# HenHouse – matériel (rev 5)

Projets KiCad 10 de la porte automatique du poulailler. Le dossier `kicad/` à la racine du dépôt contient l'ancienne version (KiCad 5).

## Cartes

| Dossier | Carte | Taille |
|---|---|---|
| `henhouse/` | Carte principale (PIC18F47Q43), rev 5.4 | 99 × 95 mm |
| `henhouse_moteur/` | Commande moteur (relais) | 76 × 50 mm |
| `henhouse_ds1631/` | Sonde de température DS1631 | 28 × 24 mm |
| `henhouse_facade/` | Façade : 5 boutons + afficheur LCD 2004A I2C | 50 × 44 mm |
| `henhouse_camir/` | Éclairage infrarouge de la caméra (couronne de 8 LED 850 nm) | 64 × 64 mm |
| `henhouse_passerelle/` | Passerelle ESP32-CAM + voyants, rev 1.2 | 74 × 54 mm |
| `henhouse_panneaux/` | Essai de panneau à ponts sécables | 94 × 64 mm |

Liaisons entre cartes en Samtec Mini Mate (embases IPL1, câbles IPD1 sertis maison).

## Autres fichiers

- `henhouse_camir/boitier_3d/` : boîtier caméra imprimé en 3D (OpenSCAD paramétrique + STL).
- `henhouse_facade/` : plaque de façade à découper au laser (SVG, DXF, plan coté, gabarit 1:1).
- `henhouse_nomenclature_stock.xlsx`, `henhouse_fabricants.xlsx` : nomenclature et suivi du stock.

## Outils (`henhouse_outils/`)

- `generateurs/` : scripts qui génèrent schémas et PCB (Python + kicad-cli).
  - `build_all.sh` : régénère les cartes, avec ERC et DRC.
  - `build_pass.sh` : idem pour la passerelle.
  - `route_all.sh` : routage automatique avec Freerouting.
  - `panel.py` : panneaux à ponts sécables.
- `nomenclature/make_bom.py` : génère la nomenclature.

OpenSCAD, Java et Freerouting ne sont pas dans le dépôt. Ils sont attendus dans `henhouse_outils/openscad/` et `henhouse_outils/routeur/`.

**Attention :** les PCB sont régénérés sans routage tant que la conception n'est pas figée.
