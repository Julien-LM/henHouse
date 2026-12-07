"""Évolution du 16/11/2026 : 3e voyant vert à faisceau étroit (D12), commandé par RA7, câble voyants à 5 fils."""
def sub(s, a, b):
    assert a in s, a[:80]
    return s.replace(a, b)

s = open("gen_sch.py", encoding="utf-8").read()
s = sub(s, '    TB4="TerminalBlock_TE-Connectivity:TerminalBlock_TE_282834-4_1x04_P2.54mm_Horizontal",',
        '    TB4="TerminalBlock_TE-Connectivity:TerminalBlock_TE_282834-4_1x04_P2.54mm_Horizontal",\n'
        '    TB5="TerminalBlock_TE-Connectivity:TerminalBlock_TE_282834-5_1x05_P2.54mm_Horizontal",')
s = sub(s, '"14": "EXT_RA6", "13": "EXT_RA7"})', '"14": "EXT_RA6", "13": "CMD_LED_OK"})')
s = sub(s, '"RA6 et RA7 sortent sur le bornier J23 (EXT_RA6 / EXT_RA7) : toutes les broches du PIC sont utilisées."',
        '"RA6 sort sur le bornier J23 (EXT_RA6), RA7 commande le voyant vert : toutes les broches du PIC sont utilisées."')
s = sub(s, '''      {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT", "5": "+5V", "6": "SDA", "7": "SCL", "8": "GND",
       "9": "+5V", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
text("J22.1-4 : câble 4 fils vers J4 de la carte voyants. J22.5-8 : câble 4 fils vers J8 de la carte DS1631. J22.9-10 : +5V / GND de réserve.\\n"''',
'''      {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT", "5": "CMD_LED_OK", "6": "+5V", "7": "SDA", "8": "SCL",
       "9": "GND", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
text("J22.1-5 : câble 5 fils vers J4 de la carte voyants. J22.6-9 : câble 4 fils vers J8 de la carte DS1631. J22.10 : masse de réserve.\\n"''')
s = sub(s, '"CMD_LED_ERR / CMD_LED_AVERT = sorties RD2 / RD3 du PIC (1 = voyant allumé)."',
        '"CMD_LED_ERR / CMD_LED_AVERT / CMD_LED_OK = sorties RD2 / RD3 / RA7 du PIC (1 = voyant allumé)."')
s = sub(s, 'reliée à J22.5-8 (bus I2C partagé', 'reliée à J22.6-9 (bus I2C partagé')
s = sub(s, '"4": "EXT_RA6", "5": "EXT_RA7", "6": "+5V",', '"4": "EXT_RA6", "5": "GND", "6": "+5V",')
s = sub(s, '"J23.4-5 : RA6 / RA7 libres (sans protection). J23.6-7 : +5V / GND pour la carte séparée.\\n"',
        '"J23.4 : RA6 libre (sans protection), J23.5 : masse. J23.6-7 : +5V / GND pour la carte séparée.\\n"')
s = sub(s, '[Sym("date"), "2026-11-10"], [Sym("rev"), "5.2"]', '[Sym("date"), "2026-11-16"], [Sym("rev"), "5.3"]')
open("gen_sch.py", "w", encoding="utf-8").write(s)

s = open("gen_sub.py", encoding="utf-8").read()
s = sub(s, '"Reliée à J22.1-4 de la carte principale par un câble 4 fils"', '"Reliée à J22.1-5 de la carte principale par un câble 5 fils"')
s = sub(s, '"Reliée à J22.5-8 de la carte principale par un câble 4 fils (à 20 cm)"', '"Reliée à J22.6-9 de la carte principale par un câble 4 fils (à 20 cm)"')
s = sub(s, '"LED rouge (erreur) et jaune (avertissement) commandées par 2N2222"', '"LED rouge (erreur), jaune (avertissement) et verte (tout va bien), faisceau ±4°, commandées par 2N2222"')
s = sub(s, '''    place("Connector:Screw_Terminal_01x04", "J4", "Voyants", 30.48, 55.88,
          {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT"}, **TB4)''',
'''    place("Connector:Screw_Terminal_01x05", "J4", "Voyants", 30.48, 55.88,
          {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT", "5": "CMD_LED_OK"},
          fp=FP["TB5"], mpn="282834-5", fab="TE Connectivity")''')
s = sub(s, '''    text("Câble 4 fils fil à fil vers J22.1-4 de la carte principale.\\n"
         "CMD_LED_ERR / CMD_LED_AVERT : sorties RD2 / RD3 du PIC (1 = voyant allumé).", 20.32, 88.9)''',
'''    text("Câble 5 fils fil à fil vers J22.1-5 de la carte principale.\\n"
         "CMD_LED_ERR / CMD_LED_AVERT / CMD_LED_OK : sorties RD2 / RD3 / RA7 du PIC (1 = voyant allumé).", 20.32, 88.9)''')
s = sub(s, '''    for i, (q, rb, cmd, d, rl, k, a, val, mpn) in enumerate([
            ("Q3", "R17", "CMD_LED_ERR", "D10", "R30", "LED_ERR_K", "LED_ERR_A", "Rouge (erreur)", "TLCR6800"),
            ("Q4", "R18", "CMD_LED_AVERT", "D11", "R31", "LED_AVERT_K", "LED_AVERT_A", "Jaune (avertissement)", "TLCY6800")]):
        ox = 121.92 + i * 50.8
        res(rl, ox + 12.7, 45.72, "+5V", a, dict(value="220", mpn="MBB02070C2200FCT00", fab="Vishay"))''',
'''    R220 = dict(value="220", mpn="MBB02070C2200FCT00", fab="Vishay")
    R100 = dict(value="100", mpn="MBB02070C1000FCT00", fab="Vishay")
    for i, (q, rb, cmd, d, rl, k, a, val, mpn, rk) in enumerate([
            ("Q3", "R17", "CMD_LED_ERR", "D10", "R30", "LED_ERR_K", "LED_ERR_A", "Rouge (erreur)", "TLCR6800", R220),
            ("Q4", "R18", "CMD_LED_AVERT", "D11", "R31", "LED_AVERT_K", "LED_AVERT_A", "Jaune (avertissement)", "TLCY6800", R220),
            ("Q5", "R33", "CMD_LED_OK", "D12", "R32", "LED_OK_K", "LED_OK_A", "Verte (tout va bien)", "TLCTG5800", R100)]):
        ox = 121.92 + i * 50.8
        res(rl, ox + 12.7, 45.72, "+5V", a, rk)''')
s = sub(s, '''         "220 ohms : ≈ 13 mA par voyant allumé.", 101.6, 96.52)''',
'''         "Rouge et jaune : 220 ohms, ≈ 13 mA. Verte (InGaN, ≈ 3,9 V) : 100 ohms, ≈ 10 mA, à ajuster selon la luminosité.", 101.6, 96.52)''')
s = sub(s, '"Câble 4 fils fil à fil vers J22.5-8 de la carte principale (à 20 cm).\\n"', '"Câble 4 fils fil à fil vers J22.6-9 de la carte principale (à 20 cm).\\n"')
s = sub(s, '[Sym("date"), "2026-11-12"], [Sym("rev"), "1.1" if BOARD == "moteur" else "1.0"]',
        '[Sym("date"), "2026-11-16"], [Sym("rev"), "1.1" if BOARD in ("moteur", "voyants") else "1.0"]')
open("gen_sub.py", "w", encoding="utf-8").write(s)

s = open("gen_board_pcb.py", encoding="utf-8").read()
a = s.index('    "henhouse_voyants": dict('); b = s.index('    "henhouse_ds1631": dict(')
s = s[:a] + '''    "henhouse_voyants": dict(W=54, H=28, title="HenHouse - Carte voyants", rev="1.1", place=[
        ("D10", 9, 1), ("D11", 17.5, 1), ("D12", 26, 1),
        ("R30", 1, 9), ("R31", 14.5, 9), ("R32", 28, 9),
        ("R17", 1, 13.5), ("R18", 14.5, 13.5), ("R33", 28, 13.5),
        ("Q3", 1, 18), ("Q4", 10, 18), ("Q5", 19, 18),
        ("J4", 38.5, 19.8),
    ], holes=("H1", "H2"), labels={"J4": ("up", "J4")}),
''' + s[b:]
s = sub(s, '"CMD_LED_AVERT": "LED_AV",', '"CMD_LED_AVERT": "LED_AV", "CMD_LED_OK": "LED_OK",')
s = sub(s, 'tb.SetDate("2026-11-12")', 'tb.SetDate("2026-11-16")')
s = sub(s, 'title="HenHouse - Carte principale", rev="5.2"', 'title="HenHouse - Carte principale", rev="5.3"')
open("gen_board_pcb.py", "w", encoding="utf-8").write(s)
print("ok")
