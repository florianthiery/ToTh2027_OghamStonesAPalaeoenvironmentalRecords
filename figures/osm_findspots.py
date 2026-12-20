"""Asks OpenStreetMap (Overpass) for Ogham/standing stones around the Dingle hub and for the Crag Cave entrance with its elevation.
Tries several public Overpass servers and waits between attempts (they are often at capacity).
Run (Windows cmd, one line):  cd /d C:\\git\\ToTh2027_KnowledgeGraph\\figures && pip install requests && python osm_findspots.py
Output: data/osm_ogham.json (stones with tags, coordinates) and data/osm_crag_cave.json (cave entrance, tag ele if mapped)."""
import json, time, requests
SERVERS = ['https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass-api.de/api/interpreter']
HDR = {'User-Agent': 'ToTh2027-figures/1.0 (florianthiery)', 'Accept': '*/*'}
Q = '''[out:json][timeout:90];
(node["historic"~"standing_stone|archaeological_site"]["inscription"~"[Oo]gham"](51.80,-11.10,52.50,-9.20);
 node["historic"="standing_stone"]["name"~"[Oo]gham"](51.80,-11.10,52.50,-9.20);
 way["historic"~"standing_stone|archaeological_site"]["name"~"[Oo]gham"](51.80,-11.10,52.50,-9.20););
out tags center;'''
Q2 = '''[out:json][timeout:60];(nwr["natural"="cave_entrance"](52.20,-9.52,52.30,-9.38);nwr["name"~"Crag Cave"](52.20,-9.52,52.30,-9.38););out tags center;'''
def ask(q, tries=8):
    wait = 5
    for i in range(tries):
        for url in SERVERS:
            try:
                r = requests.post(url, data={'data': q}, headers=HDR, timeout=150)
                if r.ok: return r.json()['elements']
                print(url.split('/')[2], r.status_code, r.text[:80].replace('\n', ' '))
            except Exception as e: print(url.split('/')[2], type(e).__name__)
        print(f'waiting {wait} s'); time.sleep(wait); wait = min(wait * 2, 120)
    raise SystemExit('no Overpass server answered, try again later')
for q, fn in ((Q, 'data/osm_ogham.json'), (Q2, 'data/osm_crag_cave.json')):
    els = ask(q); json.dump(els, open(fn, 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(fn, len(els), 'elements')
