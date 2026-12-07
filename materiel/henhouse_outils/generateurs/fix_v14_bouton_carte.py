"""Évolution du 01/12/2026 : bouton tactile SW4 sur la carte principale, sur RA7 (J23.5 devient une masse)."""
def sub(s, a, b):
    assert a in s, a[:90]
    return s.replace(a, b)

s = open("gen_sch.py", encoding="utf-8").read()
s = sub(s, '"14": "EXT_RA6", "13": "EXT_RA7"})', '"14": "EXT_RA6", "13": "BTN_CARTE"})')
s = sub(s, '"RA6 et RA7 sortent sur le bornier J23 (EXT_RA6 / EXT_RA7) : toutes les broches du PIC sont utilisées."',
        '"RA6 sort sur le bornier J23 (EXT_RA6), RA7 lit le bouton SW4 de la carte : toutes les broches du PIC sont utilisées."')
s = sub(s, '"4": "EXT_RA6", "5": "EXT_RA7", "6": "+5V",', '"4": "EXT_RA6", "5": "GND", "6": "+5V",')
s = sub(s, '"J23.4-5 : RA6 / RA7 libres (sans protection). J23.6-7 : +5V / GND pour la carte séparée.\\n"',
        '"J23.4 : RA6 libre (sans protection), J23.5 : masse. J23.6-7 : +5V / GND pour la carte séparée.\\n"')
s = sub(s, '''place("Switch:SW_Push", "SW3", "Bouton manuel", 335.28, 307.34, {"1": "BTN", "2": "GND"}, in_bom=False, on_board=False)''',
'''place("Switch:SW_Push", "SW3", "Bouton manuel", 335.28, 307.34, {"1": "BTN", "2": "GND"}, in_bom=False, on_board=False)
place("Switch:SW_Push", "SW4", "BP carte", 30.48, 228.6, {"1": "BTN_CARTE", "2": "GND"},
      fp="Button_Switch_THT:SW_PUSH_6mm", mpn="Bouton tactile 6x6 mm traversant", fab="TE (Alcoswitch FSM) ou équivalent")
text("SW4 : bouton tactile sur la carte principale, vers la masse, lu par RA7 (tirage interne du PIC, anti-rebond logiciel).\\n"
     "Usage prévu : commande d'ouverture / fermeture depuis la carte ; libre pour d'autres fonctions plus tard.", 20.32, 236.22)''')
s = sub(s, '[Sym("date"), "2026-11-17"]', '[Sym("date"), "2026-12-01"]')
open("gen_sch.py", "w", encoding="utf-8").write(s)

s = open("gen_board_pcb.py", encoding="utf-8").read()
s = sub(s, '        ("J1", 9, 0.6), ("D4", 21.5, 1.8),', '        ("SW4", 0.8, 11), ("J1", 9, 0.6), ("D4", 21.5, 1.8),')
s = sub(s, 'tb.SetDate("2026-11-17")', 'tb.SetDate("2026-12-01")')
open("gen_board_pcb.py", "w", encoding="utf-8").write(s)
print("ok")
