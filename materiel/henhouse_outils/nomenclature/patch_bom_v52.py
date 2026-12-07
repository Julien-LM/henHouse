import shutil
shutil.copy("make_bom.py", "make_bom_avant_v52.py")
L = open("make_bom.py", encoding="utf-8").read().split("\n")
out, i = [], 0
while i < len(L):
    l = L[i]
    if l.startswith('add(S, "J12", "Connecteur d\'extension"') or l.startswith('add(S, "J15", "Connecteur de la carte façade"') \
       or l.startswith('add(S, "J16", "Sortie I2C de réserve"'):
        i += 2; continue          # barrettes remplacées par des borniers à vis
    if l.startswith('add(S, "J1, J2", "Bornier 2 points"'):
        out.append('add(S, "J1", "Bornier d\'alimentation 2 points", "Pas 5,08 mm, 17,5 A, fils 30 à 12 AWG", "796949-2", "TE Connectivity", "Empreinte 2 points au pas de 5,08 mm (TerminalBlock_Phoenix_MKDS-1,5-2-5.08, compatible)", "Carte", 1, 0, None, "Stock perso", "", None, "Retenu",')
        out.append('    "Entrée 12 V batterie de la carte principale (après le fusible F2).", "Remplace le 282834-2 (fils trop fins). Vérifier sur la pièce le diamètre des broches (perçage prévu 1,3 mm) avant de commander le PCB.")')
        i += 2; continue
    if l.startswith('add(S, "J4 voyants, J8 DS1631", "Bornier 4 points"'):
        out.append(l.replace('add(S, "J4 voyants, J8 DS1631"', 'add(S, "J16 + J4 voyants + J8 DS1631"').replace('"Voyants + DS1631", 2,', '"Principale + voyants + DS1631", 3,'))
        out.append('    "J16 (carte principale) : sortie I2C de réserve. J4 (carte voyants) et J8 (carte DS1631), reliés à J22.1-4 et J22.5-8 de la carte principale.", "")')
        i += 2; continue
    if l.startswith('add(S, "J20-J23 + J10 moteur", "Bornier 10 points"'):
        out.append(l.replace('add(S, "J20-J23 + J10 moteur"', 'add(S, "J12, J15, J20-J23 + J10 moteur"').replace('"Principale + moteur", 5,', '"Principale + moteur", 7,'))
        out.append('    "Principale : J12 (extension, 8 E/S libres), J15 (façade : LCD I2C, 3 boutons, 2 modes), J20 (carte moteur), J21 (fins de course, bouton, sonde DS18B20), J22 (voyants, DS1631), J23 (commandes arrosage / clôture / fontaine, cuve, RA6-RA7). Moteur : J10 (bornier unique).",')
        out.append('    "Nom de chaque borne sérigraphié sur le PCB. Câble moteur : 7 fils, J20.1-7 <-> J10.1-7 ; moteur sur J10.9-10.")')
        i += 3; continue
    out.append(l); i += 1
open("make_bom.py", "w", encoding="utf-8").write("\n".join(out))
print("ok")
