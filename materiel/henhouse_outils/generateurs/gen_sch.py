"""Génère le schéma HenHouse rev 5.0 (carte PIC18F47Q43) au format KiCad."""
import sys, uuid, json, math
import klib, customlib
from sexpr import Sym, dump, find, findall

OUT = sys.argv[1]
ROOT = "65297510-3b94-449e-8dfd-1db7cb1d3431"   # uuid de la feuille racine du projet existant
PROJECT = "henhouse"

NS = uuid.UUID("6a1f3c2e-5b7d-4e8f-9a0b-1c2d3e4f5a6b")

def U(key=None):
    # uuid stable pour les symboles et broches : le PCB reste lié au schéma d'une génération à l'autre
    return str(uuid.uuid5(NS, key)) if key else str(uuid.uuid4())

libsyms = {}
items = []
comps = []          # pour le rapport / la nomenclature
pinmap = []         # (ref, pin, net)

def getsym(lib_id):
    if lib_id not in libsyms:
        if lib_id.startswith(customlib.LIB + ":"):
            libsyms[lib_id] = {"PIC18F47Q43-I_P": customlib.pic, "UC3610N": customlib.uc3610}[lib_id.split(":")[1]]()
        else:
            libsyms[lib_id] = klib.load(lib_id)
    return libsyms[lib_id]

def eff(size=1.27, justify=None, hide=False, bold=False):
    font = [Sym("font"), [Sym("size"), size, size]]
    if bold:
        font.append([Sym("bold"), Sym("yes")])
    e = [Sym("effects"), font]
    if justify:
        e.append([Sym("justify")] + [Sym(j) for j in justify.split()])
    if hide:
        e.append([Sym("hide"), Sym("yes")])
    return e

def prop(name, val, x, y, e, hidden, ang=0):
    p = [Sym("property"), name, val, [Sym("at"), x, y, ang]]
    if hidden:
        p.append([Sym("hide"), Sym("yes")])
    p.append(e)
    return p

OUTWARD = {0: "L", 180: "R", 90: "D", 270: "U"}
LABEL_ANGLE = {"L": 180, "R": 0, "U": 90, "D": 270}
LABEL_JUST = {"L": "right bottom", "R": "left bottom", "U": "left bottom", "D": "right bottom"}

def label(net, x, y, d):
    items.append([Sym("label"), net, [Sym("at"), x, y, LABEL_ANGLE[d]],
                  [Sym("fields_autoplaced"), Sym("yes")], eff(justify=LABEL_JUST[d]), [Sym("uuid"), U()]])

def noconnect(x, y):
    items.append([Sym("no_connect"), [Sym("at"), x, y], [Sym("uuid"), U()]])

def text(t, x, y, size=1.5, bold=False):
    items.append([Sym("text"), t, [Sym("exclude_from_sim"), Sym("no")], [Sym("at"), x, y, 0],
                  eff(size=size, justify="left top", bold=bold), [Sym("uuid"), U()]])

def r(v):
    return round(v, 4)

flag_n = [0]

def place(lib_id, ref, value, x, y, nets, fp="", unit=1, mpn="", fab="", desc_role="",
          on_board=True, in_bom=True, extra=None):
    sym = getsym(lib_id)
    pins = [p for p in klib.pins(sym) if p["unit"] in (0, unit)]
    inst = [Sym("symbol"), [Sym("lib_id"), lib_id], [Sym("at"), x, y, 0], [Sym("unit"), unit],
            [Sym("exclude_from_sim"), Sym("no")], [Sym("in_bom"), Sym("yes" if in_bom else "no")],
            [Sym("on_board"), Sym("yes" if on_board else "no")], [Sym("dnp"), Sym("no")],
            [Sym("uuid"), U("sym/%s/%d" % (ref, unit))]]
    libprops = {p[1]: p for p in findall(sym, "property")}
    vals = {"Reference": ref, "Value": value, "Footprint": fp,
            "Datasheet": libprops.get("Datasheet", [0, 0, ""])[2] if "Datasheet" in libprops else "",
            "Description": libprops["Description"][2] if "Description" in libprops else ""}
    for name in ("Reference", "Value", "Footprint", "Datasheet", "Description"):
        lp = libprops.get(name)
        if lp is not None:
            at = find(lp, "at"); e = find(lp, "effects")
            px, py = float(at[1]), float(at[2])
            pang = float(at[3]) if len(at) > 3 else 0
            hidden = any(isinstance(z, list) and z[0] == "hide" for z in e) or name in ("Footprint", "Datasheet", "Description")
            just = find(e, "justify")
            ee = eff(justify=" ".join(str(j) for j in just[1:]) if just else None)
            inst.append(prop(name, vals[name], r(x + px), r(y - py), ee, hidden, pang))
        else:
            inst.append(prop(name, vals[name], x, y, eff(), True))
    for k, v in (extra or {}).items():
        inst.append(prop(k, v, x, y, eff(), True))
    if mpn:
        inst.append(prop("Réf. fabricant", mpn, x, y, eff(), True))
    if fab:
        inst.append(prop("Fabricant", fab, x, y, eff(), True))
    for p in pins:
        inst.append([Sym("pin"), p["number"], [Sym("uuid"), U("pin/%s/%d/%s" % (ref, unit, p["number"]))]])
    inst.append([Sym("instances"), [Sym("project"), PROJECT,
                 [Sym("path"), "/" + ROOT, [Sym("reference"), ref], [Sym("unit"), unit]]]])
    items.append(inst)
    used = set()
    for p in pins:
        px, py = r(x + p["x"]), r(y - p["y"])
        d = OUTWARD[p["angle"]]
        if p["number"] not in nets:
            raise SystemExit("broche non affectée : %s.%s (%s)" % (ref, p["number"], p["name"]))
        net = nets[p["number"]]
        used.add(p["number"])
        if net is None:
            noconnect(px, py)
        else:
            label(net, px, py, d)
            pinmap.append((ref, p["number"], net))
    extra_keys = set(nets) - used
    if extra_keys:
        raise SystemExit("broches inconnues pour %s : %s" % (ref, extra_keys))
    if unit == 1 or not any(c["ref"] == ref for c in comps):
        comps.append(dict(ref=ref, value=value, fp=fp, mpn=mpn, fab=fab, on_board=on_board, in_bom=in_bom, lib=lib_id))

def pwr_flag(net, x, y):
    flag_n[0] += 1
    place("power:PWR_FLAG", "#FLG%02d" % flag_n[0], "PWR_FLAG", x, y, {"1": net}, in_bom=False, on_board=False)
    comps.pop()

# ---------------------------------------------------------------- empreintes
FP = dict(
    R="Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
    RSH="Resistor_THT:R_Axial_DIN0516_L15.5mm_D5.0mm_P20.32mm_Horizontal",
    C="Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P2.50mm",
    C100u="Capacitor_THT:CP_Radial_D6.3mm_P2.50mm",
    C47u="Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
    DO41="Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal",
    DO201="Diode_THT:D_DO-201AE_P15.24mm_Horizontal",
    TO92="Package_TO_SOT_THT:TO-92_Inline_Wide",
    DIP8="Package_DIP:DIP-8_W7.62mm_Socket",
    DIP40="Package_DIP:DIP-40_W15.24mm_Socket",
    RECOM="Converter_DCDC:Converter_DCDC_RECOM_R-78E-0.5_THT",
    IM="Relay_THT:Relay_DPDT_AXICOM_IMSeries_Pitch5.08mm",
    TB2="TerminalBlock_TE-Connectivity:TerminalBlock_TE_282834-2_1x02_P2.54mm_Horizontal",
    TB3="TerminalBlock_TE-Connectivity:TerminalBlock_TE_282834-3_1x03_P2.54mm_Horizontal",
    TB4="TerminalBlock_TE-Connectivity:TerminalBlock_TE_282834-4_1x04_P2.54mm_Horizontal",
    TB10="TerminalBlock_TE-Connectivity:TerminalBlock_TE_1-282834-0_1x10_P2.54mm_Horizontal",
    TBPWR="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
    SOCK4="Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical",
    HDR6="Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
    HDR2="Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
    RJ45="henhouse:RJ45_TE_5406299-1_Horizontal",
    TP="TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm",
    HOLE="MountingHole:MountingHole_3.2mm_M3",
    LED="LED_THT:LED_D5.0mm",
)
# brochage des 2N2222 du stock (TO-92) : CBE (onsemi P2N2222A) ou EBC (PN2222 / 2N2222 génériques)
QSYM = "Transistor_BJT:Q_NPN_EBC"   # 2N2222A du stock : E-B-C validé au testeur hFE (émetteur = broche 1)
R10K = dict(value="10k", mpn="MBB02070C1002FCT00", fab="Vishay")
R1K = dict(value="1k", mpn="MBB02070C1001FCT00", fab="Vishay")
C100N = dict(value="100nF", mpn="K104K15X7RF53L2", fab="Vishay")

def res(ref, x, y, n1, n2, kind=R10K, fp=None, **kw):
    place("Device:R", ref, kind["value"], x, y, {"1": n1, "2": n2}, fp=fp or FP["R"], mpn=kind["mpn"], fab=kind["fab"], **kw)

def cap(ref, x, y, n1, n2):
    place("Device:C", ref, "100nF", x, y, {"1": n1, "2": n2}, fp=FP["C"], mpn=C100N["mpn"], fab="Vishay")

def title(t, x, y):
    text(t, x, y, size=2.5, bold=True)

# ================================================================ 1. Alimentation
title("1. Alimentation (batterie 12 V, protection, 5 V)", 20.32, 25.4)
place("Connector:Screw_Terminal_01x02", "J1", "Alim 12 V", 30.48, 50.8, {"1": "+12V", "2": "GND"},
      fp=FP["TBPWR"], mpn="796949-2", fab="TE Connectivity")
place("Diode:1.5KExxA", "D4", "1.5KE20A", 53.34, 50.8, {"1": "+12V", "2": "GND"},
      fp=FP["DO201"], mpn="1.5KE20A", fab="Taiwan Semiconductor")
place("Device:D_Schottky", "D1", "1N5819", 78.74, 50.8, {"1": "VLOG", "2": "+12V"},
      fp=FP["DO41"], mpn="1N5819", fab="onsemi / Vishay")
place("Device:C_Polarized", "C1", "100µF 35V", 99.06, 50.8, {"1": "VLOG", "2": "GND"},
      fp=FP["C100u"], mpn="MAL214250101E3", fab="Vishay")
place("Converter_DCDC:R-78E5.0-0.5", "U2", "R-78K5.0-0.5", 121.92, 50.8, {"1": "VLOG", "2": "GND", "3": "+5V"},
      fp=FP["RECOM"], mpn="R-78K5.0-0.5", fab="Recom")
place("Device:C_Polarized", "C2", "47µF 25V", 144.78, 50.8, {"1": "+5V", "2": "GND"},
      fp=FP["C47u"], mpn="MAL214256479E3", fab="Vishay")
cap("C3", 160.02, 50.8, "+5V", "GND")
res("R2", 175.26, 50.8, "+12V", "VBAT_ADC", dict(value="300k", mpn="MBB02070C3003FCT00", fab="Vishay"))
res("R3", 187.96, 50.8, "VBAT_ADC", "GND", dict(value="100k", mpn="MBB02070C1003FCT00", fab="Vishay"))
cap("C4", 200.66, 50.8, "VBAT_ADC", "GND")
pwr_flag("+12V", 40.64, 71.12)
pwr_flag("GND", 55.88, 71.12)
pwr_flag("VLOG", 71.12, 71.12)
text("F2 (fusible 2 A temporisé) est déporté, en série sur le + batterie, AVANT le bornier J1 (TE 796949-2, pas 5,08 mm, fils jusqu'à 12 AWG).\n"
     "D4 écrête les surtensions (≈ 28 V) ; en cas d'inversion de la batterie, elle conduit et fait fondre F2.\n"
     "D1 isole la logique (Recom, bobines des relais) d'une inversion de polarité.\n"
     "VBAT_ADC = +12V / 4 (14,4 V -> 3,6 V). Diviseur 300k / 100k : ≈ 36 µA ; C4 sert de réservoir pour l'ADC.", 20.32, 81.28)

# ================================================================ 2. Microcontrôleur
title("2. Microcontrôleur PIC18F47Q43", 205.74, 25.4)
pic_nets = {str(n): None for n in range(1, 41)}
pic_nets.update({"1": "MCLR", "2": "I_MOT_F", "3": "VBAT_ADC", "11": "+5V", "12": "GND", "31": "GND", "32": "+5V",
                 "18": "SCL", "23": "SDA", "25": "TXD", "26": "RXD",
                 "19": "CMD_MONTEE", "20": "CMD_DESCENTE", "21": "CMD_LED_ERR", "22": "CMD_LED_AVERT",
                 "33": "IN_FC_HAUT", "34": "IN_FC_BAS", "35": "IN_BTN",
                 "39": "ICSPCLK", "40": "ICSPDAT", "36": "ONEWIRE",
                 "4": "EXT_AN1", "5": "EXT_AN2", "6": "EXT_AN3", "7": "EXT_AN4",
                 "37": "BTN_F4", "38": "BTN_F5", "27": "EXT_IO7", "28": "EXT_IO8",
                 "29": "CMD_ARROSAGE", "30": "CMD_CLOTURE", "24": "CMD_FONTAINE", "15": "IN_NIVEAU_CUVE",
                 "8": "BTN_F1", "9": "BTN_F2", "10": "BTN_F3", "16": "MODE1", "17": "MODE2",
                 "14": "EXT_RA6", "13": "BTN_CARTE"})
place(customlib.LIB + ":PIC18F47Q43-I_P", "U1", "PIC18F47Q43-I/P", 254.0, 76.2, pic_nets,
      fp=FP["DIP40"], mpn="PIC18F47Q43-I/P", fab="Microchip")
res("R4", 220.98, 121.92, "+5V", "MCLR")
res("R25", 220.98, 137.16, "I_MOT", "I_MOT_F", dict(value="4,7k", mpn="MBB02070C4701FCT00", fab="Vishay"))
cap("C17", 233.68, 137.16, "I_MOT_F", "GND")
text("R25 / C17 : protection et filtre de l'entrée I_MOT (RA0) : 4,7k limite le courant si une tension trop haute arrive\n"
     "par le câble moteur ; 4,7k x 100 nF = filtre ≈ 340 Hz (le courant moteur varie en quelques millisecondes).", 205.74, 152.4)
cap("C5", 231.14, 121.92, "+5V", "GND")
cap("C6", 241.3, 121.92, "+5V", "GND")
place("Connector_Generic:Conn_01x06", "J6", "ICSP", 276.86, 127.0,
      {"1": "MCLR", "2": "+5V", "3": "GND", "4": "ICSPDAT", "5": "ICSPCLK", "6": None},
      fp=FP["HDR6"], mpn="TSW-106-07-G-S (à confirmer)", fab="Samtec")
text("C5 / C6 : découplage au plus près des broches 11-12 et 31-32.\n"
     "J6 : brochage PICkit / MPLAB Snap (1 = MCLR).", 205.74, 144.78)

# ================================================================ 3. Liaison carte moteur
title("3. Liaison vers la carte commande moteur (projet henhouse_moteur)", 20.32, 119.38)
place("Connector_Generic:Conn_02x04_Top_Bottom", "J20", "Moteur", 40.64, 147.32,
      {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT", "8": "GND"},
      fp="henhouse_ipl1:Samtec_IPL1-104-01-x-D_2x04_P2.54mm_Vertical", mpn="IPL1-104-01-L-D-K", fab="Samtec")
text("J20 : embase Samtec Mini Mate 2x4, nappe MMSD-04-24 (30 cm, 24 AWG) vers J10 de la carte moteur, broche à broche.\n"
     "J20.1-2 (+12V / GND) portent le courant moteur (1,2 A au blocage) : 24 AWG, 3,9 A par contact. J20.8 : 2e masse.\n"
     "J20.3 = VLOG (bobines des relais, après D1), J20.4 = +5V (ampli MAX417 de la carte moteur).\n"
     "J20.5-7 : commandes des relais (sorties RD0 / RD1 du PIC, 1k de base sur la carte moteur), I_MOT = image\n"
     "du courant déjà amplifiée (0-1,32 V) vers RA0. Relais, UC3610N, shunt, ampli et bornes du moteur : carte moteur.", 20.32, 165.1)

# ================================================================ 4. Extension
title("4. Extension : 6 entrées / sorties libres du PIC", 299.72, 25.4)
place("Connector:Screw_Terminal_01x10", "J12", "Extension", 320.04, 58.42,
      {"1": "+5V", "2": "EXT_AN1", "3": "EXT_AN2", "4": "EXT_AN3", "5": "EXT_AN4",
       "6": "EXT_IO7", "7": "EXT_IO8", "8": "GND", "9": "+5V", "10": "GND"},
      fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
text("EXT_AN1-4 = RA2-RA5 : entrées analogiques conseillées (ADC 12 bits, 0-5 V ; RA3 peut servir de référence VREF+).\n"
     "EXT_IO7-8 = RD4-RD5 (RB4-RB5 servent aux boutons 4 et 5 de la façade). J12.8-10 : GND, +5V, GND.\n"
     "Toutes ces broches sont aussi numériques et remappables (PPS) : UART, PWM, I2C, SPI, comparateur.\n"
     "Aucune protection sur la carte : 0-5 V seulement ; prévoir une résistance série sur la carte d'extension.\n"
     "RA6 sort sur le bornier J23 (EXT_RA6), RA7 lit le bouton SW4 de la carte : toutes les broches du PIC sont utilisées.", 299.72, 86.36)

# ================================================================ 5. Liaison RS-485
title("5. Liaison RS-485 vers l'ESP32 (full duplex)", 299.72, 119.38)
place("Interface_UART:MAX488E", "U4", "MAX488EPA+", 330.2, 152.4,
      {"1": "+5V", "4": "GND", "2": "RXD", "3": "TXD", "5": "RS485_Y", "6": "RS485_Z", "7": "RS485_B", "8": "RS485_A"},
      fp=FP["DIP8"], mpn="MAX488EPA+", fab="Analog Devices (Maxim)")
cap("C10", 307.34, 165.1, "+5V", "GND")

place("Connector:RJ45_Shielded", "J7", "RJ45", 391.16, 152.4,
      {"1": "RS485_Y", "2": "RS485_Z", "3": "RS485_A", "6": "RS485_B", "4": "LED_ERR_CABLE", "5": "LED_AV_CABLE",
       "7": "+12V", "8": "GND", "SH": "GND"},
      fp=FP["RJ45"], mpn="5406299-1", fab="TE Connectivity")
res("R23", 368.3, 180.34, "CMD_LED_ERR", "LED_ERR_CABLE", dict(value="100", mpn="MBB02070C1000FCT00", fab="Vishay"))
res("R24", 381.0, 180.34, "CMD_LED_AVERT", "LED_AV_CABLE", dict(value="100", mpn="MBB02070C1000FCT00", fab="Vishay"))
text("Câble droit T568B serti aux deux bouts (2-3 m). 1-2 = Y/Z (émission vers l'ESP32), 3-6 = A/B (réception),\n"
     "4 = voyant d'erreur, 5 = voyant d'alerte (RD2 / RD3 via R23 / R24, 100 ohms de protection), 7 = +12V, 8 = masse.\n"
     "Les voyants sont sur la carte passerelle (au dos, vers l'arrière du boîtier). Paires RS-485 croisées sur la passerelle.\n"
     "Pas de terminaison 120 ohms : liaison lente et courte (évite ≈ 20 mA permanents dans l'émetteur).", 299.72, 190.5)

# ================================================================ 6. Horloge
title("6. Horloge DS3231 (module HW-084 enfiché)", 299.72, 205.74)
place("Connector_Generic:Conn_01x04", "J5", "HW-084", 325.12, 228.6, {"1": "SCL", "2": "SDA", "3": "+5V", "4": "GND"},
      fp=FP["SOCK4"], mpn="SSW-104-02-G-S", fab="Samtec")
cap("C11", 340.36, 228.6, "+5V", "GND")
text("Les résistances de tirage I2C (4,7k) sont sur le module.\n"
     "Retirer la LED d'alimentation du module (≈ 1-3 mA permanents).", 299.72, 241.3)

# ================================================================ 7. Entrées
title("7. Entrées : fins de course et bouton (filtre RC)", 20.32, 241.3)
place("Connector:Screw_Terminal_01x10", "J21", "Contacts et sonde", 30.48, 266.7,
      {"1": "FC_HAUT", "2": "GND", "3": "FC_BAS", "4": "GND", "5": "BTN", "6": "GND", "7": "+5V", "8": "DQ_EXT",
       "9": "GND", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
for i, (net, rp, rs, c) in enumerate([("FC_HAUT", "R11", "R12", "C12"), ("FC_BAS", "R13", "R14", "C13"),
                                     ("BTN", "R15", "R16", "C14")]):
    bx = 55.88 + i * 38.1
    res(rp, bx, 266.7, "+5V", net)
    res(rs, bx + 10.16, 266.7, net, "IN_" + net)
    cap(c, bx + 20.32, 266.7, "IN_" + net, "GND")
text("Fins de course NC vers la masse : entrée à 0 au repos, à 1 quand le contact s'ouvre (porte en butée).\n"
     "10k série + 100 nF : filtre ≈ 1 ms et limite le courant dans les diodes du PIC en cas d'impulsion.\n"
     "J21 : chaque contact a sa masse voisine (1-2, 3-4, 5-6). J21.7-9 : sonde DS18B20 (+5V, DQ, GND). J21.10 : masse de réserve.", 20.32, 284.48)

# ================================================================ 8. Voyants
title("8. Capteur DS1631 (les voyants sont sur la passerelle, via le RJ45)", 205.74, 205.74)
place("Connector_Generic:Conn_01x04", "J24", "DS1631", 254.0, 228.6,
      {"1": "+5V", "2": "SDA", "3": "SCL", "4": "GND"}, fp="henhouse_ipl1:Samtec_IPL1-104-01-x-S_1x04_P2.54mm_Vertical", mpn="IPL1-104-01-L-S-K", fab="Samtec")
text("J24 : embase Samtec Mini Mate 1x4, nappe MMSS-04-28 (50 cm) vers J8 de la carte DS1631.\n"
     "CMD_LED_ERR / CMD_LED_AVERT = sorties RD2 / RD3 du PIC (1 = voyant allumé), envoyées par le RJ45 (broches 4 et 5).", 205.74, 246.38)

# ================================================================ 9. Points de test et fixations
title("9. Points de test et fixations", 205.74, 269.24)
for i, (net, col, mpn) in enumerate([("+12V", "rouge", "5000"), ("+5V", "rouge", "5000"), ("GND", "noir", "5001"),
                                     ("GND", "noir", "5001"), ("I_MOT", "blanc", "5002"), ("VBAT_ADC", "blanc", "5002")]):
    place("Connector:TestPoint", "TP%d" % (i + 1), net, 213.36 + i * 15.24, 289.56, {"1": net},
          fp=FP["TP"], in_bom=False, extra={"Couleur conseillée": col})
for i in range(4):
    place("Mechanical:MountingHole", "H%d" % (i + 1), "M3", 213.36 + i * 12.7, 312.42, {}, fp=FP["HOLE"], in_bom=False)

# ================================================================ 10. Éléments déportés (hors carte)
title("10. Éléments déportés (hors carte, pour mémoire)", 299.72, 259.08)
place("Switch:SW_SPST", "SW1", "FC haut (NC)", 335.28, 281.94, {"1": "FC_HAUT", "2": "GND"}, in_bom=False, on_board=False)
place("Switch:SW_SPST", "SW2", "FC bas (NC)", 335.28, 294.64, {"1": "FC_BAS", "2": "GND"}, in_bom=False, on_board=False)
place("Switch:SW_Push", "SW3", "Bouton manuel", 335.28, 307.34, {"1": "BTN", "2": "GND"}, in_bom=False, on_board=False)
place("Switch:SW_Push", "SW4", "BP carte", 30.48, 228.6, {"1": "BTN_CARTE", "2": "GND"},
      fp="Button_Switch_THT:SW_PUSH_6mm", mpn="Bouton tactile 6x6 mm traversant", fab="TE (Alcoswitch FSM) ou équivalent")
text("SW4 : bouton tactile sur la carte principale, vers la masse, lu par RA7 (tirage interne du PIC, anti-rebond logiciel).\n"
     "Usage prévu : commande d'ouverture / fermeture depuis la carte ; libre pour d'autres fonctions plus tard.", 20.32, 236.22)
text("Batterie 12 V, régulateur de charge solaire, panneau et fusible F2 (2 A T) : câblage hors carte vers J1.\n"
     "Cartes séparées (nappes Samtec) : moteur (J20), DS1631 (J24), façade (J15) ; voyants sur la passerelle (RJ45). Fins de course, bouton et sonde : J21. Commandes et cuve : J23.\n"
     "Passerelle ESP32-CAM : carte séparée (projet henhouse_passerelle), câble RJ45 droit vers J7, alimentée par J7.7.", 299.72, 320.04)

# ================================================================ 11. Capteurs de température (déportés)
title("11. Capteurs de température (déportés)", 205.74, 330.2)
res("R19", 271.78, 355.6, "+5V", "ONEWIRE", dict(value="4,7k", mpn="MBB02070C4701FCT00", fab="Vishay"))
res("R20", 284.48, 355.6, "ONEWIRE", "DQ_EXT", dict(value="100", mpn="MBB02070C1000FCT00", fab="Vishay"))
place("Sensor_Temperature:DS18B20", "U6", "DS18B20+", 381.0, 360.68, {"1": "GND", "2": "DQ_EXT", "3": "+5V"},
      fp="Package_TO_SOT_THT:TO-92_Inline", mpn="DS18B20+", fab="Analog Devices (Maxim)", on_board=False)
text("DS1631+ : carte séparée (projet henhouse_ds1631) à 20 cm, reliée à J24 (bus I2C partagé\n"
     "avec le DS3231, adresse 0x48 : A0-A2 à la masse). Résistances de tirage I2C : celles du module HW-084.\n"
     "U6 (DS18B20+) : sonde extérieure étanche, reliée à J21.7-9 par un câble 3 fils. R19 = tirage 1-Wire, R20 = protection série.\n"
     "Le DS3231 (J5) mesure aussi la température de la carte (±3 °C).", 205.74, 375.92)

# ================================================================ 12. Commandes et niveau de cuve
title("12. Sorties de commande et niveau de cuve (vers une carte séparée)", 431.8, 25.4)
place("Connector:Screw_Terminal_01x10", "J23", "Commandes et cuve", 452.12, 60.96,
      {"1": "CMD_ARROSAGE", "2": "CMD_CLOTURE", "3": "CMD_FONTAINE", "4": "EXT_RA6", "5": "GND", "6": "+5V",
       "7": "GND", "8": "NIVEAU_CUVE", "9": "GND", "10": "GND"}, fp=FP["TB10"], mpn="1-282834-0", fab="TE Connectivity")
res("R21", 480.06, 73.66, "+5V", "NIVEAU_CUVE")
res("R22", 492.76, 73.66, "NIVEAU_CUVE", "IN_NIVEAU_CUVE")
cap("C16", 505.46, 73.66, "IN_NIVEAU_CUVE", "GND")
text("J23.1-3 : sorties logiques 0 / 5 V du PIC, sans protection, vers la future carte de puissance (relais,\n"
     "résistances de base) : arrosage serre = RD6, clôture = RD7, fontaine du bassin = RC5. 1 = charge en marche.\n"
     "J23.4 : RA6 libre (sans protection), J23.5 : masse. J23.6-7 : +5V / GND pour la carte séparée.\n"
     "J23.8-9 : capteur de trop-plein de la cuve (contact sec), filtré comme les fins de course\n"
     "(10k de tirage, 10k série, 100 nF) vers RC0. J23.10 : masse de réserve.", 431.8, 88.9)

# ================================================================ 13. Façade et I2C
title("13. Façade (afficheur, boutons, modes) et I2C de réserve", 431.8, 124.46)
place("Connector_Generic:Conn_02x05_Top_Bottom", "J15", "Façade", 452.12, 160.02,
      {"1": "+5V", "2": "GND", "3": "SDA", "4": "SCL", "5": "BTN_F1", "6": "BTN_F2", "7": "BTN_F3",
       "8": "BTN_F4", "9": "BTN_F5", "10": "GND"},
      fp="henhouse_ipl1:Samtec_IPL1-105-01-x-D_2x05_P2.54mm_Vertical", mpn="IPL1-105-01-L-D-K", fab="Samtec")
place("Connector:Screw_Terminal_01x04", "J16", "I2C réserve", 492.76, 154.94,
      {"1": "+5V", "2": "SDA", "3": "SCL", "4": "GND"},
      fp=FP["TB4"], mpn="282834-4", fab="TE Connectivity")
place("Switch:SW_DIP_x02", "SW5", "Modes", 30.48, 254.0, {"1": "MODE1", "2": "MODE2", "3": "GND", "4": "GND"},
      fp="Button_Switch_THT:SW_DIP_SPSTx02_Slide_9.78x7.26mm_W7.62mm_P2.54mm", mpn="Interrupteur DIP 2 positions traversant", fab="À choisir")
text("J15 (Samtec Mini Mate 2x5, nappe 50 cm) vers la carte façade : afficheur LCD 2004A + PCF8574T (I2C, 0x27),\n"
     "5 boutons de navigation : BTN_F1-3 = RE0-RE2, BTN_F4-5 = RB4-RB5 (interruption sur changement d'état).\n"
     "SW5 (sur la carte principale) : 2 interrupteurs DIP, MODE1 = RC1, MODE2 = RC2 : 4 modes.\n"
     "Boutons et DIP vers la masse : tirages internes du PIC (WPU) et anti-rebond logiciel.\n"
     "J16 : bus I2C de réserve. Adresses déjà prises : 0x48 (DS1631), 0x57 (mémoire HW-084), 0x68 (DS3231).\n"
     "Câble I2C : rester court (< 1 m) ou descendre à 100 kHz.", 431.8, 182.88)

# ================================================================ Points ouverts
title("Vérifications", 20.32, 299.72)
text("Toutes les vérifications sur pièces sont faites (10/11/2026) : relais IM au pas de 5 mm, HW-084 (SCL, SDA, VCC, GND),\n"
     "2N2222A en E-B-C, DS1631+ en DIP-8, moteur bloqué à 1,2 A, brochage RJ45 défini avec la passerelle,\n"
     "brochage du MAX417 validé (1 = sortie A, 4 = V-, 8 = V+).", 20.32, 307.34)

# ---------------------------------------------------------------- assemblage
title_block = [Sym("title_block"), [Sym("title"), "HenHouse - Porte de poulailler automatisée"],
               [Sym("date"), "2026-12-01"], [Sym("rev"), "5.4"], [Sym("company"), "Julien"],
               [Sym("comment"), 1, "Carte principale PIC18F47Q43 (99 x 99 mm) : alimentation, RS-485, entrées, liaisons vers cartes moteur, voyants, DS1631"],
               [Sym("comment"), 2, "Remplace la rev 4.1 (Arduino UNO, HW-095 L298N, LM2596)"]]
doc = [Sym("kicad_sch"), [Sym("version"), 20250114], [Sym("generator"), "eeschema"], [Sym("generator_version"), "9.0"],
       [Sym("uuid"), ROOT], [Sym("paper"), "A2"], title_block,
       [Sym("lib_symbols")] + list(libsyms.values())] + items + \
      [[Sym("sheet_instances"), [Sym("path"), "/", [Sym("page"), "1"]]]]
open(OUT, "w", encoding="utf-8").write(dump(doc) + "\n")

nets = {}
for ref, pin, net in pinmap:
    nets.setdefault(net, []).append(ref + "." + pin)
json.dump(dict(comps=comps, nets=nets), open(OUT + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
single = {n: v for n, v in nets.items() if len(v) < 2}
print("composants:", len(comps), " nets:", len(nets))
print("nets à une seule connexion:", single)
