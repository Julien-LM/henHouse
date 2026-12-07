"""Façade HenHouse découpée au laser : fichier de découpe (SVG + DXF) et plan coté (PDF + PNG).
Usage : python gen_facade_laser.py <dossier de sortie>
Toutes les cotes sont en mm, origine en haut à gauche de la plaque. Cotes de l'afficheur à vérifier sur la pièce."""
import os, sys
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ géométrie
W, H, R = 150.0, 110.0, 4.0                    # plaque, rayon des coins
EP = 3.0                                       # épaisseur conseillée (acrylique noir)
FIX = [(6, 6), (144, 6), (6, 104), (144, 104)]; D_FIX = 3.4           # fixation sur le boîtier, M3
LCD_X, LCD_Y, LCD_W, LCD_H = 26.0, 6.0, 98.0, 60.0                     # module 2004A
LCD_HOLES = [(LCD_X + 2.5, LCD_Y + 2.5), (LCD_X + 95.5, LCD_Y + 2.5), (LCD_X + 2.5, LCD_Y + 57.5), (LCD_X + 95.5, LCD_Y + 57.5)]
D_LCD = 3.2
WIN_W, WIN_H, WIN_R = 77.0, 26.2, 1.0                                  # zone visible 76 x 25,2 + marge
WIN_X, WIN_Y = LCD_X + LCD_W / 2 - WIN_W / 2, LCD_Y + LCD_H / 2 - WIN_H / 2
BTN = [(45, 82), (75, 82), (105, 82)]; D_BTN = 12.5                    # boutons 12 x 12 à capuchon rond
PCB_X, PCB_Y, PCB_W, PCB_H = 25.0, 68.0, 100.0, 28.0                   # carte façade en bandeau
PCB_HOLES = [(PCB_X + 3.5, PCB_Y + 3.5), (PCB_X + 96.5, PCB_Y + 3.5), (PCB_X + 3.5, PCB_Y + 24.5), (PCB_X + 96.5, PCB_Y + 24.5)]
D_PCB = 3.2
LABELS = [("MENU", 45, 96, 3.6), ("OK", 75, 96, 3.6), ("PORTE", 105, 96, 3.6)]
TITLE = ("HENHOUSE", 75, 105, 4.5)

holes = [(x, y, D_FIX) for x, y in FIX] + [(x, y, D_LCD) for x, y in LCD_HOLES] + \
        [(x, y, D_BTN) for x, y in BTN] + [(x, y, D_PCB) for x, y in PCB_HOLES]

# ------------------------------------------------------------------ SVG de découpe (rouge = découpe, noir = gravure)
def rrect_svg(x, y, w, h, r):
    return '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" ry="%g"/>' % (x, y, w, h, r, r)
svg = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<!-- HenHouse - façade découpée au laser. Rouge (#FF0000) trait 0,1 mm = découpe ; noir plein = gravure.',
       '     Plaque %g x %g mm, acrylique (PMMA) noir %g mm conseillé. Échelle 1:1. -->' % (W, H, EP),
       '<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">' % (W, H, W, H),
       '<g id="decoupe" fill="none" stroke="#FF0000" stroke-width="0.1">', rrect_svg(0, 0, W, H, R),
       rrect_svg(WIN_X, WIN_Y, WIN_W, WIN_H, WIN_R)]
svg += ['<circle cx="%g" cy="%g" r="%g"/>' % (x, y, d / 2) for x, y, d in holes]
svg += ['</g>', '<g id="gravure" fill="#000000" font-family="Arial, Helvetica, sans-serif" text-anchor="middle">']
svg += ['<text x="%g" y="%g" font-size="%g">%s</text>' % (x, y, s, t) for t, x, y, s in LABELS]
svg += ['<text x="%g" y="%g" font-size="%g" font-weight="bold" letter-spacing="0.6">%s</text>' % (TITLE[1], TITLE[2], TITLE[3], TITLE[0]),
        '</g>', '</svg>']
open(os.path.join(OUT, "facade_laser.svg"), "w", encoding="utf-8").write("\n".join(svg) + "\n")

# ------------------------------------------------------------------ DXF (calque DECOUPE / GRAVURE, Y vers le haut)
doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
doc.layers.add("DECOUPE", color=1); doc.layers.add("GRAVURE", color=7)
msp = doc.modelspace()
def Y(y): return H - y
def rrect_dxf(x, y, w, h, r):
    pts = [(x + r, y, 0), (x + w - r, y, 0), (x + w, y + r, 0), (x + w, y + h - r, 0), (x + w - r, y + h, 0), (x + r, y + h, 0), (x, y + h - r, 0), (x, y + r, 0)]
    # bulge 0,4142 = quart de cercle ; coordonnées converties en Y vers le haut
    lw = [(px, Y(py), 0, 0, b) for (px, py, _), b in zip(pts, [0, 0.41421356, 0, 0.41421356, 0, 0.41421356, 0, 0.41421356])]
    msp.add_lwpolyline([(p[0], p[1], 0, 0, -p[4]) for p in lw], format="xyseb", close=True, dxfattribs={"layer": "DECOUPE"})
rrect_dxf(0, 0, W, H, R)
rrect_dxf(WIN_X, WIN_Y, WIN_W, WIN_H, WIN_R)
for x, y, d in holes:
    msp.add_circle((x, Y(y)), d / 2, dxfattribs={"layer": "DECOUPE"})
for t, x, y, s in LABELS + [TITLE]:
    msp.add_text(t, height=s * 0.72, dxfattribs={"layer": "GRAVURE", "style": "OpenSans"}).set_placement((x, Y(y)), align=ezdxf.enums.TextEntityAlignment.BOTTOM_CENTER)
doc.saveas(os.path.join(OUT, "facade_laser.dxf"))

# ------------------------------------------------------------------ plan coté (A4 paysage)
fig, ax = plt.subplots(figsize=(11.69, 8.27))
ax.set_aspect("equal"); ax.invert_yaxis(); ax.axis("off")
ax.set_xlim(-28, W + 62); ax.set_ylim(H + 40, -26)
ax.add_patch(FancyBboxPatch((0, 0), W, H, boxstyle="round,pad=0,rounding_size=%g" % R, fill=False, ec="red", lw=1.2))
ax.add_patch(FancyBboxPatch((WIN_X, WIN_Y), WIN_W, WIN_H, boxstyle="round,pad=0,rounding_size=%g" % WIN_R, fill=False, ec="red", lw=1.2))
for x, y, d in holes:
    ax.add_patch(Circle((x, y), d / 2, fill=False, ec="red", lw=1.0))
ax.add_patch(Rectangle((LCD_X, LCD_Y), LCD_W, LCD_H, fill=False, ec="#3a7bd5", lw=0.8, ls="--"))
ax.add_patch(Rectangle((PCB_X, PCB_Y), PCB_W, PCB_H, fill=False, ec="#2e8b57", lw=0.8, ls="--"))
for t, x, y, s in LABELS + [TITLE]:
    ax.text(x, y, t, ha="center", va="baseline", fontsize=s * 2.2, weight="bold" if t == TITLE[0] else "normal")

def hdim(x0, x1, y, txt=None, off=0):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text((x0 + x1) / 2, y - 1.2 + off, txt or "%g" % (x1 - x0), ha="center", va="bottom", fontsize=7)
def vdim(y0, y1, x, txt=None):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(x + 1.2, (y0 + y1) / 2, txt or "%g" % (y1 - y0), ha="left", va="center", fontsize=7, rotation=90)
def ext(x0, y0, x1, y1):
    ax.plot([x0, x1], [y0, y1], color="0.6", lw=0.4)

# cotes globales
for x in (0, W): ext(x, 0, x, -18)
hdim(0, W, -16, "%g" % W)
for y in (0, H): ext(W, y, W + 22, y)
vdim(0, H, W + 20, "%g" % H)
# trous de fixation
hdim(0, 6, -9); vdim(0, 6, -6)
ext(0, 104, -8, 104); vdim(104, H, -6, "6")
# fenêtre de l'afficheur
for x in (WIN_X, WIN_X + WIN_W): ext(x, WIN_Y, x, -6)
hdim(0, WIN_X, -4, "%g" % WIN_X); hdim(WIN_X, WIN_X + WIN_W, -4, "%g" % WIN_W)
for y in (WIN_Y, WIN_Y + WIN_H): ext(WIN_X + WIN_W, y, W + 10, y)
vdim(0, WIN_Y, W + 8, "%g" % round(WIN_Y, 2)); vdim(WIN_Y, WIN_Y + WIN_H, W + 8, "%g" % WIN_H)
# trous de l'afficheur
for y in (LCD_HOLES[0][1], LCD_HOLES[2][1]): ext(LCD_HOLES[1][0], y, W + 15, y)
vdim(LCD_HOLES[0][1], LCD_HOLES[2][1], W + 13, "%g" % (LCD_HOLES[2][1] - LCD_HOLES[0][1]))
hdim(LCD_HOLES[2][0], LCD_HOLES[3][0], LCD_HOLES[2][1] + 4.5, "%g (trous afficheur)" % (LCD_HOLES[3][0] - LCD_HOLES[2][0]))
# boutons
for x in (BTN[0][0], BTN[1][0], BTN[2][0]): ext(x, BTN[0][1], x, H + 8)
hdim(0, BTN[0][0], H + 6, "%g" % BTN[0][0]); hdim(BTN[0][0], BTN[1][0], H + 6); hdim(BTN[1][0], BTN[2][0], H + 6)
ext(BTN[2][0], BTN[2][1], W + 28, BTN[2][1]); vdim(0, BTN[0][1], W + 27, "%g (axe boutons)" % BTN[0][1])
# trous de la carte façade
ext(PCB_HOLES[0][0], PCB_HOLES[0][1], -16, PCB_HOLES[0][1]); ext(PCB_HOLES[2][0], PCB_HOLES[2][1], -16, PCB_HOLES[2][1])
vdim(PCB_HOLES[0][1], PCB_HOLES[2][1], -14, "%g" % (PCB_HOLES[2][1] - PCB_HOLES[0][1]))
ext(LCD_HOLES[0][0], LCD_HOLES[0][1], -22, LCD_HOLES[0][1]); vdim(0, LCD_HOLES[0][1], -20, "%g" % LCD_HOLES[0][1])

legend = ("Plaque %g x %g mm, coins R%g — acrylique (PMMA) noir %g mm — échelle 1:1 dans les fichiers SVG / DXF\n"
          "Ø %g : fixation sur le boîtier (M3)    Ø %g : afficheur et carte façade (M3)    Ø %g : boutons 12 x 12 à capuchon rond\n"
          "Fenêtre %g x %g mm (zone visible 76 x 25,2 + 0,5 mm)    Rouge = découpe    Noir = gravure    Pointillés (non découpés) : bleu = afficheur 2004A 98 x 60, vert = carte façade 100 x 28\n"
          "Trous de la carte façade : même entraxe horizontal (93 mm) que ceux de l'afficheur, 21 mm en vertical\n"
          "À VÉRIFIER SUR LA PIÈCE AVANT DÉCOUPE : zone visible et entraxe des trous de l'afficheur 2004A, diamètre des capuchons de boutons."
          % (W, H, R, EP, D_FIX, D_LCD, D_BTN, WIN_W, WIN_H))
ax.text(-26, H + 22, legend, fontsize=7.5, va="top", linespacing=1.6)
ax.text(-26, -22, "HenHouse — façade découpée au laser — plan coté (cotes en mm, origine en haut à gauche)", fontsize=11, weight="bold")
fig.savefig(os.path.join(OUT, "facade_plan_cote.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "facade_plan_cote.png"), dpi=130, bbox_inches="tight")
print("ok :", ", ".join(sorted(f for f in os.listdir(OUT) if f.startswith("facade"))))
