"""Fig. 2: one statement pattern for both cases (Ogham reading, Dingle sample against the window).
Edge labels are CIDOC CRM properties; fwO names appear in the node text. Run: python fig_pattern.py  (needs figures.py next to it)."""
import figures as F
from figures import Fig, GREEN, GREY, ORANGE, PURPLE, AMBER, svgkit

def case(s, y0, title, tag, centre, left, right, note, letter=None):
    W, ph = 1760, 400
    s.panel(20, y0, W - 40, ph, title, tag, letter)
    cx = W / 2
    c = s.node(cx - 150, y0 + 170, 300, 100, centre[0], centre[1], ORANGE, 20)
    nodes = []
    for i, (h, ls, fill, lab) in enumerate(left):
        y = y0 + 80 + i * 98 - (0 if len(left) == 3 else -49)
        n = s.node(60, y, 330, 84, h, ls, fill, 19)
        s.arrow([c["l"], n["r"]], ends=(c["name"], n["name"]), sw=2.2)
        s.chip((c["l"][0] + n["r"][0]) / 2, (c["l"][1] + n["r"][1]) / 2, lab)
    for i, (h, ls, fill, lab) in enumerate(right):
        y = y0 + 80 + i * 98 - (0 if len(right) == 3 else -49)
        n = s.node(W - 60 - 330, y, 330, 84, h, ls, fill, 19)
        s.arrow([c["r"], n["l"]], ends=(c["name"], n["name"]), sw=2.2)
        s.chip((c["r"][0] + n["l"][0]) / 2, (c["r"][1] + n["l"][1]) / 2, lab)
    s.text(60, y0 + ph - 10, note, 17, False, F.MUTED, maxw=W - 140)

def fig_pattern():
    s = Fig(1760, 900)
    case(s, 20, "Ogham: one reading of Gigha 1", "the reified AMT statement drawn as an E13; the doubt sits in the statement, not in the stone",
         ("crm:E13 Attribute Assignment", ["weight 0.18 (a modelling rule)"]),
         [("Gigha 1, CIIC 506", ["crm:E22 Human-Made Object"], GREEN, "P140 assigned attribute to"),
          ("Reading, OG(H)AM edition", ["crm:E33 Linguistic Object"], GREY, "P141 assigned"),
          ("TEI text of the edition", ["2 unclear, 3 gap; crm:E31 Document"], GREY, "P15 was influenced by")],
         [("fw:FuzzinessWobbliness", ["doubt type, crm:E55 Type"], PURPLE, "P2 has type"),
          ("Confidence-agreement rule", ["crm:E29 Design or Procedure"], ORANGE, "P33 used specific technique"),
          ("Editor", ["crm:E39 Actor"], GREEN, "P14 carried out by")],
         "Five readings of this stone carry weights from 0.27 to 0.09; the type says why a weight is below 1.", "A")
    case(s, 440, "Dingle: one sample of Kilmore against the window", "the same pattern, one statement for each age model",
         ("crm:E13 Attribute Assignment", ["sample lies in the window?"]),
         [("Kilmore, sample at 112 cm", ["crm:E18 Physical Thing"], GREEN, "P140 assigned attribute to"),
          ("Window AD 400-700", ["crm:E52 Time-Span"], GREY, "P141 assigned"),
          ("Pollen record Kilmore", ["crm:E31 Document"], GREY, "P15 was influenced by")],
         [("fw:FuzzinessWobbliness", ["doubt type, crm:E55 Type"], PURPLE, "P2 has type"),
          ("Age model Chron1 or Chron2", ["crm:E29 Design or Procedure"], ORANGE, "P33 used specific technique")],
         "Inside the window under one chronology, outside under the other: each age model gives its own statement.", "B")
    s.legend([(PURPLE, "term"), (ORANGE, "CIDOC CRM class"), (GREEN, "real object"), (GREY, "record or file"), (AMBER, "CIDOC CRM property")], 20, 872, 18)
    return s

if __name__ == "__main__":
    F.render(fig_pattern(), "fig_pattern")
