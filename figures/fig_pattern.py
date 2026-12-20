"""Fig. 1: one statement pattern for both cases (Ogham reading, Dingle sample against the window).
Edge labels are CIDOC CRM properties; fwO names appear in the node text. Canvas 1460 px wide, so that 20 px text is about 6 pt in print.
Run: python fig_pattern.py  (needs figures.py next to it)."""
import figures as F
from figures import Fig, GREEN, GREY, ORANGE, PURPLE, AMBER, svgkit, tw

W, PH = 1460, 440
NW, NH, STEP = 320, 92, 106
CW = 320                                 # centre node width
NS, CS = 21, 20                          # node and chip text size

def chip2(s, cx, cy, lines, size=CS):
    w = max(tw(t, size) for t in lines) + 28
    h = round(size * 1.25 * len(lines) + 14)
    s.o.append(f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h}" rx="{min(h / 2, 22)}" fill="{AMBER}" stroke="#000" stroke-width="1.4"/>')
    for i, t in enumerate(lines):
        yy = cy + (i - (len(lines) - 1) / 2) * size * 1.25
        s.o.append(f'<text x="{cx:.1f}" y="{yy:.1f}" text-anchor="middle" dominant-baseline="central" font-size="{size}" fill="#000">{svgkit.escape(t)}</text>')
    s.chips.append((" ".join(lines), (cx - w / 2, cy - h / 2, w, h)))

def panel(s, y, title, tag, letter):
    s.rect(20, y, W - 40, PH, F.PANEL, stroke="none", sw=0, rx=26, check=False)
    s.o.append(f'<rect x="38" y="{y + 14}" width="44" height="44" rx="6" fill="#000"/>')
    s.text(60, y + 36, letter, 28, True, "#fff", anchor="middle")
    s.text(96, y + 30, title, 25, True, F.INK, maxw=W - 140)
    s.text(96, y + 62, tag, 20, False, F.MUTED, maxw=W - 140)

def case(s, y0, title, tag, centre, left, right, note, letter):
    panel(s, y0, title, tag, letter)
    cx = W / 2
    c = s.node(cx - CW / 2, y0 + 90, CW, 2 * STEP + NH, centre[0], centre[1], ORANGE, NS)
    for side, items in (("l", left), ("r", right)):
        n_items = len(items)
        for i, (h, ls, fill, lab) in enumerate(items):
            y = y0 + 90 + i * STEP + (0 if n_items == 3 else STEP / 2)
            x = 40 if side == "l" else W - 40 - NW
            n = s.node(x, y, NW, NH, h, ls, fill, NS)
            a, b = ((c["l"][0], n["r"][1]), n["r"]) if side == "l" else ((c["r"][0], n["l"][1]), n["l"])
            s.arrow([a, b], ends=(c["name"], n["name"]), sw=2.2)
            chip2(s, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, lab)
    s.text(60, y0 + PH - 22, note, 20, False, F.MUTED, maxw=W - 100)

def fig_pattern():
    s = Fig(W, 2 * PH + 100)
    case(s, 20, "Ogham: one reading of Gigha 1", "the reified AMT statement drawn as an E13; the doubt sits in the statement, not in the stone",
         ("crm:E13 Attribute Assignment", ["weight 0.18 (a modelling rule)"]),
         [("Gigha 1", ["crm:E22 Human-Made Object"], GREEN, ["P140 assigned", "attribute to"]),
          ("Reading, OG(H)AM edition", ["crm:E33 Linguistic Object"], GREY, ["P141 assigned"]),
          ("TEI text of the edition", ["crm:E31 Document", "2 unclear, 3 gap"], GREY, ["P15 was", "influenced by"])],
         [("fw:FuzzinessWobbliness", ["doubt type, crm:E55 Type"], PURPLE, ["P2 has type"]),
          ("Confidence-agreement rule", ["crm:E29 Design or Procedure"], ORANGE, ["P33 used specific", "technique"]),
          ("Editor", ["crm:E39 Actor"], GREEN, ["P14 carried", "out by"])],
         "Five readings of this stone carry weights from 0.27 to 0.09; the type says why a weight is below 1.", "A")
    case(s, 20 + PH + 20, "Dingle: one sample of Kilmore against the window", "the same pattern, one statement for each age model",
         ("crm:E13 Attribute Assignment", ["sample lies in the window?"]),
         [("Kilmore, sample at 112 cm", ["crm:E18 Physical Thing"], GREEN, ["P140 assigned", "attribute to"]),
          ("Window AD 400-700", ["crm:E52 Time-Span"], GREY, ["P141 assigned"]),
          ("Pollen record Kilmore", ["crm:E31 Document"], GREY, ["P15 was", "influenced by"])],
         [("fw:FuzzinessWobbliness", ["doubt type, crm:E55 Type"], PURPLE, ["P2 has type"]),
          ("Age model Chron1 or Chron2", ["crm:E29 Design or Procedure"], ORANGE, ["P33 used specific", "technique"])],
         "Inside the window under one chronology, outside under the other: each age model gives its own statement.", "B")
    s.legend([(PURPLE, "term"), (ORANGE, "CIDOC CRM class"), (GREEN, "real object"), (GREY, "record or file"), (AMBER, "CIDOC CRM property")], 20, 2 * PH + 78, 20)
    return s

if __name__ == "__main__":
    F.render(fig_pattern(), "fig_pattern")
