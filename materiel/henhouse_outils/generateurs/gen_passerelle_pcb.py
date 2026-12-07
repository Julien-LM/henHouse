"""PCB de la passerelle ESP32-CAM : contour, empreintes placées, nets, plan de masse hors zone du module.
À lancer avec le Python de KiCad : python.exe gen_passerelle_pcb.py <dossier projet> <comps.json>"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
from sexpr import parse, find, findall

PRJ, JSN = sys.argv[1], sys.argv[2]
NET = os.path.join(PRJ, "henhouse_passerelle.net")
OUT = os.path.join(PRJ, "henhouse_passerelle.kicad_pcb")
FPDIR = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "KiCad", "10.0", "share", "kicad", "footprints")
MM = pcbnew.FromMM
def V(x, y): return pcbnew.VECTOR2I(MM(x), MM(y))

meta = {c["ref"]: c for c in json.load(open(JSN, encoding="utf-8"))["comps"]}
nl = parse(open(NET, encoding="utf-8").read())
board = pcbnew.NewBoard(OUT)
tb = board.GetTitleBlock(); tb.SetTitle("HenHouse - Passerelle ESP32-CAM"); tb.SetRevision("1.2"); tb.SetDate("2026-11-10")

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
    path = os.path.join(PRJ, lib + ".pretty") if lib == "passerelle" else os.path.join(FPDIR, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit("empreinte introuvable : %s:%s" % (lib, name))
    fp.SetFPID(pcbnew.LIB_ID(lib, name)); fp.SetReference(ref); fp.SetValue(find(c, "value")[1])
    for f in findall(find(c, "fields"), "field"):
        fname = find(f, "name")[1]
        if fname not in ("Footprint", "Reference", "Value"):
            fp.SetField(fname, f[2] if len(f) > 2 else ""); fp.GetField(fname).SetVisible(False)
    if ref.startswith("H"):
        fp.Reference().SetVisible(False)
    fp.SetPath(pcbnew.KIID_PATH("/" + find(c, "tstamps")[1]))
    board.Add(fp)
    for pad in fp.Pads():
        net = padnet.get((ref, pad.GetNumber()))
        if net:
            pad.SetNet(netinfo[net])
    fps[ref] = fp

X0, Y0, W, H = 40.0, 40.0, 74.0, 54.0
rect = pcbnew.PCB_SHAPE(board); rect.SetShape(pcbnew.SHAPE_T_RECT)
rect.SetStart(V(X0, Y0)); rect.SetEnd(V(X0 + W, Y0 + H)); rect.SetLayer(pcbnew.Edge_Cuts); rect.SetWidth(MM(0.1))
board.Add(rect)

def courtyard(fp):
    c = fp.GetCourtyard(pcbnew.F_CrtYd)
    bb = c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False)
    return pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetRight()), pcbnew.ToMM(bb.GetBottom())

def put(ref, left, top, rot=0):
    fp = fps[ref]; fp.SetOrientationDegrees(rot)
    l, t, _, _ = courtyard(fp); p = fp.GetPosition()
    fp.SetPosition(V(left + pcbnew.ToMM(p.x) - l, top + pcbnew.ToMM(p.y) - t))

# RJ45 sur le bord gauche (ouverture vers l'extérieur), alimentation et RS-485 au milieu, module à droite
j1 = fps["J1"]; j1.SetOrientationDegrees(270)
l, t, r, b = courtyard(j1)
put("J1", X0 - 0.5, Y0 + H / 2 - (b - t) / 2, 270)
put("D1", X0 + 8.5, Y0 + 1.0)
put("C1", X0 + 28.0, Y0 + 1.0)
put("U1", X0 + 23.0, Y0 + 9.0); put("C2", X0 + 35.5, Y0 + 9.0); put("C3", X0 + 35.5, Y0 + 15.5)
put("U3", X0 + 23.0, Y0 + 20.0); put("C4", X0 + 35.5, Y0 + 20.0)
put("J2", X0 + 23.0, Y0 + 33.0, 90)
put("J3", X0 + 37.0, Y0 + 24.5)           # embase vers la carte IR (position provisoire, à caler sur la caméra)
# voyants : composants de commande dans la bande basse, LED au dos en partie haute (sous le module, côté soudure)
put("R10", X0 + 8, Y0 + 44.5); put("R11", X0 + 8, Y0 + 48.5)
put("R12", X0 + 21.5, Y0 + 44.5); put("R13", X0 + 21.5, Y0 + 48.5)
put("R14", X0 + 46, Y0 + 44.5); put("R15", X0 + 46, Y0 + 48.5)
put("Q10", X0 + 59.5, Y0 + 45.5, 90); put("Q11", X0 + 66.0, Y0 + 45.5, 90)
put("D10", X0 + 51.5, Y0 + 1.5); put("D11", X0 + 60.5, Y0 + 1.5)
for ref in ("D10", "D11"):
    fps[ref].Flip(fps[ref].GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
put("U2", X0 + 45.5, Y0 + 1.2)
# trous : 2 à gauche, 2 entre l'électronique et le module (pas sous l'antenne)
for ref, (x, y) in zip(["H1", "H2", "H3", "H4"], [(X0 + 4, Y0 + 4), (X0 + 40.5, Y0 + 4), (X0 + 4, Y0 + H - 4), (X0 + 40.5, Y0 + H - 4)]):
    fps[ref].SetPosition(V(x, y))

# plan de masse sur les 2 faces, sauf sous le module (antenne Wi-Fi)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNetCode(netinfo["/GND"].GetNetCode())
    z.SetLocalClearance(MM(0.4)); z.SetMinThickness(MM(0.3))
    ol = z.Outline(); ol.NewOutline()
    for x, y in [(X0 + 0.5, Y0 + 0.5), (X0 + W - 0.5, Y0 + 0.5), (X0 + W - 0.5, Y0 + H - 0.5), (X0 + 0.5, Y0 + H - 0.5)]:
        ol.Append(MM(x), MM(y))
    board.Add(z)
l, t, r, b = courtyard(fps["U2"])
ka = pcbnew.ZONE(board); ka.SetIsRuleArea(True); ka.SetDoNotAllowZoneFills(True)
ka.SetDoNotAllowTracks(False); ka.SetDoNotAllowVias(False); ka.SetDoNotAllowPads(False); ka.SetDoNotAllowFootprints(False)
ka.SetLayerSet(pcbnew.LSET.AllCuMask()); ka.SetZoneName("Sous module ESP32-CAM (antenne)")
ol = ka.Outline(); ol.NewOutline()
for x, y in [(l, t), (r, t), (r, b), (l, b)]:
    ol.Append(MM(x), MM(y))
board.Add(ka)

pcbnew.SaveBoard(OUT, board)
t = open(OUT, encoding="utf-8").read()
open(OUT, "w", encoding="utf-8").write(t.replace('(paper "A4")', '(paper "A3")', 1))
print("empreintes:", len(fps), " nets:", len(netinfo))
for ref in sorted(fps):
    print(" ", ref, ["%.1f" % v for v in courtyard(fps[ref])])
