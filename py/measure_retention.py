"""ToTh 2027: how much of a term's meaning is kept at the CIDOC CRM anchor?

For each station, count the source terms (classes or values), the CRM-family classes they reach through
rdfs:subClassOf, and how many distinct source terms share one CRM class (the collapse).
A term that reaches no CRM class keeps its meaning only as a label.

Run (Windows cmd, one line):
  pip install rdflib && python py\\measure_retention.py
Inputs: data/ (inside this repository). Output: out/retention.md and out/retention.json
"""
import collections
import json
import sys
from pathlib import Path

from rdflib import Graph, Namespace, RDF, RDFS, URIRef

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CRM = ("http://www.cidoc-crm.org/cidoc-crm/", "http://www.ics.forth.gr/isl/CRMsci/", "http://www.ics.forth.gr/isl/CRMgeo/",
       "http://www.cidoc-crm.org/extensions/crmarchaeo/", "http://www.ics.forth.gr/isl/CRMdig/",
       "http://www.cidoc-crm.org/extensions/crmtex/", "http://www.cidoc-crm.org/extensions/crmba/",
       "http://www.cidoc-crm.org/extensions/crminf/", "http://www.ics.forth.gr/isl/CRMinf/")
OUT = ROOT / "out"


def is_crm(u):
    return str(u).startswith(CRM)


def nearest_crm(g, c):
    """Nearest CRM-family ancestors (breadth first); the term itself counts when it is a CRM class."""
    if is_crm(c):
        return {c}
    seen, layer = {c}, [c]
    while layer:
        found, nxt = [], []
        for x in layer:
            for p in g.objects(x, RDFS.subClassOf):
                if isinstance(p, URIRef) and p not in seen:
                    seen.add(p)
                    (found if is_crm(p) else nxt).append(p)
        if found:
            return set(found)
        layer = nxt
    return set()


def short(u):
    return str(u).rstrip("/").split("/")[-1].split("#")[-1]


def summarise(name, terms, g, note=""):
    groups = collections.defaultdict(list)
    lost = []
    for t in sorted(terms, key=str):
        a = nearest_crm(g, t)
        if not a:
            lost.append(short(t))
        for x in a:
            groups[short(x)].append(short(t))
    return {
        "station": name, "terms": len(terms), "reach_crm": len(terms) - len(lost), "no_crm": len(lost),
        "distinct_crm_classes": len(groups), "largest_group": max((len(v) for v in groups.values()), default=0),
        "groups": {k: sorted(v) for k, v in sorted(groups.items())}, "lost": lost, "note": note,
    }


def load(paths):
    g = Graph()
    for p in paths:
        try:
            g.parse(str(p))
        except Exception as e:  # a file that does not parse is reported, not hidden
            print("skip", p, str(e)[:80])
    return g


def main():
    res = []
    # 1 Ogham: the classes of the Ogham ontology
    g = load([DATA / "ogham/ogham.ttl", DATA / "ogham/CIDOC_CRM_v7.1.3.rdf", DATA / "ogham/CRMtex_v2.0.rdf"])
    classes = {s for s in g.subjects(RDF.type, URIRef("http://www.w3.org/2002/07/owl#Class"))
               if str(s).startswith("http://ontology.ogham.link/")}
    res.append(summarise("1 Ogham ontology (classes)", classes, g))
    # 2 geo-lod: types of the findspot instances, and the descriptive spatial types
    g = load(list((DATA / "geolod/ontology").glob("*.ttl")) + list((DATA / "geolod/ontology/vocab").glob("*.ttl")) + [DATA / "geolod/ci/ci_findspots.ttl"])
    inst = {o for s, o in g.subject_objects(RDF.type) if str(s).startswith("http://w3id.org/geo-lod/ci/") and isinstance(o, URIRef)}
    res.append(summarise("2a geo-lod CI (instance types)", inst, g))
    GL = Namespace("http://w3id.org/geo-lod/")
    vals = collections.Counter(o for s, o in g.subject_objects(GL.hasSpatialType))
    x = summarise("2b geo-lod CI (spatial type values)", set(vals), g, "values of geolod:hasSpatialType")
    x["findspots_per_value"] = {short(k): v for k, v in vals.most_common()}
    res.append(x)
    OUT.mkdir(exist_ok=True)
    (OUT / "retention.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["| Station | terms | reach a CRM class | no CRM class | distinct CRM classes | largest group |", "|---|---|---|---|---|---|"]
    for x in res:
        lines.append(f"| {x['station']} | {x['terms']} | {x.get('reach_crm', '')} | {x.get('no_crm', '')} | {x.get('distinct_crm_classes', '')} | {x.get('largest_group', '')} |")
    (OUT / "retention.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
