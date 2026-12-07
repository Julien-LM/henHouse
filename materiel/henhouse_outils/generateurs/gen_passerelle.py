"""Génère le schéma de la passerelle ESP32-CAM (RS-485 <-> Wi-Fi) du projet HenHouse.
Usage : python gen_passerelle.py <dossier projet passerelle>"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = sys.argv[1]

# Réutilise les fonctions de placement du générateur de la carte principale (tout ce qui précède le bloc 1)
src = open(os.path.join(HERE, "gen_sch.py"), encoding="utf-8").read()
head = src[:src.index("# ================================================================ 1. Alimentation")]
sys.argv = [sys.argv[0], os.path.join(PRJ, "henhouse_passerelle.kicad_sch")]
sys.path.insert(0, HERE)
exec(compile(head, "gen_sch_head", "exec"))
import customlib
from sexpr import Sym, dump

ROOT = "3f6c1b2a-8d4e-4f7a-9c21-5e0b7d6a4c11"
PROJECT = "henhouse_passerelle"
NS = uuid.UUID("0b8e2f41-6c3d-4a5e-8f17-2d9c4b6a1e33")
LIB = "passerelle"

# ------------------------------------------------------------- symbole ESP32-CAM (AI-Thinker)
LEFT = [("5V", "power_in"), ("GND", "power_in"), ("IO12", "bidirectional"), ("IO13", "bidirectional"),
        ("IO15", "bidirectional"), ("IO14", "bidirectional"), ("IO2", "bidirectional"), ("IO4", "bidirectional")]
RIGHT = [("3V3", "power_out"), ("IO16", "bidirectional"), ("IO0", "bidirectional"), ("GND", "power_in"),
         ("VCC", "passive"), ("U0R", "input"), ("U0T", "output"), ("GND", "power_in")]

def esp32cam():
    pins = []
    for i, (name, kind) in enumerate(LEFT):
        pins.append(customlib._pin(kind, str(i + 1), name, -15.24, 8.89 - i * 2.54, 0))
    for i, (name, kind) in enumerate(RIGHT):
        pins.append(customlib._pin(kind, str(i + 9), name, 15.24, 8.89 - i * 2.54, 180))
    return customlib._symbol(LIB + ":ESP32-CAM", "U", "ESP32-CAM", LIB + ":ESP32-CAM_Socket",
                             "https://docs.ai-thinker.com/en/esp32-cam",
                             "Module ESP32-CAM AI-Thinker (Wi-Fi, caméra OV2640), enfiché sur 2 barrettes 1x8",
                             customlib._rect(-12.7, 11.43, 12.7, -11.43), pins, (-12.7, 13.97), (-12.7, -13.97))

libsyms[LIB + ":ESP32-CAM"] = esp32cam()

FPP = dict(FP)
FPP["RJ45"] = LIB + ":RJ45_TE_5406299-1_Horizontal"
FPP["OKI"] = "Converter_DCDC:Converter_DCDC_Murata_OKI-78SR_Vertical"
FPP["HDR4"] = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"

# ================================================================ 1. Entrée RJ45 et alimentation
title("1. Liaison RJ45 vers le poulailler", 20.32, 25.4)
place("Connector:RJ45_Shielded", "J1", "RJ45", 40.64, 60.96,
      {"1": "RS485_A", "2": "RS485_B", "3": "RS485_Y", "6": "RS485_Z", "4": "CMD_LED_ERR", "5": "CMD_LED_AVERT",
       "7": "+12V", "8": "GND", "SH": None},
      fp=FPP["RJ45"], mpn="5406299-1", fab="TE Connectivity")
text("Croisement des paires sur cette carte : la paire 1-2 (émission du poulailler) arrive sur A/B,\n"
     "la paire 3-6 part de Y/Z vers le récepteur du poulailler. 4 = voyant d'erreur, 5 = voyant d'alerte (PIC), 7 = +12V, 8 = masse.\n"
     "Blindage non relié ici (relié à la masse côté poulailler seulement).", 20.32, 81.28)

title("2. Alimentation 12 V -> 5 V (pics Wi-Fi de l'ESP32)", 109.22, 25.4)
place("Diode:1.5KExxA", "D1", "1.5KE20A", 121.92, 45.72, {"1": "+12V", "2": "GND"},
      fp=FPP["DO201"], mpn="1.5KE20A", fab="Taiwan Semiconductor")
place("Device:C_Polarized", "C1", "100µF 35V", 139.7, 45.72, {"1": "+12V", "2": "GND"},
      fp=FPP["C100u"], mpn="MAL214250101E3", fab="Vishay")
place("Converter_DCDC:OKI-78SR-5_1.5-W36-C", "U1", "OKI-78SR-5/1.5-W36-C", 160.02, 45.72,
      {"1": "+12V", "2": "GND", "3": "+5V"}, fp=FPP["OKI"], mpn="OKI-78SR-5/1.5-W36-C", fab="Murata")
place("Device:C_Polarized", "C2", "47µF 25V", 180.34, 45.72, {"1": "+5V", "2": "GND"},
      fp=FPP["C47u"], mpn="MAL214256479E3", fab="Vishay")
cap("C3", 190.5, 45.72, "+5V", "GND")
pwr_flag("+12V", 124.46, 63.5)
pwr_flag("GND", 134.62, 63.5)

# ================================================================ 3. ESP32-CAM
title("3. Module ESP32-CAM (enfiché)", 109.22, 76.2)
esp_nets = {str(n): None for n in range(1, 17)}
esp_nets.update({"1": "+5V", "2": "GND", "12": "GND", "16": "GND", "9": "+3V3",
                 "4": "RXD", "6": "TXD", "11": "BOOT", "14": "U0RXD", "15": "U0TXD", "7": "IR_CMD"})
place(LIB + ":ESP32-CAM", "U2", "ESP32-CAM", 147.32, 109.22, esp_nets,
      fp=FPP["RJ45"].replace("RJ45_TE_5406299-1_Horizontal", "ESP32-CAM_Socket"), mpn="ESP32-CAM (AI-Thinker)", fab="Ai-Thinker")
place("Connector_Generic:Conn_01x04", "J2", "Programmation", 190.5, 109.22,
      {"1": "GND", "2": "U0RXD", "3": "U0TXD", "4": "BOOT"}, fp=FPP["HDR4"], mpn="Barrette mâle 1×4 (stock)", fab="Générique")
text("IO13 = RX et IO14 = TX de l'UART RS-485 (GPIO16/17 occupés par la PSRAM, IO12 interdit : broche de démarrage).\n"
     "J2 : adaptateur USB-série 3,3 V (GND, TX adaptateur -> U0R, RX adaptateur -> U0T). Relier BOOT (IO0) à GND\n"
     "pendant la mise sous tension pour programmer ; ensuite, mises à jour par Wi-Fi (OTA).\n"
     "Éteindre la caméra (IO32 à 1) et les LED quand elles ne servent pas.\n"
     "J3 : embase carte à carte (barrette mâle 1x4) vers la carte éclairage IR empilée devant : +5V, GND, IR_CMD = IO2, GND.\n"
     "IO4 n'est pas utilisé : il allume aussi la LED flash blanche du module.", 109.22, 127.0)
place("Connector_Generic:Conn_01x04", "J3", "Carte éclairage IR", 190.5, 76.2, {"1": "+5V", "2": "GND", "3": "IR_CMD", "4": "GND"},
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
text("D10 / D11 montées AU DOS de la carte, en partie haute : faisceau étroit (±4°) vers l'arrière du boîtier, par 2 trous du couvercle.\n"
     "Commande par le PIC (RD2 / RD3) : voyants indépendants de l'ESP32 et du Wi-Fi. 220 ohms : ≈ 13 mA par voyant.\n"
     "R12 / R13 (10k) : voyants éteints si le câble est débranché.", 220.98, 101.6)

# ================================================================ 4. RS-485
title("4. Interface RS-485 full duplex 3,3 V", 20.32, 104.14)
place("Interface_UART:MAX3488xPA", "U3", "MAX3488APE+", 50.8, 137.16,
      {"1": "+3V3", "4": "GND", "2": "RXD", "3": "TXD", "5": "RS485_Y", "6": "RS485_Z", "7": "RS485_B", "8": "RS485_A"},
      fp=FPP["DIP8"], mpn="MAX3488APE+", fab="Analog Devices (Maxim)")
cap("C4", 30.48, 152.4, "+3V3", "GND")
text("Alimentée par le 3,3 V du module ESP32-CAM. Pas de terminaison 120 ohms (câble de 2-3 m, débit faible).", 20.32, 165.1)

# ================================================================ 5. Fixations
title("5. Fixations", 20.32, 177.8)
for i in range(4):
    place("Mechanical:MountingHole", "H%d" % (i + 1), "M3", 27.94 + i * 12.7, 190.5, {}, fp=FPP["HOLE"], in_bom=False)

# ---------------------------------------------------------------- assemblage
title_block = [Sym("title_block"), [Sym("title"), "HenHouse - Passerelle ESP32-CAM (RS-485 / Wi-Fi)"],
               [Sym("date"), "2026-11-10"], [Sym("rev"), "1.2"], [Sym("company"), "Julien"],
               [Sym("comment"), 1, "Reliée à J7 de la carte du poulailler par un câble RJ45 droit T568B (2-3 m)"],
               [Sym("comment"), 2, "Home Assistant (ESPHome) <-> ESP32-CAM <-> RS-485 <-> PIC18F47Q43"]]
doc = [Sym("kicad_sch"), [Sym("version"), 20250114], [Sym("generator"), "eeschema"], [Sym("generator_version"), "9.0"],
       [Sym("uuid"), ROOT], [Sym("paper"), "A3"], title_block,
       [Sym("lib_symbols")] + list(libsyms.values())] + items + \
      [[Sym("sheet_instances"), [Sym("path"), "/", [Sym("page"), "1"]]]]
open(OUT, "w", encoding="utf-8").write(dump(doc) + "\n")
nets = {}
for ref, pin, net in pinmap:
    nets.setdefault(net, []).append(ref + "." + pin)
json.dump(dict(comps=comps, nets=nets), open(os.path.join(HERE, "passerelle_comps.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("composants:", len(comps), " nets:", len(nets), " une seule connexion:", {n: v for n, v in nets.items() if len(v) < 2})
lib = [Sym("kicad_symbol_lib"), [Sym("version"), 20231120], [Sym("generator"), "henhouse_gen"]]
s = list(libsyms[LIB + ":ESP32-CAM"]); s[1] = "ESP32-CAM"; lib.append(s)
open(os.path.join(PRJ, "passerelle.kicad_sym"), "w", encoding="utf-8").write(dump(lib) + "\n")
