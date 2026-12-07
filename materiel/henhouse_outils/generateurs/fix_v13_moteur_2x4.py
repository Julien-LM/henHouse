"""Évolution du 17/11/2026 : liaison moteur en Samtec Mini Mate 2x4 (taille standard), 8e contact = 2e masse."""
def sub(s, a, b):
    assert a in s, a[:90]
    return s.replace(a, b)

FP7 = "henhouse_ipl1:Samtec_IPL1-107-01-x-S_1x07_P2.54mm_Vertical"
FP8 = "henhouse_ipl1:Samtec_IPL1-104-01-x-D_2x04_P2.54mm_Vertical"

s = open("gen_sch.py", encoding="utf-8").read()
s = sub(s, '''place("Connector_Generic:Conn_01x07", "J20", "Moteur", 40.64, 147.32,
      {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT"},
      fp="%s", mpn="IPL1-107-01-L-S-K", fab="Samtec")''' % FP7,
'''place("Connector_Generic:Conn_02x04_Top_Bottom", "J20", "Moteur", 40.64, 147.32,
      {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT", "8": "GND"},
      fp="%s", mpn="IPL1-104-01-L-D-K", fab="Samtec")''' % FP8)
s = sub(s, '"J20 : embase Samtec Mini Mate 1x7, nappe MMSS-07-24 (30 cm, 24 AWG) vers J10 de la carte moteur, broche à broche.\\n"',
        '"J20 : embase Samtec Mini Mate 2x4, nappe MMSD-04-24 (30 cm, 24 AWG) vers J10 de la carte moteur, broche à broche.\\n"')
s = sub(s, '"J20.1-2 (+12V / GND) portent le courant moteur (1,2 A au blocage) : 24 AWG. Une seule masse.\\n"',
        '"J20.1-2 (+12V / GND) portent le courant moteur (1,2 A au blocage) : 24 AWG, 3,9 A par contact. J20.8 : 2e masse.\\n"')
open("gen_sch.py", "w", encoding="utf-8").write(s)

s = open("gen_sub.py", encoding="utf-8").read()
s = sub(s, '"Reliée à J20 de la carte principale par une nappe Samtec MMSS-07-24 (30 cm) ; moteur sur J2"',
        '"Reliée à J20 de la carte principale par une nappe Samtec MMSD-04-24 (2x4, 30 cm) ; moteur sur J2"')
s = sub(s, '''    place("Connector_Generic:Conn_01x07", "J10", "Carte principale", 30.48, 60.96,
          {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT"},
          fp="%s", mpn="IPL1-107-01-L-S-K", fab="Samtec")''' % FP7,
'''    place("Connector_Generic:Conn_02x04_Top_Bottom", "J10", "Carte principale", 30.48, 60.96,
          {"1": "+12V", "2": "GND", "3": "VLOG", "4": "+5V", "5": "CMD_MONTEE", "6": "CMD_DESCENTE", "7": "I_MOT", "8": "GND"},
          fp="%s", mpn="IPL1-104-01-L-D-K", fab="Samtec")''' % FP8)
s = sub(s, '"J10 : embase Samtec Mini Mate 1x7, nappe MMSS-07-24 (30 cm, 24 AWG) vers J20 de la carte principale.\\n"',
        '"J10 : embase Samtec Mini Mate 2x4, nappe MMSD-04-24 (30 cm, 24 AWG) vers J20 de la carte principale.\\n"')
s = sub(s, '"J10.1-2 (+12V / GND) : courant moteur, 1,2 A au blocage. Une seule masse.\\n"',
        '"J10.1-2 (+12V / GND) : courant moteur, 1,2 A au blocage. J10.8 : 2e masse.\\n"')
open("gen_sub.py", "w", encoding="utf-8").write(s)

s = open("gen_board_pcb.py", encoding="utf-8").read()
s = sub(s, '("J20", 9, 86.8), ("J21", 33, 86.8), ("J24", 64, 86.8),', '("J20", 13.5, 81.5, 90), ("J21", 33, 86.8), ("J24", 64, 86.8),')
s = sub(s, 'labels={"J20": ("up", "J20 MOTEUR"),', 'labels={"J20": ("lr", "J20 MOTEUR"),')
s = sub(s, '("J10", 14, 42), ("J2", 52, 41.8),', '("J10", 20, 36.5, 90), ("J2", 52, 41.8),')
s = sub(s, 'labels={"J10": ("up", "J10 CARTE PRINCIPALE (J20)"), "J2": ("up", "J2 MOTEUR")}', 'labels={"J10": ("lr", "J10 CARTE PRINCIPALE (J20)"), "J2": ("up", "J2 MOTEUR")}')
open("gen_board_pcb.py", "w", encoding="utf-8").write(s)
print("ok")
