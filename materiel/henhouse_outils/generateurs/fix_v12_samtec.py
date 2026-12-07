"""Évolution du 17/11/2026 : liaisons entre cartes en Samtec Mini Mate (embases IPL1 + nappes MMSS / MMSD).
Moteur 1x7, voyants 2x2, DS1631 1x4, façade 2x5. Le moteur se branche sur un bornier 2 points de la carte moteur."""
def sub(s, a, b):
    assert a in s, a[:90]
    return s.replace(a, b)

IPL = "henhouse_ipl1:Samtec_IPL1-1%02d-01-x-%s_%dx%02d_P2.54mm_Vertical"
def ipl(kind, n):
    return IPL % (n, kind, 1 if kind == "S" else 2, n)

# ------------------------------------------------------------------ carte principale
s = open("gen_sch.py", encoding="utf-8").read()
s = sub(s, '''place("Connector:Screw_Terminal_01x10", "J20", "Moteur", 40.64, 147.32,
      {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT",
       "8": "+12V", "9": "GND", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
text("Bornier 10 points J20 : bornes 1 à 7 reliées fil à fil aux bornes 1 à 7 de J10 (carte moteur), câble 7 fils.\\n"
     "J20.1-2 (+12V / GND) portent le courant moteur (1,2 A au blocage) : fil de 0,5 mm² minimum. Une seule masse.\\n"
     "J20.8-10 (+12V, GND, GND) : réserve, par exemple pour alimenter la future carte de puissance.\\n"''',
'''place("Connector_Generic:Conn_01x07", "J20", "Moteur", 40.64, 147.32,
      {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT"},
      fp="%s", mpn="IPL1-107-01-L-S-K", fab="Samtec")
text("J20 : embase Samtec Mini Mate 1x7, nappe MMSS-07-24 (30 cm, 24 AWG) vers J10 de la carte moteur, broche à broche.\\n"
     "J20.1-2 (+12V / GND) portent le courant moteur (1,2 A au blocage) : 24 AWG. Une seule masse.\\n"''' % ipl("S", 7))
s = sub(s, '''place("Connector:Screw_Terminal_01x10", "J22", "Voyants et DS1631", 215.9, 228.6,
      {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT", "5": "+5V", "6": "SDA", "7": "SCL", "8": "GND",
       "9": "+5V", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
text("J22.1-4 : câble 4 fils vers J4 de la carte voyants. J22.5-8 : câble 4 fils vers J8 de la carte DS1631. J22.9-10 : +5V / GND de réserve.\\n"''',
'''place("Connector_Generic:Conn_02x02_Top_Bottom", "J22", "Voyants", 215.9, 228.6,
      {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT"}, fp="%s", mpn="IPL1-102-01-L-D-K", fab="Samtec")
place("Connector_Generic:Conn_01x04", "J24", "DS1631", 254.0, 228.6,
      {"1": "+5V", "2": "SDA", "3": "SCL", "4": "GND"}, fp="%s", mpn="IPL1-104-01-L-S-K", fab="Samtec")
text("J22 : embase Samtec Mini Mate 2x2, nappe MMSD-02-28 (2,5 m) vers J4 de la carte voyants.\\n"
     "J24 : embase Samtec Mini Mate 1x4, nappe MMSS-04-28 (50 cm) vers J8 de la carte DS1631.\\n"
     "Formats différents (2x2 / 1x4) : les deux nappes ne peuvent pas être inversées.\\n"''' % (ipl("D", 2), ipl("S", 4)))
s = sub(s, 'reliée à J22.5-8 (bus I2C partagé', 'reliée à J24 (bus I2C partagé')
s = sub(s, '"Cartes séparées : commande moteur (J20), voyants et DS1631 (J22). Fins de course, bouton et sonde : J21. Commandes et cuve : J23.\\n"',
        '"Cartes séparées (nappes Samtec) : moteur (J20), voyants (J22), DS1631 (J24), façade (J15). Fins de course, bouton et sonde : J21. Commandes et cuve : J23.\\n"')
s = sub(s, '''place("Connector:Screw_Terminal_01x10", "J15", "Façade", 452.12, 160.02,''',
        '''place("Connector_Generic:Conn_02x05_Top_Bottom", "J15", "Façade", 452.12, 160.02,''')
s = sub(s, '''       "8": "MODE1", "9": "MODE2", "10": "GND"},
      fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")''',
'''       "8": "MODE1", "9": "MODE2", "10": "GND"},
      fp="%s", mpn="IPL1-105-01-L-D-K", fab="Samtec")''' % ipl("D", 5))
s = sub(s, '"J15 vers la carte façade : afficheur LCD I2C (module PCF8574, adresse 0x27 ou 0x3F), 3 boutons\\n"',
        '"J15 (Samtec Mini Mate 2x5, nappe MMSD-05-28 de 50 cm) vers la carte façade : afficheur LCD I2C (PCF8574, 0x27 ou 0x3F), 3 boutons\\n"')
s = sub(s, '[Sym("rev"), "5.2"]', '[Sym("rev"), "5.3"]')
s = sub(s, '[Sym("date"), "2026-11-10"]', '[Sym("date"), "2026-11-17"]')
open("gen_sch.py", "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ cartes annexes
s = open("gen_sub.py", encoding="utf-8").read()
s = sub(s, '"Reliée à J20.1-7 de la carte principale par un câble 7 fils ; moteur sur J10.9-10"',
        '"Reliée à J20 de la carte principale par une nappe Samtec MMSS-07-24 (30 cm) ; moteur sur J2"')
s = sub(s, '"Reliée à J22.1-4 de la carte principale par un câble 4 fils"', '"Reliée à J22 de la carte principale par une nappe Samtec MMSD-02-28 (2,5 m)"')
s = sub(s, '"Reliée à J22.5-8 de la carte principale par un câble 4 fils (à 20 cm)"', '"Reliée à J24 de la carte principale par une nappe Samtec MMSS-04-28 (50 cm)"')
s = sub(s, '''    place("Connector:Screw_Terminal_01x10", "J10", "Carte principale", 30.48, 60.96,
          {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT",
           "8": None, "9": "MOT_A", "10": "MOT_B"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")''',
'''    place("Connector_Generic:Conn_01x07", "J10", "Carte principale", 30.48, 60.96,
          {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT"},
          fp="%s", mpn="IPL1-107-01-L-S-K", fab="Samtec")
    place("Connector:Screw_Terminal_01x02", "J2", "Moteur", 30.48, 81.28, {"1": "MOT_A", "2": "MOT_B"},
          fp=FP["TB2"], mpn="282834-2", fab="TE Connectivity")''' % ipl("S", 7))
s = sub(s, '''    text("Bornier unique J10. Bornes 1 à 7 : câble 7 fils, fil à fil, vers J20.1-7 de la carte principale.\\n"
         "J10.1-2 (+12V / GND) : courant moteur, 1,2 A au blocage, 0,5 mm² mini. Une seule masse.\\n"
         "J10.8 : libre (sépare I_MOT des fils du moteur). J10.9-10 : moteur (MOT_A, MOT_B).\\n"''',
'''    text("J10 : embase Samtec Mini Mate 1x7, nappe MMSS-07-24 (30 cm, 24 AWG) vers J20 de la carte principale.\\n"
         "J10.1-2 (+12V / GND) : courant moteur, 1,2 A au blocage. Une seule masse.\\n"
         "J2 : bornier à vis 2 points du moteur (MOT_A, MOT_B).\\n"''')
s = sub(s, "envoyé à RA0 du PIC par J10.7.", "envoyé à RA0 du PIC par J10.7 (nappe vers J20.7).")
s = sub(s, '"M1 : moteur déporté, relié à J10.9-10."', '"M1 : moteur déporté, relié au bornier J2."')
s = sub(s, '''    place("Connector:Screw_Terminal_01x04", "J4", "Voyants", 30.48, 55.88,
          {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT"}, **TB4)''',
'''    place("Connector_Generic:Conn_02x02_Top_Bottom", "J4", "Voyants", 30.48, 55.88,
          {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT"}, fp="%s", mpn="IPL1-102-01-L-D-K", fab="Samtec")''' % ipl("D", 2))
s = sub(s, '"Câble 4 fils fil à fil vers J22.1-4 de la carte principale.\\n"', '"Embase Samtec Mini Mate 2x2, nappe MMSD-02-28 (2,5 m) vers J22 de la carte principale.\\n"')
s = sub(s, '''    place("Connector:Screw_Terminal_01x04", "J8", "Carte principale (I2C)", 30.48, 55.88,
          {"1": "+5V", "2": "SDA", "3": "SCL", "4": "GND"}, **TB4)''',
'''    place("Connector_Generic:Conn_01x04", "J8", "Carte principale (I2C)", 30.48, 55.88,
          {"1": "+5V", "2": "SDA", "3": "SCL", "4": "GND"}, fp="%s", mpn="IPL1-104-01-L-S-K", fab="Samtec")''' % ipl("S", 4))
s = sub(s, '"Câble 4 fils fil à fil vers J22.5-8 de la carte principale (à 20 cm).\\n"', '"Embase Samtec Mini Mate 1x4, nappe MMSS-04-28 (50 cm) vers J24 de la carte principale.\\n"')
s = sub(s, '[Sym("date"), "2026-11-12"], [Sym("rev"), "1.1" if BOARD == "moteur" else "1.0"]',
        '[Sym("date"), "2026-11-17"], [Sym("rev"), "1.2" if BOARD == "moteur" else "1.1"]')
open("gen_sub.py", "w", encoding="utf-8").write(s)

# ------------------------------------------------------------------ placements
s = open("gen_board_pcb.py", encoding="utf-8").read()
s = sub(s, '        ("J23", 91, 20, 90), ("J15", 91, 49, 90),',
        '        ("J23", 91, 20, 90), ("J15", 79, 51, 90), ("J22", 79, 69, 90),')
s = sub(s, '        ("J20", 8, 86.8), ("J21", 36, 86.8), ("J22", 64, 86.8),',
        '        ("J20", 9, 86.8), ("J21", 33, 86.8), ("J24", 64, 86.8),')
s = sub(s, '''    labels={"J20": ("up", "J20 MOTEUR"), "J21": ("up", "J21 CONTACTS / SONDE"), "J22": ("up", "J22 VOYANTS / DS1631"),
            "J23": ("left", "J23 COMMANDES / CUVE"), "J15": ("left", "J15 FACADE"),''',
'''    labels={"J20": ("up", "J20 MOTEUR"), "J21": ("up", "J21 CONTACTS / SONDE"), "J24": ("up", "J24 DS1631"),
            "J22": ("lr", "J22 VOYANTS"), "J23": ("left", "J23 COMMANDES / CUVE"), "J15": ("lr", "J15 FACADE"),''')
s = sub(s, '''        ("J10", 24.5, 41.8),
    ], labels={"J10": ("up", "J10 : 1-7 CARTE PRINCIPALE (J20), 9-10 MOTEUR")}),''',
'''        ("J10", 14, 42), ("J2", 52, 41.8),
    ], labels={"J10": ("up", "J10 CARTE PRINCIPALE (J20)"), "J2": ("up", "J2 MOTEUR")}),''')
s = sub(s, '''    "henhouse_voyants": dict(W=40, H=28, title="HenHouse - Carte voyants", rev="1.0", place=[''',
        '''    "henhouse_voyants": dict(W=46, H=28, title="HenHouse - Carte voyants", rev="1.1", place=[''')
s = sub(s, '''        ("J4", 27, 19.8),
    ], holes=("H1", "H2"), labels={"J4": ("up", "J4")}),''',
'''        ("J4", 29, 18, 90),
    ], holes=("H1", "H2"), labels={"J4": ("lr", "J4")}),''')
s = sub(s, '        ("U5", 8.5, 1), ("C15", 14, 13), ("J8", 1, 15.8),', '        ("U5", 8.5, 1), ("C15", 15, 13.5), ("J8", 1, 15.5),')
# étiquettes des embases double rangée : chaque colonne de broches étiquetée de son côté
s = sub(s, '''        if side == "up":
            silk(n, px, t - 0.4, 0.8, 90, HL)''',
'''        if side == "lr":
            if px < (l + r) / 2:
                silk(n, l - 0.4, py, 0.8, 0, HR)
            else:
                silk(n, r + 0.4, py, 0.8, 0, HL)
        elif side == "up":
            silk(n, px, t - 0.4, 0.8, 90, HL)''')
s = sub(s, '''        elif side == "down":
            silk(ttl, (l + r) / 2, t - 1.0, 1.0, 0, HC)''',
'''        elif side in ("down", "lr"):
            silk(ttl, (l + r) / 2, t - 1.0, 1.0, 0, HC)''')
s = sub(s, 'title="HenHouse - Carte principale", rev="5.2"', 'title="HenHouse - Carte principale", rev="5.3"')
s = sub(s, 'title="HenHouse - Carte commande moteur", rev="1.1"', 'title="HenHouse - Carte commande moteur", rev="1.2"')
s = sub(s, 'tb.SetDate("2026-11-12")', 'tb.SetDate("2026-11-17")')
open("gen_board_pcb.py", "w", encoding="utf-8").write(s)
print("ok")
