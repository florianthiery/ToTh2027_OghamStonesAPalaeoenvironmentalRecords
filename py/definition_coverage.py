#!/usr/bin/env python3
"""Definition coverage: the third leg of concept - term - definition.

For each ontology the paper uses, count the classes that carry a written definition
(skos:definition, rdfs:comment or skos:scopeNote) and, for the CRM classes they reach,
those that carry a scope note. Without a local definition the differentia of a term
cannot be compared with the scope note of its anchor.

Run (Windows cmd, one line):
  pip install rdflib && python py\\definition_coverage.py
Output: out/definition_coverage.md and .json
"""
import sys, json
from pathlib import Path
from rdflib import Graph, RDF, RDFS, OWL, URIRef
from rdflib.namespace import SKOS
sys.path.insert(0, str(Path(__file__).parent))

ROOT = Path(__file__).resolve().parent.parent
OGH = ROOT / "data/ogham"
GLD = ROOT / "data/geolod/ontology"
DEF = (SKOS.definition, RDFS.comment, SKOS.scopeNote)
CRM = "http://www.cidoc-crm.org/cidoc-crm/"

def covered(g, c):
    return any(g.value(c, p) for p in DEF)

res = []
g = Graph()
for f in ("ogham.ttl", "CIDOC_CRM_v7.1.3.rdf", "CRMtex_v2.0.rdf"):
    g.parse(str(OGH / f))
local = [s for s in g.subjects(RDF.type, OWL.Class) if str(s).startswith("http://ontology.ogham.link/")]
with_def = [c for c in local if covered(g, c)]
import measure_retention as mr
anchors = set()
for c in local:
    anchors.update(mr.nearest_crm(g, c))
sc = [a for a in anchors if covered(g, a)]
res.append(dict(ontology="Ogham", classes=len(local), with_definition=len(with_def), crm_anchors=len(anchors), anchors_with_scope_note=len(sc)))

gl = Graph()
paths = list(GLD.glob("*.ttl")) if GLD.exists() else []
for p in paths:
    try: gl.parse(str(p))
    except Exception: pass
gl_cls = [s for s in gl.subjects(RDF.type, OWL.Class) if str(s).startswith("http://w3id.org/geo-lod/")]
res.append(dict(ontology="geo-lod", classes=len(gl_cls), with_definition=sum(1 for c in gl_cls if covered(gl, c)), files=len(paths)))

out = ["# Definition coverage", "", "| ontology | classes | with written definition | CRM anchors reached | anchors with scope note |", "|---|---|---|---|---|"]
for r in res:
    out.append(f"| {r['ontology']} | {r['classes']} | {r['with_definition']} | {r.get('crm_anchors', '-')} | {r.get('anchors_with_scope_note', '-')} |")
(ROOT / "out" / "definition_coverage.md").write_text("\n".join(out) + "\n", encoding="utf8")
json.dump(res, open(ROOT / "out" / "definition_coverage.json", "w"), indent=1)
print("\n".join(out))
