// =====================================================================================
// HenHouse - boîtier caméra infrarouge (premier jet, 01/12/2026)
// Contient : vitre unique, bloc optique anti-reflets (tube d'objectif + puits de LED inclinés),
//            carte LED henhouse_camir (80 x 38), module caméra OV2640, carte passerelle (74 x 44).
// Pièces : boitier(), bloc_optique(), couvercle(), casquette(). Choisir la pièce avec PIECE ci-dessous,
//          puis F6 et « Exporter en STL » dans OpenSCAD (https://openscad.org, gratuit).
// Axes : X = largeur, Y = hauteur (0 = bas), Z = profondeur (0 = face avant extérieure).
// Matière conseillée : ASA ou PETG NOIR (le PLA noir laisse souvent passer l'infrarouge), parois >= 2 mm.
// Les cotes marquées « À MESURER » sont des hypothèses à corriger sur les pièces réelles.
// =====================================================================================

PIECE = "assemblage";   // "boitier", "bloc_optique", "couvercle", "casquette", "assemblage"

// ---------- caméra (À MESURER) ----------
LENS_D   = 12.0;   // diamètre extérieur de l'objectif
LENS_L   = 10.0;   // distance face avant de l'objectif -> circuit du module caméra
CAM_W    = 12.0;   // côté du petit circuit carré du module caméra
FOV      = 120;    // angle de vue de l'objectif (120 ou 160)

// ---------- vitre ----------
WIN_L = 68; WIN_H = 68; WIN_T = 2.0;   // acrylique ou verre incolore
GASKET = 0.5;                          // mousse noire entre vitre et bloc optique (écrasée)

// ---------- LED (TSHG6400, 5 mm) ----------
LED_D    = 5.0;    // corps
LED_HOLE = 5.4;    // perçage des puits (corps de 5,0 mm + jeu ; un trou imprimé sort souvent 0,2 à 0,3 mm plus petit)
LED_FLANGE   = 5.8;  // collerette au pied de la LED
LED_FLANGE_H = 1.0;  // hauteur de la collerette
LED_CBORE    = 6.4;  // lamage au fond du puits pour la collerette
LED_LEN  = 8.6;    // hauteur de la LED (collerette -> sommet du dôme)
LED_TILT = 12;     // inclinaison vers l'extérieur (degrés)

// ---------- cartes (cotes des PCB KiCad) ----------
PCB_LED_W = 64; PCB_LED_H = 64; PCB_T = 1.6;
LED_RING_R = 26; LED_N = 8; LED_START = 22.5;   // couronne de LED autour de l'objectif (rayon, nombre, angle de départ)
LED_ANG  = [for (k = [0:LED_N-1]) LED_START + k * 360 / LED_N];
LED_PCB_HOLES = [[4,4],[60,4],[4,60],[60,60]];
LENS_ON_PCB = [32,32];                 // centre du trou de Ø 20 de la carte LED
PASS_W = 74; PASS_H = 54;
PASS_HOLES = [[4,4],[40.5,4],[4,50],[40.5,50]];
VOYANTS = [[52.2,4.75],[61.2,4.75]];  // centre des LED rouge / jaune au dos de la passerelle (repère carte, y vers le bas)
VOY_HOLE = 5.4;
RJ45_Y = [17.6, 36.4];                 // RJ45 sur le bord gauche de la passerelle, repère carte
RJ45_HEIGHT = 13.5;                    // hauteur de la prise au-dessus de la carte

// ---------- boîtier ----------
WALL = 2.5; FW = 2.5;                  // parois, face avant
IN_W = 92; IN_H = 70;                  // intérieur
OUT_W = IN_W + 2*WALL; OUT_H = IN_H + 2*WALL;
APER_W = 64; APER_H = 64; APER_R = 3;  // fenêtre dans la face avant (plus petite que la vitre)
VISOR = 15;                            // casquette au-dessus de la face avant
PLATE_T = 3.0;                         // épaisseur du masque du bloc optique

// profondeurs (Z depuis la face avant extérieure)
Z_WIN     = FW;                        // arrière de la face avant = appui de la vitre
Z_PLATE   = Z_WIN + WIN_T + GASKET;    // face avant du bloc optique
Z_PLATE_B = Z_PLATE + PLATE_T;
Z_LEDPCB  = Z_PLATE + LED_LEN + 1.4;   // face avant de la carte LED (pattes de 1,4 mm)
Z_CAMPCB  = Z_PLATE + LENS_L;          // circuit du module caméra
Z_POCKET_B= Z_CAMPCB + 3;              // fond du logement du module
Z_PASS    = Z_POCKET_B + 2 + 14;       // face avant de la carte passerelle (composants vers l'avant)
Z_LID     = Z_PASS + PCB_T + 2.9;      // face intérieure du couvercle
DEPTH     = Z_LID;                     // profondeur du corps (sans le couvercle)
LID_T     = 2.5;

// positions dans le repère intérieur (origine = coin intérieur bas gauche)
LEDPCB_O = [(IN_W - PCB_LED_W)/2, (IN_H - PCB_LED_H)/2];
LENS_C   = LEDPCB_O + LENS_ON_PCB;
PASS_O   = [1, (IN_H - PASS_H)/2];
WIN_O    = [(IN_W - WIN_L)/2, (IN_H - WIN_H)/2];
PLATE_SCREWS = [[3,3.5],[IN_W-3,3.5],[3,IN_H-3.5],[IN_W-3,IN_H-3.5]];   // fixation du bloc optique (M2,5)
LID_BOSSES   = [[7,3],[IN_W-7,3],[7,IN_H-3],[IN_W-7,IN_H-3]];   // chevauchent les parois (solide continu) // fixation du couvercle (M3)

$fn = 64;
function inner(p) = [p[0] + WALL, p[1] + WALL];   // repère intérieur -> repère boîtier

module rrect(w, h, r, t) { linear_extrude(t) offset(r) offset(-r) square([w, h]); }

// ================================================================== boîtier
module boitier() {
    difference() {
        union() {
            // coque : face avant + 4 parois
            difference() {
                rrect(OUT_W, OUT_H, 3, DEPTH);
                translate([WALL, WALL, FW]) cube([IN_W, IN_H, DEPTH]);
            }
            // plots de fixation du bloc optique (de la face avant jusqu'au bloc)
            for (p = PLATE_SCREWS) translate([inner(p)[0], inner(p)[1], FW - 0.01]) cylinder(d = 5, h = Z_PLATE - FW + 0.01);
            // plots du couvercle (démarrent derrière le bloc optique, cône à 45° pour l'impression)
            for (p = LID_BOSSES) translate([inner(p)[0], inner(p)[1], Z_PLATE_B + 4]) {   // derrière le bloc optique
                cylinder(d = 7, h = DEPTH - Z_PLATE_B - 4);
                translate([0, 0, -3.5]) cylinder(d1 = 0, d2 = 7, h = 3.5);              // cône à 45° pour l'impression
            }
        }
        // fenêtre dans la face avant
        translate([WALL + (IN_W - APER_W)/2, WALL + (IN_H - APER_H)/2, -1]) rrect(APER_W, APER_H, APER_R, FW + 2);
        // trous de vis
        for (p = PLATE_SCREWS) translate([inner(p)[0], inner(p)[1], 0.8]) cylinder(d = 2.1, h = 20);
        for (p = LID_BOSSES)   translate([inner(p)[0], inner(p)[1], DEPTH - 10]) cylinder(d = 2.6, h = 11);
        // passage de la prise RJ45 (paroi gauche)
        translate([-1, WALL + PASS_O[1] + RJ45_Y[0] - 0.8, Z_PASS - RJ45_HEIGHT - 0.8])
            cube([WALL + 2, RJ45_Y[1] - RJ45_Y[0] + 1.6, RJ45_HEIGHT + 0.8]);
        // évent anti-buée (dessous)
        translate([OUT_W - 12, -1, DEPTH - 8]) rotate([-90,0,0]) cylinder(d = 3, h = WALL + 2);
    }
}

// ================================================================== bloc optique (masque + tube + puits)
function led_p(a) = LENS_C + LED_RING_R * [cos(a), sin(a)];
module led_well(a, len) {
    // LED sur la couronne à l'angle a, inclinée de LED_TILT vers l'extérieur (radialement)
    p = led_p(a);
    translate([p[0], p[1], Z_LEDPCB]) rotate([0, 0, a]) rotate([0, -LED_TILT, 0]) translate([0, 0, -len]) children();
}
module bloc_optique() {
    pw = IN_W - 0.6; ph = IN_H - 0.6;
    len = Z_LEDPCB - Z_PLATE;
    ap = LENS_D + 2 * GASKET * tan(FOV/2) + 0.6;     // ouverture côté vitre
    intersection() {                                   // rien ne dépasse en avant du masque
    translate([-1, -1, Z_PLATE]) cube([IN_W + 2, IN_H + 2, 100]);
    difference() {
        union() {
            // masque plaqué contre la vitre (laisse passer seulement l'objectif et les LED)
            translate([0.3, 0.3, Z_PLATE]) rrect(pw, ph, 2, PLATE_T);
            // tube de l'objectif + logement rond du module caméra (passe dans le trou de Ø 20 de la carte LED)
            translate([LENS_C[0], LENS_C[1], Z_PLATE]) cylinder(d = LENS_D + 4, h = Z_CAMPCB - Z_PLATE);
            translate([LENS_C[0], LENS_C[1], Z_CAMPCB]) cylinder(d = 19, h = Z_POCKET_B - Z_CAMPCB);
            // puits des LED (cloisons opaques jusqu'à la carte)
            for (a = LED_ANG) led_well(a, len) cylinder(d = LED_HOLE + 3, h = len - 0.6);
            // entretoises de la carte LED
            for (h = LED_PCB_HOLES) translate([LEDPCB_O[0] + h[0], LEDPCB_O[1] + h[1], Z_PLATE]) cylinder(d = 6, h = Z_LEDPCB - Z_PLATE);
        }
        // ouverture de l'objectif (évasée selon l'angle de vue) et passage de l'objectif
        translate([LENS_C[0], LENS_C[1], Z_PLATE - 0.01]) cylinder(d1 = ap, d2 = LENS_D + 0.3, h = 0.8);
        translate([LENS_C[0], LENS_C[1], Z_PLATE]) cylinder(d = LENS_D + 0.3, h = 50);
        translate([LENS_C[0], LENS_C[1], Z_CAMPCB]) cylinder(d = CAM_W * 1.42 + 0.4, h = 10);   // module carré dans un logement rond
        // puits des LED
        for (a = LED_ANG) led_well(a, len) translate([0, 0, -5]) cylinder(d = LED_HOLE, h = len + 10);
        // lamage pour la collerette : du fond du puits jusqu'à 1 mm au-dessus de la collerette
        for (a = LED_ANG) led_well(a, len) translate([0, 0, len - 1.4 - LED_FLANGE_H - 1]) cylinder(d = LED_CBORE, h = 5);
        // vis M2,5 : fixation du bloc sur le boîtier, et de la carte LED sur le bloc
        for (p = PLATE_SCREWS) translate([p[0], p[1], Z_PLATE - 1]) cylinder(d = 2.8, h = PLATE_T + 2);
        for (h = LED_PCB_HOLES) translate([LEDPCB_O[0] + h[0], LEDPCB_O[1] + h[1], Z_LEDPCB - 6]) cylinder(d = 2.1, h = 7);
    }
    }
}

// ================================================================== casquette (pièce séparée, collée ou vissée sur le dessus)
module casquette() {
    difference() {
        union() {
            cube([OUT_W, VISOR + 8, 2.5]);                              // auvent + 8 mm de collage / vissage sur le dessus
        }
        for (x = [OUT_W/2 - 30, OUT_W/2 + 30]) translate([x, VISOR + 5, -1]) cylinder(d = 3.2, h = 5);
    }
}

// ================================================================== couvercle arrière
module couvercle() {
    difference() {
        union() {
            rrect(OUT_W, OUT_H, 3, LID_T);
            // entretoises de la carte passerelle
            for (h = PASS_HOLES) translate([WALL + PASS_O[0] + h[0], WALL + PASS_O[1] + PASS_H - h[1], -2.9]) cylinder(d = 6, h = 2.9 + 0.01);
        }
        for (p = LID_BOSSES) translate([inner(p)[0], inner(p)[1], -1]) { cylinder(d = 3.4, h = 10); translate([0,0,LID_T - 0.5]) cylinder(d = 6.5, h = 2); }
        for (h = PASS_HOLES) translate([WALL + PASS_O[0] + h[0], WALL + PASS_O[1] + PASS_H - h[1], -4]) cylinder(d = 2.6, h = 5.5);
        // passages des voyants (les LED dépassent du couvercle vers l'arrière)
        for (v = VOYANTS) translate([WALL + PASS_O[0] + v[0], WALL + PASS_O[1] + PASS_H - v[1], -4]) cylinder(d = VOY_HOLE, h = 10);
        // 2 trous en poire pour l'accrochage au mur
        for (x = [OUT_W/2 - 25, OUT_W/2 + 25]) translate([x, OUT_H - 15, -1]) {
            cylinder(d = 8, h = LID_T + 2);
            translate([-2, -8, 0]) cube([4, 8, LID_T + 2]);
            translate([0, -8, 0]) cylinder(d = 4, h = LID_T + 2);
        }
    }
}

// ================================================================== repères (non imprimés) pour l'assemblage
module vitre()     { color("lightblue", 0.4) translate([WALL + WIN_O[0], WALL + WIN_O[1], Z_WIN]) cube([WIN_L, WIN_H, WIN_T]); }
module carte_led() { color("darkgreen") translate([WALL + LEDPCB_O[0], WALL + LEDPCB_O[1], Z_LEDPCB]) difference() {
                         cube([PCB_LED_W, PCB_LED_H, PCB_T]); translate([LENS_ON_PCB[0], LENS_ON_PCB[1], -1]) cylinder(d = 20, h = 4); } }
module passerelle(){ color("green") translate([WALL + PASS_O[0], WALL + PASS_O[1], Z_PASS]) cube([PASS_W, PASS_H, PCB_T]); }

if (PIECE == "boitier")      boitier();
if (PIECE == "bloc_optique") rotate([0, 0, 0]) translate([0, 0, -Z_PLATE]) bloc_optique();   // imprimer face avant (masque) sur le plateau
if (PIECE == "couvercle")    translate([0, 0, LID_T]) rotate([180, 0, 0]) couvercle();
if (PIECE == "casquette")    casquette();
if (PIECE == "assemblage") {
    color("dimgray") boitier();
    color("black") translate([WALL, WALL, 0]) bloc_optique();
    vitre(); carte_led(); passerelle();
    color("dimgray", 0.6) translate([0, 0, DEPTH]) couvercle();
    color("dimgray") translate([0, OUT_H + 2.5, -VISOR]) rotate([90, 0, 0]) casquette();
}
echo(str("Boîtier : ", OUT_W, " x ", OUT_H, " x ", DEPTH + LID_T, " mm (sans la casquette)"));

// ================================================================== vue en coupe (contrôle de l'inclinaison des LED)
if (PIECE == "coupe") {
    len = Z_LEDPCB - Z_PLATE;
    intersection() {
        union() {
            color("gold") bloc_optique();
            // LED (corps) et axe de leur faisceau prolongé vers l'avant
            for (a = [0, 180]) led_well(a, len) {
                color("red") translate([0, 0, len - LED_LEN]) cylinder(d = LED_D, h = LED_LEN);
                color("orange") translate([0, 0, -60]) cylinder(d = 0.8, h = 60 + len);
            }
            color("darkgreen") translate([LEDPCB_O[0], LEDPCB_O[1], Z_LEDPCB]) cube([PCB_LED_W, PCB_LED_H, PCB_T]);
            color("lightblue", 0.5) translate([WIN_O[0], WIN_O[1], Z_WIN]) cube([WIN_L, WIN_H, WIN_T]);
        }
        translate([-70, LENS_C[1] - 0.4, -80]) cube([IN_W + 140, 0.8, 200]);
    }
}
