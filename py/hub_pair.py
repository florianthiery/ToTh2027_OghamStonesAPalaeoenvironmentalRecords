"""ToTh 2027: one question across the two cases. Which stones with a reading statement (AMT graphs of tei--epidoc-amt) lie
in the barony of Corkaguiny, and what do the window statements of the Dingle graph say next to them?

Join: CIIC number. The AMT stones are named stone_<CIIC>; the Wikidata items of the hub (data/dingle/ogham_in_corkaguiny.csv)
carry the CIIC number at the start of their label ('153. Ballinrannig VI ...'). The result is reported as it is.

Run (Windows cmd, one line):  pip install rdflib && python py\\hub_pair.py
Output: out/hub_pair.md
"""
import csv, re, sys
from collections import Counter
from pathlib import Path
from rdflib import Graph, Namespace, RDF
from rdflib.namespace import XSD

ROOT = Path(__file__).resolve().parent.parent
AMT_OUT = ROOT / "data/ogham/amt"
DATA = ROOT / "data/dingle"
DINGLE = DATA / "dingle_proto.ttl"
FW = Namespace("http://w3id.org/fw_ontology/"); GL = Namespace("http://w3id.org/geo-lod/"); AM = Namespace("http://academic-meta-tool.xyz/vocab#")
OG = Namespace("http://ontology.ogham.link/")

hub = {}
for r in csv.DictReader(open(DATA / "ogham_in_corkaguiny.csv", encoding="utf8")):
    m = re.match(r"(\d+)\.\s", r["label"])
    if m and r["in_corkaguiny"] == "1":
        hub[m.group(1)] = (r["qid"], r["label"].split(" (")[0])

rows = []
for f in sorted(AMT_OUT.glob("*.amt.ttl")):
    g = Graph().parse(str(f))
    by_stone = {}
    for st in [x for pr in (OG.hasReading, OG.hasInscriptionReading) for x in g.subjects(RDF.predicate, pr)]:
        by_stone.setdefault(g.value(st, RDF.subject), []).append(st)
    for s_, sts in by_stone.items():
        num = str(s_).rsplit("stone_", 1)[-1]
        types = [str(g.value(st, FW.hasType)).rsplit("/", 1)[-1] for st in sts if g.value(st, FW.hasType)]
        rows.append((num, f.name, len(sts), types, num in hub))

d = Graph().parse(str(DINGLE))
win = Counter()
for w in d.subjects(RDF.type, GL.WindowStatement):
    win[str(d.value(w, FW.hasType)).rsplit("/", 1)[-1]] += 1
out = ["# Hub pair: stones with reading statements, inside or outside the hub\n", "| CIIC / id | file | reading statements | doubt types on them | in hub |", "|---|---|---|---|---|"]
for num, fn, n, types, inhub in rows:
    out.append(f"| {num} | {fn} | {n} | {', '.join(types) or 'none'} | {'yes (' + hub[num][0] + ')' if inhub else 'no'} |")
out += ["", f"Stones with reading statements: {len({r[1] for r in rows})} ({len(rows)} reading subjects, as one stone carries two inscriptions); inside the hub: {len({r[1] for r in rows if r[4]})}.", "",
        "Dingle graph, window statements by doubt type: " + ", ".join(f"{k} {v}" for k, v in sorted(win.items())) + ".", ""]
import json
tc = Counter(t for r in rows for t in r[3]); n_all = sum(r[2] for r in rows)
cov = Counter(str(d.value(c, FW.hasType)).rsplit("/", 1)[-1] for c in d.subjects(FW.hasType, None) if (c, RDF.type, GL.WindowStatement) not in d)
json.dump({"ogham_statements": n_all, "ogham_types": dict(tc), "ogham_untyped": n_all - sum(tc.values()), "stones": len({r[1] for r in rows}),
           "stones_in_hub": sum(1 for r in rows if r[4]), "window_by_type": dict(win), "coverage_by_type": dict(cov)},
          open(ROOT / "out" / "hub_pair.json", "w"), indent=1)
ROOT.joinpath("out", "hub_pair.md").write_text("\n".join(out), encoding="utf8")
print("\n".join(out))
