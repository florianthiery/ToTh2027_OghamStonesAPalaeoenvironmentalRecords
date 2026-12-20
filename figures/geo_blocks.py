"""Building blocks copied from deRSE26/geographs/figs.py (figures-tmp-help). Figures for the revision of "From Relations to Graphs" (deRSE26 / ECEASST). Same style as dh2027/figures/figures.py.

Style: Fira Sans, flat colours, white background, no header or footer in the figure, edge labels as amber chips centred on
the arrow. Width 1700 px = the 420 pt text width of the ECEASST class, so 24 px type arrives at 5.9 pt (minimum: MIN_TYPE).
Everything that the graph states is read from data/ci_findspots.ttl (copy of CI/rdf/ci_findspots.ttl of
Research-Squirrel-Engineers/GeoScience-FAIRification-LOD, commit eec8fe5, CC BY 4.0); nothing of it is typed by hand.

Setup and run (Windows cmd, one line):
  cd /d C:\\git\\wikibase-static-help\\deRSE26\\figures && pip install resvg_py pillow rdflib && python figs.py [fig4] [z2] [z3]
Output: out/<name>.svg and out/<name>.png (use the PNG in LaTeX: the SVG names Fira Sans without embedding it).
"""
import csv, json, math, os, re, sys
import resvg_py
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F4, F5, F7 = (os.path.join(HERE, 'fonts/FiraSans-%d.ttf' % n) for n in (400, 500, 700))
W = 1760
MIN_TYPE = 24
INST, CLS, TERM, AMB = '#e2e8f0', '#9a3412', '#4c1d95', '#fbbf24'
INK, MUT, RED = '#1f1f1d', '#55544f', '#dc2626'
SEA, LAND, COAST = '#dce9f1', '#f3f0e7', '#b3b0a4'
PANEL_FILL, PANEL_LINE = '#fff', '#c5cdd9'               # one frame for every panel of a multi-panel figure: rounded, white, 4 px line; a pastel fill only where the panels are different kinds of thing (Fig. 5: GLM, CM)

_fonts = {}
def tw(s, size, w=400):
    k = (size, w)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype({500: F5, 700: F7}.get(w, F4), size, layout_engine=ImageFont.Layout.BASIC)
    return _fonts[k].getlength(s)
def esc(s): return s.replace('&', '&amp;').replace('<', '&lt;')

class Fig:
    def __init__(s, name, h, w=None):
        s.name, s.h, s.o, s.w = name, h, [], w or W
    def text(s, x, y, t, size=MIN_TYPE, w=400, fill=INK, anchor='middle', maxw=None):
        if size < MIN_TYPE: raise ValueError(f'{s.name}: type {size} px < {MIN_TYPE}: {t}')
        if maxw and tw(t, size, w) > maxw: raise ValueError(f'{s.name}: overflow {tw(t, size, w):.0f}>{maxw}: {t}')
        s.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Fira Sans" font-size="{size}" font-weight="{w}" fill="{fill}" text-anchor="{anchor}">{esc(t)}</text>')
    def box(s, x, y, w, h, fill, lines, stroke='#000', sw=2, r=14, tc=INK, size=MIN_TYPE, dash=False):
        da = ' stroke-dasharray="10 6"' if dash else ''
        s.o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}/>')
        n = len(lines); gap = size * 1.28; y0 = y + h / 2 - (n - 1) * gap / 2 + size * 0.34
        for i, l in enumerate(lines): s.text(x + w / 2, y0 + i * gap, l, size, 500 if (i == 0 and n > 1 and fill != '#fff') else 400, tc, maxw=w - 24)
    def chip(s, cx, cy, t, size=MIN_TYPE):
        w = tw(t, size) + 28
        s.o.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - 22:.1f}" width="{w:.1f}" height="44" rx="22" fill="{AMB}" stroke="#000" stroke-width="1.5"/>')
        s.text(cx, cy + size * 0.34, t, size)
    def arrow(s, x1, y1, x2, y2, col='#000', w=2.5):
        s.o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}" marker-end="url(#a)"/>')
    def done(s):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}">' + ('' if getattr(s, 'transparent', False) else f'<rect width="{s.w}" height="{s.h}" fill="#ffffff"/>') + ''
                '<defs><marker id="a" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="18" refX="16" refY="9" orient="auto"><path d="M0,0 L18,9 L0,18 z" fill="#000"/></marker></defs>')
        svg = head + '\n'.join(s.o) + '</svg>'
        os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
        open(os.path.join(HERE, f'out/{s.name}.svg'), 'w', encoding='utf8').write(svg)
        open(os.path.join(HERE, f'out/{s.name}.png'), 'wb').write(bytes(resvg_py.svg_to_bytes(svg_string=svg, font_files=[F4, F5, F7], skip_system_fonts=True, zoom=1.0)))
        print('wrote', s.name, f'{s.w}x{s.h}')

def shifted(f, dx, bands):
    """for figures whose content runs from x=20 to x=W-20: move it right by dx, widen the canvas by 2 dx and put one panel frame around each band (y0, y1)"""
    f.o = [f'<g transform="translate({dx},0)">'] + f.o + ['</g>']
    f.w = W + 2 * dx
    for y0, y1 in bands: pframe(f, 6, y0, f.w - 12, y1 - y0)

def down(f, dy):
    """move all content below a leading white background rect down by dy (more room above the panel titles) and grow the canvas"""
    i = 0
    while i < len(f.o) and f.o[i].startswith('<rect x="0" y="0"'): i += 1
    f.o = f.o[:i] + [f'<g transform="translate(0,{dy})">'] + f.o[i:] + ['</g>']
    f.h += dy

def pframe(f, x, y, w, h, r=18, fill=None):
    """panel frame (same in every multi-panel figure); inserted below the content, after a white background rect if there is one"""
    i = 0
    while i < len(f.o) and f.o[i].startswith('<rect x="0" y="0"'): i += 1
    f.o.insert(i, f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill or PANEL_FILL}" stroke="{PANEL_LINE}" stroke-width="4"/>')

# ---------------------------------------------------------------- data

def land():
    d = json.load(open(os.path.join(HERE, 'data_case/ne_50m_land.geojson'), encoding='utf8'))
    return [f['geometry']['coordinates'] for f in d['features'] if f['geometry']['type'] == 'Polygon'] + \
           [p for f in d['features'] if f['geometry']['type'] == 'MultiPolygon' for p in f['geometry']['coordinates']]

# ---------------------------------------------------------------- Fig. 4

def badge(f, x, y, letter, size=36):
    f.o.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="6" fill="#000" stroke="#000" stroke-width="1"/>')
    f.text(x + size / 2, y + size * 0.72, letter, 26, 500, '#fff')

# ---------------------------------------------------------------- Z3: where the showcases are

def basemap(f, mx, my, mw, lon0, lon1, lat0, lat1, latc, clip_id, stroke=1.2, grid=None, labels=True, detail=None, cities=None, landfile=None):
    kx = mw / (lon1 - lon0); ky = kx / math.cos(math.radians(latc)); mh = (lat1 - lat0) * ky
    X = lambda lon: mx + (lon - lon0) * kx
    Y = lambda lat: my + (lat1 - lat) * ky
    f.o.append(f'<clipPath id="{clip_id}"><rect x="{mx}" y="{my}" width="{mw}" height="{mh:.1f}"/></clipPath>')
    f.o.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh:.1f}" fill="{SEA}"/><g clip-path="url(#{clip_id})">')
    for poly in (json.load(open(os.path.join(HERE, landfile), encoding='utf8')) if landfile else land()):   # landfile: Natural Earth 10m land, for close-ups
        ring = poly[0]
        if max(p[0] for p in ring) < lon0 - 1 or min(p[0] for p in ring) > lon1 + 1 or max(p[1] for p in ring) < lat0 - 1 or min(p[1] for p in ring) > lat1 + 1: continue
        step = 1 if kx > 5 else 4
        d = ' '.join(('M' if i == 0 else 'L') + f'{X(p[0]):.1f},{Y(p[1]):.1f}' for i, p in enumerate(ring[::step])) + 'Z'
        f.o.append(f'<path d="{d}" fill="{LAND}" stroke="{COAST}" stroke-width="{stroke}"/>')
    if detail:                                      # lakes, rivers and country borders: (max min_zoom of the rivers, borders yes/no)
        zmax, bord = detail
        P = lambda c: ' '.join(('M' if i == 0 else 'L') + f'{X(p[0]):.1f},{Y(p[1]):.1f}' for i, p in enumerate(c))
        for lk in json.load(open(os.path.join(HERE, 'data_case/ne_eu_lakes.json'), encoding='utf8')):
            for poly in lk['p']: f.o.append(f'<path d="{P(poly[0])}Z" fill="{SEA}" stroke="{COAST}" stroke-width="{stroke}"/>')
        for rv in json.load(open(os.path.join(HERE, 'data_case/ne_eu_rivers.json'), encoding='utf8')):
            if rv['z'] <= zmax:
                for l in rv['l']: f.o.append(f'<path d="{P(l)}" fill="none" stroke="#8fb4cf" stroke-width="{2.2 if zmax > 5 else 1.6}" stroke-linejoin="round"/>')
        if bord:
            for l in json.load(open(os.path.join(HERE, 'data_case/ne_eu_borders.json'), encoding='utf8')): f.o.append(f'<path d="{P(l)}" fill="none" stroke="#8a877d" stroke-width="{1.6 if zmax > 5 else 1.2}" stroke-dasharray="7 5"/>')
    if cities:                                      # {name: label anchor}; places come from Natural Earth plus EXTRA_PLACES
        wanted = cities[1]
        for c in json.load(open(os.path.join(HERE, 'data_case/ne_eu_places.json'), encoding='utf8')) + [dict(n=k, x=v[0], y=v[1]) for k, v in EXTRA_PLACES.items()]:
            if c['n'] in wanted and lon0 <= c['x'] <= lon1 and lat0 <= c['y'] <= lat1:
                f.o.append(f'<rect x="{X(c["x"]) - 5:.1f}" y="{Y(c["y"]) - 5:.1f}" width="10" height="10" fill="{MUT}" stroke="#fff" stroke-width="1.5"/>')
                dx = -10 if wanted[c['n']] == 'end' else 10
                f.o.append(f'<text x="{X(c["x"]) + dx:.1f}" y="{Y(c["y"]) + 8:.1f}" text-anchor="{wanted[c["n"]]}" font-family="Fira Sans" font-size="{MIN_TYPE}" font-weight="400" fill="{INK}" stroke="{LAND}" stroke-width="5" paint-order="stroke">{esc(c["n"])}</text>')
    if grid:                                        # graticule inside, degree labels outside the frame
        dlon, dlat = grid
        for lo in range(math.ceil(lon0 / dlon) * dlon, int(lon1) + 1, dlon):
            f.o.append(f'<line x1="{X(lo):.1f}" y1="{my}" x2="{X(lo):.1f}" y2="{my + mh:.1f}" stroke="#fff" stroke-width="1.6" stroke-dasharray="3 6" opacity="0.95"/>')
        for la in range(math.ceil(lat0 / dlat) * dlat, int(lat1) + 1, dlat):
            f.o.append(f'<line x1="{mx}" y1="{Y(la):.1f}" x2="{mx + mw}" y2="{Y(la):.1f}" stroke="#fff" stroke-width="1.6" stroke-dasharray="3 6" opacity="0.95"/>')
    f.o.append('</g>')
    f.o.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh:.1f}" fill="none" stroke="#000" stroke-width="2"/>')
    if grid and labels:
        fmt = lambda v, p, n: f'{abs(v)}°{p if v >= 0 else n}'
        for lo in range(math.ceil(lon0 / dlon) * dlon, int(lon1) + 1, dlon):
            f.o.append(f'<line x1="{X(lo):.1f}" y1="{my + mh:.1f}" x2="{X(lo):.1f}" y2="{my + mh + 8:.1f}" stroke="#000" stroke-width="2"/>')
            if X(lo) + tw(fmt(lo, 'E', 'W'), MIN_TYPE) / 2 <= W - 4: f.text(X(lo), my + mh + 34, fmt(lo, 'E', 'W'), MIN_TYPE, 400, MUT)
        for la in range(math.ceil(lat0 / dlat) * dlat, int(lat1) + 1, dlat):
            f.o.append(f'<line x1="{mx - 8}" y1="{Y(la):.1f}" x2="{mx}" y2="{Y(la):.1f}" stroke="#000" stroke-width="2"/>')
            f.text(mx - 12, Y(la) + 8, fmt(la, 'N', 'S'), MIN_TYPE, 400, MUT, 'end')
    return X, Y, mh

