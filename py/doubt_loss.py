#!/usr/bin/env python3
"""Doubt-loss test: does the doubt marked in the EpiDoc source reach the Ogham graph?

Independent of the shapes: the source side is counted straight from the TEI files
(unclear, supplied, gap in the edition; app/rdg in the apparatus). The graph side
is read from the AMT output (typed statements, weights).

Two questions, each with a way to fail:
 1. Source doubt vs typed statement, per stone. A stone whose source shows doubt but
    whose statements carry no type, or a stone with no doubt whose statement carries a
    type, is a loss or an invention.
 2. Weight alone vs statement. If only the normalised weight were kept, could the type
    be read back? Counted over all statements: a weight value that occurs with more
    than one type (or typed and untyped) cannot return its type.

Run (Windows cmd, one line):
  pip install rdflib lxml && python py\\doubt_loss.py
Output: out/doubt_loss.md and .json
"""
import sys, json
from pathlib import Path
from collections import defaultdict
from lxml import etree
from rdflib import Graph, Namespace, RDF

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data/ogham"
T = {"t": "http://www.tei-c.org/ns/1.0"}
FW = Namespace("http://w3id.org/fw_ontology/")
AMT = Namespace("http://academic-meta-tool.xyz/vocab#")
OG = Namespace("http://ontology.ogham.link/")
STONES = [("S-ARL-001", "gigha1"), ("I-COR-001", "coomleagh-east"), ("I-COR-030", "garranes"),
          ("I-KER-020", "ballinrannig6"), ("S-MOR-001", "dyke"), ("S-BUT-001", "blackwaterfoot-1"),
          ("S-LKS-X01", "bishop-loch")]

rows, all_st = [], []
for xml, slug in STONES:
    doc = etree.parse(str(DATA / "epidoc" / f"{xml}.xml"))
    n = {k: len(doc.xpath(f'//t:div[@type="edition"]//t:{k}', namespaces=T)) for k in ("unclear", "supplied", "gap")}
    rdg = len(doc.xpath("//t:rdg", namespaces=T))
    g = Graph().parse(str(DATA / "amt" / f"{slug}.amt.ttl"))
    sts = [s for p in (OG.hasReading, OG.hasInscriptionReading) for s in g.subjects(RDF.predicate, p)]
    typed = [s for s in sts if g.value(s, FW.hasType)]
    ws = [(round(float(g.value(s, AMT.weight)), 4), str(g.value(s, FW.hasType)).rsplit("/", 1)[-1] if g.value(s, FW.hasType) else "none") for s in sts]
    all_st += ws
    src = sum(n.values()) + rdg
    rows.append(dict(stone=slug, source_markers=n, source_rdg=rdg, source_doubt=src > 0, statements=len(sts), typed=len(typed),
                     weights=sorted({w for w, _ in ws}, reverse=True)))

by_w = defaultdict(set)
for w, t in all_st:
    by_w[w].add(t)
amb = {w for w, ts in by_w.items() if len(ts) > 1}
recover = sum(1 for w, t in all_st if w not in amb)
loss = [r["stone"] for r in rows if r["source_doubt"] and r["typed"] == 0]
invent = [r["stone"] for r in rows if not r["source_doubt"] and r["typed"] > 0]

out = ["# Doubt loss: source markers vs graph", "",
       "| stone | unclear | supplied | gap | rdg | source shows doubt | statements | typed |", "|---|---|---|---|---|---|---|---|"]
for r in rows:
    m = r["source_markers"]
    out.append(f"| {r['stone']} | {m['unclear']} | {m['supplied']} | {m['gap']} | {r['source_rdg']} | {'yes' if r['source_doubt'] else 'no'} | {r['statements']} | {r['typed']} |")
out += ["", f"Stones whose source shows doubt but no statement is typed (loss): {loss or 'none'}",
        f"Stones whose source shows no doubt but a statement is typed (invention): {invent or 'none'}",
        f"Statements: {len(all_st)}; weight values: {len(by_w)}; weight values that occur with more than one type: {len(amb)}",
        f"Statements whose type can be read back from the weight alone: {recover} of {len(all_st)}",
        "Ambiguous weights: " + "; ".join(f"{w}: {sorted(by_w[w])}" for w in sorted(amb, reverse=True)), ""]
(ROOT / "out").mkdir(exist_ok=True)
(ROOT / "out" / "doubt_loss.md").write_text("\n".join(out), encoding="utf8")
json.dump(dict(rows=rows, loss=loss, invent=invent, statements=len(all_st), weight_values=len(by_w), ambiguous=sorted(amb),
               recoverable=recover), open(ROOT / "out" / "doubt_loss.json", "w"), indent=1)
print("\n".join(out))
