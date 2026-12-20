"""Network check for one claim of the paper: Wikidata places none of the Ogham items of the barony of Corkaguiny in it
(P131 located in stops at County Kerry).

Input : data/dingle/ogham_in_corkaguiny.csv (the Wikidata items whose coordinates lie inside the barony, found by the
        point-in-polygon test of hub_pair / the Dingle graph).
Action: asks query.wikidata.org for every item's P131 chain and counts how many chains pass a place labelled
        "Corkaguiny" and how many pass a place labelled "Kerry".
Output: out/wikidata_check.md and out/wikidata_check.json

This step needs the network, so it is not part of main.py. Run (Windows cmd, one line):
    python py\\wikidata_check.py
Standard library only.
"""
import csv
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "dingle" / "ogham_in_corkaguiny.csv"
OUT = ROOT / "out"
ENDPOINT = "https://query.wikidata.org/sparql"
UA = "ToTh2027-wikidata-check/1.0 (https://github.com/florianthiery/ToTh2027_OghamStonesAPalaeoenvironmentalRecords)"
CHUNK = 40


def sparql(query):
    data = urllib.parse.urlencode({"query": query, "format": "json"}).encode()
    req = urllib.request.Request(ENDPOINT, data=data, headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)["results"]["bindings"]
        except Exception as e:  # rate limit or timeout: wait and retry
            print(f"  retry {attempt + 1}: {e}")
            time.sleep(5 * (attempt + 1))
    sys.exit("Wikidata did not answer; try again later.")


def main():
    with open(CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    inside = [r for r in rows if r["in_corkaguiny"] == "1"]
    qids = sorted({r["qid"] for r in inside})
    print(f"{len(inside)} rows inside the barony, {len(qids)} distinct items")

    chain = defaultdict(set)          # item -> labels of everything above it via P131+
    direct = defaultdict(set)         # item -> labels of the direct P131 value
    for i in range(0, len(qids), CHUNK):
        part = qids[i:i + CHUNK]
        values = " ".join(f"wd:{q}" for q in part)
        q = f"""SELECT ?item ?anc ?ancLabel WHERE {{
          VALUES ?item {{ {values} }}
          ?item wdt:P131+ ?anc .
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}"""
        for b in sparql(q):
            chain[b["item"]["value"].rsplit("/", 1)[1]].add(b["ancLabel"]["value"])
        q = f"""SELECT ?item ?dLabel WHERE {{
          VALUES ?item {{ {values} }}
          ?item wdt:P131 ?d .
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}"""
        for b in sparql(q):
            direct[b["item"]["value"].rsplit("/", 1)[1]].add(b["dLabel"]["value"])
        print(f"  {min(i + CHUNK, len(qids))}/{len(qids)}")
        time.sleep(1.5)

    with_p131 = [q for q in qids if chain[q]]
    in_cork = [q for q in qids if any("Corkaguiny" in l for l in chain[q])]
    in_kerry = [q for q in qids if any("Kerry" in l for l in chain[q])]
    tops = defaultdict(int)
    for q in qids:
        for l in direct[q]:
            tops[l] += 1
    res = {
        "items": len(qids),
        "with_P131_chain": len(with_p131),
        "chain_passes_Corkaguiny": len(in_cork),
        "chain_passes_Kerry": len(in_kerry),
        "direct_P131_values": dict(sorted(tops.items(), key=lambda kv: -kv[1])),
        "items_without_P131": sorted(set(qids) - set(with_p131)),
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "wikidata_check.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    md = ["# Wikidata check: P131 of the Ogham items inside the barony of Corkaguiny", "",
          f"Items (distinct Q-ids inside the barony): {res['items']}",
          f"With a P131 chain: {res['with_P131_chain']}",
          f"Chain passes a place labelled Corkaguiny: {res['chain_passes_Corkaguiny']}",
          f"Chain passes a place labelled Kerry: {res['chain_passes_Kerry']}", "",
          "Direct P131 values:", ""]
    md += [f"- {k}: {v}" for k, v in res["direct_P131_values"].items()]
    md += ["", f"Items without any P131: {len(res['items_without_P131'])}", ""]
    (OUT / "wikidata_check.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
