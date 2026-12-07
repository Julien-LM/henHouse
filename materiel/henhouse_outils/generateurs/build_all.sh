#!/bin/bash
# Régénère les 4 cartes HenHouse (principale, moteur, voyants, DS1631) : schéma, ERC, netliste, PCB, DRC, PDF.
# Usage : build_all.sh <tag sauvegarde>
G="$(cd "$(dirname "$0")" && pwd -W)"
B="$(cd "$G/../.." && pwd -W)"
KC="$LOCALAPPDATA/Programs/KiCad/10.0/bin/kicad-cli.exe"; KPY="$LOCALAPPDATA/Programs/KiCad/10.0/bin/python.exe"
mkdir -p "$G/../sauvegardes/bak_$1" && cp "$B"/henhouse/henhouse.kicad_sch "$B"/henhouse/henhouse.kicad_pcb "$G/../sauvegardes/bak_$1/" || exit 1
cd "$G"
PYTHONIOENCODING=utf-8 python gen_sch.py "$B/henhouse/henhouse.kicad_sch" | head -1 || exit 1
mv "$B/henhouse/henhouse.kicad_sch.json" "$G/henhouse_comps.json"
for s in moteur ds1631 facade camir; do
  PYTHONIOENCODING=utf-8 python gen_sub.py $s "$B/henhouse_$s" || exit 1
done
for n in henhouse henhouse_moteur henhouse_ds1631 henhouse_facade henhouse_camir; do
  echo "================ $n"
  cd "$B/$n"
  "$KC" sch upgrade $n.kicad_sch >/dev/null
  "$KC" sch erc --severity-all -o "$G/erc_$n.rpt" $n.kicad_sch >/dev/null
  grep -E "^\[|Errors" "$G/erc_$n.rpt"
  "$KC" sch export netlist -o $n.net $n.kicad_sch >/dev/null
  rm -f $n.kicad_pcb
  PYTHONIOENCODING=utf-8 "$KPY" "$G/gen_board_pcb.py" "$B/$n" $n "$G/${n}_comps.json" < /dev/null
  [ -f $n.kicad_pcb ] || { [ $n = henhouse ] && cp "$G/../sauvegardes/bak_$1/henhouse.kicad_pcb" .; echo "ECHEC PCB"; }
  rm -f $n.net
  "$KC" pcb drc --schematic-parity -o "$G/drc_$n.rpt" $n.kicad_pcb >/dev/null
  grep -E "^\[" "$G/drc_$n.rpt" | sed 's/\].*/]/' | sort | uniq -c
  grep -E "unconnected|Found" "$G/drc_$n.rpt" | head -3
done
cd "$B/henhouse" && "$KC" sch export pdf -o henhouse_schema_rev5.4.pdf henhouse.kicad_sch | tail -1
for s in moteur ds1631 facade camir; do cd "$B/henhouse_$s" && "$KC" sch export pdf -o henhouse_${s}_schema.pdf henhouse_$s.kicad_sch | tail -1; done
