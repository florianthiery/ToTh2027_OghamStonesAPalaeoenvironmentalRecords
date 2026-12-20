"""ToTh 2027 extended abstract, Fig. 1: one Ogham stone (CIIC 178, Coumeenoole North) as a case.

(A) photographs of the stone (collage), (B) where it stands (Kerry, Dingle peninsula, Dunmore Head), (C) what the TEI/EpiDoc to
CIDOC CRM crosswalk (LinkedOpenOgham/tei--epidoc-crosswalk) states about it.
Style: deRSE26/geographs of figures-tmp-help (STYLE.md): Fira Sans, panel badges, amber chips centred on the arrows, colours by role
(term purple, CRM class orange, real object green, literal white). Nothing in panel C is typed by hand: every triple is read from
data_case/ogham_stone_046.ttl (excerpt of out/places.crm.ttl, crosswalk commit 0617f40).
Run (Windows cmd, one line):
  cd /d C:\\git\\ToTh2027_KnowledgeGraph\\figures && pip install resvg_py pillow rdflib && python fig_case_stone.py
Photographs: put the three files into data_case/photos/ (see PHOTOS below); the script makes the cut-outs.
Output: out/fig_case_stone.svg and .png (1760 px wide).
"""
import base64, io, json, math, os
from PIL import Image, ImageOps
from rdflib import Graph, Namespace, RDF, RDFS, URIRef
import geo_blocks as gb
from geo_blocks import tw, esc, INK, MUT, RED, AMB, CLS, TERM, SEA

HERE = gb.HERE
GREEN = '#166534'                                             # real object
CRM, OGH = Namespace('http://www.cidoc-crm.org/cidoc-crm/'), Namespace('http://ontology.ogham.link/')
DATA = Namespace('http://data.ogham.link/crm/'); GEO = Namespace('http://www.opengis.net/ont/geosparql#')
STONE_ID = 'I_KER_046'
PHOTOS = {'i': 'photos/20220827_121453.jpg', 'ii': 'photos/20220827_121718.jpg', 'iii': 'photos/20220827_131935.jpg'}      # whole photographs, no cut-outs


# ---------------------------------------------------------------- data of panel C, read from the crosswalk excerpt
def read_graph():
    g = Graph(); g.parse(os.path.join(HERE, 'data_case/ogham_stone_046.ttl'), format='turtle')
    st = DATA['stone_' + STONE_ID]; fs = DATA['findspot_' + STONE_ID]
    assert (st, RDF.type, OGH.OghamStone) in g and (st, RDF.type, CRM['E22_Human-Made_Object']) in g
    assert (fs, RDF.type, CRM.E53_Place) in g
    ident = str(g.value(st, CRM.P1_is_identified_by)); assert ident == 'I-KER-046'
    assert g.value(st, CRM.P53_has_former_or_current_location) == fs
    ptype = str(g.value(g.value(fs, CRM.P2_has_type), RDFS.label)); assert ptype == 'findspot'
    wkt = str(g.value(fs, GEO.asWKT)); town = g.value(fs, CRM.P89_falls_within)
    tl = [str(o) for o in g.objects(town, RDFS.label) if o.language == 'en'][0]
    county = g.value(town, CRM.P89_falls_within); cl = [str(o) for o in g.objects(county, RDFS.label) if o.language == 'en'][0]
    ccty = g.value(county, CRM.P89_falls_within)
    lon, lat = [float(v) for v in wkt.replace('POINT(', '').replace(')', '').split()]
    return dict(ident=ident, ptype=ptype, wkt=wkt, town=tl, county=cl, lon=lon, lat=lat, country=str([o for o in g.objects(ccty, RDFS.label)][0]) if ccty else None)


# ---------------------------------------------------------------- panel A: photograph collage
def tile(key, w, h):
    """the whole photograph `key` (no cut-out), scaled to w x h pixels (the ratio of the file), embedded as JPEG"""
    im = ImageOps.exif_transpose(Image.open(os.path.join(HERE, 'data_case', PHOTOS[key]))).convert('RGB')
    im = im.resize((int(w * 2), int(h * 2)), Image.LANCZOS)            # 2x for sharp print
    b = io.BytesIO(); im.save(b, 'JPEG', quality=86)
    return base64.b64encode(b.getvalue()).decode()


def ratio(key):
    im = ImageOps.exif_transpose(Image.open(os.path.join(HERE, 'data_case', PHOTOS[key]))); return im.size[0] / im.size[1]


def collage(f, x, y, avail_w, H):
    """whole photographs: two upright ones side by side on top (i, ii), the group photo across the full width below (iii); H = height"""
    gap = 10; ri, rii, riii = ratio('i'), ratio('ii'), ratio('iii')
    h3 = avail_w / riii; h12 = H - h3 - gap                           # height of the top row
    w1, w2 = h12 * ri, h12 * rii
    x0 = x + (avail_w - (w1 + gap + w2)) / 2
    for key, (tx, ty, tw_, th_) in {'i': (x0, y, w1, h12), 'ii': (x0 + w1 + gap, y, w2, h12), 'iii': (x, y + h12 + gap, avail_w, h3)}.items():
        f.o.append(f'<image x="{tx:.1f}" y="{ty:.1f}" width="{tw_:.1f}" height="{th_:.1f}" preserveAspectRatio="none" href="data:image/jpeg;base64,{tile(key, tw_, th_)}"/>')
        f.o.append(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{tw_:.1f}" height="{th_:.1f}" fill="none" stroke="#000" stroke-width="2"/>')
        f.o.append(f'<rect x="{tx + 8:.1f}" y="{ty + 8:.1f}" width="40" height="40" rx="6" fill="#000"/>')
        f.text(tx + 28, ty + 38, key, 28, 500, '#fff')


# ---------------------------------------------------------------- helpers for panel C
def title(f, x, y, letter, text):
    gb.badge(f, x, y, letter, 40)
    f.text(x + 56, y + 30, text, 28, 500, INK, 'start')


def node(f, cx, y, w, lines, fill, tc='#fff', h=None, stroke='#000', r=14, dash=False, sw=2):
    h = h or (24 + 32 * len(lines))
    f.box(cx - w / 2, y, w, h, fill, lines, stroke=stroke, sw=sw, r=r, tc=tc, dash=dash)
    return dict(cx=cx, x0=cx - w / 2, x1=cx + w / 2, y0=y, y1=y + h, cy=y + h / 2)


def chip2(f, cx, cy, lines):
    w = max(tw(t, gb.MIN_TYPE) for t in lines) + 28; h = 44 if len(lines) == 1 else 76
    f.o.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="22" fill="{AMB}" stroke="#000" stroke-width="1.5"/>')
    for k, t in enumerate(lines): f.text(cx, cy - (len(lines) - 1) * 16 + 32 * k + 8, t, gb.MIN_TYPE)


def edge(f, a, b, lines, kind='h'):
    """arrow a to b with an amber chip centred on its middle; kind h: right edge of a to left edge of b, v: bottom of a to top of b, up: top of a to bottom of b"""
    if kind == 'h': p, q = (a['x1'], a['cy']), (b['x0'], b['cy'])
    elif kind == 'v': p, q = (a['cx'], a['y1']), (b['cx'], b['y0'])
    else: p, q = (a['cx'], a['y0']), (b['cx'], b['y1'])
    f.arrow(p[0], p[1], q[0], q[1]); chip2(f, (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, lines)


def subclass(f, child, parent):
    """rdfs:subClassOf: vertical line with a hollow triangle at the parent, no chip"""
    x = child['cx']; y1 = child['y0']; y2 = parent['y1']
    f.o.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2 + 22}" stroke="#000" stroke-width="2.5"/>')
    f.o.append(f'<path d="M{x},{y2 + 1} L{x - 13},{y2 + 24} L{x + 13},{y2 + 24}Z" fill="#fff" stroke="#000" stroke-width="2.5" stroke-linejoin="round"/>')


# ---------------------------------------------------------------- the figure
def main():
    d = read_graph(); lat, lon = d['lat'], d['lon']
    ROW = 6; PAD = 28; TH = 76; CH = 860                              # frame top, padding, title height, content height of row 1
    H1 = TH + CH + 62                                               # height of the frames A and B
    CY = ROW + H1 + 16; HC = 720                                    # panel C
    f = gb.Fig('fig_case_stone', CY + HC + 12, gb.W)
    # ---- A
    xa, wa = 6, 760
    gb.pframe(f, xa, ROW, wa, H1)
    title(f, xa + PAD, ROW + 22, 'A', 'Ogham stone CIIC 178')
    collage(f, xa + PAD, ROW + TH, wa - 2 * PAD, CH)
    f.text(xa + wa / 2, ROW + TH + CH + 40, 'Photos: Florian and Peter Thiery, CC BY 4.0', gb.MIN_TYPE, 400, MUT)
    # ---- B
    xb, wb = 782, gb.W - 782 - 6
    gb.pframe(f, xb, ROW, wb, H1)
    title(f, xb + PAD, ROW + 22, 'B', 'Findspot on the Dingle peninsula, Co. Kerry')
    LF = 'data_case/osm_land_kerry.json'
    places = json.load(open(os.path.join(HERE, 'data_case/osm_places_kerry.json'), encoding='utf8')); pl = lambda n: next(q for q in places if q['n'] == n)
    late = []
    def mark(Xf, Yf, q, anchor, peak=False, off=None, out=None):
        px_, py_ = Xf(q['x']), Yf(q['y']); txt = q['n']; w_ = tw(txt, gb.MIN_TYPE) + 18; h_ = 34
        if not off: off = ((24 + w_ / 2) if anchor == 'start' else -(24 + w_ / 2), 0)
        bx_, by_ = px_ + off[0] - w_ / 2, py_ + off[1] - h_ / 2
        o = out if out is not None else f.o
        o.append(f'<line x1="{px_:.1f}" y1="{py_:.1f}" x2="{bx_ + w_ / 2:.1f}" y2="{by_ + h_ / 2:.1f}" stroke="{MUT}" stroke-width="1.5"/>')
        o.append(f'<rect x="{bx_:.1f}" y="{by_:.1f}" width="{w_:.1f}" height="{h_}" rx="8" fill="#fff" fill-opacity="0.92" stroke="{MUT}" stroke-width="1.5"/>')
        o.append(f'<text x="{bx_ + w_ / 2:.1f}" y="{by_ + 25:.1f}" text-anchor="middle" font-family="Fira Sans" font-size="{gb.MIN_TYPE}" font-weight="400" fill="{INK}">{esc(txt)}</text>')
        if peak: o.append(f'<path d="M{px_ - 8:.1f},{py_ + 6:.1f} L{px_:.1f},{py_ - 9:.1f} L{px_ + 8:.1f},{py_ + 6:.1f}Z" fill="#8a5a2b" stroke="#fff" stroke-width="1.5"/>')
        else: o.append(f'<rect x="{px_ - 5:.1f}" y="{py_ - 5:.1f}" width="10" height="10" fill="{MUT}" stroke="#fff" stroke-width="1.5"/>')
    my = ROW + TH; latc = 52.1
    # regional map (left)
    rx, rw = xb + PAD, 440; rlon0, rlon1 = -10.72, -9.12
    kyr = (rw / (rlon1 - rlon0)) / math.cos(math.radians(latc)); rlat1 = 52.86; rlat0 = rlat1 - CH / kyr
    X, Y, mh = gb.basemap(f, rx, my, rw, rlon0, rlon1, rlat0, rlat1, latc, 'cs_r', 1.0, grid=(1, 1), labels=False, detail=(3, False), cities=None, landfile=LF)
    f.o.append('<g clip-path="url(#cs_r)">')
    for n, anc, o in (('Tralee', 'start', (30, -34)), ('Killarney', 'end', (-20, 46)), ('Cahersiveen', 'start', (20, 40)), ('Killorglin', 'start', (30, -38))):
        if rlat0 <= pl(n)['y'] <= rlat1: mark(X, Y, pl(n), anc, off=o, out=late)
    f.o.append('</g>')
    m0, m1, n0, n1 = -10.60, -10.10, 51.99, 52.40                    # extent of the close-up
    fx0, fx1, fy0, fy1 = X(m0), X(m1), Y(n1), Y(n0)
    # close-up (right)
    cw_ = 440; cx0 = xb + wb - PAD - cw_
    kyc = (cw_ / (m1 - m0)) / math.cos(math.radians(latc)); ch_ = (n1 - n0) * kyc
    cy0 = my + (CH - ch_) / 2
    for ay_, by_ in ((fy0, cy0), (fy1, cy0 + ch_)):
        f.o.append(f'<line x1="{fx1:.1f}" y1="{ay_:.1f}" x2="{cx0}" y2="{by_:.1f}" stroke="{RED}" stroke-width="2" stroke-dasharray="8 5"/>')
    f.o.append(f'<rect x="{fx0:.1f}" y="{fy0:.1f}" width="{fx1 - fx0:.1f}" height="{fy1 - fy0:.1f}" fill="none" stroke="{RED}" stroke-width="3"/>')
    f.o.extend(late)
    # Ireland as overview, lower right corner of the regional map
    jw = 150; jl0, jl1, jb0, jb1 = -11.0, -5.3, 50.9, 55.5
    jh = (jb1 - jb0) * (jw / (jl1 - jl0)) / math.cos(math.radians(53.4)); jx, jy = rx + rw - jw - 20, my + mh - jh - 20
    f.o.append(f'<rect x="{jx - 6}" y="{jy - 6}" width="{jw + 12}" height="{jh + 12:.1f}" fill="#fff"/>')
    JX, JY, jh = gb.basemap(f, jx, jy, jw, jl0, jl1, jb0, jb1, 53.4, 'cs_j', 0.8, grid=None, labels=False, detail=None, cities=None)
    f.o.append(f'<rect x="{JX(rlon0):.1f}" y="{JY(rlat1):.1f}" width="{JX(rlon1) - JX(rlon0):.1f}" height="{JY(rlat0) - JY(rlat1):.1f}" fill="none" stroke="{INK}" stroke-width="3"/>')
    X2, Y2, ih2 = gb.basemap(f, cx0, cy0, cw_, m0, m1, n0, n1, latc, 'cs_c', 1.2, grid=None, labels=False, detail=None, cities=None, landfile=LF)
    f.o.append('<g clip-path="url(#cs_c)">')
    mark(X2, Y2, pl('Mount Brandon'), 'start', peak=True, off=(-190, -34)); mark(X2, Y2, pl('Dunquin'), 'end', off=(-10, -42))
    mark(X2, Y2, pl('Ventry'), 'middle', off=(30, 60)); mark(X2, Y2, pl('Dingle'), 'middle', off=(30, -44))
    f.o.append('</g>')
    f.o.append(f'<rect x="{cx0}" y="{cy0:.1f}" width="{cw_}" height="{ih2:.1f}" fill="none" stroke="{RED}" stroke-width="3"/>')
    qx, qy = X2(lon), Y2(lat)
    ct = f'{lat} N, {abs(lon)} W'; cwid = tw(ct, gb.MIN_TYPE, 500) + 24; cyy = qy + 96
    f.o.append(f'<line x1="{qx:.1f}" y1="{cyy - 20:.1f}" x2="{qx:.1f}" y2="{qy:.1f}" stroke="{RED}" stroke-width="3"/>')
    cxx = max(qx - cwid / 2, cx0 + 10)
    f.o.append(f'<rect x="{cxx:.1f}" y="{cyy - 20:.1f}" width="{cwid:.1f}" height="40" rx="10" fill="#fff" stroke="{RED}" stroke-width="3"/>')
    f.text(cxx + cwid / 2, cyy + 8, ct, gb.MIN_TYPE, 500)
    f.o.append(f'<circle cx="{qx:.1f}" cy="{qy:.1f}" r="10" fill="{RED}" stroke="#fff" stroke-width="3"/>')
    f.o.append(f'<text x="{rx}" y="{ROW + TH + CH + 40}" font-family="Fira Sans" font-size="{gb.MIN_TYPE}" font-style="italic" fill="{MUT}">Map data: © OpenStreetMap contributors, Natural Earth</text>')
    # ---- C: what the crosswalk states
    gb.pframe(f, 6, CY, gb.W - 12, HC)
    title(f, 6 + PAD, CY + 22, 'C', 'The same stone in the TEI/EpiDoc to CIDOC CRM crosswalk')
    y = CY + TH
    xs, xf, xt = 205, 925, 1575                                        # centres of the three columns: stone, findspot, townland
    E22 = node(f, xs, y, 360, ['crm:E22_Human-Made_Object'], CLS); E53 = node(f, xf, y, 360, ['crm:E53_Place'], CLS)
    OS = node(f, xs, y + 100, 360, ['ogham:OghamStone'], CLS); OP = node(f, xf, y + 100, 360, ['ogham:Place'], CLS)
    ST = node(f, xs, y + 290, 360, ['Coumeenoole North', 'CIIC 178'], GREEN); FS = node(f, xf, y + 290, 400, ['findspot of ' + d['ident']], GREEN, h=88)
    TN = node(f, xt, y + 290, 300, [d['town']], GREEN, h=88); CO = node(f, xt, y + 500, 300, [d['county']], GREEN)
    ID = node(f, xs, y + 500, 360, [d['ident']], '#fff', tc=INK, r=0)
    TY = node(f, xf - 125, y + 500, 180, [d['ptype']], TERM); WK = node(f, xf + 175, y + 500, 380, [d['wkt']], '#1f1f1d')
    subclass(f, OS, E22); subclass(f, OP, E53)
    edge(f, ST, OS, ['rdf:type'], 'up'); edge(f, FS, OP, ['rdf:type'], 'up')
    edge(f, ST, FS, ['P53 has former or', 'current location'])
    edge(f, FS, TN, ['P89 falls within'])
    edge(f, TN, CO, ['P89 falls within'], 'v')
    edge(f, ST, ID, ['P1 is identified by'], 'v')
    f.arrow(FS['cx'] - 125, FS['y1'], TY['cx'], TY['y0']); chip2(f, TY['cx'], (FS['y1'] + TY['y0']) / 2, ['P2 has type'])
    f.arrow(FS['cx'] + 175, FS['y1'], WK['cx'], WK['y0']); chip2(f, WK['cx'], (FS['y1'] + WK['y0']) / 2, ['geo:asWKT'])
    f.done()


if __name__ == '__main__':
    main()
