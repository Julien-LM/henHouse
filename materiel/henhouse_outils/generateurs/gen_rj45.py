"""Empreinte TE 5406299-1 relevée sur le CVM TE C-5406299-01 rév. B (vues 2D à l'échelle 2:1).
Origine = broche 1 ; face d'insertion vers +Y (bord de carte)."""
import sys
from sexpr import Sym, dump

P = 1.27          # pas des contacts
ROW = 2.54        # écart entre rangées (impaires devant, paires derrière)
CX = 3.5 * P      # axe du connecteur (4,445)
PEG_Y, PEG_DX, PEG_D = 6.35, 5.715, 3.25        # plots plastiques
TAB_Y, TAB_DX, TAB_D, TAB_PAD = 3.30, 7.83, 1.6, 2.4   # languettes du blindage (0,25 × 1,27 mm)
FRONT, BACK, HALFW = 17.15, -4.19, 8.87          # corps : 21,34 mm de profondeur, 17,73 mm de large
DRILL, PAD = 0.9, 1.5

def at(x, y): return [Sym("at"), round(x, 4), round(y, 4)]
def font(): return [Sym("effects"), [Sym("font"), [Sym("size"), 1, 1], [Sym("thickness"), 0.15]]]
def line(x1, y1, x2, y2, layer, w):
    return [Sym("fp_line"), [Sym("start"), round(x1, 4), round(y1, 4)], [Sym("end"), round(x2, 4), round(y2, 4)],
            [Sym("stroke"), [Sym("width"), w], [Sym("type"), Sym("solid")]], [Sym("layer"), layer]]
def rect(x1, y1, x2, y2, layer, w):
    return [line(x1, y1, x2, y1, layer, w), line(x2, y1, x2, y2, layer, w), line(x2, y2, x1, y2, layer, w), line(x1, y2, x1, y1, layer, w)]

fp = [Sym("footprint"), "RJ45_TE_5406299-1_Horizontal", [Sym("version"), 20240108], [Sym("generator"), "henhouse_gen"],
      [Sym("layer"), "F.Cu"],
      [Sym("descr"), "TE 5406299-1, RJ45 blindée Cat5e coudée, traversante, verrou en bas. Géométrie relevée sur le CVM TE C-5406299-01 rév. B (échelle 2:1) : contacts au pas de 1,27 mm sur 2 rangées à 2,54 mm, plots Ø3,25 à ±5,715 mm, languettes de blindage à ±7,83 mm. Face d'insertion vers +Y."],
      [Sym("tags"), "RJ45 8p8c TE AMP 5406299 blindée"],
      [Sym("property"), "Reference", "REF**", at(CX, BACK - 1.5), [Sym("layer"), "F.SilkS"], font()],
      [Sym("property"), "Value", "5406299-1", at(CX, FRONT + 1.5), [Sym("layer"), "F.Fab"], font()],
      [Sym("attr"), Sym("through_hole")]]
x1, x2 = CX - HALFW, CX + HALFW
fp += rect(x1, BACK, x2, FRONT, "F.Fab", 0.1)
fp += rect(x1 - 0.12, BACK - 0.12, x2 + 0.12, FRONT + 0.12, "F.SilkS", 0.12)
fp += rect(x1 - 0.5, BACK - 0.5, x2 + 0.5, FRONT + 0.5, "F.CrtYd", 0.05)
fp.append([Sym("fp_text"), Sym("user"), "Bord de carte", at(CX, FRONT - 1.0), [Sym("layer"), "F.Fab"], font()])
for n in range(1, 9):
    x = (n - 1) * P
    y = 0.0 if n % 2 else -ROW
    shape = Sym("rect") if n == 1 else Sym("circle")
    fp.append([Sym("pad"), str(n), Sym("thru_hole"), shape, at(x, y), [Sym("size"), PAD, PAD], [Sym("drill"), DRILL],
               [Sym("layers"), "*.Cu", "*.Mask"]])
for s in (-1, 1):
    fp.append([Sym("pad"), "", Sym("np_thru_hole"), Sym("circle"), at(CX + s * PEG_DX, PEG_Y), [Sym("size"), PEG_D, PEG_D],
               [Sym("drill"), PEG_D], [Sym("layers"), "*.Cu", "*.Mask"]])
    fp.append([Sym("pad"), "SH", Sym("thru_hole"), Sym("circle"), at(CX + s * TAB_DX, TAB_Y), [Sym("size"), TAB_PAD, TAB_PAD],
               [Sym("drill"), TAB_D], [Sym("layers"), "*.Cu", "*.Mask"]])
open(sys.argv[1], "w", encoding="utf-8").write(dump(fp) + "\n")
print("ok")
