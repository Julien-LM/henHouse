import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter

OUT = sys.argv[1]

# Stock déjà saisi dans l'ancien fichier (colonne M de l'ancienne mise en page),
# indexé par (référence, désignation) pour le reporter.
KEEP = {}
QTY = {}
if len(sys.argv) > 2:
    import openpyxl
    old = openpyxl.load_workbook(sys.argv[2])["Nomenclature"]
    hdr = [c.value for c in old[4]]
    ci = {h: i for i, h in enumerate(hdr)}
    for row in old.iter_rows(min_row=5, values_only=True):
        if row[0] is None:
            continue
        key = (row[ci["Référence retenue"]], row[ci["Désignation"]])
        KEEP[key] = row[ci["Stock local"]]
        q = row[ci["Qté requise"]] if "Qté par carte" not in ci else row[ci["Qté par carte"]]
        QTY[key] = q

# (section, repères, désignation, valeur, réf, fabricant, boîtier, emplacement,
#  qté/carte, (inutilisé), stock, appro, code RS, prix, décision, rôle, remarques)
P = []
def add(*a): P.append(a)

S = "Microcontrôleur"
add(S, "U1", "Microcontrôleur", "8 bits, 128 Ko Flash, 5 V, oscillateur interne 64 MHz", "PIC18F47Q43-I/P", "Microchip", "DIP-40 (Package_DIP:DIP-40_W15.24mm)", "Carte", 1, 0, None, "Sample (Microchip validé)", "", None, "Retenu",
    "Cerveau de la porte : lit l'horloge, les fins de course, le bouton et les mesures, puis pilote les relais et les voyants.", "Remplace l'Arduino UNO du schéma 4.1.")
add(S, "XU1", "Support de circuit intégré", "40 broches, pas 2,54 mm, 600 mil", "ICA-640-SGT (proposé)", "Samtec", "Package_DIP:DIP-40_W15.24mm_Socket (empreinte de U1)", "Carte", 1, 0, 10, "Reçu", "", None, "Retenu",
    "Permet de retirer le PIC sans dessouder (remplacement, programmation hors carte).", "10 supports DIP-40 reçus le 20/11/2026. Vérifier qu'ils sont bien en 600 mil (rangées à 15,24 mm).")
add(S, "XU4 + XU3, XD6 moteur + XU5 DS1631 + XU3 passerelle", "Support de circuit intégré", "8 broches, pas 2,54 mm, 300 mil", "Support DIP-8 (stock)", "—", "Package_DIP:DIP-8_W7.62mm_Socket (empreintes de U3, U4, U5, D6)", "Toutes cartes", 5, 0, 10, "Stock perso", "", None, "Retenu",
    "Supports de U4 (MAX488, carte principale), U3 (MAX417) et D6 (UC3610N, carte moteur), U5 (DS1631, carte DS1631) et U3 (MAX3488, passerelle).", "Permet de remplacer la MAX488, la plus exposée (câble long).")
add(S, "J6", "Connecteur de programmation ICSP", "Barrette mâle 1×6, pas 2,54 mm", "Barrette mâle 1×6 (stock)", "Générique", "PinHeader_1x06_P2.54mm_Vertical", "Carte", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Branche le MPLAB Snap / PICkit pour programmer et déboguer le PIC sur la carte.", "")
add(S, "U2", "Extension d'entrées/sorties I2C", "16 E/S, adresse 0x20", "MCP23017-E/SP", "Microchip", "DIP-28 étroit", "Carte", 0, 0, None, "Sample (Microchip validé)", "", None, "Option",
    "Ajoute 16 entrées/sorties sur le bus I2C pour des usages futurs.", "Plus indispensable avec les 36 E/S du PIC18F47Q43. Passer la quantité à 1 si retenu.")

S = "Horloge"
add(S, "Sur J5", "Module horloge temps réel", "DS3231, pile de sauvegarde, pull-up I2C 4,7k intégrées", "HW-084 (DS3231)", "Module générique", "Enfiché sur J5", "Carte", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Donne l'heure exacte même hors tension, pour ouvrir et fermer la porte aux bons horaires.", "Module existant du projet. Ses pull-up servent à tout le bus I2C. Retirer sa LED d'alimentation (≈ 1-3 mA permanents).")
add(S, "J5", "Connecteur femelle pour le module horloge", "1×4, pas 2,54 mm, contacts dorés", "SSW-104-02-G-S", "Samtec", "PinSocket_1x04_P2.54mm_Vertical", "Carte", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Reçoit le module HW-084 enfiché.", "Une barrette SSW-110-02-G-S (10 broches) est en stock : elle se recoupe en 4 broches.")

S = "Alimentation"
add(S, "U2", "Régulateur 5 V à découpage", "Entrée 6,5 à 36 V, sortie 5 V 0,5 A, rendement jusqu'à 92 %, courant à vide 1 mA", "R-78K5.0-0.5", "Recom", "SIP-3, pas 2,54 mm (1 = +VIN, 2 = GND, 3 = +VOUT), 11,5 × 7,55 × 10,2 mm", "Carte", 1, 0, 3, "Stock perso", "", None, "Retenu",
    "Fabrique le 5 V de la logique (PIC, ampli, RS-485) à partir de la batterie 12 V.",
    "Remplace le MCP1702 (entrée limitée à 13,2 V). Tient les 28 V écrêtés par la TVS d'entrée. Aucun condensateur externe obligatoire ; la datasheet conseille 27 µF électrolytique en entrée au-delà de 18 V (C_IN suffit).")
add(S, "C_REG", "Condensateur céramique", "1 µF, 50 V, X7R, ±10 %, pas 2,5 mm, taille 20 (5,0 × 5,0 × 3,2 mm)", "K105K20X7RF53L2", "Vishay", "Radiale, pas 2,5 mm, corps 5,0 × 3,2 mm", "Carte", 0, 0, None, "Sample (Vishay validé)", "", None, "Écarté",
    "Stabilise l'entrée et la sortie du régulateur MCP1702 (exigé par sa datasheet).",
    "Seule taille disponible en 1 µF X7R 50 V (datasheet série K, doc. 45171). Variantes : K105M20X7RF53L2 (±20 %), K105K20X7RF53H5 (pas 5 mm).")
add(S, "C1 + C20 moteur + C1 passerelle", "Condensateur électrolytique", "100 µF, 35 V, ±20 %, 105 °C, Ø 6,3 × 11 mm, série 142 RHS", "MAL214250101E3", "Vishay", "CP_Radial_D6.3mm_P2.50mm", "Principale + moteur + passerelle", 3, 0, 10, "Reçu", "", None, "Retenu",
    "Réserve d'énergie sur l'entrée 12 V (C1) et au plus près des relais et du moteur (C20, carte moteur).",
    "C12 du schéma 4.1. Forme CA (pattes longues), pas 2,5 mm. 35 V : supporte les 27,7 V écrêtés par la TVS D6. Couvre les 27 µF conseillés par Recom en entrée.")
add(S, "C2 + C2 passerelle + C2 façade", "Condensateur électrolytique", "47 µF, 25 V, ±20 %, 105 °C, Ø 5 × 11 mm, série 142 RHS", "MAL214256479E3", "Vishay", "CP_Radial_D5.0mm_P2.00mm", "Principale + passerelle + façade", 3, 0, 10, "Reçu", "", None, "Retenu",
    "Réserve d'énergie sur le 5 V.",
    "C5 du schéma 4.1. Forme CA (pattes longues), pas 2,0 mm. 25 V, largement assez pour le rail 5 V.")
add(S, "D1-D3", "Diode Schottky", "40 V, 1 A", "1N5819", "onsemi / Vishay", "DO-41 (D_DO-41_SOD81_P10.16mm_Horizontal)", "Principale + moteur", 3, 0, None, "Stock perso", "", None, "Retenu",
    "D1 (carte principale) : isole la logique (Recom, bobines des relais) d'une inversion de polarité. D2-D3 (carte moteur) : diodes de roue libre des bobines des 2 relais.",
    "En stock : quantité à renseigner. Remplace les 1N4148/1N4448 (pas de sample traversant chez Vishay).")
add(S, "—", "Diode de signal", "100 V, 200 mA, rapide", "1N4148", "—", "DO-35", "Réserve", 0, 0, 10, "Reçu", "", None, "Option",
    "Réserve : 10 reçues le 20/11/2026 (marquage A0G).", "Non utilisée dans les cartes actuelles (les 1N5819 assurent la roue libre des relais).")
add(S, "F1", "Fusible réarmable", "0,5 A", "MF-RHT050", "Bourns", "Fuse_Bourns_MF-RHT050", "Carte", 0, 0, None, "", "", None, "Écarté",
    "Ancienne protection de la carte.", "« À supprimer » d'après le classeur des fabricants.")

S = "Commande moteur"
add(S, "K1-K2", "Relais de signal Axicom IM (IM06DTS)", "Bobine 12 V 140 mW (≈ 12 mA), polarisée monostable, 2 inverseurs, 5 A", "3-1462039-8", "TE Connectivity (Axicom)", "Relay_DPDT_AXICOM_IMSeries_Pitch5.08mm", "Carte moteur", 2, 0, None, "Stock perso", "", None, "Retenu",
    "Les deux relais forment un inverseur de sens : l'un fait monter la porte, l'autre la fait descendre (carte moteur).",
    "Remplace le RT314012 : suffisant pour le JGA25-370 (blocage ≈ 1,3 A) et 3 fois moins gourmand. ATTENTION : bobine polarisée, respecter + et − (et garder la diode 1N5819). Utiliser un inverseur par relais ou les deux en parallèle. Stock à renseigner.")
add(S, "Q1-Q2 moteur + Q10-Q11 passerelle + Q1-Q2 caméra IR", "Transistor NPN", "40 V, 600 mA", "2N2222", "Générique (stock)", "TO-92_Inline_Wide (pattes écartées au pas de 2,54 mm)", "Moteur + passerelle + caméra IR", 6, 0, 30, "Stock perso", "", None, "Retenu",
    "Q1-Q2 (carte moteur) : bobines des relais. Q10-Q11 (passerelle) : voyants. Q1-Q2 (carte IR) : 2 branches de LED infrarouges chacun.", "Marquage « 24 2N2222A H 331 ». Brochage E-B-C validé au testeur hFE : émetteur = broche 1.")
add(S, "D6", "Double pont de diodes Schottky", "8 diodes, 50 V, 3 A crête", "UC3610N", "Texas Instruments", "DIP-8 sur support", "Carte moteur", 1, 0, 4, "Stock perso", "", None, "Retenu",
    "Écrête les surtensions du moteur à l'ouverture des relais (un pont = 4 diodes vers +12 V et GND).", "Un seul pont suffit : le JGA25-370 bloque vers 1,3 A (3 A crête par diode). Le 2e pont peut rester libre ou être mis en parallèle par sécurité.")
add(S, "R1", "Résistance de mesure de courant", "0,1 Ω, 5 %, 3 W, bobinée cimentée, Ø 4,8 × 13 mm", "AC03000001007JAC00", "Vishay", "R_Axial_DIN0516 (pas 20,32 mm, couchée)", "Carte moteur", 1, 0, None, "Reçu", "782-925", 0.511, "Retenu",
    "Convertit le courant du moteur en petite tension pour détecter un blocage ou un obstacle.", "5 % compensé par un étalonnage logiciel unique. Vendue par sachet de 10.")
add(S, "U3", "Double amplificateur opérationnel", "Rail-à-rail, 1,2 µA par ampli, 150 kHz, stable pour un gain >= 10", "MAX417EPA", "Analog Devices (Maxim)", "DIP-8 sur support", "Carte moteur", 1, 0, 3, "Stock perso", "", None, "Retenu",
    "Amplifie la tension de la résistance de mesure pour l'entrée analogique du PIC.", "Remplace le MCP6002 (≈ 0,2 mA gagnés au repos). Gain 11 par 100k / 10k. 2e ampli : + à la masse, - au +5V. Brochage standard validé. Placé à côté du shunt : seul I_MOT amplifié passe dans le câble.")
add(S, "D5", "Diode TVS bidirectionnelle", "1 500 W, tension de veille 17,1 V, écrêtage 27,7 V, fuite 1 µA max", "1.5KE20CA", "Taiwan Semiconductor", "DO-201 axiale (Ø ~5,3 mm)", "Carte moteur", 1, 0, 5, "Reçu", "", None, "Retenu",
    "Absorbe aux bornes du moteur les pics que les diodes n'arrêtent pas (clôture électrique proche).", "5 reçues le 20/11/2026 (sample Taiwan Semiconductor).")
add(S, "D4 + D1 passerelle", "Diode TVS unidirectionnelle", "1 500 W, tension de veille 17,1 V, écrêtage 27,7 V, fuite 1 µA max", "1.5KE20A", "Taiwan Semiconductor", "DO-201 axiale (Ø ~5,3 mm)", "Carte + passerelle", 2, 0, None, "Sample (Taiwan Semiconductor)", "", None, "Retenu",
    "Protège l'entrée 12 V (et le régulateur 5 V) des surtensions venant du panneau solaire et des longs fils.", "Placée juste après le fusible F2. Secours : P6KE20A (600 W, DO-15). Sample demandé.")

S = "Liaison RS-485"
add(S, "U4", "Émetteur-récepteur RS-485", "5 V, full duplex, -40 à +85 °C", "MAX488EPA+", "Analog Devices (Maxim)", "DIP-8", "Carte", 1, 0, None, "Sample (Analog Devices probable)", "", None, "Retenu",
    "Fait dialoguer la carte avec la passerelle Wi-Fi ESP32 sur un câble long.", "3 en stock. Côté ESP32 (3,3 V) : MAX3488APE+.")
add(S, "U3 passerelle", "Émetteur-récepteur RS-485 3,3 V", "Full duplex, côté passerelle ESP32", "MAX3488APE+", "Analog Devices (Maxim)", "DIP-8 sur support", "Passerelle", 1, 0, 3, "Stock perso", "", None, "Retenu",
    "Interface RS-485 de la passerelle ESP32 (3,3 V), à l'autre bout du câble RJ45.", "Carte passerelle (projet henhouse_passerelle). RO -> IO13, DI <- IO14 de l'ESP32-CAM.")
add(S, "J7 + J1 passerelle", "Prise RJ45", "8 contacts, blindée, Cat 5e, coudée, traversante, verrou en bas, -40 à +85 °C", "5406299-1", "TE Connectivity", "Selon dessin TE 5406299 (RJ45 coudée blindée, traversante)", "Carte + passerelle", 2, 0, 10, "Sample (TE validé)", "", None, "Retenu",
    "Connecte le câble réseau qui porte la liaison RS-485.",
    "Reçues aussi : 1-406507-4 ×10 (Cat 5, traversante, verrou en haut), 106066-2 ×5 (Cat 3, traversante, profil bas, verrou en bas), 1955491-1 ×5 (Cat 3, contacts CMS, verrou en haut). Blindage à relier au GND. Empreinte KiCad henhouse:RJ45_TE_5406299-1_Horizontal relevée sur le CVM TE (DXF).")
add(S, "JP1", "Barrette 1×2 + cavalier", "Pas 2,54 mm, dorée", "TSW-102-07-G-S + SNT-100-BK-G", "Samtec", "PinHeader_1x02_P2.54mm_Vertical", "Carte", 0, 0, None, "Sample", "", None, "À confirmer",
    "Met en service la terminaison 120 Ω (R10) de la liaison RS-485.", "Cavalier en place si la carte est en bout de ligne.")

S = "Entrées et mesures"
add(S, "SW1-SW2", "Interrupteur de fin de course", "Contact NC", "Existant", "—", "Déporté (bornier)", "Déporté", 2, 0, None, "Stock perso", "", None, "Retenu",
    "Indiquent au PIC que la porte est en butée haute ou basse. En NC, un fil coupé est vu comme une butée.", "")
add(S, "SW3", "Bouton poussoir", "Contact NO", "Existant", "—", "Déporté (bornier)", "Déporté", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Permet d'ouvrir ou fermer la porte à la main.", "")
add(S, "SW4", "Bouton tactile sur la carte principale", "6 x 6 mm, traversant", "Bouton tactile 6x6 mm traversant", "TE (Alcoswitch FSM) ou équivalent", "Button_Switch_THT:SW_PUSH_6mm", "Carte", 1, 0, 1, "Stock perso", "", None, "Retenu",
    "Commande d'ouverture / fermeture depuis la carte (RA7), libre pour d'autres fonctions plus tard.", "Vers la masse, tirage interne du PIC. Référence exacte à choisir selon ton stock.")
add(S, "SW5", "Interrupteur DIP 2 positions (modes)", "Traversant, pas de 2,54 mm, rangées à 7,62 mm", "Interrupteur DIP 2 positions traversant", "À choisir", "Button_Switch_THT:SW_DIP_SPSTx02_Slide_9.78x7.26mm_W7.62mm_P2.54mm", "Carte", 1, 0, 1, "Stock perso", "", None, "Retenu",
    "MODE1 (RC1) et MODE2 (RC2) : 4 modes de fonctionnement, réglés sur la carte principale.", "Déplacé de la carte façade vers la carte principale le 01/12/2026. Vers la masse, tirages internes du PIC.")
add(S, "U5", "Capteur de température I2C", "±0,5 °C (0 à +70 °C), -55 à +125 °C, adresse 0x48", "DS1631+", "Analog Devices (Maxim)", "DIP-8 sur support", "Carte DS1631", 1, 0, 2, "Stock perso", "", None, "Retenu",
    "Mesure la température du boîtier, à 20 cm de la carte, sur le bus I2C partagé avec le DS3231 (bornier J8).", "A0-A2 à la masse. Découplage C15 (100 nF) sur la petite carte. Boîtier DIP-8 (confirmé), sur support.")
add(S, "U6", "Sonde de température 1-Wire", "±0,5 °C (-10 à +85 °C), -55 à +125 °C, alimentation externe", "DS18B20+", "Analog Devices (Maxim)", "TO-92 (sonde étanche à monter)", "Déporté", 1, 0, 2, "Stock perso", "", None, "Retenu",
    "Mesure la température extérieure, au bout d'un câble 3 fils (bornier J9).", "À monter en sonde : câble 3 fils, gaine thermo, silicone ou tube inox.")
add(S, "TH1", "Thermistance CTN", "10 kΩ, 5 %", "NTCLE100E3103JB0", "Vishay", "Radiale", "Déporté", 0, 0, None, "Achat RS", "754-6645", 0.448, "Option",
    "Mesure la température (par exemple pour ne pas ouvrir par grand froid).", "Capteur de température encore à l'étude (DS18B20, AD592, LMT01). Passer à 1 si retenue.")
add(S, "PH1", "Phototransistor de lumière ambiante", "Lumière visible, 5 mm", "TEPT5600", "Vishay", "LED_D5.0mm", "Déporté", 0, 0, None, "Achat RS", "700-0779", 0.464, "Option",
    "Détecte le jour et la nuit pour suivre l'heure réelle du coucher des poules.", "Passer à 1 si retenu.")

S = "Résistances (MBB 0207 Vishay, 1 %)"
add(S, "R4, R6, R11-R16, R21, R22 + R12-R13 passerelle + R7-R8 caméra IR", "Résistance 10 kΩ", "1 %, 0,6 W", "MBB02070C1002FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Carte + passerelle + caméra IR", 14, 2, None, "Achat RS", "477-8246", 0.114, "Retenu",
    "Carte principale : R4 (pull-up du MCLR), R11-R16 (tirage et filtre des 3 entrées), R21-R22 (trop-plein de cuve). Carte moteur : R6 (gain de l'ampli de courant).", "")
add(S, "R19, R25", "Résistance 4,7 kΩ", "1 %, 0,6 W", "MBB02070C4701FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Carte", 2, 1, None, "Sample (Vishay validé)", "", None, "Retenu",
    "R19 : tirage de la ligne 1-Wire (DS18B20). R25 : protection et filtre de l'entrée I_MOT (RA0).", "")
add(S, "R20, R23, R24", "Résistance 100 Ω", "1 %, 0,6 W", "MBB02070C1000FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Carte", 3, 0, None, "Sample (Vishay validé)", "", None, "Retenu",
    "R20 : protection série de la ligne 1-Wire. R23-R24 : protection des sorties voyants du PIC vers le câble RJ45.", "")
add(S, "R5, R8, R9 + R10-R11 passerelle + R1-R5 façade", "Résistance 1 kΩ", "1 %, 0,6 W", "MBB02070C1001FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Moteur + passerelle + façade", 10, 1, None, "Sample (Vishay validé)", "", None, "Retenu",
    "Carte moteur : R5 (filtre de mesure), R8-R9 (bases des transistors des relais). Carte voyants : R17-R18 (bases des transistors des LED).", "")
add(S, "R14-R15 passerelle", "Résistance 220 Ω", "1 %, 0,6 W", "MBB02070C2200FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Passerelle", 2, 1, None, "Sample (Vishay validé)", "", None, "Retenu",
    "Limitent le courant des 2 voyants (≈ 13 mA).", "")
add(S, "R2", "Résistance 300 kΩ", "1 %, 0,6 W", "MBB02070C3003FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Carte", 1, 0, None, "Sample (Vishay validé)", "", None, "Retenu",
    "Haut du diviseur de mesure de la tension batterie (VBAT / 4).", "300k / 100k au lieu de 30k / 10k : ≈ 36 µA au lieu de 0,36 mA.")
add(S, "R3, R7", "Résistance 100 kΩ", "1 %, 0,6 W", "MBB02070C1003FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Carte", 2, 0, None, "Sample (Vishay validé)", "", None, "Retenu",
    "R3 (carte principale) : bas du diviseur de tension batterie. R7 (carte moteur) : contre-réaction de l'ampli (gain 11).", "")
add(S, "R10", "Résistance 120 Ω", "1 %, 0,6 W", "MBB02070C1200FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Carte", 0, 1, None, "Sample (Vishay validé)", "", None, "Retenu",
    "Terminaison de la ligne RS-485 (évite les réflexions sur le câble).", "")

S = "Condensateurs"
add(S, "C3-C17, C21 + C3, C4 passerelle + C1 façade", "Condensateur céramique 100 nF", "50 V, X7R, ±10 %, pas 2,5 mm", "K104K15X7RF53L2", "Vishay", "C_Disc_D5.0mm_W2.5mm_P2.50mm", "Toutes cartes", 19, 2, None, "Reçu", "181-6552", 0.10, "Retenu",
    "Découplage des circuits intégrés (PIC ×2, ampli, RS-485), filtres RC des entrées et des mesures, antiparasite aux bornes du moteur.", "Principale : C3-C6, C10-C14, C16 (10). Moteur : C7-C9, C21 (4). DS1631 : C15. Passerelle : C3, C4.")

S = "Voyants (au dos de la passerelle)"
add(S, "D10", "LED rouge 5 mm", "Haute luminosité", "TLCR6800", "Vishay", "LED_D5.0mm", "Passerelle (dos)", 1, 1, None, "À voir", "", None, "Retenu",
    "Voyant d'erreur (porte bloquée, défaut).", "Remplace la TLHR5400. R30 = 220 Ω (≈ 13 mA) : augmenter si trop lumineuse.")
add(S, "D11", "LED jaune 5 mm", "Haute luminosité", "TLCY6800", "Vishay", "LED_D5.0mm", "Passerelle (dos)", 1, 1, None, "À voir", "", None, "Retenu",
    "Voyant d'avertissement (batterie faible, par exemple).", "Remplace la TLHY5400. R31 = 220 Ω (≈ 13 mA) : augmenter si trop lumineuse.")

S = "Connectique"
add(S, "J1", "Bornier d'alimentation 2 points", "Pas 5,08 mm, 17,5 A, fils 30 à 12 AWG", "796949-2", "TE Connectivity", "Empreinte 2 points au pas de 5,08 mm (TerminalBlock_Phoenix_MKDS-1,5-2-5.08, compatible)", "Carte", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Entrée 12 V batterie de la carte principale (après le fusible F2).", "Remplace le 282834-2 (fils trop fins). Vérifier sur la pièce le diamètre des broches (perçage prévu 1,3 mm) avant de commander le PCB.")
add(S, "—", "Bornier 3 points", "Pas 2,54 mm", "282834-3", "TE Connectivity", "TerminalBlock_TE_282834-3_1x03_P2.54mm_Horizontal", "Réserve", 0, 1, 10, "Sample (TE validé)", "", None, "Option",
    "Plus utilisé : la passerelle et la carte IR sont reliées par une embase carte à carte.", "Stock gardé en réserve.")
add(S, "J3 passerelle", "Embase carte à carte mâle", "Barrette mâle 1×4, pas 2,54 mm", "Barrette mâle 1×4 (stock)", "Générique", "PinHeader_1x04_P2.54mm_Vertical", "Passerelle", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Vers la carte éclairage IR empilée devant : +5V, GND, IR_CMD (IO2), GND.", "Hauteur des broches à choisir d'après l'empilement (hauteur de la caméra).")
add(S, "J1 caméra IR", "Embase carte à carte femelle", "Barrette femelle 1×4, pas 2,54 mm, au dos de la carte IR", "SSW-104-02-G-S", "Samtec", "PinSocket_1x04_P2.54mm_Vertical", "Caméra IR", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Reçoit J3 de la passerelle.", "Même stock que J5 (SSW-104).")
add(S, "J16", "Bornier 4 points", "Pas 2,54 mm", "282834-4", "TE Connectivity", "TerminalBlock_TE_282834-4_1x04_P2.54mm_Horizontal", "Carte", 1, 1, None, "Sample (TE validé)", "", None, "Retenu",
    "J16 (carte principale) : sortie I2C de réserve.", "Les cartes voyants et DS1631 passent en embases Samtec.")
add(S, "J12, J21, J23 + J3 façade", "Bornier 10 points", "Pas 2,54 mm", "1-282834-0", "TE Connectivity", "TerminalBlock_TE_1-282834-0_1x10_P2.54mm_Horizontal", "Principale + façade", 4, 0, None, "Sample (TE validé)", "", None, "Retenu",
    "J12 (extension, 6 E/S libres), J21 (fins de course, bouton, sonde DS18B20), J23 (commandes arrosage / clôture / fontaine, cuve, RA6-RA7).",
    "Nom de chaque borne sérigraphié sur le PCB. Les liaisons entre cartes (J15, J20, J22, J24) passent en Samtec Mini Mate.")
add(S, "J2 moteur", "Bornier 2 points", "Pas 2,54 mm", "282834-2", "TE Connectivity", "TerminalBlock_TE_282834-2_1x02_P2.54mm_Horizontal", "Carte moteur", 1, 0, 10, "Sample (TE validé)", "", None, "Retenu",
    "J2 (carte moteur) : fils du moteur (MOT_A, MOT_B).", "Courant moteur 1,2 A au blocage, fusible F2 2 A T.")
add(S, "J20 + J10 moteur", "Embase Samtec Mini Mate 2×4", "Double rangée, droite, traversante, carénée, verrouillée, pas 2,54 mm, 3,9 A en 24 AWG", "IPL1-104-01-L-D-K", "Samtec", "henhouse_ipl1 (plan Samtec IPL1-01 rév. E : pas 2,54, perçage 1,02 mm)", "Principale + moteur", 2, 0, None, "Sample (Samtec)", "", None, "Retenu",
    "Liaison carte principale <-> carte moteur (+12V, GND, VLOG, +5V, MONTEE, DESCENTE, I_MOT, GND). 2×4 : taille standard Samtec (7 ne l'est pas).", "Mate avec les nappes Samtec MMSS / MMSD (option -D, connecteur aux 2 bouts).")
add(S, "J24 + J8 DS1631", "Embase Samtec Mini Mate 1×4", "Droite, traversante, carénée, verrouillée, pas 2,54 mm", "IPL1-104-01-L-S-K", "Samtec", "henhouse_ipl1 (plan Samtec IPL1-01 rév. E : pas 2,54, perçage 1,02 mm)", "Principale + DS1631", 2, 0, None, "Sample (Samtec)", "", None, "Retenu",
    "Liaison carte principale <-> carte DS1631 (+5V, SDA, SCL, GND).", "Mate avec les nappes Samtec MMSS / MMSD (option -D, connecteur aux 2 bouts).")
add(S, "J15 + carte façade", "Embase Samtec Mini Mate 2×5", "Double rangée, droite, traversante, carénée, verrouillée, pas 2,54 mm", "IPL1-105-01-L-D-K", "Samtec", "henhouse_ipl1 (plan Samtec IPL1-01 rév. E : pas 2,54, perçage 1,02 mm)", "Principale + façade", 2, 0, None, "Sample (Samtec)", "", None, "Retenu",
    "Liaison carte principale <-> carte façade (+5V, GND, SDA, SCL, 5 boutons de navigation, GND).", "Mate avec les nappes Samtec MMSS / MMSD (option -D, connecteur aux 2 bouts).")
add(S, "Câble moteur (2 bouts)", "Boîtier de câble Samtec Mini Mate 2×4", "Pour câble serti maison, verrou plastique, détrompé", "IPD1-04-D-K", "Samtec", "Câble (hors carte)", "Câblage", 2, 0, 4, "Reçu", "", None, "Retenu",
    "Câble J20 <-> J10 (carte moteur), 30 cm, fil 24 AWG.", "Quantité reçue à vérifier.")
add(S, "Câble DS1631 (2 bouts)", "Boîtier de câble Samtec Mini Mate 1×4", "Pour câble serti maison, verrou plastique, détrompé", "IPD1-04-S-K", "Samtec", "Câble (hors carte)", "Câblage", 2, 0, 4, "Reçu", "", None, "Retenu",
    "Câble J24 <-> J8 (carte DS1631), 50 cm, fil 28 AWG.", "Quantité reçue à vérifier.")
add(S, "Câble façade (2 bouts)", "Boîtier de câble Samtec Mini Mate 2×5", "Pour câble serti maison, verrou plastique, détrompé", "IPD1-05-D-K", "Samtec", "Câble (hors carte)", "Câblage", 2, 0, 4, "Reçu", "", None, "Retenu",
    "Câble J15 <-> J1 (carte façade), 50 cm, fil 28 AWG.", "Quantité reçue à vérifier.")
add(S, "Contacts câble moteur", "Contact à sertir Samtec Mini Mate", "20 à 24 AWG, dorure 0,25 µm", "CC79L-2024-01-L", "Samtec", "Dans IPD1", "Câblage", 16, 0, 50, "Reçu", "", None, "Retenu",
    "8 contacts par bout du câble moteur.", "Quantité reçue à vérifier ; garder une marge pour les essais de sertissage.")
add(S, "Contacts câbles signaux", "Contact à sertir Samtec Mini Mate", "26 à 30 AWG, dorure 0,25 µm", "CC79L-2630-01-L", "Samtec", "Dans IPD1", "Câblage", 28, 0, 120, "Reçu", "", None, "Retenu",
    "Câbles DS1631 (2 x 4) et façade (2 x 10).", "Quantité reçue à vérifier.")
add(S, "Fil des câbles", "Fil multibrin isolant PTFE", "24 AWG (moteur) et 28 AWG (signaux), -60 à +200 °C", "Fil PTFE 24 AWG et 28 AWG", "Générique", "Câble (hors carte)", "Câblage", 1, 0, None, "À voir", "", None, "Retenu",
    "Fil des câbles sertis maison (le Teflon Samtec a été refusé en sample).", "Vérifier que le diamètre de l'isolant entre dans la languette arrière du contact CC79L.")
add(S, "—", "Bornier 5 points", "Pas 2,54 mm", "282834-5", "TE Connectivity", "TerminalBlock_TE_282834-5_1x05_P2.54mm_Horizontal", "Carte", 0, 0, None, "Sample (TE validé)", "", None, "Retenu",
    "Réserves +5 V et GND pour les éléments déportés.", "")
add(S, "TP1-TP2", "Point de test rouge", "", "5000", "Keystone Electronics", "TestPoint_Keystone_5000-5004_Miniature", "Carte", 0, 0, None, "", "", None, "Écarté",
    "Points de mesure +12 V et +5 V (carte principale).", "Remplacé par une pastille nue sur le PCB (TestPoint_THTPad_D2.0mm) : rien à souder.")
add(S, "TP3-TP4", "Point de test noir", "", "5001", "Keystone Electronics", "TestPoint_Keystone_5000-5004_Miniature", "Principale + moteur", 0, 0, None, "", "", None, "Écarté",
    "Points de mesure GND (pointe noire du multimètre).", "Remplacé par une pastille nue sur le PCB (TestPoint_THTPad_D2.0mm) : rien à souder.")
add(S, "TP5-TP7", "Point de test blanc", "", "5002", "Keystone Electronics", "TestPoint_Keystone_5000-5004_Miniature", "Principale + moteur", 0, 0, None, "", "", None, "Écarté",
    "Principale : TP5 (I_MOT), TP6 (VBAT). Moteur : TP1 (MOT_LOW), TP2 (I_MOT).", "Remplacé par une pastille nue sur le PCB (TestPoint_THTPad_D2.0mm) : rien à souder.")

S = "Énergie et éléments déportés"
add(S, "BT1", "Batterie plomb", "12 V", "Existante", "—", "—", "Déporté", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Stocke l'énergie du panneau solaire pour faire fonctionner la porte la nuit.", "")
add(S, "PV1", "Panneau solaire", "", "Existant", "—", "—", "Déporté", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Recharge la batterie.", "")
add(S, "U7", "Régulateur de charge solaire", "", "Existant", "—", "—", "Déporté", 1, 0, None, "Stock perso", "", None, "Retenu",
    "Gère la charge de la batterie par le panneau.", "")
add(S, "F2", "Fusible + porte-fusible", "5 × 20 mm, 2 A temporisé (T)", "Fusible 5×20 T2A + porte-fusible 5×20", "—", "Porte-fusible 5×20 mm (hors carte)", "Déporté", 1, 1, None, "Stock perso", "", None, "Retenu",
    "Protège le câblage. Avec D4, protège aussi contre l'inversion de la batterie (D4 conduit, F2 fond).", "Seule protection contre l'inversion retenue (validée). Le JGA25-370 bloque à 1,2 A (mesuré).")
add(S, "M1", "Motoréducteur à courant continu", "12 V, à vide ≈ 50-60 mA, nominal ≈ 0,35-0,45 A, blocage 1,2 A (mesuré)", "JGA25-370", "Générique", "Déporté (bornier)", "Déporté", 1, 0, 1, "Stock perso", "", None, "Retenu",
    "Monte et descend la porte (relié à J2 de la carte moteur).", "Courant de blocage mesuré : 1,2 A. Un seul pont de la UC3610N suffit ; fusible 2 A T.")
add(S, "U2 passerelle", "Module Wi-Fi + caméra", "ESP32, 4 Mo Flash, PSRAM, OV2640", "ESP32-CAM (AI-Thinker)", "Ai-Thinker", "Enfiché sur 2 barrettes femelles 1×8 (passerelle:ESP32-CAM_Socket)", "Passerelle", 1, 0, 1, "Stock perso", "", None, "Retenu",
    "Relie la porte à Home Assistant (ESPHome) par Wi-Fi, et à la carte du poulailler par RS-485.", "Veille Wi-Fi « high » par défaut, mode réactif 5 min sur demande. IO13/IO14 = UART RS-485. Caméra éteinte (IO32) hors usage.")
add(S, "D1-D8 caméra IR", "LED infrarouge 850 nm", "5 mm, ±22°, 100 mA en continu", "TSHG6400", "Vishay", "LED_D5.0mm (pattes de 8 à 10 mm, inclinées par le bloc optique)", "Caméra IR", 8, 0, 15, "Stock perso", "", None, "Retenu",
    "Éclairage infrarouge de la caméra (850 nm, accordé au capteur OV2640 vision nocturne), invisible pour les poules.", "4 branches de 2 LED en série, 18 Ω par branche, sur le +5V régulé de la passerelle.")
add(S, "R1-R4 caméra IR", "Résistance 18 Ω", "1 %, 0,6 W", "MBB02070C1809FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Caméra IR", 4, 0, 4, "Stock perso", "", None, "Retenu",
    "Limitent le courant de chaque branche de 2 LED à ≈ 95 mA (0,16 W dissipés).", "Référence à vérifier dans la gamme MBB 0207.")
add(S, "R5-R6 caméra IR", "Résistance 470 Ω", "1 %, 0,6 W", "MBB02070C4700FCT00", "Vishay", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal", "Caméra IR", 2, 0, 2, "Stock perso", "", None, "Retenu",
    "Résistances de base des 2N2222 (≈ 5 mA depuis le 3,3 V de l'ESP32).", "")
add(S, "Caméra", "Module caméra OV2640 vision nocturne", "850 nm, sans filtre IR, nappe DVP 24 broches", "OV2640 vision nocturne (grand angle)", "Générique", "Logé dans le bloc optique imprimé", "Caméra IR", 1, 0, 1, "Stock perso", "", None, "Retenu",
    "Remplace la caméra d'origine de l'ESP32-CAM pour voir de nuit avec l'éclairage 850 nm.", "Diamètre et longueur de l'objectif, taille du module et longueur de la nappe à mesurer pour le boîtier.")
add(S, "Boîtier caméra", "Boîtier imprimé 3D", "ASA ou PETG noir : boîtier, bloc optique, couvercle, casquette", "boitier_camera_ir.scad", "Impression 3D", "Perso/henhouse_camir/boitier_3d", "Caméra IR", 1, 0, None, "À voir", "", None, "Retenu",
    "Loge la caméra, l'éclairage IR et la passerelle derrière une seule vitre, avec masque anti-reflets.", "Vitre acrylique ou verre incolore 82 x 40 x 2 mm, mousse noire 0,5 mm, vis M2,5 et M3.")
add(S, "U1 passerelle", "Régulateur 5 V à découpage", "Entrée 7 à 36 V, 5 V 1,5 A", "OKI-78SR-5/1.5-W36-C", "Murata", "Converter_DCDC_Murata_OKI-78SR_Vertical", "Passerelle", 1, 0, 1, "Stock perso", "", None, "Retenu",
    "Fabrique le 5 V de l'ESP32-CAM à partir du +12 V reçu par le câble RJ45 (broche 7).", "1,5 A : encaisse les pics de courant du Wi-Fi.")
add(S, "XU2 passerelle", "Barrette femelle 1×8", "Pas 2,54 mm", "Barrette femelle 1×8 (à recouper)", "Générique", "Intégrée à passerelle:ESP32-CAM_Socket", "Passerelle", 2, 0, None, "Stock perso", "", None, "Retenu",
    "Supports de l'ESP32-CAM (rangées espacées de 22,86 mm).", "Stock à renseigner (barrettes SSW-110 recoupées possibles).")
add(S, "J2 passerelle", "Connecteur de programmation", "Barrette mâle 1×4, pas 2,54 mm", "Barrette mâle 1×4 (stock)", "Générique", "PinHeader_1x04_P2.54mm_Vertical", "Passerelle", 1, 0, None, "Stock perso", "", None, "Retenu",
    "GND, U0R, U0T, BOOT (IO0) pour l'adaptateur USB-série 3,3 V.", "Même stock de barrettes que J6.")
add(S, "J2 façade", "Sortie vers l'afficheur", "Barrette mâle 1×4, pas 2,54 mm + cordon 4 fils femelle-femelle", "Barrette mâle 1×4 (stock)", "Générique", "PinHeader_1x04_P2.54mm_Vertical", "Façade", 1, 0, None, "Stock perso", "", None, "Retenu",
    "GND, +5V, SDA, SCL vers le module PCF8574T de l'afficheur.", "Même stock de barrettes que J6.")
add(S, "Afficheur façade", "Afficheur LCD 20 x 4 I2C", "HD44780 + module PCF8574T, 5 V, adresse 0x27", "LCD 2004A v1.5 + PCF8574T", "Générique", "Vissé sur la plaque de façade (4 vis M3)", "Façade", 1, 0, 1, "Stock perso", "", None, "Retenu",
    "Affichage des états, menus et réglages.", "Rétroéclairage à couper par logiciel (bit P3 du PCF8574T).")
add(S, "Bouton OK façade", "Bouton de panneau IP68 vert", "Momentané, filetage M12 x 0,75", "1-2329383-4", "TE Connectivity (Alcoswitch)", "Perçage Ø 12,2 mm dans la plaque", "Façade", 1, 0, 2, "Stock perso", "", None, "Retenu",
    "Bouton OK, au centre de la croix de navigation.", "Câblé sur J3 de la carte façade.")
add(S, "Boutons flèches façade", "Bouton de panneau IP68 noir à LED", "Momentané, filetage M12 x 0,75, LED non câblée", "2329387-1 / 2329387-2", "TE Connectivity (Alcoswitch)", "Perçage Ø 12,2 mm dans la plaque", "Façade", 4, 0, 4, "Stock perso", "", None, "Retenu",
    "HAUT, BAS (2329387-1, LED blanche), GAUCHE, DROITE (2329387-2, LED rouge).", "Câblés sur J3 de la carte façade.")
add(S, "Plaque façade", "Plaque découpée au laser", "Acrylique (PMMA) noir 3 mm, 180 x 78 mm", "facade_laser.dxf", "Découpe laser", "Perso/henhouse_facade", "Façade", 1, 0, None, "À voir", "", None, "Retenu",
    "Face avant : fenêtre de l'écran, croix de 5 boutons, gravures.", "Gabarit à l'échelle 1:1 à imprimer avant découpe (facade_gabarit_1-1_A4.pdf).")
add(S, "—", "Module régulateur à découpage", "LM2596", "Module LM2596", "Module générique", "—", "Déporté", 0, 0, None, "Stock perso", "", None, "Écarté",
    "Ancienne alimentation 7,5 V de l'Arduino.", "« À remplacer » d'après le classeur.")
add(S, "—", "Carte pilote moteur", "L298N", "HW-095", "Module générique", "—", "Déporté", 0, 0, None, "Stock perso", "", None, "Écarté",
    "Ancien pilote du moteur.", "Remplacée par les relais RT314012.")
add(S, "—", "Carte Arduino", "UNO R3", "Arduino UNO R3", "Arduino", "—", "Carte", 0, 0, None, "Stock perso", "", None, "Écarté",
    "Ancien microcontrôleur.", "Remplacée par le PIC18F47Q43.")

S = "Outillage"
add(S, "—", "Programmateur / débogueur", "", "MPLAB Snap", "Microchip", "—", "Outillage", 1, 0, 1, "Stock perso", "", None, "Retenu",
    "Programme et débogue le PIC par le connecteur ICSP.", "Non soudé sur la carte.")
add(S, "—", "Adaptateur USB-série 3,3 V", "Niveaux 3,3 V", "FT232 ou CH340", "FTDI / WCH", "—", "Outillage", 1, 0, 1, "Stock perso", "", None, "Retenu",
    "Première programmation de l'ESP32-CAM (J2 de la passerelle), et lecture des messages du PIC.", "Ensuite, mises à jour de l'ESP32 par Wi-Fi (OTA).")
add(S, "—", "Pince à sertir contacts ouverts", "28 à 20 AWG, à cliquet", "Pince à sertir (commandée)", "Générique", "—", "Outillage", 1, 0, None, "Commandée", "", None, "Retenu",
    "Sertissage des contacts CC79L des câbles Samtec Mini Mate.", "Faire quelques essais et tirer sur chaque fil.")

# ---------------------------------------------------------------- styles
wb = Workbook()
ws = wb.active
ws.title = "Nomenclature"
pr = wb.create_sheet("Légende")
sy = wb.create_sheet("Synthèse")

thin = Side(style="thin", color="BFBFBF")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
hdr_fill = PatternFill("solid", fgColor="1F4E78")
sec_fill = PatternFill("solid", fgColor="D9E1F2")
wrap = Alignment(wrap_text=True, vertical="top")
center = Alignment(horizontal="center", vertical="top", wrap_text=True)

# Légende
pr["A1"] = "Légende et sources"; pr["A1"].font = Font(bold=True, size=14)
pr["A3"] = "Quantités pour une seule carte, sans marge de sécurité."
pr["A3"].font = Font(italic=True, color="595959")
pr["A5"] = "Légende de la colonne « État »"; pr["A5"].font = Font(bold=True)
legend = [("Suffisant", "C6EFCE", "Stock local ≥ quantité requise"),
          ("Partiel", "FFEB9C", "Stock présent mais insuffisant"),
          ("Absent", "FFC7CE", "Aucun stock (0)"),
          ("À renseigner", "DDEBF7", "Stock local non saisi : case vide")]
for i, (t, c, d) in enumerate(legend, start=6):
    pr.cell(i, 1, t).fill = PatternFill("solid", fgColor=c); pr.cell(i, 1).border = border
    pr.cell(i, 2, d)
pr["A11"] = "Saisir 0 dans « Stock local » quand le composant n'est pas en stock : une case vide reste « À renseigner »."
pr["A11"].font = Font(italic=True, color="595959")
pr["A13"] = "Sources"; pr["A13"].font = Font(bold=True)
pr["A14"] = "Schéma henhouse.kicad_sch rév. 4.1 (12/10/2026), classeur henhouse_fabricants.xlsx, choix validés le 02/11/2026."
pr["A15"] = "Les quantités de la carte PIC sont estimées : le schéma PIC n'est pas encore dessiné."
pr.column_dimensions["A"].width = 44; pr.column_dimensions["B"].width = 50

headers = ["N°", "Section", "Repères", "Désignation", "Valeur / caractéristiques", "Référence retenue", "Fabricant",
           "Boîtier / empreinte", "Emplacement", "Qté requise", "Stock local", "Manque",
           "État", "Approvisionnement prévu", "Décision", "Rôle", "Remarques"]
widths = [5, 18, 10, 28, 30, 26, 20, 30, 13, 10, 10, 9, 13, 22, 13, 55, 50]
ws["A1"] = "HenHouse – Nomenclature et stock (1 carte)"
ws["A1"].font = Font(bold=True, size=14)
ws["A2"] = "Remplir « Stock local » (colonne K) ; « Manque » et « État » se calculent seuls."
ws["A2"].font = Font(italic=True, color="595959")
HR = 4
for c, (h, w) in enumerate(zip(headers, widths), start=1):
    cell = ws.cell(HR, c, h)
    cell.font = Font(bold=True, color="FFFFFF"); cell.fill = hdr_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); cell.border = border
    ws.column_dimensions[get_column_letter(c)].width = w
ws.row_dimensions[HR].height = 32

r = HR + 1
first = r
n = 0
for p in P:
    (sec, rep, des, val, ref, fab, boi, emp, q, _, stk, appro, rs, prix, dec, role, rem) = p
    stk = KEEP.get((ref, des)) if KEEP.get((ref, des)) is not None else stk   # stock saisi prioritaire, sinon valeur du script
    # quantités : issues du schéma rev 5.0 (plus reprises de l'ancien fichier)
    if not q:  # composant non requis : hors nomenclature
        continue
    n += 1
    vals = [n, sec, rep, des, val, ref, fab, boi, emp, q, stk,
            f'=IF(K{r}="","",MAX(0,J{r}-K{r}))',
            f'=IF(K{r}="","À renseigner",IF(K{r}>=J{r},"Suffisant",IF(K{r}>0,"Partiel","Absent")))',
            appro, dec, role, rem]
    for c, v in enumerate(vals, start=1):
        cell = ws.cell(r, c, v); cell.border = border
        cell.alignment = center if c in (1, 9, 10, 11, 12, 13, 15) else wrap
    ws.cell(r, 11).fill = PatternFill("solid", fgColor="FFF2CC")  # case de saisie
    ws.cell(r, 13).font = Font(bold=True)
    r += 1
last = r - 1

# Mise en forme conditionnelle : ligne entière teintée, cellule État plus soutenue
rules = [("Suffisant", "E2F5E6", "C6EFCE", "006100"), ("Partiel", "FFF6D5", "FFEB9C", "9C5700"),
         ("Absent", "FDE4E7", "FFC7CE", "9C0006"), ("À renseigner", "EEF5FB", "DDEBF7", "1F4E78")]
for txt, light, strong, fcol in rules:
    ws.conditional_formatting.add(f"M{first}:M{last}", FormulaRule(formula=[f'$M{first}="{txt}"'], fill=PatternFill("solid", fgColor=strong, bgColor=strong), font=Font(bold=True, color=fcol), stopIfTrue=True))
for txt, light, strong, fcol in rules:
    ws.conditional_formatting.add(f"A{first}:Q{last}", FormulaRule(formula=[f'$M{first}="{txt}"'], fill=PatternFill("solid", fgColor=light, bgColor=light)))

dv_dec = DataValidation(type="list", formula1='"Retenu,À confirmer,Option"', allow_blank=True)
dv_app = DataValidation(type="list", formula1='"Stock perso,Reçu,Achat RS,Achat,Sample,Sample (Microchip validé),Sample (Vishay validé),Sample (TE validé),Sample (onsemi probable),Sample (Analog Devices probable),Sample (Keystone probable),Sample (Taiwan Semiconductor),À voir"', allow_blank=True)
dv_app.showErrorMessage = False
dv_stk = DataValidation(type="whole", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                        error="Saisir un nombre entier ≥ 0", errorTitle="Stock local")
for dv, col in ((dv_dec, "O"), (dv_app, "N"), (dv_stk, "K")):
    ws.add_data_validation(dv); dv.add(f"{col}{first}:{col}{last}")

ws.freeze_panes = ws.cell(HR + 1, 5)
ws.auto_filter.ref = f"A{HR}:Q{last}"
ws.sheet_view.zoomScale = 90

# Synthèse
sy["A1"] = "Synthèse"; sy["A1"].font = Font(bold=True, size=14)
sy["A3"] = "État"; sy["B3"] = "Nb de lignes"
for c in ("A3", "B3"):
    sy[c].font = Font(bold=True, color="FFFFFF"); sy[c].fill = hdr_fill; sy[c].border = border
rng = f"Nomenclature!$M${first}:$M${last}"
for i, (txt, light, strong, fcol) in enumerate(rules, start=4):
    sy.cell(i, 1, txt).fill = PatternFill("solid", fgColor=strong)
    sy.cell(i, 2, f'=COUNTIF({rng},A{i})')
    for c in (1, 2): sy.cell(i, c).border = border
tot = 4 + len(rules)
sy.cell(tot, 1, "Total"); sy.cell(tot, 2, f"=SUM(B4:B{tot - 1})")
sy.cell(tot, 1).font = sy.cell(tot, 2).font = Font(bold=True)
sy.column_dimensions["A"].width = 24; sy.column_dimensions["B"].width = 16

wb.save(OUT)
print("lignes", n, "de", first, "à", last)
