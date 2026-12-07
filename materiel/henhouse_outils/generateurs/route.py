"""Routage automatique d'une carte HenHouse en 3 étapes (processus séparés : le module pcbnew perd ses types
après suppression de pistes ou import SES dans le même processus).
  python.exe route.py export <carte non routée .kicad_pcb> <dsn>     -> bande interdite le long des bords + export Specctra
  python.exe route.py import <carte non routée> <ses> <sortie>      -> plans de masse F/B + import du routage
  python.exe route.py fill <sortie>                                 -> remplissage des plans de masse"""
import sys
import pcbnew

MM = pcbnew.FromMM
mode = sys.argv[1]

def poly(pts):
    sp = pcbnew.SHAPE_POLY_SET(); sp.NewOutline()
    for x, y in pts:
        sp.Append(int(x), int(y))
    sp.thisown = 0      # la zone devient propriétaire du contour (sinon double libération)
    return sp

def load_clean(path):
    b = pcbnew.LoadBoard(path)     # zones déjà retirées par strip_zones.py
    bb = b.GetBoardEdgesBoundingBox()
    return b, (bb.GetLeft(), bb.GetTop(), bb.GetRight(), bb.GetBottom())

if mode == "export":
    board, (L, T, R, B) = load_clean(sys.argv[2])
    E = MM(0.65)    # Freerouting ignore l'isolement au contour : bande interdite aux pistes et vias
    for x0, y0, x1, y1 in ((L, T, R, T + E), (L, B - E, R, B), (L, T, L + E, B), (R - E, T, R, B)):
        ka = pcbnew.ZONE(board); ka.SetIsRuleArea(True)
        ka.SetDoNotAllowTracks(True); ka.SetDoNotAllowVias(True); ka.SetDoNotAllowPads(False)
        ka.SetDoNotAllowFootprints(False); ka.SetDoNotAllowZoneFills(False)
        ka.SetLayerSet(pcbnew.LSET.AllCuMask())
        ka.SetOutline(poly(((x0, y0), (x1, y0), (x1, y1), (x0, y1))))
        board.Add(ka)
    # même bande interdite autour des découpes intérieures rondes (ex. passage de l'objectif de la carte IR)
    import math
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and d.GetClass() == "PCB_SHAPE" and d.GetShape() == pcbnew.SHAPE_T_CIRCLE:
            c, r = d.GetCenter(), d.GetRadius() + E
            ka = pcbnew.ZONE(board); ka.SetIsRuleArea(True)
            ka.SetDoNotAllowTracks(True); ka.SetDoNotAllowVias(True); ka.SetDoNotAllowPads(False)
            ka.SetDoNotAllowFootprints(False); ka.SetDoNotAllowZoneFills(False)
            ka.SetLayerSet(pcbnew.LSET.AllCuMask())
            ka.SetOutline(poly([(c.x + r * math.cos(2 * math.pi * k / 48), c.y + r * math.sin(2 * math.pi * k / 48)) for k in range(48)]))
            board.Add(ka)
    sys.exit(0 if pcbnew.ExportSpecctraDSN(board, sys.argv[3]) else 1)

elif mode == "import":
    board = pcbnew.LoadBoard(sys.argv[2])
    if not pcbnew.ImportSpecctraSES(board, sys.argv[3]):
        sys.exit(1)
    pcbnew.SaveBoard(sys.argv[4], board)

elif mode == "fill":
    board, (L, T, R, B) = load_clean(sys.argv[2])
    gnd = board.FindNet("/GND"); m = MM(0.5)
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(gnd)
        z.SetLocalClearance(MM(0.4)); z.SetMinThickness(MM(0.3))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(MM(0.4)); z.SetThermalReliefSpokeWidth(MM(0.5))
        z.SetOutline(poly(((L + m, T + m), (R - m, T + m), (R - m, B - m), (L + m, B - m))))
        board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(sys.argv[2], board)
    nt = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_TRACK")
    nv = sum(1 for t in board.GetTracks() if t.GetClass() == "PCB_VIA")
    print("segments %d, vias %d" % (nt, nv))
