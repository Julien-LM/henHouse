import shutil
shutil.copy("make_bom.py", "make_bom_avant_samtec.py")
L = open("make_bom.py", encoding="utf-8").read().split("\n")
out, i = [], 0
def rep(l, a, b):
    assert a in l, a
    return l.replace(a, b)
SAMTEC = [
 ("J20 + J10 moteur", "Embase Samtec Mini Mate 1×7", "Droite, traversante, carénée, verrouillée, pas 2,54 mm, 3,8 A", "IPL1-107-01-L-S-K", "Principale + moteur", 2,
  "Liaison carte principale <-> carte moteur (+12V, GND, VLOG, +5V, MONTEE, DESCENTE, I_MOT)."),
 ("J22 + J4 voyants", "Embase Samtec Mini Mate 2×2", "Double rangée, droite, traversante, carénée, verrouillée, pas 2,54 mm", "IPL1-102-01-L-D-K", "Principale + voyants", 2,
  "Liaison carte principale <-> carte voyants (+5V, GND, LED_ERR, LED_AV). Format 2×2 : impossible à confondre avec le 1×4 du DS1631."),
 ("J24 + J8 DS1631", "Embase Samtec Mini Mate 1×4", "Droite, traversante, carénée, verrouillée, pas 2,54 mm", "IPL1-104-01-L-S-K", "Principale + DS1631", 2,
  "Liaison carte principale <-> carte DS1631 (+5V, SDA, SCL, GND)."),
 ("J15 + carte façade", "Embase Samtec Mini Mate 2×5", "Double rangée, droite, traversante, carénée, verrouillée, pas 2,54 mm", "IPL1-105-01-L-D-K", "Principale + façade", 2,
  "Liaison carte principale <-> carte façade (+5V, GND, SDA, SCL, 3 boutons, 2 modes, GND)."),
]
CABLES = [
 ("Nappe moteur", "Nappe Samtec Mini Mate 1×7, 30 cm", "24 AWG, connecteur aux 2 bouts", "MMSS-07-24-F-11.81-D-K-LUS", "J20 <-> J10, courant moteur jusqu'à 1,2 A (24 AWG)."),
 ("Nappe voyants", "Nappe Samtec Mini Mate 2×2, 2,5 m", "28 AWG, connecteur aux 2 bouts", "MMSD-02-28-F-98.43-D-K-LUS", "J22 <-> J4 (carte voyants)."),
 ("Nappe DS1631", "Nappe Samtec Mini Mate 1×4, 50 cm", "28 AWG, connecteur aux 2 bouts", "MMSS-04-28-F-19.69-D-K-LUS", "J24 <-> J8 (carte DS1631)."),
 ("Nappe façade", "Nappe Samtec Mini Mate 2×5, 50 cm", "28 AWG, connecteur aux 2 bouts", "MMSD-05-28-F-19.69-D-K-LUS", "J15 <-> carte façade."),
]
while i < len(L):
    l = L[i]
    if l.startswith('add(S, "J16 + J4 voyants + J8 DS1631", "Bornier 4 points"'):
        out.append(rep(rep(l, '"J16 + J4 voyants + J8 DS1631"', '"J16"'), '"Principale + voyants + DS1631", 3,', '"Carte", 1,'))
        out.append('    "J16 (carte principale) : sortie I2C de réserve.", "Les cartes voyants et DS1631 passent en embases Samtec.")')
        i += 2; continue
    if l.startswith('add(S, "J12, J15, J20-J23 + J10 moteur", "Bornier 10 points"'):
        out.append(rep(rep(l, '"J12, J15, J20-J23 + J10 moteur"', '"J12, J21, J23"'), '"Principale + moteur", 7,', '"Carte", 3,'))
        out.append('    "J12 (extension, 8 E/S libres), J21 (fins de course, bouton, sonde DS18B20), J23 (commandes arrosage / clôture / fontaine, cuve, RA6-RA7).",')
        out.append('    "Nom de chaque borne sérigraphié sur le PCB. Les liaisons entre cartes (J15, J20, J22, J24) passent en Samtec Mini Mate.")')
        i += 3; continue
    if l.startswith('add(S, "—", "Bornier 5 points"'):
        out.append('add(S, "J2 moteur", "Bornier 2 points", "Pas 2,54 mm", "282834-2", "TE Connectivity", "TerminalBlock_TE_282834-2_1x02_P2.54mm_Horizontal", "Carte moteur", 1, 0, 10, "Sample (TE validé)", "", None, "Retenu",')
        out.append('    "J2 (carte moteur) : fils du moteur (MOT_A, MOT_B).", "Courant moteur 1,2 A au blocage, fusible F2 2 A T.")')
        for rep_, des, val, mpn, where, q, role in SAMTEC:
            out.append('add(S, "%s", "%s", "%s", "%s", "Samtec", "henhouse_ipl1 (plan Samtec IPL1-01 rév. E : pas 2,54, perçage 1,02 mm)", "%s", %d, 0, None, "Sample (Samtec)", "", None, "Retenu",' % (rep_, des, val, mpn, where, q))
            out.append('    "%s", "Mate avec les nappes Samtec MMSS / MMSD (option -D, connecteur aux 2 bouts).")' % role)
        for rep_, des, val, mpn, role in CABLES:
            out.append('add(S, "%s", "%s", "%s", "%s", "Samtec", "Câble (hors carte)", "Câblage", 1, 0, None, "Sample (Samtec)", "", None, "Retenu",' % (rep_, des, val, mpn))
            out.append('    "%s", "Longueur en pouces dans la référence. Prévoir une nappe de rechange.")' % role)
    out.append(l); i += 1
open("make_bom.py", "w", encoding="utf-8").write("\n".join(out))
print("ok")
