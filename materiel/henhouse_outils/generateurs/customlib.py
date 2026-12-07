"""Symboles propres au projet (absents des bibliothèques KiCad) : PIC18F47Q43-I/P et UC3610N."""
from sexpr import Sym, dump

LIB = "henhouse5"

def _font():
    return [Sym("effects"), [Sym("font"), [Sym("size"), 1.27, 1.27]]]

def _prop(name, val, x, y, hide=False, justify=None):
    eff = _font()
    if justify:
        eff.append([Sym("justify"), Sym(justify)])
    p = [Sym("property"), name, val, [Sym("at"), x, y, 0]]
    if hide:
        p.append([Sym("hide"), Sym("yes")])
    return p + [eff]

def _pin(kind, number, name, x, y, angle, length=2.54):
    return [Sym("pin"), Sym(kind), Sym("line"), [Sym("at"), x, y, angle], [Sym("length"), length],
            [Sym("name"), name, _font()], [Sym("number"), number, _font()]]

def _symbol(name, ref, value, fp, ds, desc, body, pins, ref_xy, val_xy):
    sym = [Sym("symbol"), name,
           [Sym("pin_names"), [Sym("offset"), 1.016]],
           [Sym("exclude_from_sim"), Sym("no")], [Sym("in_bom"), Sym("yes")], [Sym("on_board"), Sym("yes")],
           _prop("Reference", ref, *ref_xy, justify="left"),
           _prop("Value", value, *val_xy, justify="left"),
           _prop("Footprint", fp, 0, 0, hide=True),
           _prop("Datasheet", ds, 0, 0, hide=True),
           _prop("Description", desc, 0, 0, hide=True),
           [Sym("symbol"), name.split(":")[-1] + "_0_1", body],
           [Sym("symbol"), name.split(":")[-1] + "_1_1"] + pins]
    return sym

def _rect(x1, y1, x2, y2):
    return [Sym("rectangle"), [Sym("start"), x1, y1], [Sym("end"), x2, y2],
            [Sym("stroke"), [Sym("width"), 0.254], [Sym("type"), Sym("default")]],
            [Sym("fill"), [Sym("type"), Sym("background")]]]

# Brochage PDIP-40 standard PIC18 (PIC18F27/47/57Q43, DS40002147)
PIC_PINS = {
    1: ("MCLR/VPP/RE3", "input"), 2: ("RA0", "bidirectional"), 3: ("RA1", "bidirectional"),
    4: ("RA2", "bidirectional"), 5: ("RA3", "bidirectional"), 6: ("RA4", "bidirectional"),
    7: ("RA5", "bidirectional"), 8: ("RE0", "bidirectional"), 9: ("RE1", "bidirectional"),
    10: ("RE2", "bidirectional"), 11: ("VDD", "power_in"), 12: ("VSS", "power_in"),
    13: ("RA7", "bidirectional"), 14: ("RA6", "bidirectional"), 15: ("RC0", "bidirectional"),
    16: ("RC1", "bidirectional"), 17: ("RC2", "bidirectional"), 18: ("RC3", "bidirectional"),
    19: ("RD0", "bidirectional"), 20: ("RD1", "bidirectional"), 21: ("RD2", "bidirectional"),
    22: ("RD3", "bidirectional"), 23: ("RC4", "bidirectional"), 24: ("RC5", "bidirectional"),
    25: ("RC6", "bidirectional"), 26: ("RC7", "bidirectional"), 27: ("RD4", "bidirectional"),
    28: ("RD5", "bidirectional"), 29: ("RD6", "bidirectional"), 30: ("RD7", "bidirectional"),
    31: ("VSS", "power_in"), 32: ("VDD", "power_in"), 33: ("RB0", "bidirectional"),
    34: ("RB1", "bidirectional"), 35: ("RB2", "bidirectional"), 36: ("RB3", "bidirectional"),
    37: ("RB4", "bidirectional"), 38: ("RB5", "bidirectional"), 39: ("RB6/ICSPCLK", "bidirectional"),
    40: ("RB7/ICSPDAT", "bidirectional"),
}

def pic():
    pins = []
    for n in range(1, 21):          # côté gauche, 1 en haut
        name, kind = PIC_PINS[n]
        pins.append(_pin(kind, str(n), name, -17.78, 24.13 - (n - 1) * 2.54, 0, 5.08))
    for n in range(21, 41):         # côté droit, 40 en haut
        name, kind = PIC_PINS[n]
        pins.append(_pin(kind, str(n), name, 17.78, 24.13 - (40 - n) * 2.54, 180, 5.08))
    return _symbol(LIB + ":PIC18F47Q43-I_P", "U", "PIC18F47Q43-I/P", "Package_DIP:DIP-40_W15.24mm_Socket",
                   "https://ww1.microchip.com/downloads/aemDocuments/documents/MCU08/ProductDocuments/DataSheets/PIC18F27-47-57Q43-Data-Sheet-DS40002147.pdf",
                   "PIC18F47Q43, 8 bits, 128 Ko Flash, PDIP-40",
                   _rect(-12.7, 26.67, 12.7, -26.67), pins, (-12.7, 29.21), (-12.7, -29.21))

def uc3610():
    # TI SLUS339B : 2 et 6 = cathodes communes (+), 4 et 8 = anodes communes (GND), 1/3/5/7 = sorties
    names = {1: "OUT1", 2: "K", 3: "OUT2", 4: "A", 5: "OUT3", 6: "K", 7: "OUT4", 8: "A"}
    pins = []
    for n in range(1, 5):
        kind = "passive"
        pins.append(_pin(kind, str(n), names[n], -10.16, 3.81 - (n - 1) * 2.54, 0))
    for n in range(5, 9):
        pins.append(_pin("passive", str(n), names[n], 10.16, 3.81 - (8 - n) * 2.54, 180))
    return _symbol(LIB + ":UC3610N", "D", "UC3610N", "Package_DIP:DIP-8_W7.62mm_Socket",
                   "https://www.ti.com/lit/ds/symlink/uc3610.pdf",
                   "Double pont de diodes Schottky, 50 V, 3 A crête",
                   _rect(-7.62, 6.35, 7.62, -6.35), pins, (-7.62, 8.89), (-7.62, -8.89))

def library_file():
    out = [Sym("kicad_symbol_lib"), [Sym("version"), 20231120], [Sym("generator"), "henhouse_gen"]]
    for s in (pic(), uc3610()):
        s2 = list(s); s2[1] = s[1].split(":")[1]
        out.append(s2)
    return dump(out) + "\n"
