# Provenance of the numbers that are not recomputed here

Numbers of the paper that come from public sources outside this repository, each with its origin, so that it can be checked.

| Number in the paper | Origin | How to check |
|---|---|---|
| 506 editions, 506 stones | OG(H)AM corpus (`lguariento/og-h-am`, folder `XML`), state of commit `9a68afd5157dec5998252cc0b6e43732b283246d` (29 Oct 2026). 510 files, 506 of them editions. | `data/corpus-manifest.yaml` and `README.md` of the repository `tei--epidoc-crosswalk` (`edition_count: 506`; "506 stones, 393 distinct places") |
| 477 bare coordinate pairs, 29 (6 %) hedged, external, prose or missing | The crosswalk assigns every findspot an `ogham:geoStatus`: asserted 477, qualified 6, textual_only 3, missing 20 (6 + 3 + 20 = 29) | Section "Coordinate status" of the `README.md` of `tei--epidoc-crosswalk` |
| Wikidata class "ogham stone", Q2016147 | Wikidata item Q2016147 | https://www.wikidata.org/wiki/Q2016147 |
| 256 Wikidata items inside Corkaguiny on 257 coordinates and 60 distinct places | `data/dingle/ogham_in_corkaguiny.csv` (flag `in_corkaguiny`); the items are concept items of several projects, not 256 stones | count rows, distinct `qid` and distinct (`lat`, `lon`) pairs in the file; Fig. 4 reads the same numbers |
| Wikidata places none of these items in Corkaguiny; P131 stops at County Kerry for 238 items and is missing for 18 | Live Wikidata, so the count can change | `python py\wikidata_check.py` (needs the network; writes `out/wikidata_check.md`) |
| Kilmore: 6 samples inside the window under every age model, 1 more under one | Labels "Age (Chron1): 6 samples in window" and "(Chron2): 7" in `data/dingle/dingle_proto.ttl` | Fig. 5B derives both numbers from these labels (`figures/fig_eval.py`) |
| BALLIN has no date younger than 4,100 BP; its one window sample comes from the uncalibrated Barnosky 1988 model | Age file of the BALLIN core, Whitlock 2010, doi:10.1594/PANGAEA.740183; the model label is in `data/dingle/dingle_proto.ttl` | open the PANGAEA file; `grep Barnosky data/dingle/dingle_proto.ttl` |
| The pollen record at Kilmore starts around AD 760 | Cole and Mitchell 2003, doi:10.1191/0959683603hl616rp | the paper's own text; not recomputed |
| 60 % string similarity in the agreement a; weights c and a | The converter `tei--epidoc-amt` (Linked Open Ogham). The AMT files in `data/ogham/amt/` are its output and the input of the checks here | The rule is in the converter, not in this repository; no sensitivity test of the threshold has been made |

Everything else the paper reports as a count is recomputed by `python py\main.py`.

## Barony identifiers (checked 2026-12-20)

Wikidata Q59419929 (Corkaguiny, instance of barony Q853565) carries P402 (OpenStreetMap relation ID) 5304974, so the pair "Q59419929 / OSM 5304974" in Fig. 3C and Fig. 4 is consistent. The OSM relation itself is tagged `wikidata=Q1127558` (Dingle Peninsula, whose own P402 is 11247814): the tag on the OSM side points to the peninsula, not to the barony. The paper uses the boundary of relation 5304974 and the Wikidata item that links to it.
