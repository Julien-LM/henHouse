"""Façade HenHouse découpée au laser (v2, 01/12/2026) : écran 2004A à gauche, croix de navigation 5 boutons à droite.
Sorties : fichier de découpe (SVG + DXF) et plan coté (PDF + PNG).
Usage : python gen_facade_laser.py <dossier de sortie>
Cotes en mm, origine en haut à gauche de la plaque. Cotes de l'afficheur à vérifier sur la pièce."""
import os, sys
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Rectangle, Polygon

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ géométrie
W, H, R, EP = 174.0, 78.0, 4.0, 3.0                                    # plaque, rayon des coins, épaisseur
FIX = [(5, 5), (W - 5, 5), (5, H - 5), (W - 5, H - 5)]; D_FIX = 3.4    # fixation sur le boîtier, M3
LCD_X, LCD_Y, LCD_W, LCD_H = 10.0, 9.0, 98.0, 60.0                     # module 2004A (vu de face)
LCD_HOLES = [(LCD_X + 2.5, LCD_Y + 2.5), (LCD_X + 95.5, LCD_Y + 2.5), (LCD_X + 2.5, LCD_Y + 57.5), (LCD_X + 95.5, LCD_Y + 57.5)]
D_LCD = 3.2
WIN_W, WIN_H, WIN_R = 77.0, 26.2, 1.0                                  # zone visible 76 x 25,2 + marge
WIN_X, WIN_Y = LCD_X + LCD_W / 2 - WIN_W / 2, LCD_Y + LCD_H / 2 - WIN_H / 2
CX, CY, PAS = 141.0, 39.0, 16.0                                        # croix de navigation
BTN = {"OK": (CX, CY), "HAUT": (CX, CY - PAS), "BAS": (CX, CY + PAS), "GAUCHE": (CX - PAS, CY), "DROITE": (CX + PAS, CY)}
D_BTN = 12.5                                                           # boutons 12 x 12 à capuchon rond
PCB_W = PCB_H = 60.0                                                   # carte façade derrière la croix
PCB_X, PCB_Y = CX - PCB_W / 2, CY - PCB_H / 2
PCB_HOLES = [(PCB_X + 3.5, PCB_Y + 3.5), (PCB_X + PCB_W - 3.5, PCB_Y + 3.5), (PCB_X + 3.5, PCB_Y + PCB_H - 3.5), (PCB_X + PCB_W - 3.5, PCB_Y + PCB_H - 3.5)]
D_PCB = 3.2
TITLE = ("HENHOUSE", LCD_X + LCD_W / 2, H - 3.2, 4.5)
A = 2.2                                                                # demi-largeur des flèches gravées
G = D_BTN / 2 + 3.2                                                    # distance centre bouton -> pointe de flèche
ARROWS = [  # triangles gravés à côté des boutons de direction
    [(CX, CY - PAS - G - 2 * A), (CX - A, CY - PAS - G), (CX + A, CY - PAS - G)],
    [(CX, CY + PAS + G + 2 * A), (CX - A, CY + PAS + G), (CX + A, CY + PAS + G)],
    [(CX - PAS - G - 2 * A, CY), (CX - PAS - G, CY - A), (CX - PAS - G, CY + A)],
    [(CX + PAS + G + 2 * A, CY), (CX + PAS + G, CY - A), (CX + PAS + G, CY + A)],
]
OK_TXT = ("OK", CX + PAS * 0.78, CY + PAS * 0.78 + 1.2, 3.2)          # gravé en diagonale du bouton central

holes = [(x, y, D_FIX) for x, y in FIX] + [(x, y, D_LCD) for x, y in LCD_HOLES] + \
        [(x, y, D_BTN) for x, y in BTN.values()] + [(x, y, D_PCB) for x, y in PCB_HOLES]
texts = [OK_TXT, TITLE]

# ------------------------------------------------------------------ SVG (rouge = découpe, noir = gravure)
def rr(x, y, w, h, r):
    return '<rect x="%g" y="%g" width="%g" height="%g" rx="%g" ry="%g"/>' % (x, y, w, h, r, r)
svg = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<!-- HenHouse - façade découpée au laser (v2). Rouge (#FF0000) trait 0,1 mm = découpe ; noir plein = gravure.',
       '     Plaque %g x %g mm, acrylique (PMMA) noir %g mm conseillé. Échelle 1:1. -->' % (W, H, EP),
       '<svg xmlns="http://www.w3.org/2000/svg" width="%gmm" height="%gmm" viewBox="0 0 %g %g">' % (W, H, W, H),
       '<g id="decoupe" fill="none" stroke="#FF0000" stroke-width="0.1">', rr(0, 0, W, H, R), rr(WIN_X, WIN_Y, WIN_W, WIN_H, WIN_R)]
svg += ['<circle cx="%g" cy="%g" r="%g"/>' % (x, y, d / 2) for x, y, d in holes]
svg += ['</g>', '<g id="gravure" fill="#000000" font-family="Arial, Helvetica, sans-serif" text-anchor="middle">']
svg += ['<polygon points="%s"/>' % " ".join("%g,%g" % p for p in tri) for tri in ARROWS]
svg += ['<text x="%g" y="%g" font-size="%g"%s>%s</text>' % (x, y, s, ' font-weight="bold" letter-spacing="0.6"' if t == TITLE[0] else "", t)
        for t, x, y, s in texts]
svg += ['</g>', '</svg>']
open(os.path.join(OUT, "facade_laser.svg"), "w", encoding="utf-8").write("\n".join(svg) + "\n")

# ------------------------------------------------------------------ DXF (calques DECOUPE / GRAVURE, Y vers le haut)
doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
doc.layers.add("DECOUPE", color=1); doc.layers.add("GRAVURE", color=7)
msp = doc.modelspace()
def Y(y): return H - y
def rrect_dxf(x, y, w, h, r):
    pts = [(x + r, y), (x + w - r, y), (x + w, y + r), (x + w, y + h - r), (x + w - r, y + h), (x + r, y + h), (x, y + h - r), (x, y + r)]
    bul = [0, -0.41421356, 0, -0.41421356, 0, -0.41421356, 0, -0.41421356]   # quarts de cercle (sens inversé par Y vers le haut)
    msp.add_lwpolyline([(px, Y(py), 0, 0, b) for (px, py), b in zip(pts, bul)], format="xyseb", close=True, dxfattribs={"layer": "DECOUPE"})
rrect_dxf(0, 0, W, H, R); rrect_dxf(WIN_X, WIN_Y, WIN_W, WIN_H, WIN_R)
for x, y, d in holes:
    msp.add_circle((x, Y(y)), d / 2, dxfattribs={"layer": "DECOUPE"})
for tri in ARROWS:
    h = msp.add_hatch(color=7, dxfattribs={"layer": "GRAVURE"})
    h.paths.add_polyline_path([(x, Y(y)) for x, y in tri], is_closed=True)
for t, x, y, s in texts:
    msp.add_text(t, height=s * 0.72, dxfattribs={"layer": "GRAVURE", "style": "OpenSans"}).set_placement((x, Y(y)), align=ezdxf.enums.TextEntityAlignment.BOTTOM_CENTER)
doc.saveas(os.path.join(OUT, "facade_laser.dxf"))

# ------------------------------------------------------------------ plan coté (A4 paysage)
fig, ax = plt.subplots(figsize=(11.69, 8.27))
ax.set_aspect("equal"); ax.invert_yaxis(); ax.axis("off")
ax.set_xlim(-30, W + 40); ax.set_ylim(H + 46, -28)
ax.add_patch(FancyBboxPatch((0, 0), W, H, boxstyle="round,pad=0,rounding_size=%g" % R, fill=False, ec="red", lw=1.2))
ax.add_patch(FancyBboxPatch((WIN_X, WIN_Y), WIN_W, WIN_H, boxstyle="round,pad=0,rounding_size=%g" % WIN_R, fill=False, ec="red", lw=1.2))
for x, y, d in holes:
    ax.add_patch(Circle((x, y), d / 2, fill=False, ec="red", lw=1.0))
for tri in ARROWS:
    ax.add_patch(Polygon(tri, closed=True, fc="black", ec="none"))
ax.add_patch(Rectangle((LCD_X, LCD_Y), LCD_W, LCD_H, fill=False, ec="#3a7bd5", lw=0.8, ls="--"))
ax.add_patch(Rectangle((PCB_X, PCB_Y), PCB_W, PCB_H, fill=False, ec="#2e8b57", lw=0.8, ls="--"))
for t, x, y, s in texts:
    ax.text(x, y, t, ha="center", va="baseline", fontsize=s * 2.2, weight="bold" if t == TITLE[0] else "normal")
for name, (x, y) in BTN.items():
    ax.text(x, y, name, ha="center", va="center", fontsize=5.5, color="0.45")

def hdim(x0, x1, y, txt=None):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text((x0 + x1) / 2, y - 1.0, txt or "%g" % round(x1 - x0, 2), ha="center", va="bottom", fontsize=7)
def vdim(y0, y1, x, txt=None):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", lw=0.6))
    ax.text(x + 1.0, (y0 + y1) / 2, txt or "%g" % round(y1 - y0, 2), ha="left", va="center", fontsize=7, rotation=90)
def ext(x0, y0, x1, y1):
    ax.plot([x0, x1], [y0, y1], color="0.65", lw=0.4)

# cotes horizontales (au-dessus)
for x in (0, W): ext(x, 0, x, -22)
hdim(0, W, -20)
for x in (WIN_X, WIN_X + WIN_W, CX - PAS, CX, CX + PAS): ext(x, 0 if x > WIN_X + WIN_W else WIN_Y, x, -13)
hdim(0, WIN_X, -11, "%g" % WIN_X); hdim(WIN_X, WIN_X + WIN_W, -11)
hdim(0, CX - PAS, -5, "%g" % (CX - PAS)); hdim(CX - PAS, CX, -5); hdim(CX, CX + PAS, -5)
# cotes verticales (à droite)
for y in (0, H): ext(W, y, W + 30, y)
vdim(0, H, W + 28)
for y in (CY - PAS, CY, CY + PAS): ext(CX + PAS, y, W + 21, y)
vdim(0, CY - PAS, W + 19, "%g" % (CY - PAS)); vdim(CY - PAS, CY, W + 19); vdim(CY, CY + PAS, W + 19)
# cotes verticales (à gauche) : fenêtre, trous de l'afficheur
for y in (WIN_Y, WIN_Y + WIN_H): ext(WIN_X, y, -16, y)
vdim(0, WIN_Y, -14, "%g" % round(WIN_Y, 2)); vdim(WIN_Y, WIN_Y + WIN_H, -14)
for y in (LCD_HOLES[0][1], LCD_HOLES[2][1]): ext(LCD_HOLES[0][0], y, -24, y)
vdim(0, LCD_HOLES[0][1], -22, "%g" % LCD_HOLES[0][1]); vdim(LCD_HOLES[0][1], LCD_HOLES[2][1], -22)
# entraxes horizontaux (en dessous)
for x in (LCD_HOLES[2][0], LCD_HOLES[3][0], PCB_HOLES[2][0], PCB_HOLES[3][0]): ext(x, LCD_HOLES[2][1] if x < 110 else PCB_HOLES[2][1], x, H + 12)
hdim(0, LCD_HOLES[2][0], H + 10, "%g" % LCD_HOLES[2][0]); hdim(LCD_HOLES[2][0], LCD_HOLES[3][0], H + 10, "%g (trous afficheur)" % (LCD_HOLES[3][0] - LCD_HOLES[2][0]))
hdim(PCB_HOLES[2][0], PCB_HOLES[3][0], H + 10, "%g" % (PCB_HOLES[3][0] - PCB_HOLES[2][0]))
hdim(LCD_HOLES[3][0], PCB_HOLES[2][0], H + 4, "%g" % round(PCB_HOLES[2][0] - LCD_HOLES[3][0], 2))
for x in (5, W - 5): ext(x, H - 5, x, H + 18)
hdim(0, 5, H + 16, "5"); hdim(W - 5, W, H + 16, "5")

legend = ("Plaque %g x %g mm, coins R%g — acrylique (PMMA) noir %g mm — échelle 1:1 dans les fichiers SVG / DXF\n"
          "Ø %g : fixation sur le boîtier (M3, à 5 mm des bords)    Ø %g : afficheur et carte façade (M3)    Ø %g : 5 boutons 12 x 12 à capuchon rond\n"
          "Fenêtre %g x %g mm (zone visible 76 x 25,2 + 0,5 mm), centrée sur l'afficheur    Croix de navigation au pas de %g mm, centre en (%g ; %g)\n"
          "Trous de la carte façade (%g x %g mm) : carré de %g mm d'entraxe centré sur le bouton OK    Rouge = découpe    Noir = gravure\n"
          "Pointillés (non découpés) : bleu = afficheur 2004A 98 x 60, vert = carte façade %g x %g\n"
          "À VÉRIFIER SUR LA PIÈCE AVANT DÉCOUPE : zone visible et entraxe des trous de l'afficheur 2004A, diamètre des capuchons de boutons."
          % (W, H, R, EP, D_FIX, D_LCD, D_BTN, WIN_W, WIN_H, PAS, CX, CY, PCB_W, PCB_H, PCB_W - 7, PCB_W, PCB_H))
ax.text(-28, H + 24, legend, fontsize=7.3, va="top", linespacing=1.6)
ax.text(-28, -25, "HenHouse — façade découpée au laser (v2) — plan coté (cotes en mm, origine en haut à gauche)", fontsize=11, weight="bold")
fig.savefig(os.path.join(OUT, "facade_plan_cote.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "facade_plan_cote.png"), dpi=130, bbox_inches="tight")
print("ok :", ", ".join(sorted(f for f in os.listdir(OUT) if f.startswith("facade"))))
