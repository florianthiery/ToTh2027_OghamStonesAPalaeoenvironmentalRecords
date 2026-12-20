# Ogham stones and palaeoenvironmental records: checks and figures for ToTh 2027

Supplementary repository for the extended abstract *Words that Hold the Graph Together: Classes as Terms in a Knowledge Graph of Ogham Stones and Palaeoenvironmental Records, Carrying Vagueness and Uncertainty* (ToTh 2027, Florian Thiery, Fiona Schenk, Peter A. Thiery). The counts of the paper are recomputed from here, from the input copies kept in `data/`; four numbers that come from public sources outside the repository (506 editions, 477 / 29 coordinates, the Wikidata class, P131 of the Corkaguiny items) are documented in `docs/PROVENANCE.md`, and the last of them has its own network script, `py\wikidata_check.py`.

## Run (Windows cmd, one line)

```
pip install -r requirements.txt && python py\main.py
```

Figures (after the checks): `pip install resvg_py pillow rdflib && cd figures && python build_all.py`. One check only: `python py\main.py doubt_loss`. Results go to `out/`; the files are tracked, so `git status` shows after a rerun whether any number changed. All checks are deterministic (fault seed 2027).

## What each check answers

| Step (`py/`) | Question | Paper | Output (`out/`) |
|---|---|---|---|
| `measure_retention.py` | How many classes of the Ogham ontology and of geo-lod reach a CIDOC CRM class, and how many share one? | Fig. 5A | `retention.md` |
| `hub_pair.py` | Which of the seven stones lie in the barony of Corkaguiny, and what do the Dingle window statements say? | Fig. 5B, Fig. 5C | `hub_pair.md` |
| `doubt_loss.py` | Does the doubt marked in the EpiDoc source (unclear, supplied, gap, apparatus) reach a typed statement? Can the type be read back from the weight alone? | Evaluation, Doubt | `doubt_loss.md` |
| `definition_coverage.py` | Which classes carry a written definition (the third leg of concept, term, definition)? | Evaluation, Meaning | `definition_coverage.md` |
| `gate_faults_cases.py` | Which seeded faults do the SHACL gates of the Dingle and Ogham graphs catch? | Evaluation, The gate | `gate_faults_cases.md` |
| `wikidata_check.py` (network, not in `main.py`) | Does any P131 chain of the 256 Ogham items inside the barony pass Corkaguiny? | The geoscientific case | `wikidata_check.md` |

## Layout

- `data/ogham/`: Ogham ontology (`ogham.ttl`), CIDOC CRM 7.1.3 and CRMtex 2.0, the seven EpiDoc editions (`epidoc/`) and the AMT statements made from them (`amt/`).
- `data/geolod/`: geo-lod ontology files and the findspot instances used for the retention count.
- `data/dingle/`: the Dingle graph (`dingle_proto.ttl`), its shapes, and the Wikidata Ogham items inside the barony.
- `shapes/ogham_shapes.ttl`: the gate written for the Ogham readings (required fields, weight range, weights per stone sum to 1).
- `figures/`: scripts and inputs for the five figures. `python build_all.py` (run inside `figures/`, after `py/main.py`) rebuilds them into `figures/out/`. `figures/README.md` is the working log of the figure scripts; paths in it refer to the original working folder.

## What the checks are not

The ontology, the weight rule and the seeded faults are ours, and there is no external ground truth. The counts describe what the graphs and shapes show; they are not a validation against independent data.

## Sources and licences

Code: MIT (`LICENSE`). Data copies keep the licence of their source: CIDOC CRM and CRMtex (CC BY 4.0), Wikidata (CC0), OpenStreetMap (ODbL), Neotoma (CC BY 4.0), BALLIN pollen profile on PANGAEA (CC BY-NC 3.0), SISAL v3 (CC BY), Tephrabase (own terms, free for academic use). The licence of the Ogham ontology and of the EpiDoc editions is that of the OG(H)AM corpus and the Linked Open Ogham repositories they were copied from.

## Cite

See `CITATION.cff`.
