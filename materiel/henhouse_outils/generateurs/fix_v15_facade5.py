"""Évolution du 01/12/2026 : façade à 5 boutons (BTN_F4 = RB4, BTN_F5 = RB5, pris sur J12),
interrupteurs de mode (DIP 2 positions) déplacés sur la carte principale (SW5, RC1 / RC2)."""
def sub(s, a, b):
    assert a in s, a[:90]
    return s.replace(a, b)

s = open("gen_sch.py", encoding="utf-8").read()
s = sub(s, '"37": "EXT_IO5", "38": "EXT_IO6", "27": "EXT_IO7", "28": "EXT_IO8",',
        '"37": "BTN_F4", "38": "BTN_F5", "27": "EXT_IO7", "28": "EXT_IO8",')
s = sub(s, 'title("4. Extension : 8 entrées / sorties libres du PIC", 299.72, 25.4)',
        'title("4. Extension : 6 entrées / sorties libres du PIC", 299.72, 25.4)')
s = sub(s, '''       "6": "EXT_IO5", "7": "EXT_IO6", "8": "EXT_IO7", "9": "EXT_IO8", "10": "GND"},''',
        '''       "6": "EXT_IO7", "7": "EXT_IO8", "8": "GND", "9": "+5V", "10": "GND"},''')
s = sub(s, '"EXT_IO5-6 = RB4-RB5 : interruption sur changement d\'état (capteur, bouton). EXT_IO7-8 = RD4-RD5.\\n"',
        '"EXT_IO7-8 = RD4-RD5 (RB4-RB5 servent aux boutons 4 et 5 de la façade). J12.8-10 : GND, +5V, GND.\\n"')
s = sub(s, '''       "8": "MODE1", "9": "MODE2", "10": "GND"},''', '''       "8": "BTN_F4", "9": "BTN_F5", "10": "GND"},''')
s = sub(s, '''text("J15 (Samtec Mini Mate 2x5, nappe MMSD-05-28 de 50 cm) vers la carte façade : afficheur LCD I2C (PCF8574, 0x27 ou 0x3F), 3 boutons\\n"
     "(BTN_F1-3 = RE0-RE2) et 2 interrupteurs DIP (MODE1 = RC1, MODE2 = RC2 : 4 modes).\\n"
     "Boutons et DIP vers la masse : tirages internes du PIC (WPU) et anti-rebond logiciel.\\n"''',
'''place("Switch:SW_DIP_x02", "SW5", "Modes", 30.48, 254.0, {"1": "MODE1", "2": "MODE2", "3": "GND", "4": "GND"},
      fp="Button_Switch_THT:SW_DIP_SPSTx02_Slide_9.78x7.26mm_W7.62mm_P2.54mm", mpn="Interrupteur DIP 2 positions traversant", fab="À choisir")
text("J15 (Samtec Mini Mate 2x5, nappe 50 cm) vers la carte façade : afficheur LCD 2004A + PCF8574T (I2C, 0x27),\\n"
     "5 boutons de navigation : BTN_F1-3 = RE0-RE2, BTN_F4-5 = RB4-RB5 (interruption sur changement d'état).\\n"
     "SW5 (sur la carte principale) : 2 interrupteurs DIP, MODE1 = RC1, MODE2 = RC2 : 4 modes.\\n"
     "Boutons et DIP vers la masse : tirages internes du PIC (WPU) et anti-rebond logiciel.\\n"''')
open("gen_sch.py", "w", encoding="utf-8").write(s)

s = open("gen_board_pcb.py", encoding="utf-8").read()
s = sub(s, '("U1", 45, 22), ("U4", 66, 23.5), ("C10", 66, 36), ("C6", 73, 36),',
        '("U1", 45, 22), ("U4", 66, 23.5), ("C10", 66, 36), ("C6", 73, 36), ("SW5", 65.5, 40.5),')
s = sub(s, '"BTN_F1": "BTN1", "BTN_F2": "BTN2", "BTN_F3": "BTN3",', '"BTN_F1": "BTN1", "BTN_F2": "BTN2", "BTN_F3": "BTN3", "BTN_F4": "BTN4", "BTN_F5": "BTN5",')
open("gen_board_pcb.py", "w", encoding="utf-8").write(s)
print("ok")
