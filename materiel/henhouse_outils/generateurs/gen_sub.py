"""Génère le schéma d'une carte fille HenHouse (moteur, voyants ou DS1631) et les fichiers projet KiCad.
Usage : python gen_sub.py <moteur|voyants|ds1631> <dossier projet>"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
BOARD, PRJ = sys.argv[1], sys.argv[2]
os.makedirs(PRJ, exist_ok=True)
NAME = "henhouse_" + BOARD

# Réutilise les fonctions de placement du générateur de la carte principale (tout ce qui précède le bloc 1)
src = open(os.path.join(HERE, "gen_sch.py"), encoding="utf-8").read()
head = src[:src.index("# ================================================================ 1. Alimentation")]
sys.argv = [sys.argv[0], os.path.join(PRJ, NAME + ".kicad_sch")]
sys.path.insert(0, HERE)
exec(compile(head, "gen_sch_head", "exec"))
import customlib
from sexpr import Sym, dump

CFG = {
    "moteur": ("8c2d4e6f-1a3b-4c5d-9e7f-0a1b2c3d4e51", "1d7e3a90-4b2c-4f6e-8a1d-5c9b0e2f7a41",
               "HenHouse - Carte commande moteur", "Relais IM (montée / descente), UC3610N, TVS moteur, shunt et ampli MAX417",
               "Reliée à J20 de la carte principale par une nappe Samtec MMSD-04-24 (2x4, 30 cm) ; moteur sur J2"),
    "voyants": ("9d3e5f70-2b4c-4d6e-8f80-1b2c3d4e5f62", "2e8f4b01-5c3d-4071-9b2e-6d0c1f3a8b52",
                "HenHouse - Carte voyants", "LED rouge (erreur) et jaune (avertissement) commandées par 2N2222",
                "Reliée à J22 de la carte principale par une nappe Samtec MMSD-02-28 (2,5 m)"),
    "ds1631": ("ae4f6081-3c5d-4e7f-9091-2c3d4e5f6a73", "3f905c12-6d4e-4182-ac3f-7e1d2a4b9c63",
               "HenHouse - Carte capteur DS1631", "Capteur de température du boîtier (I2C, adresse 0x48)",
               "Reliée à J24 de la carte principale par une nappe Samtec MMSS-04-28 (50 cm)"),
    "camir": ("c0618203-5e7f-4091-b2b3-4e5f60718c95", "5b127e34-8f60-43a4-ce51-903f4c6dbe85",
              "HenHouse - Carte éclairage infrarouge caméra", "8 LED TSHG6400 850 nm (4 branches de 2, 100 mA), commande par 2 x 2N2222",
              "Empilée devant la passerelle ESP32-CAM (embase J1 sur J3) ; trou central pour l'objectif"),
    "facade": ("bf507192-4d6e-4f80-a1a2-3d4e5f607b84", "4a016d23-7e5f-4293-bd40-8f2e3b5cad74",
               "HenHouse - Carte façade", "Afficheur LCD 2004A (I2C, PCF8574T) et 5 boutons de panneau TE IP68 (croix de navigation)",
               "Reliée à J15 de la carte principale par une nappe Samtec Mini Mate 2x5 (50 cm)"),
}
ROOT, nsid, TITLE, C1TXT, C2TXT = CFG[BOARD]
PROJECT = NAME
NS = uuid.UUID(nsid)
TB4 = dict(fp=FP["TB4"], mpn="282834-4", fab="TE Connectivity")
def tp(ref, net, mpn, col, x, y):
    # pastille nue (aucun composant à souder)
    place("Connector:TestPoint", ref, net, x, y, {"1": net}, fp=FP["TP"], in_bom=False, extra={"Couleur conseillée": col})

def holes(n, x, y):
    for i in range(n):
        place("Mechanical:MountingHole", "H%d" % (i + 1), "M3", x + i * 12.7, y, {}, fp=FP["HOLE"], in_bom=False)

if BOARD == "moteur":
    title("1. Liaison vers la carte principale", 20.32, 25.4)
    place("Connector_Generic:Conn_02x04_Top_Bottom", "J10", "Carte principale", 30.48, 60.96,
          {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT", "8": "GND"},
          fp="henhouse_ipl1:Samtec_IPL1-104-01-x-D_2x04_P2.54mm_Vertical", mpn="IPL1-104-01-L-D-K", fab="Samtec")
    place("Connector:Screw_Terminal_01x02", "J2", "Moteur", 30.48, 81.28, {"1": "MOT_A", "2": "MOT_B"},
          fp=FP["TB2"], mpn="282834-2", fab="TE Connectivity")
    place("Device:C_Polarized", "C20", "100µF 35V", 60.96, 50.8, {"1": "+12V", "2": "GND"},
          fp=FP["C100u"], mpn="MAL214250101E3", fab="Vishay")
    cap("C21", 73.66, 50.8, "+12V", "GND")
    pwr_flag("+12V", 55.88, 63.5); pwr_flag("GND", 66.04, 63.5); pwr_flag("VLOG", 76.2, 63.5); pwr_flag("+5V", 86.36, 63.5)
    text("J10 : embase Samtec Mini Mate 2x4, nappe MMSD-04-24 (30 cm, 24 AWG) vers J20 de la carte principale.\n"
         "J10.1-2 (+12V / GND) : courant moteur, 1,2 A au blocage. J10.8 : 2e masse.\n"
         "J2 : bornier à vis 2 points du moteur (MOT_A, MOT_B).\n"
         "C20 / C21 : réserve locale pour les appels de courant du moteur et des relais.", 20.32, 88.9)

    title("2. Commande moteur (relais IM, UC3610N, TVS)", 109.22, 25.4)
    for i, (k, d, q, rb, cmd, coil, mot) in enumerate([("K1", "D2", "Q1", "R8", "CMD_MONTEE", "COIL1", "MOT_A"),
                                                       ("K2", "D3", "Q2", "R9", "CMD_DESCENTE", "COIL2", "MOT_B")]):
        ox = 139.7 + i * 55.88
        place("Relay:IM06", k, "3-1462039-8 (IM06DTS)", ox, 58.42,
              {"1": "VLOG", "8": coil, "3": mot, "6": mot, "2": "MOT_LOW", "7": "MOT_LOW", "4": "+12V", "5": "+12V"},
              fp=FP["IM"], mpn="3-1462039-8", fab="TE Connectivity (Axicom)")
        place("Device:D_Schottky", d, "1N5819", ox - 12.7, 83.82, {"1": "VLOG", "2": coil},
              fp=FP["DO41"], mpn="1N5819", fab="onsemi / Vishay")
        place(QSYM, q, "2N2222", ox + 2.54, 101.6, {"3": coil, "2": q + "_B", "1": "GND"},
              fp=FP["TO92"], mpn="2N2222 (stock)", fab="—")
        res(rb, ox - 15.24, 101.6, cmd, q + "_B", R1K)
    place(customlib.LIB + ":UC3610N", "D6", "UC3610N", 264.16, 58.42,
          {"1": "MOT_A", "3": "MOT_A", "7": "MOT_B", "5": "MOT_B", "2": "+12V", "6": "+12V", "4": "GND", "8": "GND"},
          fp=FP["DIP8"], mpn="UC3610N", fab="Texas Instruments")
    place("Diode:1.5KExxCA", "D5", "1.5KE20CA", 264.16, 83.82, {"1": "MOT_A", "2": "MOT_B"},
          fp=FP["DO201"], mpn="1.5KE20CA", fab="Taiwan Semiconductor")
    place("Device:C", "C9", "100nF", 287.02, 83.82, {"1": "MOT_A", "2": "MOT_B"}, fp=FP["C"], mpn=C100N["mpn"], fab="Vishay")
    place("Device:R", "R1", "0,1R 3W", 241.3, 111.76, {"1": "MOT_LOW", "2": "GND"},
          fp=FP["RSH"], mpn="AC03000001007JAC00", fab="Vishay")
    text("K1 colle = montée (MOT_A au +12V), K2 colle = descente (MOT_B au +12V). Ne jamais coller les deux (logiciel).\n"
         "Au repos, les deux bornes du moteur sont sur MOT_LOW : moteur freiné, aucune consommation.\n"
         "Relais IM : bobine POLARISÉE (broche 1 = +). Les deux inverseurs de chaque relais sont mis en parallèle.\n"
         "R1 (shunt 0,1 ohm) : tout le courant moteur revient à la masse par MOT_LOW.\n"
         "UC3610N : les deux ponts en parallèle renvoient les pics du moteur vers +12V / GND.", 109.22, 124.46)

    title("3. Mesure du courant moteur (gain 11)", 20.32, 152.4)
    res("R5", 30.48, 177.8, "MOT_LOW", "ISENSE", R1K)
    cap("C7", 40.64, 177.8, "ISENSE", "GND")
    place("Amplifier_Operational:MCP6002-xP", "U3", "MAX417EPA", 66.04, 177.8, {"3": "ISENSE", "2": "AMP_FB", "1": "I_MOT"},
          fp=FP["DIP8"], unit=1, mpn="MAX417EPA", fab="Analog Devices (Maxim)")
    res("R6", 53.34, 198.12, "AMP_FB", "GND")
    res("R7", 66.04, 198.12, "I_MOT", "AMP_FB", dict(value="100k", mpn="MBB02070C1003FCT00", fab="Vishay"))
    place("Amplifier_Operational:MCP6002-xP", "U3", "MAX417EPA", 66.04, 218.44, {"5": "GND", "6": "+5V", "7": None},
          fp=FP["DIP8"], unit=2, mpn="MAX417EPA", fab="Analog Devices (Maxim)")
    place("Amplifier_Operational:MCP6002-xP", "U3", "MAX417EPA", 91.44, 198.12, {"8": "+5V", "4": "GND"},
          fp=FP["DIP8"], unit=3, mpn="MAX417EPA", fab="Analog Devices (Maxim)")
    cap("C8", 101.6, 198.12, "+5V", "GND")
    text("I_MOT = 11 x 0,1 ohm x I : 1,2 A (moteur bloqué, mesuré) -> 1,32 V, envoyé à RA0 du PIC par J10.7 (nappe vers J20.7).\n"
         "R5 / C7 : filtre (fc ≈ 1,6 kHz). MAX417 stable seulement pour un gain >= 10 : gain 11 (100k / 10k).\n"
         "U3B inutilisé : + à la masse, - au +5V (sortie figée à 0 V ; pas de suiveur, il oscillerait).\n"
         "L'ampli reste à côté du shunt : seul le signal amplifié passe dans le câble.", 20.32, 233.68)

    title("4. Points de test, fixations, moteur déporté", 160.02, 152.4)
    tp("TP1", "MOT_LOW", "5002", "blanc", 170.18, 177.8)
    tp("TP2", "I_MOT", "5002", "blanc", 185.42, 177.8)
    tp("TP3", "GND", "5001", "noir", 200.66, 177.8)
    holes(4, 170.18, 198.12)
    place("Motor:Motor_DC", "M1", "JGA25-370 12V (blocage 1,2 A)", 254.0, 182.88, {"1": "MOT_A", "2": "MOT_B"}, in_bom=False, on_board=False)
    text("M1 : moteur déporté, relié au bornier J2.", 160.02, 213.36)

elif BOARD == "voyants":
    title("1. Liaison vers la carte principale", 20.32, 25.4)
    place("Connector_Generic:Conn_02x02_Top_Bottom", "J4", "Voyants", 30.48, 55.88,
          {"1": "+5V", "2": "GND", "3": "CMD_LED_ERR", "4": "CMD_LED_AVERT"}, fp="henhouse_ipl1:Samtec_IPL1-102-01-x-D_2x02_P2.54mm_Vertical", mpn="IPL1-102-01-L-D-K", fab="Samtec")
    pwr_flag("+5V", 45.72, 76.2); pwr_flag("GND", 55.88, 76.2)
    text("Embase Samtec Mini Mate 2x2, nappe MMSD-02-28 (2,5 m) vers J22 de la carte principale.\n"
         "CMD_LED_ERR / CMD_LED_AVERT : sorties RD2 / RD3 du PIC (1 = voyant allumé).", 20.32, 88.9)
    title("2. Voyants", 101.6, 25.4)
    for i, (q, rb, cmd, d, rl, k, a, val, mpn) in enumerate([
            ("Q3", "R17", "CMD_LED_ERR", "D10", "R30", "LED_ERR_K", "LED_ERR_A", "Rouge (erreur)", "TLCR6800"),
            ("Q4", "R18", "CMD_LED_AVERT", "D11", "R31", "LED_AVERT_K", "LED_AVERT_A", "Jaune (avertissement)", "TLCY6800")]):
        ox = 121.92 + i * 50.8
        res(rl, ox + 12.7, 45.72, "+5V", a, dict(value="220", mpn="MBB02070C2200FCT00", fab="Vishay"))
        place("Device:LED", d, val, ox + 12.7, 60.96, {"1": k, "2": a}, fp=FP["LED"], mpn=mpn, fab="Vishay")
        place(QSYM, q, "2N2222", ox + 12.7, 78.74, {"3": k, "2": q + "_B", "1": "GND"},
              fp=FP["TO92"], mpn="2N2222 (stock)", fab="—")
        res(rb, ox, 78.74, cmd, q + "_B", R1K)
    text("LED 5 mm montées debout, 2N2222 en TO-92 debout, résistances couchées.\n"
         "220 ohms : ≈ 13 mA par voyant allumé.", 101.6, 96.52)
    title("3. Fixations", 20.32, 114.3)
    holes(2, 30.48, 129.54)

elif BOARD == "facade":
    title("1. Liaison vers la carte principale", 20.32, 25.4)
    place("Connector_Generic:Conn_02x05_Top_Bottom", "J1", "Carte principale (J15)", 33.02, 60.96,
          {"1": "+5V", "2": "GND", "3": "SDA", "4": "SCL", "5": "BTN_HAUT", "6": "BTN_BAS", "7": "BTN_GAUCHE",
           "8": "BTN_OK", "9": "BTN_DROITE", "10": "GND"},
          fp="henhouse_ipl1:Samtec_IPL1-105-01-x-D_2x05_P2.54mm_Vertical", mpn="IPL1-105-01-L-D-K", fab="Samtec")
    place("Device:C_Polarized", "C2", "47µF 25V", 66.04, 50.8, {"1": "+5V", "2": "GND"},
          fp=FP["C47u"], mpn="MAL214256479E3", fab="Vishay")
    cap("C1", 78.74, 50.8, "+5V", "GND")
    pwr_flag("+5V", 66.04, 68.58); pwr_flag("GND", 78.74, 68.58)
    text("Nappe Samtec Mini Mate 2x5, 50 cm, broche à broche vers J15 de la carte principale.\n"
         "Boutons : HAUT = BTN1 (RE0), BAS = BTN2 (RE1), GAUCHE = BTN3 (RE2), OK = BTN4 (RB4), DROITE = BTN5 (RB5).\n"
         "OK et DROITE sont sur des broches à interruption sur changement d'état (réveil du PIC).", 20.32, 81.28)

    title("2. Boutons de panneau (croix de navigation)", 119.38, 25.4)
    place("Connector:Screw_Terminal_01x10", "J3", "Boutons", 129.54, 60.96,
          {"1": "HAUT", "2": "GND", "3": "BAS", "4": "GND", "5": "GAUCHE", "6": "GND", "7": "OK", "8": "GND",
           "9": "DROITE", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
    for i, (n, rr) in enumerate([("HAUT", "R1"), ("BAS", "R2"), ("GAUCHE", "R3"), ("OK", "R4"), ("DROITE", "R5")]):
        res(rr, 160.02 + i * 12.7, 60.96, n, "BTN_" + n, R1K)
    text("Chaque bouton entre sa borne et la masse voisine (contact fermé = appui).\n"
         "Tirages internes du PIC sur la carte principale ; 1k en série : protection des broches (câble de 50 cm).\n"
         "Boutons TE IP68 M12 : OK = 1-2329383-4 (vert), flèches = 2329387-1 / 2329387-2 (noirs).", 119.38, 81.28)

    title("3. Afficheur LCD 2004A + PCF8574T", 20.32, 101.6)
    place("Connector_Generic:Conn_01x04", "J2", "Afficheur", 33.02, 124.46, {"1": "GND", "2": "+5V", "3": "SDA", "4": "SCL"},
          fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", mpn="Barrette mâle 1×4 (stock)", fab="Générique")
    text("Cordon 4 fils femelle-femelle vers le module PCF8574T (GND, VCC, SDA, SCL, dans cet ordre sur le module).\n"
         "Adresse I2C 0x27. Rétroéclairage commandé par le PCF8574T (bit P3) : l'éteindre hors utilisation.", 20.32, 137.16)
    title("4. Fixations", 119.38, 101.6)
    holes(4, 129.54, 116.84)

elif BOARD == "camir":
    title("1. Liaison vers la passerelle ESP32-CAM", 20.32, 25.4)
    place("Connector_Generic:Conn_01x04", "J1", "Passerelle (J3)", 30.48, 55.88,
          {"1": "+5V", "2": "GND", "3": "IR_CMD", "4": "GND"},
          fp="Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical", mpn="SSW-104-02-G-S (stock)", fab="Samtec")
    pwr_flag("+5V", 45.72, 73.66); pwr_flag("GND", 55.88, 73.66)
    text("Embase carte à carte J1 (barrette femelle 1x4, au dos) sur J3 de la passerelle : +5V régulé, GND, IR_CMD (IO2), GND.\n"
         "Hauteur de l'empilement (barrette + entretoises) à fixer d'après la hauteur de la caméra sur l'ESP32-CAM.\n"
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
    text("Chaque branche : +5V -> 18 ohms -> 2 LED en série -> 2N2222 : (5 - 2 x 1,5 - 0,3) / 18 ≈ 95 mA (100 mA max en continu).\n"
         "Q1 et Q2 commutent 2 branches chacun (≈ 190 mA, base 470 ohms : ≈ 5 mA depuis le 3,3 V de l'ESP32).\n"
         "R7 / R8 (10k) : maintiennent l'éclairage éteint au démarrage et quand le câble est débranché.\n"
         "LED montées sur pattes de 8 à 10 mm : le support imprimé les incline de 12° vers l'extérieur.\n"
         "Trou de Ø 20 mm au centre : passage du module caméra OV2640 et de son tube anti-reflet.", 109.22, 124.46)
    title("3. Fixations (M2,5)", 20.32, 109.22)
    for i in range(4):
        place("Mechanical:MountingHole", "H%d" % (i + 1), "M2.5", 30.48 + i * 12.7, 124.46, {},
              fp="MountingHole:MountingHole_2.7mm_M2.5", in_bom=False)

elif BOARD == "ds1631":
    title("1. Capteur de température du boîtier", 20.32, 25.4)
    place("Connector_Generic:Conn_01x04", "J8", "Carte principale (I2C)", 30.48, 55.88,
          {"1": "+5V", "2": "SDA", "3": "SCL", "4": "GND"}, fp="henhouse_ipl1:Samtec_IPL1-104-01-x-S_1x04_P2.54mm_Vertical", mpn="IPL1-104-01-L-S-K", fab="Samtec")
    pwr_flag("+5V", 45.72, 76.2); pwr_flag("GND", 55.88, 76.2)
    place("Sensor_Temperature:DS1621", "U5", "DS1631+", 81.28, 55.88,
          {"1": "SDA", "2": "SCL", "3": None, "4": "GND", "5": "GND", "6": "GND", "7": "GND", "8": "+5V"},
          fp=FP["DIP8"], mpn="DS1631+", fab="Analog Devices (Maxim)")
    cap("C15", 106.68, 55.88, "+5V", "GND")
    text("Embase Samtec Mini Mate 1x4, nappe MMSS-04-28 (50 cm) vers J24 de la carte principale.\n"
         "DS1631+ (symbole DS1621 compatible broche à broche), adresse 0x48 : A0-A2 à la masse.\n"
         "Résistances de tirage I2C : celles du module HW-084 sur la carte principale. Tout (broche 3) non utilisée.", 20.32, 81.28)
    title("2. Fixations", 20.32, 101.6)
    holes(2, 30.48, 116.84)

title_block = [Sym("title_block"), [Sym("title"), TITLE], [Sym("date"), "2026-11-17"], [Sym("rev"), "1.2" if BOARD == "moteur" else "1.1"],
               [Sym("company"), "Julien"], [Sym("comment"), 1, C1TXT], [Sym("comment"), 2, C2TXT]]
doc = [Sym("kicad_sch"), [Sym("version"), 20250114], [Sym("generator"), "eeschema"], [Sym("generator_version"), "9.0"],
       [Sym("uuid"), ROOT], [Sym("paper"), "A3" if BOARD == "moteur" else "A4"], title_block,
       [Sym("lib_symbols")] + list(libsyms.values())] + items + \
      [[Sym("sheet_instances"), [Sym("path"), "/", [Sym("page"), "1"]]]]
open(OUT, "w", encoding="utf-8").write(dump(doc) + "\n")
nets = {}
for ref, pin, net in pinmap:
    nets.setdefault(net, []).append(ref + "." + pin)
json.dump(dict(comps=comps, nets=nets), open(os.path.join(HERE, NAME + "_comps.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(NAME, "composants:", len(comps), " nets:", len(nets), " une seule connexion:", {n: v for n, v in nets.items() if len(v) < 2})

# ---------------------------------------------------------------- fichiers projet (classes de nets reprises de la carte principale)
MAIN = os.path.join(os.path.dirname(PRJ), "henhouse")
pro = json.load(open(os.path.join(MAIN, "henhouse.kicad_pro"), encoding="utf-8"))
pro["meta"]["filename"] = NAME + ".kicad_pro"
pro["sheets"] = [[ROOT, "Root"]]
pro["boards"] = []
open(os.path.join(PRJ, NAME + ".kicad_pro"), "w", encoding="utf-8").write(json.dumps(pro, ensure_ascii=False, indent=2) + "\n")
if BOARD == "moteur":
    import shutil
    shutil.copy(os.path.join(MAIN, "henhouse5.kicad_sym"), os.path.join(PRJ, "henhouse5.kicad_sym"))
    open(os.path.join(PRJ, "sym-lib-table"), "w", encoding="utf-8").write(
        '(sym_lib_table\n  (version 7)\n  (lib (name "henhouse5")(type "KiCad")(uri "${KIPRJMOD}/henhouse5.kicad_sym")(options "")(descr "Symboles HenHouse rev 5 (UC3610N)"))\n)\n')
