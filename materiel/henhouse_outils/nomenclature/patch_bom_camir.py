import shutil
shutil.copy("make_bom.py", "make_bom_avant_camir.py")
L = open("make_bom.py", encoding="utf-8").read().split("\n")
out, i = [], 0
def rep(l, a, b):
    assert a in l, a
    return l.replace(a, b)
while i < len(L):
    l = L[i]
    if l.startswith('add(S, "Q1-Q4", "Transistor NPN"'):
        out.append(rep(rep(l, '"Q1-Q4"', '"Q1-Q4 + Q1-Q2 caméra IR"'), '"Moteur + voyants", 4,', '"Moteur + voyants + caméra IR", 6,'))
        out.append('    "Q1-Q2 (carte moteur) : bobines des relais. Q3-Q4 (carte voyants) : LED. Q1-Q2 (carte IR) : 2 branches de LED infrarouges chacun (≈ 190 mA).", "Marquage « 24 2N2222A H 331 ». Brochage E-B-C validé au testeur hFE : émetteur = broche 1.")')
        i += 2; continue
    if l.startswith('add(S, "R4, R6, R11-R16, R21, R22", "Résistance 10 kΩ"'):
        out.append(rep(rep(l, '"R4, R6, R11-R16, R21, R22"', '"R4, R6, R11-R16, R21, R22 + R7-R8 caméra IR"'), '"Carte", 10,', '"Carte + caméra IR", 12,'))
        i += 1; continue
    if l.startswith('add(S, "J4, J9", "Bornier 3 points"'):
        out.append(rep(rep(l, 'add(S, "J4, J9", "Bornier 3 points"', 'add(S, "J3 passerelle + J1 caméra IR", "Bornier 3 points"'), '"Réserve", 0, 1, None, "Sample (TE validé)", "", None, "Option",', '"Passerelle + caméra IR", 2, 1, 10, "Sample (TE validé)", "", None, "Retenu",'))
        out.append('    "Liaison passerelle (J3) <-> carte éclairage IR (J1) : +5V, GND, IR_CMD (IO2).", "Stock de 10.")')
        i += 2; continue
    if l.startswith('add(S, "U2 passerelle", "Module Wi-Fi'):
        out.append(l); out.append(L[i + 1])
        out += [
         'add(S, "D1-D8 caméra IR", "LED infrarouge 850 nm", "5 mm, ±22°, 100 mA en continu", "TSHG6400", "Vishay", "LED_D5.0mm (pattes de 8 à 10 mm, inclinées par le bloc optique)", "Caméra IR", 8, 0, 15, "Stock perso", "", None, "Retenu",',
         '    "Éclairage infrarouge de la caméra (850 nm, accordé au capteur OV2640 vision nocturne), invisible pour les poules.", "4 branches de 2 LED en série, 18 Ω par branche, sur le +5V régulé de la passerelle.")',
         'add(S, "R1-R4 caméra IR", "Résistance 18 Ω", "1 %, 0,6 W", "MBB02070C1809FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Caméra IR", 4, 0, None, "Sample (Vishay validé)", "", None, "Retenu",',
         '    "Limitent le courant de chaque branche de 2 LED à ≈ 95 mA (0,16 W dissipés).", "Référence à vérifier dans la gamme MBB 0207.")',
         'add(S, "R5-R6 caméra IR", "Résistance 470 Ω", "1 %, 0,6 W", "MBB02070C4700FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Caméra IR", 2, 0, None, "Sample (Vishay validé)", "", None, "Retenu",',
         '    "Résistances de base des 2N2222 (≈ 5 mA depuis le 3,3 V de l\'ESP32).", "")',
         'add(S, "Caméra", "Module caméra OV2640 vision nocturne", "850 nm, sans filtre IR, nappe DVP 24 broches", "OV2640 vision nocturne (grand angle)", "Générique", "Logé dans le bloc optique imprimé", "Caméra IR", 1, 0, 1, "Stock perso", "", None, "Retenu",',
         '    "Remplace la caméra d\'origine de l\'ESP32-CAM pour voir de nuit avec l\'éclairage 850 nm.", "Diamètre et longueur de l\'objectif, taille du module et longueur de la nappe à mesurer pour le boîtier.")',
         'add(S, "Boîtier caméra", "Boîtier imprimé 3D", "ASA ou PETG noir : boîtier, bloc optique, couvercle, casquette", "boitier_camera_ir.scad", "Impression 3D", "Perso/henhouse_camir/boitier_3d", "Caméra IR", 1, 0, None, "À voir", "", None, "Retenu",',
         '    "Loge la caméra, l\'éclairage IR et la passerelle derrière une seule vitre, avec masque anti-reflets.", "Vitre acrylique ou verre incolore 82 x 40 x 2 mm, mousse noire 0,5 mm, vis M2,5 et M3.")',
        ]
        i += 2; continue
    out.append(l); i += 1
open("make_bom.py", "w", encoding="utf-8").write("\n".join(out))
print("ok")
