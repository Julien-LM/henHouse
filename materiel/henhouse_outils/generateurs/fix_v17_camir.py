"""Évolution du 01/12/2026 : carte d'éclairage infrarouge de la caméra (projet henhouse_camir) et sortie IR_CMD sur la passerelle.
8 LED TSHG6400 (850 nm) en 4 branches de 2, 18 Ω par branche, sur le +5V de la passerelle ; 2 x 2N2222 commandés par IO2."""
def sub(s, a, b):
    assert a in s, a[:90]
    return s.replace(a, b)

# ------------------------------------------------------------------ schéma de la carte IR
s = open("gen_sub.py", encoding="utf-8").read()
s = sub(s, '''    "facade": ("bf507192-4d6e-4f80-a1a2-3d4e5f607b84",''', '''    "camir": ("c0618203-5e7f-4091-b2b3-4e5f60718c95", "5b127e34-8f60-43a4-ce51-903f4c6dbe85",
              "HenHouse - Carte éclairage infrarouge caméra", "8 LED TSHG6400 850 nm (4 branches de 2, 100 mA), commande par 2 x 2N2222",
              "Reliée à J3 de la passerelle ESP32-CAM (+5V, GND, IR_CMD = IO2) ; trou central pour l'objectif"),
    "facade": ("bf507192-4d6e-4f80-a1a2-3d4e5f607b84",''')
s = sub(s, '''elif BOARD == "ds1631":''', '''elif BOARD == "camir":
    title("1. Liaison vers la passerelle ESP32-CAM", 20.32, 25.4)
    place("Connector:Screw_Terminal_01x03", "J1", "Passerelle (J3)", 30.48, 55.88,
          {"1": "+5V", "2": "GND", "3": "IR_CMD"}, fp=FP["TB3"], mpn="282834-3", fab="TE Connectivity")
    pwr_flag("+5V", 45.72, 73.66); pwr_flag("GND", 55.88, 73.66)
    text("Câble 3 fils vers J3 de la passerelle : +5V régulé (OKI-78SR, 1,5 A), GND, IR_CMD (IO2 de l'ESP32-CAM).\\n"
         "IR_CMD à 1 = éclairage allumé (≈ 400 mA sur le 5 V, soit ≈ 190 mA sur la batterie 12 V).", 20.32, 86.36)

    title("2. LED infrarouges 850 nm (TSHG6400)", 109.22, 25.4)
    R18 = dict(value="18", mpn="MBB02070C1809FCT00", fab="Vishay")
    R470 = dict(value="470", mpn="MBB02070C4700FCT00", fab="Vishay")
    for b in range(4):
        q = "Q1" if b < 2 else "Q2"
        x = 119.38 + b * 33.02
        res("R%d" % (b + 1), x, 45.72, "+5V", "S%dA" % (b + 1), R18)
        place("Device:LED", "D%d" % (2 * b + 1), "TSHG6400", x, 60.96, {"2": "S%dA" % (b + 1), "1": "S%dM" % (b + 1)},
              fp=FP["LED"], mpn="TSHG6400", fab="Vishay")
        place("Device:LED", "D%d" % (2 * b + 2), "TSHG6400", x, 76.2, {"2": "S%dM" % (b + 1), "1": q + "_C"},
              fp=FP["LED"], mpn="TSHG6400", fab="Vishay")
    for i, q in enumerate(("Q1", "Q2")):
        x = 132.08 + i * 66.04
        place(QSYM, q, "2N2222", x, 99.06, {"3": q + "_C", "2": q + "_B", "1": "GND"}, fp=FP["TO92"], mpn="2N2222 (stock)", fab="—")
        res("R%d" % (5 + i), x - 15.24, 99.06, "IR_CMD", q + "_B", R470)
        res("R%d" % (7 + i), x - 7.62, 111.76, q + "_B", "GND")
    text("Chaque branche : +5V -> 18 ohms -> 2 LED en série -> 2N2222 : (5 - 2 x 1,5 - 0,3) / 18 ≈ 95 mA (100 mA max en continu).\\n"
         "Q1 et Q2 commutent 2 branches chacun (≈ 190 mA, base 470 ohms : ≈ 5 mA depuis le 3,3 V de l'ESP32).\\n"
         "R7 / R8 (10k) : maintiennent l'éclairage éteint au démarrage et quand le câble est débranché.\\n"
         "LED montées sur pattes de 8 à 10 mm : le support imprimé les incline de 12° vers l'extérieur.\\n"
         "Trou de Ø 20 mm au centre : passage du module caméra OV2640 et de son tube anti-reflet.", 109.22, 124.46)
    title("3. Fixations (M2,5)", 20.32, 109.22)
    for i in range(4):
        place("Mechanical:MountingHole", "H%d" % (i + 1), "M2.5", 30.48 + i * 12.7, 124.46, {},
              fp="MountingHole:MountingHole_2.7mm_M2.5", in_bom=False)

elif BOARD == "ds1631":''')
open("gen_sub.py", "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ placement de la carte IR
s = open("gen_board_pcb.py", encoding="utf-8").read()
LED = lambda ref, cx, cy: '("%s", %g, %g)' % (ref, cx - 3.26, cy - 3.25)
leds = ", ".join(LED("D%d" % i, cx, cy) for i, (cx, cy) in enumerate(
    [(13, 14.5), (13, 23.5), (20, 14.5), (20, 23.5), (60, 14.5), (60, 23.5), (67, 14.5), (67, 23.5)], 1))
s = sub(s, '''    "henhouse_facade": dict(''', '''    "henhouse_camir": dict(W=80, H=38, title="HenHouse - Carte éclairage IR caméra", rev="1.0", place=[
        %s,
        ("R1", 27, 0.8), ("R2", 40.5, 0.8), ("R3", 27, 4.6), ("R4", 40.5, 4.6),
        ("R5", 8, 29.6), ("R7", 8, 33.7), ("Q1", 21.5, 31), ("J1", 30.5, 30), ("Q2", 41, 31),
        ("R6", 59.7, 29.6), ("R8", 59.7, 33.7),
    ], cutouts=[(40, 19, 20)], labels={"J1": ("up", None)}),
    "henhouse_facade": dict(''' % leds)
s = sub(s, '''rect = pcbnew.PCB_SHAPE(board); rect.SetShape(pcbnew.SHAPE_T_RECT)''',
'''for cx, cy, d in L.get("cutouts", []):          # découpes intérieures (passage de l'objectif)
    c = pcbnew.PCB_SHAPE(board); c.SetShape(pcbnew.SHAPE_T_CIRCLE); c.SetLayer(pcbnew.Edge_Cuts); c.SetWidth(MM(0.1))
    c.SetCenter(V(X0 + cx, Y0 + cy)); c.SetEnd(V(X0 + cx + d / 2, Y0 + cy)); board.Add(c)
rect = pcbnew.PCB_SHAPE(board); rect.SetShape(pcbnew.SHAPE_T_RECT)''')
s = sub(s, '"CMD_LED_AVERT": "LED_AV",', '"CMD_LED_AVERT": "LED_AV", "IR_CMD": "IR",')
open("gen_board_pcb.py", "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ passerelle : sortie IR_CMD sur J3
s = open("gen_passerelle.py", encoding="utf-8").read()
s = sub(s, '''                 "4": "RXD", "6": "TXD", "11": "BOOT", "14": "U0RXD", "15": "U0TXD"})''',
        '''                 "4": "RXD", "6": "TXD", "11": "BOOT", "14": "U0RXD", "15": "U0TXD", "7": "IR_CMD"})''')
s = sub(s, '''     "Éteindre la caméra (IO32 à 1) et les LED quand elles ne servent pas.", 109.22, 127.0)''',
'''     "Éteindre la caméra (IO32 à 1) et les LED quand elles ne servent pas.\\n"
     "J3 : éclairage infrarouge (carte henhouse_camir) : +5V, GND, IR_CMD = IO2 (bas au démarrage grâce aux 10k de la carte IR).\\n"
     "IO4 n'est pas utilisé : il allume aussi la LED flash blanche du module.", 109.22, 127.0)
place("Connector:Screw_Terminal_01x03", "J3", "Éclairage IR", 190.5, 76.2, {"1": "+5V", "2": "GND", "3": "IR_CMD"},
      fp=FPP["TB3"], mpn="282834-3", fab="TE Connectivity")''')
s = sub(s, '[Sym("rev"), "1.0"]', '[Sym("rev"), "1.1"]')
open("gen_passerelle.py", "w", encoding="utf-8").write(s)
s = open("gen_passerelle_pcb.py", encoding="utf-8").read()
s = sub(s, 'put("J2", X0 + 23.0, Y0 + 33.0, 90)', 'put("J2", X0 + 23.0, Y0 + 33.0, 90)\nput("J3", X0 + 8.5, Y0 + 35.6)')
open("gen_passerelle_pcb.py", "w", encoding="utf-8").write(s)
print("ok")
