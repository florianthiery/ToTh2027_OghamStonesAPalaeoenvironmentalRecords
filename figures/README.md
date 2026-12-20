# figures.py: figures for the ToTh 2027 extended abstract

Builds `out/fig*.svg` and `out/fig*.png` (Fira Sans, 1760 px wide, English, no title or footer inside the figure). Fonts and the drawing toolkit (`svgkit.py`, `fira.py`) are included.

## Setup and run (Windows cmd, one line)

```
cd /d C:\git\figures-tmp-help\toth2027\figures && pip install resvg_py pillow && python figures.py
```

## Figures

- `fig1_five_stations`: one Ogham stone and the data around it in five stations. 1 Archaeology and hubs (Wikidata item, OSM node, EpiDoc edition, bound by wikibase-static; hub term anchored to `crm:E22`; holy well E26 against water well E25). 2 Geoscience (geo-lod, Campanian Ignimbrite findspots as RO-Crate, anchored to `crm:E53` Place). 3 Software (Chublet item or MD.cff, `crmdig:D14`, keywords shared with the other stations). 4 Designed ontology (LEGO pyramid, Minimal Brick Ontology; AI-made models and readings stay beliefs, `crminf:I4`). 5 The SHACL gate across all stations.
- `fig1_four_stations`: superseded four-station draft (hubs, FAIR Digital Object, designed ontology, gate).
- `fig1_three_stations`: the earlier three-station draft (R1 Meaning, R2 Anchor, R3 Findability), kept for reference; superseded.

All edge labels are CIDOC CRM properties (P2, P67, P129) as amber chips centred on the arrows. Colours: term purple, CRM class orange, real object green, record or file grey, property amber. Not yet checked against the CRM and CRMinf scope notes: the domains of P138 (E36 Visual Item) and of P67 and P129 for the CRMinf classes.

## Status

First draft. The class anchors for holy well (E26) and water well (E25) follow the decisions of 2026-11-18 in the `wd-` satellites; check them against the current `data/crm.csv` before the paper is submitted.

## fig_case_stone.py (Fig. 1 candidate: Ogham stone CIIC 178 as a case)

(A) photographs (whole, no cut-outs; originals in `data_case/photos/`), (B) regional map and close-up, (C) the stone in the TEI/EpiDoc to CIDOC CRM crosswalk, read from `data_case/ogham_stone_046.ttl` (excerpt of `out/places.crm.ttl`, tei--epidoc-crosswalk, commit 0617f40). Building blocks in `geo_blocks.py` come from `deRSE26/geographs/figs.py`. Photographs: Florian and Peter Thiery, CC BY 4.0. Maps: OpenStreetMap contributors (ODbL), Natural Earth (public domain).
Run (Windows cmd): `cd /d C:\git\figures-tmp-help\toth2027\figures && pip install resvg_py pillow rdflib && python fig_case_stone.py`
This repository is the working place; the LaTeX repository only gets the final image (`img/fig_case_stone.png`/`.pdf`).

## fig_dingle_proxies.py (Fig. 4: geoscience proxies around the Dingle Peninsula)

Redrawn from `figure/dingle_geo_proxies.svg` of the geo-lod hand-over (Research-Squirrel-Engineers/GeoScience-FAIRification-LOD, tag `dingle-v0.1`, folder `dingle/`, MIT) with type of 24 px or more on a 1760 px canvas. The numbers are a transcript of the hand-over in `data_dingle/proxies.json`. Datasets keep their own licences (see `dingle/LICENCE.md` of the tag); the figure shows counts and identifiers only.
Run (Windows cmd): `cd /d C:\git\figures-tmp-help\toth2027\figures && pip install resvg_py pillow && python fig_dingle_proxies.py`
`figures.py` now draws station 2 of `fig1_five_stations` as the Dingle strand (E13 attribute assignment with a term as value of P177) and the place hub as the bridge between stations 1 and 2.
