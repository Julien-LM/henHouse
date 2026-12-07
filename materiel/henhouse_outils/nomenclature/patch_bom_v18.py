import shutil, re
shutil.copy("make_bom.py", "make_bom_avant_v18.py")
L = open("make_bom.py", encoding="utf-8").read().split("\n")
out, i = [], 0
def rep(l, a, b):
    assert a in l, a
    return l.replace(a, b)
while i < len(L):
    l = L[i]
    if l.startswith('add(S, "Q1-Q4 + Q1-Q2 caméra IR"'):
        out.append(rep(rep(l, '"Q1-Q4 + Q1-Q2 caméra IR"', '"Q1-Q2 moteur + Q10-Q11 passerelle + Q1-Q2 caméra IR"'), '"Moteur + voyants + caméra IR", 6,', '"Moteur + passerelle + caméra IR", 6,'))
        out.append('    "Q1-Q2 (carte moteur) : bobines des relais. Q10-Q11 (passerelle) : voyants. Q1-Q2 (carte IR) : 2 branches de LED infrarouges chacun.", "Marquage « 24 2N2222A H 331 ». Brochage E-B-C validé au testeur hFE : émetteur = broche 1.")')
        i += 2; continue
    if l.startswith('add(S, "R4, R6, R11-R16, R21, R22 + R7-R8 caméra IR"'):
        out.append(rep(rep(l, '"R4, R6, R11-R16, R21, R22 + R7-R8 caméra IR"', '"R4, R6, R11-R16, R21, R22 + R12-R13 passerelle + R7-R8 caméra IR"'), '"Carte + caméra IR", 12,', '"Carte + passerelle + caméra IR", 14,'))
        i += 1; continue
    if l.startswith('add(S, "R20", "Résistance 100 Ω"'):
        out.append(rep(rep(l, 'add(S, "R20",', 'add(S, "R20, R23, R24",'), '"Carte", 1,', '"Carte", 3,'))
        out.append('    "R20 : protection série de la ligne 1-Wire. R23-R24 : protection des sorties voyants du PIC vers le câble RJ45.", "")')
        i += 2; continue
    if l.startswith('add(S, "R5, R8, R9, R17, R18 + R1-R5 façade"'):
        out.append(rep(l, '"R5, R8, R9, R17, R18 + R1-R5 façade"', '"R5, R8, R9 + R10-R11 passerelle + R1-R5 façade"').replace('"Moteur + voyants + façade"', '"Moteur + passerelle + façade"'))
        i += 1; continue
    if l.startswith('add(S, "R30, R31", "Résistance 220 Ω"'):
        out.append(rep(rep(l, 'add(S, "R30, R31",', 'add(S, "R14-R15 passerelle",'), '"Carte voyants"', '"Passerelle"'))
        out.append('    "Limitent le courant des 2 voyants (≈ 13 mA).", "")')
        i += 2; continue
    if l.startswith('S = "Voyants (carte voyants)"'):
        out.append('S = "Voyants (au dos de la passerelle)"'); i += 1; continue
    if l.startswith('add(S, "D10", "LED rouge 5 mm"') or l.startswith('add(S, "D11", "LED jaune 5 mm"'):
        out.append(l.replace('"Carte voyants"', '"Passerelle (dos)"')); i += 1; continue
    if l.startswith('add(S, "J3 passerelle + J1 caméra IR", "Bornier 3 points"'):
        out.append('add(S, "—", "Bornier 3 points", "Pas 2,54 mm", "282834-3", "TE Connectivity", "TerminalBlock_TE_282834-3_1x03_P2.54mm_Horizontal", "Réserve", 0, 1, 10, "Sample (TE validé)", "", None, "Option",')
        out.append('    "Plus utilisé : la passerelle et la carte IR sont reliées par une embase carte à carte.", "Stock gardé en réserve.")')
        out.append('add(S, "J3 passerelle", "Embase carte à carte mâle", "Barrette mâle 1×4, pas 2,54 mm", "Barrette mâle 1×4 (stock)", "Générique", "PinHeader_1x04_P2.54mm_Vertical", "Passerelle", 1, 0, None, "Stock perso", "", None, "Retenu",')
        out.append('    "Vers la carte éclairage IR empilée devant : +5V, GND, IR_CMD (IO2), GND.", "Hauteur des broches à choisir d\'après l\'empilement (hauteur de la caméra).")')
        out.append('add(S, "J1 caméra IR", "Embase carte à carte femelle", "Barrette femelle 1×4, pas 2,54 mm, au dos de la carte IR", "SSW-104-02-G-S", "Samtec", "PinSocket_1x04_P2.54mm_Vertical", "Caméra IR", 1, 0, None, "Stock perso", "", None, "Retenu",')
        out.append('    "Reçoit J3 de la passerelle.", "Même stock que J5 (SSW-104).")')
        i += 2; continue
    if l.startswith('add(S, "J22 + J4 voyants", "Embase Samtec Mini Mate 2×2"') or l.startswith('add(S, "Nappe voyants"'):
        i += 2; continue
    out.append(l); i += 1
open("make_bom.py", "w", encoding="utf-8").write("\n".join(out))
print("ok")
