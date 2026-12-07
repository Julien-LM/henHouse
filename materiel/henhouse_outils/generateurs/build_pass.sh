#!/bin/bash
# Régénère schéma + PCB de la passerelle ESP32-CAM et lance ERC / DRC.
G="$(cd "$(dirname "$0")" && pwd -W)"; Q="$(cd "$G/../../henhouse_passerelle" && pwd -W)"
KC="$LOCALAPPDATA/Programs/KiCad/10.0/bin/kicad-cli.exe"; KPY="$LOCALAPPDATA/Programs/KiCad/10.0/bin/python.exe"
cd "$G" && PYTHONIOENCODING=utf-8 python gen_passerelle.py "$Q" || exit 1
cd "$Q"
"$KC" sch upgrade henhouse_passerelle.kicad_sch >/dev/null
"$KC" sch erc --severity-all -o "$G/erc_pass.rpt" henhouse_passerelle.kicad_sch >/dev/null; grep -E "^\[|Errors" "$G/erc_pass.rpt"
"$KC" sch export netlist -o henhouse_passerelle.net henhouse_passerelle.kicad_sch >/dev/null
rm -f henhouse_passerelle.kicad_pcb
PYTHONIOENCODING=utf-8 "$KPY" "$G/gen_passerelle_pcb.py" "$Q" "$G/passerelle_comps.json" < /dev/null | head -1
rm -f henhouse_passerelle.net
"$KC" pcb drc --schematic-parity -o "$G/drc_pass.rpt" henhouse_passerelle.kicad_pcb >/dev/null; grep -E "^\[" "$G/drc_pass.rpt" | sed 's/\].*/]/' | sort | uniq -c
"$KC" sch export pdf -o henhouse_passerelle_schema.pdf henhouse_passerelle.kicad_sch | tail -1
