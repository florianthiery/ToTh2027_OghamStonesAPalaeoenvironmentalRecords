"""ToTh 2027: seeded-fault test of the gate on the paper's own graphs (Ogham readings and Dingle).

Both graphs conform on the published state. Each fault type is applied to a fixed random sample (seed 2027, at most 100,
in practice the whole small pool) of nodes in a copy of the graph, the gate is run, and the injected nodes found in the
report are counted. Meaning faults keep the form valid; the gate is not expected to see them, and the table shows it.

Run (Windows cmd, one line):
  pip install rdflib pyshacl && python py\\gate_faults_cases.py
Output: out/gate_faults_cases.md and out/gate_faults_cases.json
"""
import json, random, sys
from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF, URIRef, BNode
from rdflib.namespace import XSD
from pyshacl import validate

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SH = Namespace("http://www.w3.org/ns/shacl#")
CRM = Namespace("http://www.cidoc-crm.org/cidoc-crm/")
DCT = Namespace("http://purl.org/dc/terms/")
DCAT = Namespace("http://www.w3.org/ns/dcat#")
GL = Namespace("http://w3id.org/geo-lod/")
FW = Namespace("http://w3id.org/fw_ontology/")
AMT = Namespace("http://academic-meta-tool.xyz/vocab#")
OG = Namespace("http://ontology.ogham.link/")
RDFNS = RDF
N = 100


def run(data, shapes):
    conforms, rg, _ = validate(data, shacl_graph=shapes, inference="none", advanced=True)
    viol, warn = set(), set()
    for r in rg.subjects(RDF.type, SH.ValidationResult):
        node = rg.value(r, SH.focusNode)
        (warn if rg.value(r, SH.resultSeverity) == SH.Warning else viol).add(node)
    return conforms, viol, warn


def copy(g):
    c = Graph()
    for t in g: c.add(t)
    return c


def trial(res, graph_name, name, kind, g0, shapes, pool, mutate, focus, rnd):
    pool = sorted(pool, key=str)
    sample = rnd.sample(pool, min(N, len(pool)))
    g = copy(g0)
    touched = [n for n in sample if mutate(g, n, rnd, pool)]
    conf, viol, warn = run(g, shapes)
    fo = (lambda n: focus(g, n)) if focus else (lambda n: n)
    found = sum(1 for n in touched if fo(n) in viol)
    warned = sum(1 for n in touched if fo(n) not in viol and fo(n) in warn)
    res.append({"graph": graph_name, "fault": name, "kind": kind, "injected": len(touched), "found": found, "found_as_warning": warned})
    print(graph_name, name, len(touched), found, warned)


def drop(p):
    def m(g, n, rnd, pool):
        if (n, p, None) not in g: return False
        g.remove((n, p, None)); return True
    return m


def replace(p, val):
    def m(g, n, rnd, pool):
        if (n, p, None) not in g: return False
        g.set((n, p, val)); return True
    return m


def swap_with_other(p):
    """Meaning fault: n takes the value of p from another node in the pool that has a different value."""
    def m(g, n, rnd, pool):
        mine = g.value(n, p)
        others = [o for o in pool if o != n and g.value(o, p) is not None and g.value(o, p) != mine]
        if mine is None or not others: return False
        g.set((n, p, g.value(rnd.choice(others), p))); return True
    return m


def dingle(res, rnd):
    g0 = Graph(); g0.parse(str(ROOT / "data/dingle/dingle_proto.ttl"))
    shapes = Graph(); shapes.parse(str(ROOT / "data/dingle/dingle_shapes.ttl"))
    conf, bv, bw = run(g0, shapes)
    res.append({"graph": "Dingle", "fault": "(none) baseline", "kind": "baseline", "injected": 0, "found": 0,
                "note": f"conforms={conf}, violations={len(bv)}, warnings={len(bw)}"})
    ws = list(g0.subjects(RDF.type, GL.WindowStatement)); da = list(g0.subjects(RDF.type, GL.DatingAssignment))
    ds = list(g0.subjects(RDF.type, DCAT.Dataset)); pa = list(g0.subjects(RDF.type, GL.ProxyAssertion))
    wc = list(g0.subjects(RDF.type, GL.WindowCoverage))
    t = lambda *a: trial(res, "Dingle", *a[:3], g0, shapes, a[3], a[4], None, rnd)
    for name, pool, mut in [
        ("window statement: age model removed (P33)", ws, drop(CRM.P33_used_specific_technique)),
        ("window statement: dating assignment removed (P15)", ws, drop(CRM.P15_was_influenced_by)),
        ("window statement: inWindow removed", ws, drop(GL.inWindow)),
        ("window statement: type removed (P2)", ws, drop(CRM.P2_has_type)),
        ("window statement: type outside the list", ws, replace(CRM.P2_has_type, URIRef("http://example.org/NotAType"))),
        ("window coverage: type outside the list", wc, replace(CRM.P2_has_type, URIRef("http://example.org/NotAType"))),
        ("dataset: title removed", ds, drop(DCT.title)),
        ("dataset: spatial coverage removed", ds, drop(DCT.spatial)),
        ("dataset: licence removed", ds, drop(DCT.license)),
        ("proxy assertion: confidence outside the list", pa, replace(GL.confidence, Literal("certain"))),
        ("proxy assertion: distance removed", pa, drop(GL.distanceKm))]:
        trial(res, "Dingle", name, "form", g0, shapes, pool, mut, None, rnd)
    for name, pool, mut in [
        ("window statement: age model swapped for another one", ws, swap_with_other(CRM.P33_used_specific_technique)),
        ("window statement: type swapped for another statement's", ws, swap_with_other(CRM.P2_has_type)),
        ("window statement: inWindow swapped for another's", ws, swap_with_other(GL.inWindow))]:
        trial(res, "Dingle", name, "meaning", g0, shapes, pool, mut, None, rnd)


def ogham(res, rnd):
    import glob
    g0 = Graph()
    for f in sorted(glob.glob(str(ROOT / "data/ogham/amt/*.amt.ttl"))): g0.parse(f)
    for s in set(g0.subjects(FW.hasMethod, None)): g0.add((s, RDF.type, OG.ReadingStatement))
    for st in list(g0.subjects(RDF.type, OG.ReadingStatement)):
        g0.add((g0.value(st, RDFNS.subject), RDF.type, OG.ReadingSubject))
    shapes = Graph(); shapes.parse(str(ROOT / "shapes/ogham_shapes.ttl"))
    conf, bv, bw = run(g0, shapes)
    res.append({"graph": "Ogham", "fault": "(none) baseline", "kind": "baseline", "injected": 0, "found": 0,
                "note": f"conforms={conf}, violations={len(bv)}, warnings={len(bw)}"})
    st = [s for s in g0.subjects(RDF.type, OG.ReadingStatement) if s not in bw]
    stwt = [s for s in g0.subjects(RDF.type, OG.ReadingStatement)]

    def wsum(g, n, rnd, pool):  # halve the weight (still valid): the weights of the stone no longer sum to 1
        w = g.value(n, AMT.weight)
        if w is None: return False
        nv = Literal(f"{float(w) / 2:.4f}", datatype=XSD.decimal)
        g.set((n, AMT.weight, nv)); return True

    def swap_weight_in_stone(g, n, rnd, pool):  # exchange weights of two readings of one stone: sum preserved
        stone = g.value(n, RDFNS.subject)
        sib = [o for o in pool if o != n and g.value(o, RDFNS.subject) == stone and g.value(o, AMT.weight) != g.value(n, AMT.weight)]
        if not sib: return False
        o = rnd.choice(sib); a, b = g.value(n, AMT.weight), g.value(o, AMT.weight)
        g.set((n, AMT.weight, b)); g.set((o, AMT.weight, a)); return True

    def type_swap(g, n, rnd, pool):  # vagueness <-> uncertainty, FW -> uncertainty: still a valid type
        t = g.value(n, FW.hasType)
        if t is None: return False
        g.set((n, FW.hasType, FW.Vagueness if t == FW.Uncertainty else FW.Uncertainty)); return True

    for name, pool, mut in [
        ("reading: method removed", stwt, drop(FW.hasMethod)),
        ("reading: evidence removed", stwt, drop(FW.derivedFrom)),
        ("reading: weight removed", stwt, drop(AMT.weight)),
        ("reading: type removed", st, drop(FW.hasType)),
        ("reading: type outside the list", st, replace(FW.hasType, URIRef("http://example.org/NotAType"))),
        ("reading: weight out of range (1.7)", stwt, replace(AMT.weight, Literal("1.7", datatype=XSD.decimal)))
        ]:
        trial(res, "Ogham", name, "form", g0, shapes, pool, mut, None, rnd)
    trial(res, "Ogham", "reading: weight changed, sum no longer 1", "form", g0, shapes, stwt, wsum,
          lambda g, n: g.value(n, RDFNS.subject), rnd)
    for name, pool, mut in [
        ("reading: type swapped (vagueness / uncertainty)", st, type_swap),
        ("reading: weights swapped between two readings of a stone", stwt, swap_weight_in_stone)]:
        trial(res, "Ogham", name, "meaning", g0, shapes, pool, mut, None, rnd)


def main():
    OUT.mkdir(exist_ok=True)
    rnd = random.Random(2027)
    res = []
    dingle(res, rnd); ogham(res, rnd)
    (OUT / "gate_faults_cases.json").write_text(json.dumps(res, indent=1), encoding="utf8")
    L = ["# Seeded faults on the paper's own graphs (seed 2027)", "",
         "| graph | fault | kind | injected | flagged as violation | flagged only as warning | missed |", "|---|---|---|---|---|---|---|"]
    for r in res:
        if r["kind"] == "baseline":
            L.append(f"| {r['graph']} | {r['fault']} | baseline | 0 | | | {r['note']} |"); continue
        miss = r["injected"] - r["found"] - r["found_as_warning"]
        L.append(f"| {r['graph']} | {r['fault']} | {r['kind']} | {r['injected']} | {r['found']} | {r['found_as_warning']} | {miss} |")
    (OUT / "gate_faults_cases.md").write_text("\n".join(L) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
