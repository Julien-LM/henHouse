"""Façade HenHouse découpée au laser (v3, 01/12/2026) : écran 2004A à gauche, croix de 5 boutons de panneau TE IP68 (M12) à droite.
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
W, H, R, EP = 180.0, 78.0, 4.0, 3.0                                    # plaque, rayon des coins, épaisseur
FIX = [(5, 5), (W - 5, 5), (5, H - 5), (W - 5, H - 5)]; D_FIX = 3.4    # fixation sur le boîtier, M3
LCD_X, LCD_Y, LCD_W, LCD_H = 10.0, 9.0, 98.0, 60.0                     # module 2004A (vu de face)
LCD_HOLES = [(LCD_X + 2.5, LCD_Y + 2.5), (LCD_X + 95.5, LCD_Y + 2.5), (LCD_X + 2.5, LCD_Y + 57.5), (LCD_X + 95.5, LCD_Y + 57.5)]
D_LCD = 3.2
WIN_W, WIN_H, WIN_R = 77.0, 26.2, 1.0                                  # zone visible 76 x 25,2 + marge
WIN_X, WIN_Y = LCD_X + LCD_W / 2 - WIN_W / 2, LCD_Y + LCD_H / 2 - WIN_H / 2
CX, CY, PAS = 144.0, 39.0, 20.0                                        # croix de navigation (20 mm : place pour les écrous M12)
BTN = {"OK": (CX, CY), "HAUT": (CX, CY - PAS), "BAS": (CX, CY + PAS), "GAUCHE": (CX - PAS, CY), "DROITE": (CX + PAS, CY)}
D_BTN = 12.2                                                           # boutons de panneau TE IP68, filetage M12 x 0,75
PCB_W = PCB_H = 0.0                                                    # plus de carte derrière la croix (boutons câblés)
PCB_X, PCB_Y = CX - PCB_W / 2, CY - PCB_H / 2
PCB_HOLES = []
D_PCB = 3.2
TITLE = ("HENHOUSE", LCD_X + LCD_W / 2, H - 3.2, 4.5)
A = 2.2                                                                # demi-largeur des flèches gravées
G = 13.6 / 2 + 2.6                                                    # distance centre bouton -> pointe de flèche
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
       '<!-- HenHouse - façade découpée au laser (v3). Rouge (#FF0000) trait 0,1 mm = découpe ; noir plein = gravure.',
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
# textes convertis en contours (les services de découpe n'ont pas forcément la police)
from ezdxf.addons import text2path
for t in list(msp.query("TEXT")):
    for p in text2path.make_paths_from_entity(t):
        for sp in p.sub_paths():
            pts = list(sp.flattening(0.02))
            if len(pts) > 2:
                msp.add_lwpolyline([(v.x, v.y) for v in pts], close=True, dxfattribs={"layer": "GRAVURE"})
    msp.delete_entity(t)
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
for x in (LCD_HOLES[2][0], LCD_HOLES[3][0]): ext(x, LCD_HOLES[2][1], x, H + 12)
hdim(0, LCD_HOLES[2][0], H + 10, "%g" % LCD_HOLES[2][0]); hdim(LCD_HOLES[2][0], LCD_HOLES[3][0], H + 10, "%g (trous afficheur)" % (LCD_HOLES[3][0] - LCD_HOLES[2][0]))
for x in (5, W - 5): ext(x, H - 5, x, H + 18)
hdim(0, 5, H + 16, "5"); hdim(W - 5, W, H + 16, "5")

legend = ("Plaque %g x %g mm, coins R%g — acrylique (PMMA) noir %g mm — échelle 1:1 dans les fichiers SVG / DXF\n"
          "Ø %g : fixation sur le boîtier (M3, à 5 mm des bords)    Ø %g : afficheur (M3)    Ø %g : 5 boutons de panneau TE IP68 (filetage M12 x 0,75, collerette 13,6)\n"
          "Fenêtre %g x %g mm (zone visible 76 x 25,2 + 0,5 mm), centrée sur l'afficheur    Croix de navigation au pas de %g mm, centre en (%g ; %g)\n"
          "Boutons espacés de 20 mm pour laisser la place aux écrous M12 à l'arrière    Rouge = découpe    Noir = gravure\n"
          "Pointillés (non découpés) : afficheur 2004A 98 x 60 (arrière). La carte façade est fixée dans le boîtier, pas sur la plaque.\n"
          "À VÉRIFIER SUR LA PIÈCE AVANT DÉCOUPE : zone visible et entraxe des trous de l'afficheur, perçage conseillé des boutons (méplat éventuel)."
          % (W, H, R, EP, D_FIX, D_LCD, D_BTN, WIN_W, WIN_H, PAS, CX, CY))
ax.text(-28, H + 24, legend, fontsize=7.3, va="top", linespacing=1.6)
ax.text(-28, -25, "HenHouse — façade découpée au laser (v3) — plan coté (cotes en mm, origine en haut à gauche)", fontsize=11, weight="bold")
fig.savefig(os.path.join(OUT, "facade_plan_cote.pdf"), bbox_inches="tight")
fig.savefig(os.path.join(OUT, "facade_plan_cote.png"), dpi=130, bbox_inches="tight")
# ------------------------------------------------------------------ gabarit à l'échelle 1:1 (A4 paysage, à imprimer à 100 %)
PW, PH = 297.0, 210.0
fig = plt.figure(figsize=(PW / 25.4, PH / 25.4))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, PW); ax.set_ylim(PH, 0); ax.axis("off")
OX, OY = (PW - W) / 2, 62.0
def P(x, y): return (OX + x, OY + y)
ax.add_patch(FancyBboxPatch(P(0, 0), W, H, boxstyle="round,pad=0,rounding_size=%g" % R, fill=False, ec="red", lw=0.6))
ax.add_patch(FancyBboxPatch(P(WIN_X, WIN_Y), WIN_W, WIN_H, boxstyle="round,pad=0,rounding_size=%g" % WIN_R, fill=False, ec="red", lw=0.6))
for x, y, d in holes:
    ax.add_patch(Circle(P(x, y), d / 2, fill=False, ec="red", lw=0.6))
    ax.plot([P(x, y)[0] - 1, P(x, y)[0] + 1], [P(x, y)[1]] * 2, color="red", lw=0.3)
    ax.plot([P(x, y)[0]] * 2, [P(x, y)[1] - 1, P(x, y)[1] + 1], color="red", lw=0.3)
for tri in ARROWS:
    ax.add_patch(Polygon([P(*p) for p in tri], closed=True, fc="black", ec="none"))
ax.add_patch(Rectangle(P(LCD_X, LCD_Y), LCD_W, LCD_H, fill=False, ec="#3a7bd5", lw=0.4, ls="--"))
for t, x, y, s in texts:
    ax.text(*P(x, y), t, ha="center", va="baseline", fontsize=s / 0.3528 * 0.72, weight="bold" if t == TITLE[0] else "normal")
# règles de contrôle : 100 mm horizontal et 50 mm vertical
ax.plot([20, 120], [190, 190], color="black", lw=0.8)
for x in range(20, 121, 10):
    ax.plot([x, x], [190, 187 if x % 50 else 185], color="black", lw=0.6)
ax.text(70, 196, "Contrôle : ce trait doit mesurer exactement 100 mm", ha="center", fontsize=8)
ax.plot([280, 280], [20, 70], color="black", lw=0.8)
for y in range(20, 71, 10):
    ax.plot([280, 277 if y % 50 else 275], [y, y], color="black", lw=0.6)
ax.text(284, 45, "50 mm", rotation=90, va="center", fontsize=8)
ax.text(PW / 2, 14, "HenHouse — façade v3 — GABARIT À L'ÉCHELLE 1:1", ha="center", fontsize=12, weight="bold")
ax.text(PW / 2, 22, "Imprimer en A4 paysage à 100 % (« taille réelle », sans « ajuster à la page »), puis vérifier les deux traits de contrôle.",
        ha="center", fontsize=8.5)
ax.text(PW / 2, 28, "Rouge = découpe   Noir = gravure   Pointillés bleus = afficheur 2004A derrière la plaque   + = centre des trous",
        ha="center", fontsize=7.5, color="0.3")
fig.savefig(os.path.join(OUT, "facade_gabarit_1-1_A4.pdf"))
plt.close(fig)
print("ok :", ", ".join(sorted(f for f in os.listdir(OUT) if f.startswith("facade"))))
