"""Empreinte de l'ESP32-CAM AI-Thinker enfiché sur deux barrettes femelles 1x8.
Cotes : module 27 x 40,5 mm, rangées espacées de 22,86 mm, 1re broche à 4,66 mm du bord (fiche AZ-Delivery).
Vue de dessus côté caméra : rangée gauche 5V..IO4 (pastilles 1-8), rangée droite 3V3..GND (9-16)."""
import sys
from sexpr import Sym, dump

P, ROWS = 2.54, 22.86
X0, X1, Y0, Y1 = -2.07, 24.93, -4.66, 35.84

def at(x, y): return [Sym("at"), round(x, 4), round(y, 4)]
def font(s=1.0): return [Sym("effects"), [Sym("font"), [Sym("size"), s, s], [Sym("thickness"), 0.15]]]
def line(x1, y1, x2, y2, layer, w):
    return [Sym("fp_line"), [Sym("start"), round(x1, 4), round(y1, 4)], [Sym("end"), round(x2, 4), round(y2, 4)],
            [Sym("stroke"), [Sym("width"), w], [Sym("type"), Sym("solid")]], [Sym("layer"), layer]]
def rect(x1, y1, x2, y2, layer, w):
    return [line(x1, y1, x2, y1, layer, w), line(x2, y1, x2, y2, layer, w), line(x2, y2, x1, y2, layer, w), line(x1, y2, x1, y1, layer, w)]
def text(t, x, y, layer, s=1.0):
    return [Sym("fp_text"), Sym("user"), t, at(x, y), [Sym("layer"), layer], font(s)]

fp = [Sym("footprint"), "ESP32-CAM_Socket", [Sym("version"), 20240108], [Sym("generator"), "henhouse_gen"],
      [Sym("layer"), "F.Cu"],
      [Sym("descr"), "Module ESP32-CAM AI-Thinker (27 x 40,5 mm) enfiché sur 2 barrettes femelles 1x8 au pas de 2,54 mm, rangées à 22,86 mm. Pastille 1 = 5V, 9 = 3V3."],
      [Sym("tags"), "ESP32 ESP32-CAM AI-Thinker socket"],
      [Sym("property"), "Reference", "REF**", at(ROWS / 2, Y0 - 1.5), [Sym("layer"), "F.SilkS"], font()],
      [Sym("property"), "Value", "ESP32-CAM", at(ROWS / 2, Y1 + 1.5), [Sym("layer"), "F.Fab"], font()],
      [Sym("attr"), Sym("through_hole")]]
fp += rect(X0, Y0, X1, Y1, "F.Fab", 0.1)
fp += rect(X0 - 0.12, Y0 - 0.12, X1 + 0.12, Y1 + 0.12, "F.SilkS", 0.12)
fp += rect(X0 - 0.5, Y0 - 0.5, X1 + 0.5, Y1 + 0.5, "F.CrtYd", 0.05)
fp += [text("5V", 2.6, 0, "F.SilkS", 0.8), text("3V3", ROWS - 2.9, 0, "F.SilkS", 0.8),
       text("Côté caméra vers le haut", ROWS / 2, 20, "F.Fab", 1.0)]
for i in range(8):
    for col, base in ((0.0, 1), (ROWS, 9)):
        n = base + i
        shape = Sym("rect") if n in (1, 9) else Sym("oval")
        fp.append([Sym("pad"), str(n), Sym("thru_hole"), shape, at(col, i * P), [Sym("size"), 1.7, 1.7],
                   [Sym("drill"), 1.0], [Sym("layers"), "*.Cu", "*.Mask"]])
open(sys.argv[1], "w", encoding="utf-8").write(dump(fp) + "\n")
print("ok")
