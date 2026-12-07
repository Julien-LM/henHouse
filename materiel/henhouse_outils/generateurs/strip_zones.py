"""Retire les zones d'un .kicad_pcb au niveau du texte (sans passer par pcbnew).
Usage : python strip_zones.py <entrée> <sortie> <garder_zones_interdites 0|1>"""
import sys
src, dst, keep = sys.argv[1], sys.argv[2], sys.argv[3] == "1"
s = open(src, encoding="utf-8").read()
out, i = [], 0
while True:
    j = s.find("\n\t(zone", i)
    if j < 0:
        out.append(s[i:]); break
    d, k = 0, j + 2
    while True:
        c = s[k]
        if c == '"':
            k = s.index('"', k + 1)
        elif c == "(":
            d += 1
        elif c == ")":
            d -= 1
            if d == 0:
                break
        k += 1
    block = s[j:k + 1]
    out.append(s[i:j])
    if keep and "(keepout" in block:
        out.append(block)
    i = k + 1
open(dst, "w", encoding="utf-8").write("".join(out))
