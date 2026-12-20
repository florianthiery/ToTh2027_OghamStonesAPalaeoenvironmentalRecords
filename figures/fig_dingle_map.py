"""ToTh 2027, Fig. 3: the Dingle hub. (A) findspots of Ogham stones in the barony of Corkaguiny and the four proxy sites,
(B) how one proxy (Crag Cave, SISAL entity 196) is stated in the graph. Style of fig_case_stone.py (Fig. 2B map, Fig. 2C graph).
Nothing is typed by hand: points from data/ogham_in_corkaguiny.csv (Wikidata coordinates of the Ogham items, one E53 findspot each),
polygons from data/baronies.geojson (OpenStreetMap, ODbL), the assertion from data/dingle_proto.ttl (geo-lod, branch dingle).
Run (Windows cmd, one line):
  cd /d C:\\git\\ToTh2027_KnowledgeGraph\\figures && pip install resvg_py pillow rdflib shapely && python fig_dingle_map.py
Output: out/fig_dingle_map.svg and .png (1760 px wide)."""
import base64, io
from PIL import Image
import csv, json, math
from rdflib import Graph, Namespace, RDF, RDFS, URIRef
from shapely.geometry import shape
import geo_blocks as gb
from geo_blocks import tw, esc, INK, MUT, AMB, CLS, TERM, SEA
from fig_case_stone import title, node, edge, subclass, GREEN

HERE = gb.HERE
CRM, GL = Namespace('http://www.cidoc-crm.org/cidoc-crm/'), Namespace('http://w3id.org/geo-lod/')
DGL, GEO = Namespace('http://w3id.org/geo-lod/dingle/'), Namespace('http://www.opengis.net/ont/geosparql#')
DCT, SKOS = Namespace('http://purl.org/dc/terms/'), Namespace('http://www.w3.org/2004/02/skos/core#')
GREY = '#e2e8f0'
LF = 'data_case/osm_land_kerry.json'

# ---------------------------------------------------------------- data
g = Graph(); g.parse(f'{HERE}/data/dingle_proto.ttl')
def lit(s, p): return str(next(g.objects(s, p)))
ASS = {k: DGL['assertion/' + k] for k in ('kilmore-pollen', 'ballin-pollen', 'crag-cave-cc3', 'ballygisheen-tephra')}
def km(k): return lit(ASS[k], GL.distanceKm)
A = ASS['crag-cave-cc3']
ds = next(g.objects(A, CRM.P141_assigned)); hub = next(g.objects(A, CRM.P140_assigned_attribute_to)); typ = next(g.objects(A, CRM.P177_assigned_property_of_type))
place = next(g.objects(ds, DCT.spatial)); wkt = lit(next(g.objects(place, GEO.hasGeometry)), GEO.asWKT)
wd = str(next(g.objects(hub, SKOS.exactMatch))).rsplit('/', 1)[-1]
site = next(g.subjects(CRM.P53_has_former_or_current_location, place)); site_lab = lit(site, RDFS.label)
wd_site = 'wd:' + str(next(g.objects(site, SKOS.exactMatch))).rsplit('/', 1)[-1]; osm_site = 'osm:' + '/'.join(str(next(g.objects(site, SKOS.closeMatch))).split('/')[-2:])
conf, dist = lit(A, GL.confidence), lit(A, GL.distanceKm)
ds_title = lit(ds, DCT.title); ds_id = lit(ds, DCT.identifier).split(':')[-1].replace('=', ' ')
lon_c, lat_c = (float(v) for v in wkt[wkt.index('(') + 1:-1].split())
rows = list(csv.DictReader(open(f'{HERE}/data/ogham_in_corkaguiny.csv', encoding='utf8')))
GJ = json.load(open(f'{HERE}/data/baronies.geojson', encoding='utf8'))

# ---------------------------------------------------------------- layout
ROW, PAD, TH = 6, 28, 76
LON0, LON1, LAT0, LAT1 = -10.80, -9.34, 51.92, 52.40
latc = 52.1
MW = gb.W - 12 - 2 * PAD
MH = (LAT1 - LAT0) * (MW / (LON1 - LON0)) / math.cos(math.radians(latc))
HA = TH + MH + 112
PHW = (gb.W - 12 - 2 * PAD - 2 * 10) / 3; PHH = PHW * 9 / 16
HP = TH + PHH + 62                                                  # photo panel A
ROW = 6 + HP + 16                                                   # map panel starts below it
CY = ROW + HA + 16; HC = 1100
f = gb.Fig('fig_dingle_map', int(CY + HC + 12), gb.W)

# ---- A: photographs of Crag Cave
PHOTOS = ['ireland2019_1191_20190803_113329.jpg', 'ireland2019_1204_20190803_122109.jpg', 'ireland2019_1251_20190803_125336.jpg']
gb.pframe(f, 6, 6, gb.W - 12, HP)
title(f, 6 + PAD, 6 + 22, 'A', 'Crag Cave, Castlemaine, Co. Kerry')
for i, fn in enumerate(PHOTOS):
    im = Image.open(f'{HERE}/data_dingle/photos/{fn}').convert('RGB').resize((int(PHW * 2), int(PHH * 2)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=86)
    tx = 6 + PAD + i * (PHW + 10); ty = 6 + TH
    f.o.append(f'<image x="{tx:.1f}" y="{ty:.1f}" width="{PHW:.1f}" height="{PHH:.1f}" preserveAspectRatio="none" href="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"/>')
    f.o.append(f'<rect x="{tx:.1f}" y="{ty:.1f}" width="{PHW:.1f}" height="{PHH:.1f}" fill="none" stroke="#000" stroke-width="2"/>')
    f.o.append(f'<rect x="{tx + 8:.1f}" y="{ty + 8:.1f}" width="40" height="40" rx="6" fill="#000"/>')
    f.text(tx + 28, ty + 38, ['i', 'ii', 'iii'][i], 28, 500, '#fff')
f.text(gb.W / 2, 6 + TH + PHH + 40, 'Photos: Florian Thiery, 3 August 2019, CC BY 4.0', gb.MIN_TYPE, 400, MUT)

# ---- A: map
gb.pframe(f, 6, ROW, gb.W - 12, HA)
title(f, 6 + PAD, ROW + 22, 'B', 'Findspots of Ogham stones in the barony of Corkaguiny and four record sites')
mx, my = 6 + PAD, ROW + TH
X, Y, mh = gb.basemap(f, mx, my, MW, LON0, LON1, LAT0, LAT1, latc, 'dm', 1.2, grid=None, labels=False, detail=(3, False), cities=None, landfile=LF)
f.o.append('<g clip-path="url(#dm)">')
labels = []
for ft in GJ['features']:
    nm = ft['properties']['name']; hubf = nm == 'Corkaguiny'
    gm = ft['geometry']; polys = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
    d = ''.join('M' + 'L'.join(f'{X(lo):.1f},{Y(la):.1f}' for lo, la in ring) + 'Z' for poly in polys for ring in poly)
    f.o.append(f'<path d="{d}" fill="{"#fff" if hubf else "none"}" fill-opacity="0.35" fill-rule="evenodd" stroke="{"#000" if hubf else "#6b7280"}" stroke-width="{3 if hubf else 1.5}" stroke-linejoin="round" stroke-dasharray="{"" if hubf else "9 6"}"/>')
    if not hubf:
        sh = shape(gm); pt = (max(sh.geoms, key=lambda q: q.area) if gm['type'] == 'MultiPolygon' else sh).representative_point()
        labels.append((nm, pt.x, pt.y))
for nm, lo, la in labels:
    x, y = X(lo), Y(la)
    if mx + 90 < x < mx + MW - 90 and my + 40 < y < my + mh - 40:
        f.o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Fira Sans" font-size="{gb.MIN_TYPE}" font-style="italic" text-anchor="middle" fill="{MUT}" stroke="{gb.LAND}" stroke-width="5" paint-order="stroke">{esc(nm)}</text>')
OSMS = json.load(open(f'{HERE}/data/osm_sites.geojson', encoding='utf8'))
for ft in [q for q in OSMS['features'] if q['properties']['tags'].get('boundary')]:                                                       # OSM objects at the two inner proxy sites
    gm = ft['geometry']; polys = gm['coordinates'] if gm['type'] == 'MultiPolygon' else [gm['coordinates']]
    d = ''.join('M' + 'L'.join(f'{X(lo):.1f},{Y(la):.1f}' for lo, la in ring) + 'Z' for poly in polys for ring in poly)
    lake = ft['properties']['tags'].get('natural') == 'water'
    f.o.append(f'<path d="{d}" fill="{"#7fb3d5" if lake else "none"}" stroke="{"#1f4e79" if lake else TERM}" stroke-width="3" stroke-linejoin="round"/>')
n_f = 0
for r in rows:                                                                     # findspots inside the hub only
    if r['in_corkaguiny'] != '1': continue
    n_f += 1; f.o.append(f'<circle cx="{X(float(r["lon"])):.1f}" cy="{Y(float(r["lat"])):.1f}" r="5.5" fill="{GREEN}" stroke="#fff" stroke-width="1.5"/>')
def callout(px, py, txt, off, kind):
    w = tw(txt, gb.MIN_TYPE) + 22; h = 36; bx, by = px + off[0] - w / 2, py + off[1] - h / 2
    f.o.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{bx + w / 2:.1f}" y2="{by + h / 2:.1f}" stroke="#000" stroke-width="2"/>')
    f.o.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{w:.1f}" height="{h}" rx="9" fill="#fff" fill-opacity="0.94" stroke="{"#000" if kind == "p" else MUT}" stroke-width="{2 if kind == "p" else 1.5}"/>')
    f.o.append(f'<text x="{bx + w / 2:.1f}" y="{by + 27:.1f}" text-anchor="middle" font-family="Fira Sans" font-size="{gb.MIN_TYPE}" font-weight="400" fill="{INK}">{esc(txt)}</text>')
    if kind == 'p': f.o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="12" fill="{TERM}" stroke="#fff" stroke-width="3"/><circle cx="{px:.1f}" cy="{py:.1f}" r="13.5" fill="none" stroke="#000" stroke-width="1.5"/>')
    else: f.o.append(f'<rect x="{px - 6:.1f}" y="{py - 6:.1f}" width="12" height="12" fill="#000" stroke="#fff" stroke-width="2"/>')
callout(X(-10.2768), Y(52.143), 'Dingle town', (-60, 80), 't')
PRX = [('Kilmore, KLM 1 (pollen)', 52.2048, -10.1658, 'kilmore-pollen', (150, -80)), ('BALLIN, Ballinloghig (pollen)', 52.2000, -10.308333, 'ballin-pollen', (-200, -90)),
       ('Crag Cave, CC3 (stalagmite)', lat_c, lon_c, 'crag-cave-cc3', (-150, -70)), ('Ballygisheen Bog (tephra)', 51.9667, -9.9, 'ballygisheen-tephra', (150, 50))]
for nm, la, lo, k, off in PRX: callout(X(lo), Y(la), f'{nm} · {km(k)} km', off, 'p')
f.o.append('</g>')
f.o.append(f'<rect x="{mx}" y="{my}" width="{MW}" height="{mh:.1f}" fill="none" stroke="#000" stroke-width="2"/>')
bx_, by_ = X(-10.0), Y(52.183)
f.o.append(f'<text x="{bx_:.1f}" y="{by_:.1f}" font-family="Fira Sans" font-size="28" font-weight="500" fill="{INK}" stroke="{gb.LAND}" stroke-width="6" paint-order="stroke">Corkaguiny</text>')
# Ireland overview, upper right
jw = 150; jl0, jl1, jb0, jb1 = -11.0, -5.3, 50.9, 55.5
jh = (jb1 - jb0) * (jw / (jl1 - jl0)) / math.cos(math.radians(53.4)); jx, jy = mx + 24, my + 24
f.o.append(f'<rect x="{jx - 6}" y="{jy - 6}" width="{jw + 12}" height="{jh + 12:.1f}" fill="#fff"/>')
JX, JY, jh = gb.basemap(f, jx, jy, jw, jl0, jl1, jb0, jb1, 53.4, 'dj', 0.8, grid=None, labels=False, detail=None, cities=None)
f.o.append(f'<rect x="{JX(LON0):.1f}" y="{JY(LAT1):.1f}" width="{JX(LON1) - JX(LON0):.1f}" height="{JY(LAT0) - JY(LAT1):.1f}" fill="none" stroke="{INK}" stroke-width="3"/>')
# scale bar and north arrow, lower left
k10 = 10 / 111.32 * (MW / (LON1 - LON0)) / math.cos(math.radians(latc)) * math.cos(math.radians(latc))
k10 = 10 / (111.32 * math.cos(math.radians(latc))) * (MW / (LON1 - LON0))
sxp, syp = mx + 40, my + mh - 40
f.o.append(f'<path d="M{sxp:.1f},{syp:.1f}h{k10:.1f}M{sxp:.1f},{syp - 9:.1f}v18M{sxp + k10:.1f},{syp - 9:.1f}v18" stroke="#000" stroke-width="3"/>')
f.o.append(f'<text x="{sxp + k10 / 2:.1f}" y="{syp - 16:.1f}" text-anchor="middle" font-family="Fira Sans" font-size="{gb.MIN_TYPE}" fill="{INK}" stroke="{gb.SEA}" stroke-width="5" paint-order="stroke">10 km</text>')
# legend under the map, then the credit
ly = my + mh + 40; lx = mx
for kind, lab in (('dot', f'findspot (E53), {n_f} coordinates'), ('prx', 'record site, km from Dingle town'), ('bar', 'Corkaguiny barony'), ('osm', 'Kilmore townland (OSM)')):
    if kind == 'osm': f.o.append(f'<rect x="{lx}" y="{ly - 20}" width="32" height="24" rx="4" fill="none" stroke="{TERM}" stroke-width="3"/>')
    elif kind == 'dot': f.o.append(f'<circle cx="{lx + 10}" cy="{ly - 8}" r="7" fill="{GREEN}"/>')
    elif kind == 'prx': f.o.append(f'<circle cx="{lx + 10}" cy="{ly - 8}" r="11" fill="{TERM}" stroke="#000" stroke-width="1.5"/>')
    else: f.o.append(f'<rect x="{lx}" y="{ly - 20}" width="32" height="24" rx="4" fill="#fff" stroke="#000" stroke-width="3"/>')
    f.text(lx + 44, ly, lab, gb.MIN_TYPE, 400, INK, 'start'); lx += 44 + tw(lab, gb.MIN_TYPE) + 44
f.o.append(f'<text x="{mx}" y="{ly + 40}" font-family="Fira Sans" font-size="{gb.MIN_TYPE}" font-style="italic" fill="{MUT}">Map data: © OpenStreetMap contributors (ODbL), Natural Earth, Wikidata</text>')

# ---- B: the Crag Cave assertion
gb.pframe(f, 6, CY, gb.W - 12, HC)
title(f, 6 + PAD, CY + 22, 'C', 'One proxy in the graph: the Crag Cave stalagmite')
y = CY + TH
E13 = node(f, 560, y, 420, ['crm:E13_Attribute_Assignment'], CLS); PA = node(f, 560, y + 100, 420, ['geolod:ProxyAssertion'], CLS)
E53 = node(f, 1440, y + 100, 300, ['crm:E53_Place'], CLS)
AS = node(f, 560, y + 290, 1000, ['assertion ' + str(A).rsplit('/', 1)[-1]], GREEN)
HB = node(f, 1440, y + 290, 300, ['Corkaguiny', 'barony'], GREEN, h=88); WD = node(f, 1440, y + 500, 300, ['wd:' + wd], GREY, tc=INK)
DS = node(f, 200, y + 500, 300, [ds_title.split(' (')[0], '(' + ds_title.split(' (')[1]], GREEN, h=120)
TY = node(f, 480, y + 500, 240, [str(next(g.objects(typ, SKOS.prefLabel)))], TERM); CF = node(f, 720, y + 500, 130, [conf], '#fff', tc=INK, r=0); DI = node(f, 990, y + 500, 150, [dist], '#fff', tc=INK, r=0)
PL = node(f, 200, y + 700, 300, ['Location of', 'Crag Cave'], GREEN, h=88)
ST = node(f, 830, y + 700, 400, ['Crag Cave', '(SISAL site 98)'], GREEN, h=88); ST['lab'] = site_lab
WS = node(f, 1440, y + 700, 300, [wd_site], GREY, tc=INK, h=88)
PT = node(f, 200, y + 900, 300, [wkt], '#1f1f1d', h=56); OS = node(f, 830, y + 900, 400, [osm_site], GREY, tc=INK, h=56)
subclass(f, PA, E13)
edge(f, AS, PA, ['rdf:type'], 'up'); edge(f, HB, E53, ['rdf:type'], 'up')
edge(f, AS, HB, ['P140 assigned', 'attribute to'])
edge(f, HB, WD, ['skos:exactMatch'], 'v')
from fig_case_stone import chip2
for src_x, dst, lines in ((200, DS, ['P141 assigned']), (480, TY, ['P177 assigned', 'property of type']), (720, CF, ['geolod:confidence']), (990, DI, ['geolod:distanceKm'])):
    f.arrow(src_x, AS['y1'], dst['cx'], dst['y0']); chip2(f, (src_x + dst['cx']) / 2, (AS['y1'] + dst['y0']) / 2, lines)
edge(f, DS, PL, ['dct:spatial'], 'v')
f.arrow(ST['x0'], ST['cy'], PL['x1'], PL['cy']); chip2(f, (ST['x0'] + PL['x1']) / 2, ST['cy'], ['P53 has former or', 'current location'])
edge(f, ST, WS, ['skos:exactMatch']); edge(f, ST, OS, ['skos:closeMatch'], 'v'); edge(f, PL, PT, ['geo:asWKT'], 'v')
f.done()
