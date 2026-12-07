"""Évolution du 03/12/2026 : les voyants (rouge / jaune) passent sur la carte passerelle, au dos, vers l'arrière du boîtier.
Commandés par le PIC via les broches 4 et 5 du câble RJ45 (la broche 8 reste la masse).
La carte passerelle et la carte éclairage IR sont reliées par une embase carte à carte 1x4 (+5V, GND, IR_CMD, GND).
La carte voyants (henhouse_voyants) et l'embase J22 de la carte principale sont supprimées."""
def sub(s, a, b):
    assert a in s, a[:90]
    return s.replace(a, b)

# ------------------------------------------------------------------ carte principale
s = open("gen_sch.py", encoding="utf-8").read()
s = sub(s, '''      {"1": "RS485_Y", "2": "RS485_Z", "3": "RS485_A", "6": "RS485_B", "4": "GND", "5": "GND",
       "7": "+12V", "8": "GND", "SH": "GND"},
      fp=FP["RJ45"], mpn="5406299-1", fab="TE Connectivity")''',
'''      {"1": "RS485_Y", "2": "RS485_Z", "3": "RS485_A", "6": "RS485_B", "4": "LED_ERR_CABLE", "5": "LED_AV_CABLE",
       "7": "+12V", "8": "GND", "SH": "GND"},
      fp=FP["RJ45"], mpn="5406299-1", fab="TE Connectivity")
res("R23", 368.3, 180.34, "CMD_LED_ERR", "LED_ERR_CABLE", dict(value="100", mpn="MBB02070C1000FCT00", fab="Vishay"))
res("R24", 381.0, 180.34, "CMD_LED_AVERT", "LED_AV_CABLE", dict(value="100", mpn="MBB02070C1000FCT00", fab="Vishay"))''')
s = sub(s, '''     "4-5 = masse, 7 = +12V vers la passerelle ESP32-CAM, 8 = masse. Les paires sont croisées sur la carte passerelle.\\n"''',
        '''     "4 = voyant d'erreur, 5 = voyant d'alerte (RD2 / RD3 via R23 / R24, 100 ohms de protection), 7 = +12V, 8 = masse.\\n"
     "Les voyants sont sur la carte passerelle (au dos, vers l'arrière du boîtier). Paires RS-485 croisées sur la passerelle.\\n"''')
s = sub(s, '''title("8. Liaison vers la carte voyants (projet henhouse_voyants)", 205.74, 205.74)
place("Connector_Generic:Conn_02x02_Top_Bottom", "J22", "Voyants", 215.9, 228.6,
      {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT"}, fp="henhouse_ipl1:Samtec_IPL1-102-01-x-D_2x02_P2.54mm_Vertical", mpn="IPL1-102-01-L-D-K", fab="Samtec")
''', '''title("8. Capteur DS1631 (les voyants sont sur la passerelle, via le RJ45)", 205.74, 205.74)
''')
s = sub(s, '''text("J22 : embase Samtec Mini Mate 2x2, nappe MMSD-02-28 (2,5 m) vers J4 de la carte voyants.\\n"
     "J24 : embase Samtec Mini Mate 1x4, nappe MMSS-04-28 (50 cm) vers J8 de la carte DS1631.\\n"
     "Formats différents (2x2 / 1x4) : les deux nappes ne peuvent pas être inversées.\\n"
     "Carte voyants : 2N2222, résistances de base et LED sont sur cette carte.\\n"
     "CMD_LED_ERR / CMD_LED_AVERT = sorties RD2 / RD3 du PIC (1 = voyant allumé).", 205.74, 246.38)''',
'''text("J24 : embase Samtec Mini Mate 1x4, nappe MMSS-04-28 (50 cm) vers J8 de la carte DS1631.\\n"
     "CMD_LED_ERR / CMD_LED_AVERT = sorties RD2 / RD3 du PIC (1 = voyant allumé), envoyées par le RJ45 (broches 4 et 5).", 205.74, 246.38)''')
s = sub(s, '"Cartes séparées (nappes Samtec) : moteur (J20), voyants (J22), DS1631 (J24), façade (J15).',
        '"Cartes séparées (nappes Samtec) : moteur (J20), DS1631 (J24), façade (J15) ; voyants sur la passerelle (RJ45).')
s = sub(s, '[Sym("rev"), "5.3"]', '[Sym("rev"), "5.4"]')
open("gen_sch.py", "w", encoding="utf-8").write(s)

s = open("gen_board_pcb.py", encoding="utf-8").read()
s = sub(s, '("J23", 91, 20, 90), ("J15", 79, 51, 90), ("J22", 79, 69, 90),',
        '("J23", 91, 20, 90), ("J15", 79, 51, 90), ("R23", 77.5, 23.5, 90), ("R24", 81, 23.5, 90),')
s = sub(s, '"J22": ("lr", "J22 VOYANTS"), ', '')
s = sub(s, 'title="HenHouse - Carte principale", rev="5.3"', 'title="HenHouse - Carte principale", rev="5.4"')
# carte IR : embase femelle 1x4 au dos (vers la passerelle), position provisoire
s = sub(s, '''        ("Q1", 8, 46), ("Q2", 48.8, 46), ("J1", 46, 9.5),
    ], cutouts=[(32, 32, 20)]),''', '''        ("Q1", 8, 46), ("Q2", 48.8, 46), ("J1", 50, 8),
    ], cutouts=[(32, 32, 20)], back=["J1"]),''')
# retournement des empreintes listées dans « back » (montées sur la face arrière)
s = sub(s, '''hole_refs = L.get("holes", ("H1", "H2", "H3", "H4"))''', '''for ref in L.get("back", []):
    fps[ref].Flip(fps[ref].GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
hole_refs = L.get("holes", ("H1", "H2", "H3", "H4"))''')
s = sub(s, '''        if A[0] < B[2] - 0.01 and B[0] < A[2] - 0.01 and A[1] < B[3] - 0.01 and B[1] < A[3] - 0.01:''',
        '''        if fps[a].IsFlipped() != fps[bref].IsFlipped():
            continue                      # faces opposées
        if A[0] < B[2] - 0.01 and B[0] < A[2] - 0.01 and A[1] < B[3] - 0.01 and B[1] < A[3] - 0.01:''')
s = sub(s, '''def courtyard(fp):
    c = fp.GetCourtyard(pcbnew.F_CrtYd)''', '''def courtyard(fp):
    c = fp.GetCourtyard(pcbnew.B_CrtYd if fp.IsFlipped() else pcbnew.F_CrtYd)''')
open("gen_board_pcb.py", "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ carte IR : embase femelle 1x4 vers la passerelle
s = open("gen_sub.py", encoding="utf-8").read()
s = sub(s, '''    place("Connector:Screw_Terminal_01x03", "J1", "Passerelle (J3)", 30.48, 55.88,
          {"1": "+5V", "2": "GND", "3": "IR_CMD"}, fp=FP["TB3"], mpn="282834-3", fab="TE Connectivity")''',
'''    place("Connector_Generic:Conn_01x04", "J1", "Passerelle (J3)", 30.48, 55.88,
          {"1": "+5V", "2": "GND", "3": "IR_CMD", "4": "GND"},
          fp="Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical", mpn="SSW-104-02-G-S (stock)", fab="Samtec")''')
s = sub(s, '''    text("Câble 3 fils vers J3 de la passerelle : +5V régulé (OKI-78SR, 1,5 A), GND, IR_CMD (IO2 de l'ESP32-CAM).\\n"''',
        '''    text("Embase carte à carte J1 (barrette femelle 1x4, au dos) sur J3 de la passerelle : +5V régulé, GND, IR_CMD (IO2), GND.\\n"
         "Hauteur de l'empilement (barrette + entretoises) à fixer d'après la hauteur de la caméra sur l'ESP32-CAM.\\n"''')
s = sub(s, '"Reliée à J3 de la passerelle ESP32-CAM (+5V, GND, IR_CMD = IO2) ; trou central pour l\'objectif"',
        '"Empilée devant la passerelle ESP32-CAM (embase J1 sur J3) ; trou central pour l\'objectif"')
open("gen_sub.py", "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ passerelle : voyants au dos + embase J3 1x4
s = open("gen_passerelle.py", encoding="utf-8").read()
s = sub(s, '''      {"1": "RS485_A", "2": "RS485_B", "3": "RS485_Y", "6": "RS485_Z", "4": "GND", "5": "GND",
       "7": "+12V", "8": "GND", "SH": None},''', '''      {"1": "RS485_A", "2": "RS485_B", "3": "RS485_Y", "6": "RS485_Z", "4": "CMD_LED_ERR", "5": "CMD_LED_AVERT",
       "7": "+12V", "8": "GND", "SH": None},''')
s = sub(s, '"la paire 3-6 part de Y/Z vers le récepteur du poulailler. 7 = +12V batterie, 4-5-8 = masse.\\n"',
        '"la paire 3-6 part de Y/Z vers le récepteur du poulailler. 4 = voyant d\'erreur, 5 = voyant d\'alerte (PIC), 7 = +12V, 8 = masse.\\n"')
s = sub(s, '''place("Connector:Screw_Terminal_01x03", "J3", "Éclairage IR", 190.5, 76.2, {"1": "+5V", "2": "GND", "3": "IR_CMD"},
      fp=FPP["TB3"], mpn="282834-3", fab="TE Connectivity")''',
'''place("Connector_Generic:Conn_01x04", "J3", "Carte éclairage IR", 190.5, 76.2, {"1": "+5V", "2": "GND", "3": "IR_CMD", "4": "GND"},
      fp=FPP["HDR4"], mpn="Barrette mâle 1×4 (stock)", fab="Générique")

# ================================================================ 6. Voyants (au dos de la carte, vers l'arrière du boîtier)
title("6. Voyants d'erreur et d'alerte (commandés par le PIC via le RJ45)", 220.98, 25.4)
R1K_ = dict(value="1k", mpn="MBB02070C1001FCT00", fab="Vishay")
R10K_ = dict(value="10k", mpn="MBB02070C1002FCT00", fab="Vishay")
R220_ = dict(value="220", mpn="MBB02070C2200FCT00", fab="Vishay")
for i, (q, rb, rp, rl, d, cmd, val, mpn) in enumerate([
        ("Q10", "R10", "R12", "R14", "D10", "CMD_LED_ERR", "Rouge (erreur)", "TLCR6800"),
        ("Q11", "R11", "R13", "R15", "D11", "CMD_LED_AVERT", "Jaune (alerte)", "TLCY6800")]):
    x = 236.22 + i * 50.8
    res(rl, x + 12.7, 45.72, "+5V", d + "_A", R220_)
    place("Device:LED", d, val, x + 12.7, 60.96, {"1": d + "_K", "2": d + "_A"}, fp=FP["LED"], mpn=mpn, fab="Vishay")
    place(QSYM, q, "2N2222", x + 12.7, 78.74, {"3": d + "_K", "2": q + "_B", "1": "GND"}, fp=FP["TO92"], mpn="2N2222 (stock)", fab="—")
    res(rb, x, 78.74, cmd, q + "_B", R1K_)
    res(rp, x + 5.08, 91.44, q + "_B", "GND", R10K_)
text("D10 / D11 montées AU DOS de la carte, en partie haute : faisceau étroit (±4°) vers l'arrière du boîtier, par 2 trous du couvercle.\\n"
     "Commande par le PIC (RD2 / RD3) : voyants indépendants de l'ESP32 et du Wi-Fi. 220 ohms : ≈ 13 mA par voyant.\\n"
     "R12 / R13 (10k) : voyants éteints si le câble est débranché.", 220.98, 101.6)''')
s = sub(s, '''     "J3 : éclairage infrarouge (carte henhouse_camir) : +5V, GND, IR_CMD = IO2 (bas au démarrage grâce aux 10k de la carte IR).\\n"''',
        '''     "J3 : embase carte à carte (barrette mâle 1x4) vers la carte éclairage IR empilée devant : +5V, GND, IR_CMD = IO2, GND.\\n"''')
s = sub(s, '[Sym("rev"), "1.1"]', '[Sym("rev"), "1.2"]')
open("gen_passerelle.py", "w", encoding="utf-8").write(s)

s = open("gen_passerelle_pcb.py", encoding="utf-8").read()
s = sub(s, "X0, Y0, W, H = 40.0, 40.0, 74.0, 44.0", "X0, Y0, W, H = 40.0, 40.0, 74.0, 54.0")
s = sub(s, '''put("J3", X0 + 8.5, Y0 + 35.6)''', '''put("J3", X0 + 37.0, Y0 + 24.5)           # embase vers la carte IR (position provisoire, à caler sur la caméra)
# voyants : composants de commande dans la bande basse, LED au dos en partie haute (sous le module, côté soudure)
put("R10", X0 + 8, Y0 + 44.5); put("R11", X0 + 8, Y0 + 48.5)
put("R12", X0 + 21.5, Y0 + 44.5); put("R13", X0 + 21.5, Y0 + 48.5)
put("R14", X0 + 46, Y0 + 44.5); put("R15", X0 + 46, Y0 + 48.5)
put("Q10", X0 + 59.6, Y0 + 45); put("Q11", X0 + 66.4, Y0 + 45)
put("D10", X0 + 51.5, Y0 + 1.5); put("D11", X0 + 60.5, Y0 + 1.5)
for ref in ("D10", "D11"):
    fps[ref].Flip(fps[ref].GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)''')
s = sub(s, 'tb.SetRevision("1.0")', 'tb.SetRevision("1.2")')
open("gen_passerelle_pcb.py", "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ la carte voyants n'est plus générée
s = open("build_all.sh", encoding="utf-8").read()
s = s.replace("for s in moteur voyants ds1631 facade camir; do", "for s in moteur ds1631 facade camir; do")
s = s.replace("henhouse henhouse_moteur henhouse_voyants henhouse_ds1631 henhouse_facade henhouse_camir; do", "henhouse henhouse_moteur henhouse_ds1631 henhouse_facade henhouse_camir; do")
open("build_all.sh", "w", encoding="utf-8").write(s)
print("ok")
