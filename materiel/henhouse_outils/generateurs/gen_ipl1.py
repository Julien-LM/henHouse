"""Empreintes Samtec Mini Mate IPL1 (embase droite traversante, carénée, verrouillée), d'après le plan Samtec
« Recommended PCB layout for IPL1-1XX-01-XXX-X-XX-X » rév. E : pas 2,54 mm, perçage 1,02 mm, rangées à 2,54 mm.
Numérotation Samtec : rangée 1 = 1..N, rangée 2 = N+1..2N (comme le symbole KiCad Conn_02xNN_Top_Bottom).
Encombrement relevé sur le plan (à confirmer sur pièce) : corps de N x 2,54 + 1,52 mm de long,
≈ 2,2 mm de part et d'autre des rangées, ergot de verrouillage ≈ 3,2 mm côté opposé à la rangée 1.
Usage : python gen_ipl1.py <dossier .pretty> S:4 S:7 D:2 D:5 ..."""
import os, sys
from sexpr import Sym, dump

P, DRILL, PAD = 2.54, 1.02, 1.7
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

def at(x, y): return [Sym("at"), round(x, 4), round(y, 4)]
def font(s=1.0): return [Sym("effects"), [Sym("font"), [Sym("size"), s, s], [Sym("thickness"), 0.15]]]
def line(x1, y1, x2, y2, layer, w):
    return [Sym("fp_line"), [Sym("start"), round(x1, 4), round(y1, 4)], [Sym("end"), round(x2, 4), round(y2, 4)],
            [Sym("stroke"), [Sym("width"), w], [Sym("type"), Sym("solid")]], [Sym("layer"), layer]]
def poly(pts, layer, w):
    return [line(*pts[i], *pts[(i + 1) % len(pts)], layer, w) for i in range(len(pts))]

for spec in sys.argv[2:]:
    kind, n = spec.split(":"); n = int(n)
    rows = 1 if kind == "S" else 2
    name = "Samtec_IPL1-1%02d-01-x-%s_%dx%02d_P2.54mm_Vertical" % (n, kind, rows, n)
    x0, x1 = -1.27 - 0.76, (n - 1) * P + 1.27 + 0.76          # longueur N x 2,54 + 1,52
    yb = (rows - 1) * P                                       # rangée du bas
    y0, y1 = -2.2, yb + 2.2                                   # corps
    xm, lat = (n - 1) * P / 2, yb + 3.2                       # ergot centré côté opposé à la rangée 1
    body = [(x0, y0), (x1, y0), (x1, y1), (xm + 1.5, y1), (xm + 1.5, lat), (xm - 1.5, lat), (xm - 1.5, y1), (x0, y1)]
    fp = [Sym("footprint"), name, [Sym("version"), 20240108], [Sym("generator"), "henhouse_gen"], [Sym("layer"), "F.Cu"],
          [Sym("descr"), "Samtec Mini Mate IPL1, %d x %d contacts, pas 2,54 mm, droit, traversant, caréné, verrouillé. Mate avec les nappes MMS%s." % (rows, n, kind)],
          [Sym("tags"), "Samtec Mini Mate IPL1 MMSS MMSD"],
          [Sym("property"), "Reference", "REF**", at(xm, y0 - 1.6), [Sym("layer"), "F.SilkS"], font()],
          [Sym("property"), "Value", name, at(xm, lat + 1.6), [Sym("layer"), "F.Fab"], font(0.8)],
          [Sym("attr"), Sym("through_hole")]]
    fp += poly(body, "F.Fab", 0.1)
    fp += poly([(x - 0.12 if x <= xm else x + 0.12, y - 0.12 if y <= yb / 2 else y + 0.12) for x, y in body], "F.SilkS", 0.12)
    fp += poly([(x0 - 0.5, y0 - 0.5), (x1 + 0.5, y0 - 0.5), (x1 + 0.5, lat + 0.5), (x0 - 0.5, lat + 0.5)], "F.CrtYd", 0.05)
    fp.append(line(x0 - 0.6, -0.9, x0 - 0.6, 0.9, "F.SilkS", 0.2))      # repère broche 1
    for r in range(rows):
        for i in range(n):
            num = r * n + i + 1
            fp.append([Sym("pad"), str(num), Sym("thru_hole"), Sym("rect") if num == 1 else Sym("oval"), at(i * P, r * P),
                       [Sym("size"), PAD, PAD], [Sym("drill"), DRILL], [Sym("layers"), "*.Cu", "*.Mask"]])
    open(os.path.join(OUT, name + ".kicad_mod"), "w", encoding="utf-8").write(dump(fp) + "\n")
    print(name)
