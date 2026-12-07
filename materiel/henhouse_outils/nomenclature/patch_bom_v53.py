import shutil
shutil.copy("make_bom.py", "make_bom_avant_v53.py")
L = open("make_bom.py", encoding="utf-8").read().split("\n")
out, i = [], 0
def rep(l, a, b):
    assert a in l, a
    return l.replace(a, b)
while i < len(L):
    l = L[i]
    if l.startswith('add(S, "Q1-Q4", "Transistor NPN"'):
        l = rep(rep(l, '"Q1-Q4"', '"Q1-Q5"'), '"Moteur + voyants", 4,', '"Moteur + voyants", 5,')
        out.append(l)
        out.append('    "Q1-Q2 (carte moteur) : commandent les bobines des relais. Q3-Q5 (carte voyants) : commandent les 3 LED. Montés debout, avec leur résistance de base à côté.", "Marquage « 24 2N2222A H 331 ». Brochage E-B-C validé au testeur hFE : émetteur = broche 1 (face plate vers soi, à gauche).")')
        i += 2; continue
    if l.startswith('add(S, "R20", "Résistance 100 Ω"'):
        l = rep(rep(l, '"R20"', '"R20, R32"'), '"Carte", 1, 0,', '"Principale + voyants", 2, 0,')
        out.append(l)
        out.append('    "R20 : protection série de la ligne 1-Wire. R32 (carte voyants) : limite le courant de la LED verte (≈ 10 mA).", "")')
        i += 2; continue
    if l.startswith('add(S, "R5, R8, R9, R17, R18", "Résistance 1 kΩ"'):
        l = rep(rep(l, '"R5, R8, R9, R17, R18"', '"R5, R8, R9, R17, R18, R33"'), '"Carte", 5,', '"Moteur + voyants", 6,')
        out.append(l)
        out.append('    "Carte moteur : R5 (filtre de mesure), R8-R9 (bases des transistors des relais). Carte voyants : R17, R18, R33 (bases des transistors des 3 LED).", "")')
        i += 2; continue
    if l.startswith('add(S, "D11", "LED jaune 5 mm"'):
        out.append(l); out.append(L[i + 1])
        out.append('add(S, "D12", "LED verte 5 mm", "Vert pur (InGaN), faisceau ±4°, > 2 400 mcd, ≈ 3,9 V", "TLCTG5800", "Vishay", "LED_D5.0mm", "Carte voyants", 1, 0, None, "À voir", "", None, "À confirmer",')
        out.append('    "Voyant « tout va bien », visible de loin comme les deux autres (même faisceau étroit).", "Disponibilité à vérifier : un distributeur la signale obsolète. R32 = 100 Ω (≈ 10 mA sous 5 V), à ajuster.")')
        i += 2; continue
    if l.startswith('add(S, "J16 + J4 voyants + J8 DS1631", "Bornier 4 points"'):
        l = rep(rep(l, '"J16 + J4 voyants + J8 DS1631"', '"J16 + J8 DS1631"'), '"Principale + voyants + DS1631", 3,', '"Principale + DS1631", 2,')
        out.append(l)
        out.append('    "J16 (carte principale) : sortie I2C de réserve. J8 (carte DS1631), relié à J22.6-9 de la carte principale.", "")')
        i += 2; continue
    if l.startswith('add(S, "—", "Bornier 5 points"'):
        l = rep(rep(l, 'add(S, "—", "Bornier 5 points"', 'add(S, "J4 voyants", "Bornier 5 points"'), '"Carte", 0, 0,', '"Carte voyants", 1, 0,')
        out.append(l)
        out.append('    "J4 (carte voyants) : +5V, GND et les 3 commandes de LED, relié à J22.1-5 de la carte principale.", "5 points : ne peut pas être confondu avec le bornier 4 points de la carte DS1631.")')
        i += 2; continue
    out.append(l); i += 1
open("make_bom.py", "w", encoding="utf-8").write("\n".join(out))
print("ok")
