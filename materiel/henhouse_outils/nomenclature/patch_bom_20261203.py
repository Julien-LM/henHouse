"""Mise à jour du 03/12/2026 : boîtiers IPD1 et contacts CC79L reçus (câbles sertis maison), pince commandée,
résistances 18 Ω / 470 Ω, boutons 6x6, DIP 2 positions et adaptateur USB-série en stock."""
import shutil
shutil.copy("make_bom.py", "make_bom_avant_20261203.py")
L = open("make_bom.py", encoding="utf-8").read().split("\n")
out, i = [], 0
def rep(l, a, b):
    assert a in l, a
    return l.replace(a, b)
CABLES = [
 'add(S, "Câble moteur (2 bouts)", "Boîtier de câble Samtec Mini Mate 2×4", "Pour câble serti maison, verrou plastique, détrompé", "IPD1-04-D-K", "Samtec", "Câble (hors carte)", "Câblage", 2, 0, 4, "Reçu", "", None, "Retenu",',
 '    "Câble J20 <-> J10 (carte moteur), 30 cm, fil 24 AWG.", "Quantité reçue à vérifier.")',
 'add(S, "Câble DS1631 (2 bouts)", "Boîtier de câble Samtec Mini Mate 1×4", "Pour câble serti maison, verrou plastique, détrompé", "IPD1-04-S-K", "Samtec", "Câble (hors carte)", "Câblage", 2, 0, 4, "Reçu", "", None, "Retenu",',
 '    "Câble J24 <-> J8 (carte DS1631), 50 cm, fil 28 AWG.", "Quantité reçue à vérifier.")',
 'add(S, "Câble façade (2 bouts)", "Boîtier de câble Samtec Mini Mate 2×5", "Pour câble serti maison, verrou plastique, détrompé", "IPD1-05-D-K", "Samtec", "Câble (hors carte)", "Câblage", 2, 0, 4, "Reçu", "", None, "Retenu",',
 '    "Câble J15 <-> J1 (carte façade), 50 cm, fil 28 AWG.", "Quantité reçue à vérifier.")',
 'add(S, "Contacts câble moteur", "Contact à sertir Samtec Mini Mate", "20 à 24 AWG, dorure 0,25 µm", "CC79L-2024-01-L", "Samtec", "Dans IPD1", "Câblage", 16, 0, 50, "Reçu", "", None, "Retenu",',
 '    "8 contacts par bout du câble moteur.", "Quantité reçue à vérifier ; garder une marge pour les essais de sertissage.")',
 'add(S, "Contacts câbles signaux", "Contact à sertir Samtec Mini Mate", "26 à 30 AWG, dorure 0,25 µm", "CC79L-2630-01-L", "Samtec", "Dans IPD1", "Câblage", 28, 0, 120, "Reçu", "", None, "Retenu",',
 '    "Câbles DS1631 (2 x 4) et façade (2 x 10).", "Quantité reçue à vérifier.")',
 'add(S, "Fil des câbles", "Fil multibrin isolant PTFE", "24 AWG (moteur) et 28 AWG (signaux), -60 à +200 °C", "Fil PTFE 24 AWG et 28 AWG", "Générique", "Câble (hors carte)", "Câblage", 1, 0, None, "À voir", "", None, "Retenu",',
 '    "Fil des câbles sertis maison (le Teflon Samtec a été refusé en sample).", "Vérifier que le diamètre de l\'isolant entre dans la languette arrière du contact CC79L.")',
]
while i < len(L):
    l = L[i]
    if l.startswith('add(S, "Nappe moteur"'):
        out += CABLES; i += 2; continue
    if l.startswith('add(S, "Nappe DS1631"') or l.startswith('add(S, "Nappe façade"'):
        i += 2; continue
    if l.startswith('add(S, "SW4", "Bouton tactile sur la carte principale"'):
        out.append(rep(l, '"Carte", 1, 0, None, "À voir"', '"Carte", 1, 0, 1, "Stock perso"')); i += 1; continue
    if l.startswith('add(S, "SW5", "Interrupteur DIP 2 positions (modes)"'):
        out.append(rep(l, '"Carte", 1, 0, None, "À voir"', '"Carte", 1, 0, 1, "Stock perso"')); i += 1; continue
    if l.startswith('add(S, "R1-R4 caméra IR"'):
        out.append(rep(l, '"Caméra IR", 4, 0, None, "Sample (Vishay validé)"', '"Caméra IR", 4, 0, 4, "Stock perso"')); i += 1; continue
    if l.startswith('add(S, "R5-R6 caméra IR"'):
        out.append(rep(l, '"Caméra IR", 2, 0, None, "Sample (Vishay validé)"', '"Caméra IR", 2, 0, 2, "Stock perso"')); i += 1; continue
    if l.startswith('add(S, "—", "Adaptateur USB-série"'):
        out.append('add(S, "—", "Adaptateur USB-série 3,3 V", "Niveaux 3,3 V", "FT232 ou CH340", "FTDI / WCH", "—", "Outillage", 1, 0, 1, "Stock perso", "", None, "Retenu",')
        out.append('    "Première programmation de l\'ESP32-CAM (J2 de la passerelle), et lecture des messages du PIC.", "Ensuite, mises à jour de l\'ESP32 par Wi-Fi (OTA).")')
        out.append('add(S, "—", "Pince à sertir contacts ouverts", "28 à 20 AWG, à cliquet", "Pince à sertir (commandée)", "Générique", "—", "Outillage", 1, 0, None, "Commandée", "", None, "Retenu",')
        out.append('    "Sertissage des contacts CC79L des câbles Samtec Mini Mate.", "Faire quelques essais et tirer sur chaque fil.")')
        i += 2; continue
    out.append(l); i += 1
open("make_bom.py", "w", encoding="utf-8").write("\n".join(out))
print("ok")
