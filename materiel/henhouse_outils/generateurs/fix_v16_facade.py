"""Évolution du 01/12/2026 : nouvelle carte façade (projet henhouse_facade).
J1 Samtec 2x5 vers J15, J3 bornier 10 points pour les 5 boutons de panneau, J2 sortie 4 fils vers l'afficheur."""
def sub(s, a, b):
    assert a in s, a[:90]
    return s.replace(a, b)

s = open("gen_sub.py", encoding="utf-8").read()
s = sub(s, '''               "Reliée à J24 de la carte principale par une nappe Samtec MMSS-04-28 (50 cm)"),
}''', '''               "Reliée à J24 de la carte principale par une nappe Samtec MMSS-04-28 (50 cm)"),
    "facade": ("bf507192-4d6e-4f80-a1a2-3d4e5f607b84", "4a016d23-7e5f-4293-bd40-8f2e3b5cad74",
               "HenHouse - Carte façade", "Afficheur LCD 2004A (I2C, PCF8574T) et 5 boutons de panneau TE IP68 (croix de navigation)",
               "Reliée à J15 de la carte principale par une nappe Samtec Mini Mate 2x5 (50 cm)"),
}''')
s = sub(s, '''elif BOARD == "ds1631":''', '''elif BOARD == "facade":
    title("1. Liaison vers la carte principale", 20.32, 25.4)
    place("Connector_Generic:Conn_02x05_Top_Bottom", "J1", "Carte principale (J15)", 33.02, 60.96,
          {"1": "+5V", "2": "GND", "3": "SDA", "4": "SCL", "5": "BTN_HAUT", "6": "BTN_BAS", "7": "BTN_GAUCHE",
           "8": "BTN_OK", "9": "BTN_DROITE", "10": "GND"},
          fp="henhouse_ipl1:Samtec_IPL1-105-01-x-D_2x05_P2.54mm_Vertical", mpn="IPL1-105-01-L-D-K", fab="Samtec")
    place("Device:C_Polarized", "C2", "47µF 25V", 66.04, 50.8, {"1": "+5V", "2": "GND"},
          fp=FP["C47u"], mpn="MAL214256479E3", fab="Vishay")
    cap("C1", 78.74, 50.8, "+5V", "GND")
    pwr_flag("+5V", 66.04, 68.58); pwr_flag("GND", 78.74, 68.58)
    text("Nappe Samtec Mini Mate 2x5, 50 cm, broche à broche vers J15 de la carte principale.\\n"
         "Boutons : HAUT = BTN1 (RE0), BAS = BTN2 (RE1), GAUCHE = BTN3 (RE2), OK = BTN4 (RB4), DROITE = BTN5 (RB5).\\n"
         "OK et DROITE sont sur des broches à interruption sur changement d'état (réveil du PIC).", 20.32, 81.28)

    title("2. Boutons de panneau (croix de navigation)", 119.38, 25.4)
    place("Connector:Screw_Terminal_01x10", "J3", "Boutons", 129.54, 60.96,
          {"1": "HAUT", "2": "GND", "3": "BAS", "4": "GND", "5": "GAUCHE", "6": "GND", "7": "OK", "8": "GND",
           "9": "DROITE", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
    for i, (n, rr) in enumerate([("HAUT", "R1"), ("BAS", "R2"), ("GAUCHE", "R3"), ("OK", "R4"), ("DROITE", "R5")]):
        res(rr, 160.02 + i * 12.7, 60.96, n, "BTN_" + n, R1K)
    text("Chaque bouton entre sa borne et la masse voisine (contact fermé = appui).\\n"
         "Tirages internes du PIC sur la carte principale ; 1k en série : protection des broches (câble de 50 cm).\\n"
         "Boutons TE IP68 M12 : OK = 1-2329383-4 (vert), flèches = 2329387-1 / 2329387-2 (noirs).", 119.38, 81.28)

    title("3. Afficheur LCD 2004A + PCF8574T", 20.32, 101.6)
    place("Connector_Generic:Conn_01x04", "J2", "Afficheur", 33.02, 124.46, {"1": "GND", "2": "+5V", "3": "SDA", "4": "SCL"},
          fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", mpn="Barrette mâle 1×4 (stock)", fab="Générique")
    text("Cordon 4 fils femelle-femelle vers le module PCF8574T (GND, VCC, SDA, SCL, dans cet ordre sur le module).\\n"
         "Adresse I2C 0x27. Rétroéclairage commandé par le PCF8574T (bit P3) : l'éteindre hors utilisation.", 20.32, 137.16)
    title("4. Fixations", 119.38, 101.6)
    holes(4, 129.54, 116.84)

elif BOARD == "ds1631":''')
open("gen_sub.py", "w", encoding="utf-8").write(s)

s = open("gen_board_pcb.py", encoding="utf-8").read()
s = sub(s, '''    ], holes=("H1", "H2"), labels={"J8": ("up", "J8")}),
}''', '''    ], holes=("H1", "H2"), labels={"J8": ("up", "J8")}),
    "henhouse_facade": dict(W=50, H=44, title="HenHouse - Carte façade", rev="1.0", place=[
        ("J1", 19.5, 3.2, 90), ("J2", 40.5, 3.2),
        ("C2", 1.5, 8.5), ("C1", 8.2, 8.5),
        ("R1", 1, 18.3), ("R2", 14.6, 18.3), ("R3", 28.2, 18.3),
        ("R4", 1, 22.8), ("R5", 14.6, 22.8),
        ("J3", 11.5, 35.8),
    ], labels={"J1": ("lr", "J1 CARTE PRINCIPALE"), "J2": ("right", "J2 LCD"), "J3": ("up", "J3 BOUTONS")}),
}''')
s = sub(s, '"BTN_F1": "BTN1",', '"BTN_HAUT": "HAUT", "BTN_BAS": "BAS", "BTN_GAUCHE": "GAUCHE", "BTN_OK": "OK", "BTN_DROITE": "DROITE", "BTN_F1": "BTN1",')
open("gen_board_pcb.py", "w", encoding="utf-8").write(s)

s = open("build_all.sh", encoding="utf-8").read()
s = s.replace("for s in moteur voyants ds1631; do", "for s in moteur voyants ds1631 facade; do")
s = s.replace("for n in henhouse henhouse_moteur henhouse_voyants henhouse_ds1631; do", "for n in henhouse henhouse_moteur henhouse_voyants henhouse_ds1631 henhouse_facade; do")
open("build_all.sh", "w", encoding="utf-8").write(s)
print("ok")
