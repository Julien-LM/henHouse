#!/bin/bash
# Route les cartes données en argument à partir des PCB non routés de bak_avant_routage.
G="$(cd "$(dirname "$0")" && pwd -W)"
S="$G/../routeur"
B="$(cd "$G/../.." && pwd -W)"
KC="$LOCALAPPDATA/Programs/KiCad/10.0/bin/kicad-cli.exe"; KPY="$LOCALAPPDATA/Programs/KiCad/10.0/bin/python.exe"
JAVA="$S/jre25/bin/java.exe"; FR="$S/freerouting-2.5.0.jar"
PASSES=${PASSES:-40}
cd "$G"; mkdir -p route_work
for n in "$@"; do
  echo "================ $n"
  SRC="$G/../sauvegardes/pcb_non_routes/$n.kicad_pcb"; W="$G/route_work"
  # copie de travail dans le dossier projet (même .kicad_pro / .kicad_dru que la carte)
  P="$B/$n/$n.kicad_pcb"
  python strip_zones.py "$SRC" "$P" 0
  rm -f "$W/$n.dsn"
  PYTHONIOENCODING=utf-8 "$KPY" route.py export "$P" "$W/$n.dsn" < /dev/null 2>&1 | grep -v leak
  [ -f "$W/$n.dsn" ] || { echo "ECHEC EXPORT"; continue; }
  grep -c "(class " "$W/$n.dsn" | sed 's/^/classes DSN : /' 
  rm -f "$W/$n.ses"
  "$JAVA" -jar "$FR" -de "$W/$n.dsn" -do "$W/$n.ses" -mp $PASSES < /dev/null > "$W/$n.log" 2>&1
  grep -E "stage completed|Optimization was completed" "$W/$n.log" | sed 's/.*\] //' | cut -c1-160
  [ -f "$W/$n.ses" ] || { echo "PAS DE SES"; continue; }
  python strip_zones.py "$SRC" "$P" 1
  PYTHONIOENCODING=utf-8 "$KPY" route.py import "$P" "$W/$n.ses" "$P" < /dev/null 2>&1 | grep -v leak
  PYTHONIOENCODING=utf-8 "$KPY" route.py fill "$B/$n/$n.kicad_pcb" < /dev/null 2>&1 | grep -v leak
  "$KC" pcb drc --schematic-parity -o "$G/drcr_$n.rpt" "$B/$n/$n.kicad_pcb" >/dev/null
  grep -E "^\[" "$G/drcr_$n.rpt" | sed 's/\].*/]/' | sort | uniq -c
  grep -E "Found" "$G/drcr_$n.rpt" | head -2
  "$KC" pcb render --side top --width 900 --height 800 -o "$G/rr_${n}_top.png" "$B/$n/$n.kicad_pcb" >/dev/null 2>&1
  "$KC" pcb render --side bottom --width 900 --height 800 -o "$G/rr_${n}_bot.png" "$B/$n/$n.kicad_pcb" >/dev/null 2>&1
done
