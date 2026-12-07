"""PCB des cartes HenHouse (principale, moteur, voyants, DS1631) : contour <= 99 x 99 mm, empreintes placées, nets, plan de masse.
À lancer avec le Python de KiCad : python.exe gen_board_pcb.py <dossier projet> <nom projet> <comps.json>
Les positions sont celles du coin haut-gauche de la zone d'encombrement (courtyard), relatives au coin du contour."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
from sexpr import parse, find, findall

PRJ, NAME, JSN = sys.argv[1], sys.argv[2], sys.argv[3]
NET = os.path.join(PRJ, NAME + ".net")
OUT = os.path.join(PRJ, NAME + ".kicad_pcb")
FPDIR = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "KiCad", "10.0", "share", "kicad", "footprints")
MM = pcbnew.FromMM
def V(x, y): return pcbnew.VECTOR2I(MM(x), MM(y))

# ------------------------------------------------------------------ placements (left, top, rotation)
def corner_holes(W, H, refs=("H1", "H2", "H3", "H4"), d=4.0):
    pts = [(d, d), (W - d, d), (d, H - d), (W - d, H - d)]
    return {r: ("C", x, y) for r, (x, y) in zip(refs, pts)}

def row(refs, left, top, gap=1.5, rot=0, widths=None):
    """dispose des empreintes côte à côte ; la largeur réelle est calculée au placement"""
    return [("ROW", refs, left, top, gap, rot)]

LAYOUTS = {
    "henhouse": dict(W=99, H=95, title="HenHouse - Carte principale", rev="5.4", place=[
        # bord haut : alimentation (J1 au pas de 5,08 mm) puis RJ45 ouverte vers le haut
        ("SW4", 0.8, 11.9), ("J1", 9, 0.6, 180), ("D4", 21.5, 1.8), ("U2", 41.5, 1), ("C1", 55, 1), ("J7", 63, -0.5, 180),
        ("D1", 22, 12), ("C4", 36, 12), ("TP1", 43, 12), ("TP2", 47.5, 12), ("TP3", 52, 12),
        ("C2", 56.5, 9.5), ("C3", 56.5, 16),
        # bord gauche : borniers extension et I2C de réserve
        ("J12", 0.5, 20, 270), ("J16", 0.5, 50, 270),
        # bloc gauche : diviseur batterie, MCLR, 1-Wire, filtres des entrées, horloge, ICSP
        ("R2", 16, 20), ("R3", 29.5, 20),
        ("R4", 16, 24.5), ("R19", 29.5, 24.5),
        ("R20", 16, 29), ("R11", 29.5, 29),
        ("R12", 16, 33.5), ("R13", 29.5, 33.5),
        ("R14", 16, 38), ("R15", 29.5, 38),
        ("R16", 16, 42.5), ("R21", 29.5, 42.5),
        ("R22", 16, 47), ("C16", 29.5, 47),
        ("C5", 16, 51.5), ("C12", 23, 51.5), ("C13", 30, 51.5), ("C14", 37, 51.5),
        ("J5", 16, 57), ("J6", 27, 57), ("C11", 36.5, 57),
        ("TP4", 36.5, 62), ("TP5", 36.5, 66.5), ("TP6", 36.5, 71), ("R25", 41, 60.5, 90), ("C17", 41, 73.3, 90),
        # centre : PIC ; à droite : RS-485 sous la RJ45
        ("U1", 45, 22), ("U4", 66, 23.5), ("C10", 66, 36), ("C6", 73, 36), ("SW5", 65.5, 40.5),
        # bord droit : commandes / cuve et façade
        ("J23", 91, 20, 90), ("J15", 79, 51, 90), ("R23", 77.5, 23.5, 90), ("R24", 81, 23.5, 90),
        # bord bas : moteur, contacts / sonde, voyants / DS1631
        ("J20", 13.5, 81.5, 90), ("J21", 33, 86.8), ("J24", 64, 86.8),
    ],
    labels={"J20": ("lr", "J20 MOTEUR"), "J21": ("up", "J21 CONTACTS / SONDE"), "J24": ("up", "J24 DS1631"),
            "J23": ("left", "J23 COMMANDES / CUVE"), "J15": ("lr", "J15 FACADE"),
            "J12": ("right", "J12 EXT"), "J16": ("right", "J16 I2C"), "J1": ("down", None),
            "J5": ("right", "J5 HW-084"), "J6": ("right", "J6 ICSP")}),
    "henhouse_moteur": dict(W=76, H=50, title="HenHouse - Carte commande moteur", rev="1.2", place=[
        ("R1", 9, 1), ("D5", 34, 1.2), ("C9", 54, 2), ("C20", 61, 0.8),
        ("K1", 1, 9.5), ("K2", 9.6, 9.5), ("D6", 19, 9.5), ("U3", 32, 9.5), ("C7", 44.5, 9.5), ("C8", 44.5, 14),
        ("C21", 51.5, 9.5), ("TP1", 59, 9.5), ("TP2", 63.5, 9.5), ("TP3", 68, 9.5),
        ("D2", 1, 22), ("D3", 15.4, 22), ("R5", 31, 22), ("R6", 45, 22), ("R7", 59, 22),
        ("Q1", 1, 27.5), ("Q2", 10, 27.5), ("R8", 19, 27.5), ("R9", 33, 27.5),
        ("J10", 20, 36.5, 90), ("J2", 52, 41.8),
    ], labels={"J10": ("lr", "J10 CARTE PRINCIPALE (J20)"), "J2": ("up", "J2 MOTEUR")}),
    "henhouse_voyants": dict(W=46, H=28, title="HenHouse - Carte voyants", rev="1.1", place=[
        ("D10", 9, 1), ("D11", 17.5, 1),
        ("R30", 1, 9), ("R31", 14.5, 9), ("R17", 1, 13.5), ("R18", 14.5, 13.5),
        ("Q3", 1, 18), ("Q4", 10, 18),
        ("J4", 29, 18, 90),
    ], holes=("H1", "H2"), labels={"J4": ("lr", "J4")}),
    "henhouse_ds1631": dict(W=28, H=24, title="HenHouse - Carte capteur DS1631", rev="1.0", place=[
        ("U5", 8.5, 1), ("C15", 15, 13.5), ("J8", 1, 15.5),
    ], holes=("H1", "H2"), labels={"J8": ("up", "J8")}),
    "henhouse_camir": dict(W=64, H=64, title="HenHouse - Carte éclairage IR caméra (couronne)", rev="1.2", place=[
        ("D1", 52.76, 18.80),
        ("D2", 38.69, 4.73),
        ("D3", 18.79, 4.73),
        ("D4", 4.72, 18.80),
        ("D5", 4.72, 38.70),
        ("D6", 18.79, 52.77),
        ("D7", 38.69, 52.77),
        ("D8", 52.76, 38.70),
        ("R1", 19, 0.8), ("R2", 33, 0.8), ("R3", 19, 60.1), ("R4", 33, 60.1),
        ("R5", 1, 26, 90), ("R7", 5, 26, 90), ("R6", 55.6, 26, 90), ("R8", 59.4, 26, 90),
        ("Q1", 8, 46), ("Q2", 48.8, 46), ("J1", 50, 8),
    ], cutouts=[(32, 32, 20)], back=["J1"], ref_toward=((32, 32), 5.0, ["D%d" % k for k in range(1, 9)])),
    "henhouse_facade": dict(W=50, H=44, title="HenHouse - Carte façade", rev="1.0", place=[
        ("J1", 19.5, 3.2, 90), ("J2", 40.5, 8.4),
        ("C2", 1.5, 8.5), ("C1", 8.2, 8.5),
        ("R1", 1, 20), ("R2", 14.6, 20), ("R3", 28.2, 20),
        ("R4", 1, 24.5), ("R5", 14.6, 24.5),
        ("J3", 11.5, 35.8),
    ], labels={"J1": ("lr", "J1 CARTE PRINCIPALE"), "J2": ("right", "J2 LCD"), "J3": ("up", "J3 BOUTONS")}),
}
L = LAYOUTS[NAME]
W, H = L["W"], L["H"]
X0, Y0 = 40.0, 40.0

meta = {c["ref"]: c for c in json.load(open(JSN, encoding="utf-8"))["comps"]}
nl = parse(open(NET, encoding="utf-8").read())
board = pcbnew.NewBoard(OUT)
tb = board.GetTitleBlock(); tb.SetTitle(L["title"]); tb.SetRevision(L["rev"]); tb.SetDate("2026-12-01")

netinfo, padnet = {}, {}
for n in findall(find(nl, "nets"), "net"):
    name = find(n, "name")[1]
    ni = pcbnew.NETINFO_ITEM(board, name); board.Add(ni); netinfo[name] = ni
    for node in findall(n, "node"):
        padnet[(find(node, "ref")[1], find(node, "pin")[1])] = name

fps = {}
for c in findall(find(nl, "components"), "comp"):
    ref = find(c, "ref")[1]
    if ref not in meta or not meta[ref]["on_board"]:
        continue
    lib, name = find(c, "footprint")[1].split(":", 1)
    local = os.path.join(PRJ, lib + ".pretty")
    path = local if os.path.isdir(local) else os.path.join(FPDIR, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit("empreinte introuvable : %s:%s" % (lib, name))
    fp.SetFPID(pcbnew.LIB_ID(lib, name)); fp.SetReference(ref); fp.SetValue(find(c, "value")[1])
    for f in findall(find(c, "fields"), "field"):
        fname = find(f, "name")[1]
        if fname not in ("Footprint", "Reference", "Value"):
            fp.SetField(fname, f[2] if len(f) > 2 else "")
            if fp.GetField(fname) is not None:
                fp.GetField(fname).SetVisible(False)
    if ref.startswith("H"):
        fp.Reference().SetVisible(False)
    fp.SetPath(pcbnew.KIID_PATH("/" + find(c, "tstamps")[1]))
    board.Add(fp)
    for pad in fp.Pads():
        net = padnet.get((ref, pad.GetNumber()))
        if net:
            pad.SetNet(netinfo[net])
    fps[ref] = fp

for cx, cy, d in L.get("cutouts", []):          # découpes intérieures (passage de l'objectif)
    c = pcbnew.PCB_SHAPE(board); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(MM(0.1))
    c.SetCenter(V(X0 + cx, Y0 + cy)); c.SetEnd(V(X0 + cx + d / 2, Y0 + cy)); board.Add(c)
rect = pcbnew.PCB_SHAPE(board); rect.SetShape(pcbnew.SHAPE_T_RECT)
rect.SetStart(V(X0, Y0)); rect.SetEnd(V(X0 + W, Y0 + H)); rect.SetLayer(pcbnew.Edge_Cuts); rect.SetWidth(MM(0.1))
board.Add(rect)

def courtyard(fp):
    c = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)
    bb = c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False)
    return pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())

def put(ref, left, top, rot=0):
    fp = fps[ref]; fp.SetOrientationDegrees(rot)
    l, t, _, _ = courtyard(fp); p = fp.GetPosition()
    fp.SetPosition(V(X0 + left + pcbnew.ToMM(p.x) - l, Y0 + top + pcbnew.ToMM(p.y) - t))

placed = set()
for item in L["place"]:
    ref, left, top = item[:3]
    put(ref, left, top, item[3] if len(item) > 3 else 0); placed.add(ref)
for ref, (side, top, rot) in L.get("special", {}).items():
    fps[ref].SetOrientationDegrees(rot)
    l, t, r, b = courtyard(fps[ref])
    put(ref, W + 0.5 - (r - l), top, rot); placed.add(ref)
for ref in L.get("back", []):
    fps[ref].Flip(fps[ref].GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
if "ref_toward" in L:                              # repères des LED de la couronne : côté centre, entre LED et trou
    (ox, oy), dist, refs = L["ref_toward"]
    for ref in refs:
        l, t, r, b = courtyard(fps[ref]); px, py = (l + r) / 2, (t + b) / 2
        dx, dy = X0 + ox - px, Y0 + oy - py; k = dist / (dx * dx + dy * dy) ** 0.5
        fps[ref].Reference().SetTextAngleDegrees(0)
        fps[ref].Reference().SetPosition(V(px + dx * k, py + dy * k))
hole_refs = L.get("holes", ("H1", "H2", "H3", "H4"))
pts = [(4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4)]
if len(hole_refs) == 2:
    pts = [(4, 4), (W - 4, 4)]
for ref, (x, y) in zip(hole_refs, pts):
    fps[ref].SetPosition(V(X0 + x, Y0 + y)); placed.add(ref)

missing = set(fps) - placed
if missing:
    raise SystemExit("empreintes non placées : %s" % sorted(missing))

# contrôle : tout dans le contour, aucun chevauchement de courtyard
cy = {r: courtyard(f) for r, f in fps.items()}
pb = []
for r, (l, t, rr, b) in cy.items():
    if l < X0 - 0.6 or t < Y0 - 0.6 or rr > X0 + W + 0.6 or b > Y0 + H + 0.01:
        pb.append("%s hors contour (%.1f %.1f %.1f %.1f)" % (r, l - X0, t - Y0, rr - X0, b - Y0))
refs = sorted(cy)
for i, a in enumerate(refs):
    for bref in refs[i + 1:]:
        A, B = cy[a], cy[bref]
        if fps[a].IsFlipped() != fps[bref].IsFlipped():
            continue                      # faces opposées
        if A[0] < B[2] - 0.01 and B[0] < A[2] - 0.01 and A[1] < B[3] - 0.01 and B[1] < A[3] - 0.01:
            pb.append("chevauchement %s / %s" % (a, bref))


# ------------------------------------------------------------------ sérigraphie : nom de chaque borne
SHORT = {"CMD_MONTEE": "MONTEE", "CMD_DESCENTE": "DESCENTE", "CMD_LED_ERR": "LED_ERR", "CMD_LED_AVERT": "LED_AV", "IR_CMD": "IR",
         "CMD_ARROSAGE": "ARROSAGE", "CMD_CLOTURE": "CLOTURE", "CMD_FONTAINE": "FONTAINE", "NIVEAU_CUVE": "CUVE",
         "EXT_RA6": "RA6", "EXT_RA7": "RA7", "DQ_EXT": "DQ", "ICSPDAT": "DAT", "ICSPCLK": "CLK",
         "BTN_HAUT": "HAUT", "BTN_BAS": "BAS", "BTN_GAUCHE": "GAUCHE", "BTN_OK": "OK", "BTN_DROITE": "DROITE", "BTN_F1": "BTN1", "BTN_F2": "BTN2", "BTN_F3": "BTN3", "BTN_F4": "BTN4", "BTN_F5": "BTN5", "MOT_A": "MOT_A", "MOT_B": "MOT_B"}
def short(net):
    n = net.lstrip("/")
    if not n or n.startswith("unconnected"):
        return "NC"
    if n.startswith("EXT_"):
        return n[4:]
    return SHORT.get(n, n)

CW = 0.68   # largeur moyenne d'un caractère de 0,8 mm (police KiCad)
def silk(txt, x, y, size, ang, halign):
    t = pcbnew.PCB_TEXT(board); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(V(size, size)); t.SetTextThickness(MM(0.15 if size >= 1 else 0.12))
    t.SetTextAngleDegrees(ang); t.SetHorizJustify(halign); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_CENTER)
    t.SetPosition(V(x, y)); board.Add(t)

HL, HR, HC = pcbnew.GR_TEXT_H_ALIGN_LEFT, pcbnew.GR_TEXT_H_ALIGN_RIGHT, pcbnew.GR_TEXT_H_ALIGN_CENTER
for ref, (side, ttl) in L.get("labels", {}).items():
    fp = fps[ref]; l, t, r, b = courtyard(fp)
    pads = sorted(fp.Pads(), key=lambda p: int(p.GetNumber()) if p.GetNumber().isdigit() else 99)
    names = [short(p.GetNetname()) for p in pads]
    span = max(len(n) for n in names) * CW + 0.6
    for p, n in zip(pads, names):
        px, py = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
        if side == "lr":
            if px < (l + r) / 2:
                silk(n, l - 0.4, py, 0.8, 0, HR)
            else:
                silk(n, r + 0.4, py, 0.8, 0, HL)
        elif side == "up":
            silk(n, px, t - 0.4, 0.8, 90, HL)
        elif side == "down":
            silk(n, px, b + 0.4, 0.8, 90, HR)
        elif side == "left":
            silk(n, l - 0.4, py, 0.8, 0, HR)
        else:
            silk(n, r + 0.4, py, 0.8, 0, HL)
    if ttl:
        fp.Reference().SetVisible(False)
        if side == "up":
            silk(ttl, (l + r) / 2, t - 0.4 - span - 0.8, 1.0, 0, HC)
        elif side == "left":
            silk(ttl, l - 0.4 - span - 0.8, (t + b) / 2, 1.0, 90, HC)
        elif side == "right":
            silk(ttl, l, t - 1.2, 1.0, 0, HL)
        elif side in ("down", "lr"):
            silk(ttl, (l + r) / 2, t - 1.0, 1.0, 0, HC)

for layer in (pcbnew.B_Cu,):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNetCode(netinfo["/GND"].GetNetCode())
    z.SetLocalClearance(MM(0.4)); z.SetMinThickness(MM(0.3))
    ol = z.Outline(); ol.NewOutline()
    for x, y in [(0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)]:
        ol.Append(MM(X0 + x), MM(Y0 + y))
    board.Add(z)

pcbnew.SaveBoard(OUT, board)
print("%s : %d x %d mm, empreintes %d, nets %d" % (NAME, W, H, len(fps), len(netinfo)))
print("\n".join(pb) if pb else "placement OK (dans le contour, sans chevauchement)")
