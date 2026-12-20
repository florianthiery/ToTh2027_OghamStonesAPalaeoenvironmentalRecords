"""ToTh 2027 extended abstract, Fig. 5: what the checks show (A) what the class keeps, (B) what the graphs answer, (C) which doubt is typed.

All numbers are read from data_eval/retention.json and data_eval/hub_pair.json (copies of eval/out of ToTh2027_KnowledgeGraph);
nothing is typed into the drawing. Style as the other figures: Fira Sans, >= 24 px at 1760 px, panel letters as black boxes.
Run (Windows cmd, one line):  cd /d C:\\git\\figures-tmp-help\\toth2027\\figures && pip install resvg_py pillow && python fig_eval.py
Output: out/fig_eval.svg and .png
"""
import json, os
import geo_blocks as gb
from geo_blocks import tw, INK, MUT, CLS, TERM
from fig_case_stone import title, GREEN

HERE = gb.HERE
GREY = '#e2e8f0'
ret = {r['station']: r for r in json.load(open(os.path.join(HERE, 'data_eval/retention.json'), encoding='utf8'))}
import re
_ttl = open(os.path.join(HERE, 'data/dingle_proto.ttl'), encoding='utf8').read()
_k = [int(x) for x in re.findall(r'Age \(Chron\d\): (\d+) samples in window', _ttl)]
DATASET_STATEMENTS = len(re.findall(r'samples in window', _ttl))  # one statement per age model and dataset
KIL_EVERY, KIL_ONE = min(_k), max(_k) - min(_k)  # samples inside under every Kilmore age model, and under one only
hp = json.load(open(os.path.join(HERE, 'data_eval/hub_pair.json'), encoding='utf8'))
PAD, TH = 28, 76


def bar(f, x, y, bw, k, n, fill, label, lw):
    f.text(x, y + 8, label, gb.MIN_TYPE, 400, INK, 'start', maxw=lw - 12)
    bx = x + lw
    f.o.append(f'<rect x="{bx}" y="{y - 14}" width="{bw}" height="32" rx="5" fill="{GREY}" stroke="#000" stroke-width="1.5"/>')
    if k: f.o.append(f'<rect x="{bx}" y="{y - 14}" width="{bw * k / n:.1f}" height="32" rx="5" fill="{fill}" stroke="#000" stroke-width="1.5"/>')
    f.text(bx + bw + 16, y + 8, f'{k} of {n}', gb.MIN_TYPE, 700, INK, 'start')


def wrap(t, w):
    out, cur = [], ''
    for word in t.split():
        if tw((cur + ' ' + word).strip(), gb.MIN_TYPE) <= w: cur = (cur + ' ' + word).strip()
        else: out.append(cur); cur = word
    return out + [cur]


R1, HA = 6, 510
HC = 330
f = gb.Fig('fig_eval', R1 + HA + 16 + HC + 12, gb.W)
wA = wB = (gb.W - 12 - 16) // 2
xA, xB = 6, 6 + wA + 16

# ---- A: what the class keeps
gb.pframe(f, xA, R1, wA, HA); title(f, xA + PAD, R1 + 22, 'A', 'What the class keeps')
y = R1 + TH + 30
for lab, key in (('Ogham classes', '1 Ogham ontology (classes)'), ('geo-lod instance types', '2a geo-lod CI (instance types)'), ('geo-lod spatial type values', '2b geo-lod CI (spatial type values)')):
    r = ret[key]; bar(f, xA + PAD, y, 170, r['reach_crm'], r['terms'], CLS, lab, 380); y += 50
o = ret['1 Ogham ontology (classes)']
e22 = len(o['groups']['E22_Human-Made_Object']); nd = o['distinct_crm_classes']
bar(f, xA + PAD, y, 170, e22, o['terms'], TERM, 'Ogham classes sharing E22', 380); y += 50
f.o.append(f'<rect x="{xA + PAD}" y="{y + 4}" width="26" height="26" rx="5" fill="{CLS}" stroke="#000" stroke-width="1.5"/>')
f.text(xA + PAD + 40, y + 24, 'reaches a CIDOC CRM class', gb.MIN_TYPE, 400, INK, 'start')
f.o.append(f'<rect x="{xA + PAD + 400}" y="{y + 4}" width="26" height="26" rx="5" fill="{GREY}" stroke="#000" stroke-width="1.5"/>')
f.text(xA + PAD + 440, y + 24, 'stays a label', gb.MIN_TYPE, 400, INK, 'start')
y += 36
f.o.append(f'<rect x="{xA + PAD}" y="{y + 4}" width="26" height="26" rx="5" fill="{TERM}" stroke="#000" stroke-width="1.5"/>')
f.text(xA + PAD + 40, y + 24, 'shares E22 as the nearest class', gb.MIN_TYPE, 400, INK, 'start')
y += 62
for ln in wrap(f"The {o['terms']} Ogham classes reach {nd} CRM classes; {e22} of the {o['terms']}, among them the stone and its collection, share E22 Human-Made Object, so the nearest CRM class alone does not keep the difference.", wA - 2 * PAD):
    f.text(xA + PAD, y, ln, gb.MIN_TYPE, 400, MUT, 'start'); y += 32

# ---- B: what the graphs answer
gb.pframe(f, xB, R1, wB, HA); title(f, xB + PAD, R1 + 22, 'B', 'Questions the graphs answer')
qs = [('Stones with a reading statement inside the hub?', f"{hp['stones_in_hub']} of {hp['stones']}"),
      ('Kilmore samples in AD 400\u2013700 under every age model, under one only?', f'{KIL_EVERY} | {KIL_ONE}'),
      ('Window statements typed vague, FW?', f"{hp['window_by_type']['Vagueness']} | {hp['window_by_type']['FuzzinessWobbliness']}"),
      ('Coverage statements typed FW?', f"{hp['coverage_by_type']['FuzzinessWobbliness']} of {DATASET_STATEMENTS}")]
y = R1 + TH + 30
for q, a in qs:
    pw_ = max(110, tw(a, 28, 700) + 36); lines = wrap(q, wB - 2 * PAD - pw_ - 24)
    mid = y + 12 + (len(lines) - 1) * 16
    for i, ln in enumerate(lines): f.text(xB + PAD, mid - (len(lines) - 1) * 16 + i * 32, ln, gb.MIN_TYPE, 400, INK, 'start')
    f.o.append(f'<rect x="{xB + wB - PAD - pw_}" y="{mid - 24}" width="{pw_}" height="48" rx="24" fill="{CLS}" stroke="#000" stroke-width="1.5"/>')
    f.text(xB + wB - PAD - pw_ / 2, mid + 10, a, 28, 700, '#fff'); y += 36 + 32 * len(lines) + 10
f.text(xB + PAD, R1 + HA - 28, 'Each answer is a count on the graphs.', gb.MIN_TYPE, 400, MUT, 'start')

# ---- C: which doubt is typed
CY = R1 + HA + 16
gb.pframe(f, 6, CY, gb.W - 12, HC); title(f, 6 + PAD, CY + 22, 'C', 'Doubt by type')
names = {'Uncertainty': ('Uncertainty', GREEN), 'FuzzinessWobbliness': ('FW', CLS), 'Vagueness': ('Vagueness', TERM)}
yy = CY + TH + 30
f.text(6 + PAD, yy, f"Ogham readings ({hp['ogham_statements']} statements, {hp['stones']} stones)", gb.MIN_TYPE, 700, INK, 'start')
x0 = 6 + PAD
rows = [(names[k][0], v, names[k][1]) for k, v in sorted(hp['ogham_types'].items(), key=lambda kv: -kv[1])] + [('no type', hp['ogham_untyped'], '#9aa3af')]
y2 = yy + 44
for lab, n, col in rows:
    f.text(x0, y2 + 8, lab, gb.MIN_TYPE, 400, INK, 'start')
    f.o.append(f'<rect x="{x0 + 190}" y="{y2 - 14}" width="{n * 26}" height="32" rx="5" fill="{col}" stroke="#000" stroke-width="1.5"/>')
    f.text(x0 + 190 + n * 26 + 14, y2 + 8, str(n), gb.MIN_TYPE, 700, INK, 'start'); y2 += 46
x1 = 6 + gb.W // 2 + 10
f.text(x1, yy, 'Dingle window statements', gb.MIN_TYPE, 700, INK, 'start')
y2 = yy + 44
lvl = [('sample, vague', hp['window_by_type']['Vagueness'], TERM), ('sample, FW', hp['window_by_type']['FuzzinessWobbliness'], CLS), ('coverage, FW', hp['coverage_by_type']['FuzzinessWobbliness'], CLS)]
for lab, n, col in lvl:
    f.text(x1, y2 + 8, lab, gb.MIN_TYPE, 400, INK, 'start')
    f.o.append(f'<rect x="{x1 + 230}" y="{y2 - 14}" width="{n * 26}" height="32" rx="5" fill="{col}" stroke="#000" stroke-width="1.5"/>')
    f.text(x1 + 230 + n * 26 + 14, y2 + 8, str(n), gb.MIN_TYPE, 700, INK, 'start'); y2 += 46
f.text(x1, y2 + 20, 'Weights are a modelling rule, not probabilities.', gb.MIN_TYPE, 400, MUT, 'start')
f.done()
