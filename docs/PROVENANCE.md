# Provenance of the counts that are not recomputed here

Four numbers of the paper come from public sources outside this repository. Each has a stated origin so that it can be checked.

| Number in the paper | Origin | How to check |
|---|---|---|
| 506 editions, 506 stones | OG(H)AM corpus (`lguariento/og-h-am`, folder `XML`), state of commit `9a68afd5157dec5998252cc0b6e43732b283246d` (29 Oct 2026). 510 files, 506 of them editions. | `data/corpus-manifest.yaml` and `README.md` of the repository `tei--epidoc-crosswalk` (`edition_count: 506`; "506 stones, 393 distinct places") |
| 477 bare coordinate pairs, 29 (6 %) hedged, external, prose or missing | The crosswalk assigns every findspot an `ogham:geoStatus`: asserted 477, qualified 6, textual_only 3, missing 20 (6 + 3 + 20 = 29) | Section "Coordinate status" of the `README.md` of `tei--epidoc-crosswalk` |
| Wikidata class "ogham stone", Q2016147 | Wikidata item Q2016147 | https://www.wikidata.org/wiki/Q2016147 |
| Wikidata places none of the 256 items inside Corkaguiny in it (P131 stops at County Kerry) | Live Wikidata, so the count can change | `python py\wikidata_check.py` (needs the network; writes `out/wikidata_check.md`) |

Everything else the paper reports as a count is recomputed by `python py\main.py`.
