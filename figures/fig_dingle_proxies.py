"""ToTh 2027 extended abstract, Fig. 4: geoscience proxies around the Dingle Peninsula, attached to one place hub.

Redrawn from figure/dingle_geo_proxies.svg of the geo-lod hand-over (Research-Squirrel-Engineers/GeoScience-FAIRification-LOD,
tag dingle-v0.1, folder dingle/) so that the type is 24 px or more on a 1760 px canvas (print legibility); the content is the
hand-over's: chain stone -> location -> hub, one E13 attribute assignment per proxy (P140 hub, P141 dataset, P177 term), and for each
proxy what it says and what it does not say about the Ogham window (AD 400-700, a working assumption of the author).
Numbers (samples in the window, distances, confidence) are read from data_dingle/proxies.json, a transcript of HANDOVER-DINGLE-ToTh.md
sections 2-4 and data/datasets.csv of the tag; nothing else is typed into the drawing.
Style: Fira Sans, amber chips (CIDOC properties) centred on the arrows, instance grey, real object green, CRM class orange, term purple.
Run (Windows cmd, one line):
  cd /d C:\\git\\figures-tmp-help\\toth2027\\figures && pip install resvg_py pillow && python fig_dingle_proxies.py
Output: out/fig_dingle_proxies.svg and .png (1760 px wide).
"""
import csv, json, os
import geo_blocks as gb
from geo_blocks import tw, INK, MUT, CLS, TERM, INST, AMB

HERE = gb.HERE
GREEN = '#166534'
DATA = json.load(open(os.path.join(HERE, 'data_dingle/proxies.json'), encoding='utf8'))
_rows = [r for r in csv.DictReader(open(os.path.join(HERE, 'data/ogham_in_corkaguiny.csv'), encoding='utf8')) if r['in_corkaguiny'] == '1']
LOCATIONS = len({(r['lat'], r['lon']) for r in _rows})  # distinct coordinate pairs of the items inside the hub


def pill(f, x, y, text, fill, tc='#fff', size=gb.MIN_TYPE, h=34, anchor='start'):
    """rounded label (class tag or term) with its left edge at x; returns its width"""
    w = tw(text, size, 500) + 24
    x0 = x if anchor == 'start' else x - w / 2
    f.o.append(f'<rect x="{x0:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="#000" stroke-width="1.5"/>')
    f.text(x0 + w / 2, y + h / 2 + size * 0.34, text, size, 500, tc)
    return w


def inst(f, cx, y, w, tag, main, sub, fill=INST, tc=INK, h=130):
    """node of the chain: a CRM class tag on top, the name, one line of detail"""
    f.o.append(f'<rect x="{cx - w / 2:.1f}" y="{y}" width="{w}" height="{h}" rx="16" fill="{fill}" stroke="#000" stroke-width="2"/>')
    pill(f, cx, y + 12, tag, CLS, anchor='middle')
    f.text(cx, y + 84, main, 28, 500, tc, maxw=w - 20)
    f.text(cx, y + 114, sub, gb.MIN_TYPE, 400, tc if fill != INST else MUT, maxw=w - 20)
    return dict(cx=cx, x0=cx - w / 2, x1=cx + w / 2, y0=y, y1=y + h, cy=y + h / 2)


def chip2(f, cx, cy, lines):
    w = max(tw(t, gb.MIN_TYPE) for t in lines) + 28; h = 44 if len(lines) == 1 else 76
    f.o.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="22" fill="{AMB}" stroke="#000" stroke-width="1.5"/>')
    for k, t in enumerate(lines): f.text(cx, cy - (len(lines) - 1) * 16 + 32 * k + 8, t, gb.MIN_TYPE)


def link(f, p, q, lines):
    """arrow p -> q with the amber chip centred on its middle"""
    f.arrow(p[0], p[1], q[0], q[1]); chip2(f, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, lines)


def card(f, x, y, w, p):
    """one proxy: name, term and place, then In window / Says / Does not say"""
    LAB, PADX = 168, 24
    rows = [('In window', p['window']), ('Says', p['says']), ('Does not say', p['not'])]
    h = 24 + 40 + 48 + sum(34 * len(v) + 8 for _, v in rows) + 10
    f.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#fff" stroke="#000" stroke-width="2"/>')
    f.text(x + PADX, y + 46, p['title'], 28, 500, INK, 'start', maxw=w - 2 * PADX)
    tx = x + PADX + pill(f, x + PADX, y + 68, p['term'], TERM, '#fff') + 14
    f.text(tx, y + 94, p['where'], gb.MIN_TYPE, 400, MUT, 'start', maxw=x + w - PADX - tx)
    yy = y + 150
    for lab, lines in rows:
        f.text(x + PADX, yy, lab, gb.MIN_TYPE, 500, CLS if lab == 'Does not say' else INK, 'start')
        for k, ln in enumerate(lines):
            f.text(x + PADX + LAB, yy + 34 * k, ln, gb.MIN_TYPE, 400, INK, 'start', maxw=w - 2 * PADX - LAB)
        yy += 34 * len(lines) + 8
    return dict(x0=x, x1=x + w, y0=y, y1=y + h, cy=y + h / 2)


def main():
    CX, NW = 212, 390                                                   # left chain: centre and width of the nodes
    GAP = 150                                                           # arrow length between chain nodes (chip centred)
    top = 20
    f = gb.Fig('fig_dingle_proxies', 1000, gb.W)
    # right: four proxy cards
    cards, y = [], top
    for p in DATA['proxies']:
        c = card(f, 1040, y, 700, p); cards.append(c); y = c['y1'] + 22
    H = max(y - 22 + 20 + 100, top + 5 * 130 + 4 * (150 + 22) + 20 + 100)  # + legend rows; the chain has five nodes
    f.h = H
    # left: chain, from the window down to the hub
    n = DATA['chain']
    win = inst(f, CX, top, NW, 'E52 Time-Span', 'Ogham window AD 400\u2013700', 'working assumption')
    prd = inst(f, CX, win['y1'] + GAP + 22, NW, 'E12 Production', 'Making of the stones', 'carries the window')
    stn = inst(f, CX, prd['y1'] + GAP + 22, NW, 'E22 Human-Made Object', 'Wikidata Ogham items', f"{n['stones']} concept items, typed E22", GREEN, '#fff')
    loc = inst(f, CX, stn['y1'] + GAP + 22, NW, 'E53 Place', 'Stone locations', f"{n['coordinates']} coordinates, {LOCATIONS} places")
    hub = inst(f, CX, loc['y1'] + GAP + 22, NW, 'E53 Place', 'Corkaguiny barony', f"{n['hub_wikidata']} \u00b7 OSM {n['hub_osm']}")
    link(f, (prd['cx'], prd['y0']), (win['cx'], win['y1']), ['P4 has time-span'])
    link(f, (stn['cx'], stn['y0']), (prd['cx'], prd['y1']), ['P108i was', 'produced by'])
    link(f, (stn['cx'], stn['y1']), (loc['cx'], loc['y0']), ['P53 has former or', 'current location'])
    link(f, (loc['cx'], loc['y1']), (hub['cx'], hub['y0']), ['P89 falls within'])
    # middle: the assertion, one per proxy
    ex, ew = 610, 330; ey = (cards[0]['y0'] + cards[-1]['y1']) / 2 - 65
    e13 = inst(f, ex, ey, ew, 'E13 Attribute Assignment', 'Proxy assertion', 'source, distance, confidence', h=130)
    link(f, (ex - 70, e13['y1']), (hub['x1'], hub['cy']), ['P140 assigned', 'attribute to'])
    for i, c in enumerate(cards):                                       # arrows leave E13 side by side, so that none crosses another
        link(f, (e13['x1'], e13['y0'] + 22 + i * 28.7), (c['x0'], c['cy']), ['P141 assigned'])
    # legend
    ly = H - 74; lx = 28
    for fill, lab, kind in ((INST, 'instance', 'box'), (GREEN, 'real object', 'box'), (CLS, 'CIDOC class', 'box'), (TERM, 'term (value of P177)', 'box'), (AMB, 'CIDOC property', 'chip')):
        f.o.append(f'<rect x="{lx}" y="{ly - 20}" width="44" height="28" rx="{14 if kind == "chip" else 6}" fill="{fill}" stroke="#000" stroke-width="1.5"/>')
        f.text(lx + 56, ly + 2, lab, gb.MIN_TYPE, 400, INK, 'start'); lx += 56 + tw(lab, gb.MIN_TYPE) + 44
    f.done()


if __name__ == '__main__':
    main()
