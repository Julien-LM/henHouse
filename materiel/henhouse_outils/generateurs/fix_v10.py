"""Évolution du 12/11/2026 : bornier moteur unique, J12/J15/J16 en borniers à vis, J1 en 796949-2 (pas 5,08 mm)."""
import re

def sub(s, a, b):
    assert a in s, a[:80]
    return s.replace(a, b)

# ------------------------------------------------------------------ schéma carte principale
s = open("gen_sch.py", encoding="utf-8").read()
s = sub(s, '    TB10="TerminalBlock_TE-Connectivity:TerminalBlock_TE_1-282834-0_1x10_P2.54mm_Horizontal",',
        '    TB10="TerminalBlock_TE-Connectivity:TerminalBlock_TE_1-282834-0_1x10_P2.54mm_Horizontal",\n'
        '    TBPWR="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",')
s = sub(s, '''place("Connector:Screw_Terminal_01x02", "J1", "Alim 12 V", 30.48, 50.8, {"1": "+12V", "2": "GND"},
      fp=FP["TB2"], mpn="282834-2", fab="TE Connectivity")''',
'''place("Connector:Screw_Terminal_01x02", "J1", "Alim 12 V", 30.48, 50.8, {"1": "+12V", "2": "GND"},
      fp=FP["TBPWR"], mpn="796949-2", fab="TE Connectivity")''')
s = sub(s, '''       "8": "GND", "9": "+12V", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
text("Bornier 10 points J20, câble fil à fil vers J10 de la carte moteur (même brochage des deux côtés).\\n"
     "J20.1-2 et J20.9-10 (+12V / GND) portent le courant moteur (1,2 A au blocage) : 0,5 mm² mini, ou fils doublés.\\n"''',
'''       "8": "+12V", "9": "GND", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
text("Bornier 10 points J20 : bornes 1 à 7 reliées fil à fil aux bornes 1 à 7 de J10 (carte moteur), câble 7 fils.\\n"
     "J20.1-2 (+12V / GND) portent le courant moteur (1,2 A au blocage) : fil de 0,5 mm² minimum. Une seule masse.\\n"
     "J20.8-10 (+12V, GND, GND) : réserve, par exemple pour alimenter la future carte de puissance.\\n"''')
s = sub(s, 'du courant déjà amplifiée (0-1,32 V) vers RA0, masse de signal. Relais, UC3610N, shunt et ampli : carte moteur.',
        'du courant déjà amplifiée (0-1,32 V) vers RA0. Relais, UC3610N, shunt, ampli et bornes du moteur : carte moteur.')
s = sub(s, '''place("Connector_Generic:Conn_01x10", "J12", "Extension", 320.04, 58.42,''',
        '''place("Connector:Screw_Terminal_01x10", "J12", "Extension", 320.04, 58.42,''')
s = sub(s, '''       "6": "EXT_IO5", "7": "EXT_IO6", "8": "EXT_IO7", "9": "EXT_IO8", "10": "GND"},
      fp="Connector_PinHeader_2.54mm:PinHeader_1x10_P2.54mm_Vertical", mpn="Barrette mâle 1×10 (stock)", fab="Générique")''',
'''       "6": "EXT_IO5", "7": "EXT_IO6", "8": "EXT_IO7", "9": "EXT_IO8", "10": "GND"},
      fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")''')
s = sub(s, '''place("Connector_Generic:Conn_01x10", "J15", "Façade", 452.12, 160.02,''',
        '''place("Connector:Screw_Terminal_01x10", "J15", "Façade", 452.12, 160.02,''')
s = sub(s, '''       "8": "MODE1", "9": "MODE2", "10": "GND"},
      fp="Connector_PinHeader_2.54mm:PinHeader_1x10_P2.54mm_Vertical", mpn="Barrette mâle 1×10 (stock)", fab="Générique")
place("Connector_Generic:Conn_01x04", "J16", "I2C réserve", 492.76, 154.94,
      {"1": "+5V", "2": "SDA", "3": "SCL", "4": "GND"},
      fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", mpn="Barrette mâle 1×4 (stock)", fab="Générique")''',
'''       "8": "MODE1", "9": "MODE2", "10": "GND"},
      fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
place("Connector:Screw_Terminal_01x04", "J16", "I2C réserve", 492.76, 154.94,
      {"1": "+5V", "2": "SDA", "3": "SCL", "4": "GND"},
      fp=FP["TB4"], mpn="282834-4", fab="TE Connectivity")''')
s = sub(s, '[Sym("rev"), "5.1"]', '[Sym("rev"), "5.2"]')
s = sub(s, '"F2 (fusible 2 A temporisé) est déporté, en série sur le + batterie, AVANT le bornier J1.\\n"',
        '"F2 (fusible 2 A temporisé) est déporté, en série sur le + batterie, AVANT le bornier J1 (TE 796949-2, pas 5,08 mm, fils jusqu\'à 12 AWG).\\n"')
open("gen_sch.py", "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ schéma carte moteur
s = open("gen_sub.py", encoding="utf-8").read()
s = sub(s, '"Reliée à J20 de la carte principale par un câble 10 fils (fil à fil)"', '"Reliée à J20.1-7 de la carte principale par un câble 7 fils ; moteur sur J10.9-10"')
s = sub(s, '''           "8": "GND", "9": "+12V", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")''',
        '''           "8": None, "9": "MOT_A", "10": "MOT_B"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")''')
s = sub(s, '''    text("Câble fil à fil vers J20 de la carte principale (même brochage, 10 points).\\n"
         "J10.1-2 et J10.9-10 (+12V / GND) : courant moteur, 1,2 A au blocage, 0,5 mm² mini ou fils doublés.\\n"''',
'''    text("Bornier unique J10. Bornes 1 à 7 : câble 7 fils, fil à fil, vers J20.1-7 de la carte principale.\\n"
         "J10.1-2 (+12V / GND) : courant moteur, 1,2 A au blocage, 0,5 mm² mini. Une seule masse.\\n"
         "J10.8 : libre (sépare I_MOT des fils du moteur). J10.9-10 : moteur (MOT_A, MOT_B).\\n"''')
s = sub(s, '''    place("Connector:Screw_Terminal_01x02", "J2", "Moteur", 304.8, 58.42, {"1": "MOT_A", "2": "MOT_B"},
          fp=FP["TB2"], mpn="282834-2", fab="TE Connectivity")
''', '')
s = sub(s, '"M1 : moteur déporté, relié à J2."', '"M1 : moteur déporté, relié à J10.9-10."')
s = sub(s, '[Sym("date"), "2026-11-10"], [Sym("rev"), "1.0"]', '[Sym("date"), "2026-11-12"], [Sym("rev"), "1.1" if BOARD == "moteur" else "1.0"]')
open("gen_sub.py", "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ placements PCB
s = open("gen_board_pcb.py", encoding="utf-8").read()
a = s.index('    "henhouse": dict('); b = s.index('    "henhouse_voyants": dict(')
NEW = '''    "henhouse": dict(W=99, H=95, title="HenHouse - Carte principale", rev="5.2", place=[
        # bord haut : alimentation (J1 au pas de 5,08 mm) puis RJ45 ouverte vers le haut
        ("J1", 9, 0.6), ("D4", 21.5, 1.8), ("U2", 41.5, 1), ("C1", 55, 1), ("J7", 63, -0.5, 180),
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
        ("TP4", 36.5, 62), ("TP5", 36.5, 66.5), ("TP6", 36.5, 71),
        # centre : PIC ; à droite : RS-485 sous la RJ45
        ("U1", 45, 22), ("U4", 66, 20), ("C10", 78, 20), ("C6", 66, 33),
        # bord droit : commandes / cuve et façade
        ("J23", 91, 20, 90), ("J15", 91, 49, 90),
        # bord bas : moteur, contacts / sonde, voyants / DS1631
        ("J20", 8, 86.8), ("J21", 36, 86.8), ("J22", 64, 86.8),
    ],
    labels={"J20": ("up", "J20 MOTEUR"), "J21": ("up", "J21 CONTACTS / SONDE"), "J22": ("up", "J22 VOYANTS / DS1631"),
            "J23": ("left", "J23 COMMANDES / CUVE"), "J15": ("left", "J15 FACADE"),
            "J12": ("right", "J12 EXT"), "J16": ("right", "J16 I2C"), "J1": ("down", None),
            "J5": ("right", "J5 HW-084"), "J6": ("right", "J6 ICSP")}),
    "henhouse_moteur": dict(W=76, H=50, title="HenHouse - Carte commande moteur", rev="1.1", place=[
        ("R1", 9, 1), ("D5", 34, 1.2), ("C9", 54, 2), ("C20", 61, 0.8),
        ("K1", 1, 9.5), ("K2", 9.6, 9.5), ("D6", 19, 9.5), ("U3", 32, 9.5), ("C7", 44.5, 9.5), ("C8", 44.5, 14),
        ("C21", 51.5, 9.5), ("TP1", 59, 9.5), ("TP2", 63.5, 9.5), ("TP3", 68, 9.5),
        ("D2", 1, 22), ("D3", 15.4, 22), ("R5", 31, 22), ("R6", 45, 22), ("R7", 59, 22),
        ("Q1", 1, 27.5), ("Q2", 10, 27.5), ("R8", 19, 27.5), ("R9", 33, 27.5),
        ("J10", 24.5, 41.8),
    ], labels={"J10": ("up", "J10 : 1-7 CARTE PRINCIPALE (J20), 9-10 MOTEUR")}),
'''
s = s[:a] + NEW + s[b:]
s = sub(s, "if l < X0 - 0.6 or t < Y0 - 0.01 or rr > X0 + W + 0.6 or b > Y0 + H + 0.01:",
        "if l < X0 - 0.6 or t < Y0 - 0.6 or rr > X0 + W + 0.6 or b > Y0 + H + 0.01:")
s = sub(s, 'tb.SetDate("2026-11-10")', 'tb.SetDate("2026-11-12")')
open("gen_board_pcb.py", "w", encoding="utf-8").write(s)
print("ok")
