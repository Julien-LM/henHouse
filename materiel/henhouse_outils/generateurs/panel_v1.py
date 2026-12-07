"""Regroupe plusieurs cartes routées dans un seul fichier .kicad_pcb (panneau à scier), pour une seule commande de PCB.
Usage : python panel.py <sortie.kicad_pcb> <titre> <carte1.kicad_pcb>:<dx>:<dy> <carte2.kicad_pcb>:<dx>:<dy> ...
Chaque carte a son coin haut-gauche en (40, 40) ; dx, dy = décalage en mm dans le panneau.
Les nets des cartes suivantes sont préfixés (/P2_, /P3_...) pour rester indépendants."""
import re, sys

class Sym(str):
    pass
class Raw(str):      # chaîne quotée, gardée telle quelle (échappements compris)
    pass

_tok = re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))', re.S)
def parse(text):
    stack, cur, pos = [], [], 0
    while True:
        m = _tok.match(text, pos)
        if not m:
            break
        pos = m.end()
        if m.group(1):
            stack.append(cur); cur = []
        elif m.group(2):
            done = cur; cur = stack.pop(); cur.append(done)
        elif m.group(3) is not None:
            cur.append(Raw(m.group(3)))
        else:
            cur.append(Sym(m.group(4)))
    return cur[0]

def dump(e, ind=0):
    if isinstance(e, list):
        if all(not isinstance(x, list) for x in e):
            return "(" + " ".join(dump(x) for x in e) + ")"
        out = "(" + dump(e[0])
        for x in e[1:]:
            out += "\n" + "\t" * (ind + 1) + dump(x, ind + 1)
        return out + "\n" + "\t" * ind + ")"
    if isinstance(e, Raw):
        return '"' + e + '"'
    return str(e)

def num(v):
    s = ("%.6f" % v).rstrip("0").rstrip(".")
    return Sym(s if s not in ("", "-0") else "0")

COORD = {"at", "start", "end", "mid", "center", "xy"}
def shift(e, dx, dy):
    if not isinstance(e, list) or not e:
        return
    if e[0] in COORD and len(e) >= 3 and not isinstance(e[1], list):
        e[1] = num(float(e[1]) + dx); e[2] = num(float(e[2]) + dy)
        return
    for x in e[1:]:
        shift(x, dx, dy)

def rename(e, prefix):
    if not isinstance(e, list) or not e:
        return
    if e[0] in ("net", "net_name") and len(e) == 2 and isinstance(e[1], Raw) and e[1].startswith("/"):
        e[1] = Raw("/" + prefix + e[1][1:])
        return
    for x in e[1:]:
        rename(x, prefix)

def is_edge(e):
    return isinstance(e, list) and e and str(e[0]).startswith("gr_") and any(isinstance(x, list) and x[0] == "layer" and x[1] == "Edge.Cuts" for x in e)

def bbox_edge(e):
    s = [x for x in e if isinstance(x, list) and x[0] == "start"][0]; t = [x for x in e if isinstance(x, list) and x[0] == "end"][0]
    return float(s[1]), float(s[2]), float(t[1]), float(t[2])

out, title = sys.argv[1], sys.argv[2]
panel, boxes = None, []
KEEP = ("footprint", "segment", "via", "arc", "zone", "gr_text", "gr_line", "gr_rect", "gr_poly", "gr_circle", "gr_arc")
for k, spec in enumerate(sys.argv[3:]):
    path, dx, dy = spec.rsplit(":", 2); dx, dy = float(dx), float(dy)
    b = parse(open(path, encoding="utf-8").read())
    items = []
    for it in b[1:]:
        if not (isinstance(it, list) and it and it[0] in KEEP):
            continue
        if is_edge(it):
            x0, y0, x1, y1 = bbox_edge(it); boxes.append((x0 + dx, y0 + dy, x1 + dx, y1 + dy)); continue
        if it[0] == "footprint":
            for sub in it:
                if isinstance(sub, list) and sub and sub[0] == "at":
                    shift(sub, dx, dy); break
        else:
            shift(it, dx, dy)
        if k:
            rename(it, "P%d_" % (k + 1))
        items.append(it)
    if panel is None:
        panel = [it for it in b if not (isinstance(it, list) and it and it[0] in KEEP)]
        tail = [it for it in panel if isinstance(it, list) and it and it[0] == "embedded_fonts"]
        panel = [it for it in panel if it not in tail]
        for it in panel:
            if isinstance(it, list) and it and it[0] == "title_block":
                for sub in it:
                    if isinstance(sub, list) and sub[0] == "title":
                        sub[1] = Raw(title)
    panel += items

def line(x0, y0, x1, y1, layer, w):
    return [Sym("gr_line"), [Sym("start"), num(x0), num(y0)], [Sym("end"), num(x1), num(y1)],
            [Sym("stroke"), [Sym("width"), num(w)], [Sym("type"), Sym("solid")]], [Sym("layer"), Raw(layer)]]

X0, Y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
X1, Y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
panel.append([Sym("gr_rect"), [Sym("start"), num(X0), num(Y0)], [Sym("end"), num(X1), num(Y1)],
              [Sym("stroke"), [Sym("width"), num(0.1)], [Sym("type"), Sym("default")]], [Sym("fill"), Sym("no")], [Sym("layer"), Raw("Edge.Cuts")]])
# traits de découpe (sérigraphie des deux faces) sur les bords de chaque carte qui ne sont pas le bord du panneau
for (a, b_, c, d) in boxes:
    for (x0, y0, x1, y1) in ((a, b_, c, b_), (a, d, c, d), (a, b_, a, d), (c, b_, c, d)):
        if (y0 == y1 and y0 not in (Y0, Y1)) or (x0 == x1 and x0 not in (X0, X1)):
            for layer in ("F.SilkS", "B.SilkS"):
                panel.append(line(x0, y0, x1, y1, layer, 0.2))
panel += tail
open(out, "w", encoding="utf-8").write(dump(panel) + "\n")
print("panneau %s : %.0f x %.0f mm, %d cartes" % (out.split("/")[-1], X1 - X0, Y1 - Y0, len(boxes)))
