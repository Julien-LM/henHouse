"""Regroupe plusieurs cartes routées dans un seul fichier .kicad_pcb, reliées par des ponts sécables (« mouse bites ») :
languettes de 3 mm percées de trous de 0,5 mm au pas de 0,75 mm, à casser à la main après fabrication.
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

def is_outline(e):
    """contour rectangulaire d'une carte (gr_rect sur Edge.Cuts)"""
    return isinstance(e, list) and e and e[0] == "gr_rect" and any(isinstance(x, list) and x[0] == "layer" and x[1] == "Edge.Cuts" for x in e)

def bbox_rect(e):
    s = [x for x in e if isinstance(x, list) and x[0] == "start"][0]; t = [x for x in e if isinstance(x, list) and x[0] == "end"][0]
    x0, y0, x1, y1 = float(s[1]), float(s[2]), float(t[1]), float(t[2])
    return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)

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
        if is_outline(it):
            x0, y0, x1, y1 = bbox_rect(it); boxes.append((x0 + dx, y0 + dy, x1 + dx, y1 + dy)); continue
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

# ------------------------------------------------------------------ ponts sécables (« mouse bites ») entre cartes voisines
TAB, GAP_MAX, HOLE, PITCH = 3.0, 3.0, 0.5, 0.75
cuts = {i: {"t": [], "b": [], "l": [], "r": []} for i in range(len(boxes))}   # intervalles retirés de chaque bord
tabs = []                                                                       # (orientation, position, début, fin)
for i, A in enumerate(boxes):
    for j, B in enumerate(boxes):
        if j <= i:
            continue
        for (P, Q, pi_, qj) in ((A, B, i, j), (B, A, j, i)):
            # Q à droite de P
            g = Q[0] - P[2]
            o0, o1 = max(P[1], Q[1]), min(P[3], Q[3])
            if 0 < g <= GAP_MAX and o1 - o0 > TAB + 4:
                L = o1 - o0; n = 2 if L < 45 else 3
                for m in range(n):
                    c = o0 + L * (m + 1) / (n + 1); t0, t1 = c - TAB / 2, c + TAB / 2
                    cuts[pi_]["r"].append((t0, t1)); cuts[qj]["l"].append((t0, t1)); tabs.append(("v", P[2], Q[0], t0, t1))
            # Q en dessous de P
            g = Q[1] - P[3]
            o0, o1 = max(P[0], Q[0]), min(P[2], Q[2])
            if 0 < g <= GAP_MAX and o1 - o0 > TAB + 4:
                L = o1 - o0; n = 2 if L < 45 else 3
                for m in range(n):
                    c = o0 + L * (m + 1) / (n + 1); t0, t1 = c - TAB / 2, c + TAB / 2
                    cuts[pi_]["b"].append((t0, t1)); cuts[qj]["t"].append((t0, t1)); tabs.append(("h", P[3], Q[1], t0, t1))

def split(a, b, holes):
    segs, cur = [], a
    for h0, h1 in sorted(holes):
        if h0 > cur: segs.append((cur, h0))
        cur = max(cur, h1)
    if cur < b: segs.append((cur, b))
    return segs

for i, (x0, y0, x1, y1) in enumerate(boxes):
    for a, b in split(x0, x1, cuts[i]["t"]): panel.append(line(a, y0, b, y0, "Edge.Cuts", 0.1))
    for a, b in split(x0, x1, cuts[i]["b"]): panel.append(line(a, y1, b, y1, "Edge.Cuts", 0.1))
    for a, b in split(y0, y1, cuts[i]["l"]): panel.append(line(x0, a, x0, b, "Edge.Cuts", 0.1))
    for a, b in split(y0, y1, cuts[i]["r"]): panel.append(line(x1, a, x1, b, "Edge.Cuts", 0.1))

def mousebite(n, x, y, pts):
    fp = [Sym("footprint"), Raw("panel:mousebite"), [Sym("layer"), Raw("F.Cu")], [Sym("at"), num(x), num(y)],
          [Sym("property"), Raw("Reference"), Raw("MB%d" % n), [Sym("at"), 0, 0, 0], [Sym("layer"), Raw("F.Fab")], [Sym("hide"), Sym("yes")],
           [Sym("effects"), [Sym("font"), [Sym("size"), 1, 1], [Sym("thickness"), 0.15]]]],
          [Sym("property"), Raw("Value"), Raw("pont sécable"), [Sym("at"), 0, 0, 0], [Sym("layer"), Raw("F.Fab")], [Sym("hide"), Sym("yes")],
           [Sym("effects"), [Sym("font"), [Sym("size"), 1, 1], [Sym("thickness"), 0.15]]]],
          [Sym("attr"), Sym("exclude_from_pos_files"), Sym("exclude_from_bom")]]
    for px, py in pts:
        fp.append([Sym("pad"), Raw(""), Sym("np_thru_hole"), Sym("circle"), [Sym("at"), num(px - x), num(py - y)],
                   [Sym("size"), num(HOLE), num(HOLE)], [Sym("drill"), num(HOLE)], [Sym("layers"), Raw("*.Cu"), Raw("*.Mask")]])
    return fp

nb = 0
for (o, p, q, t0, t1) in tabs:
    if o == "v":
        panel.append(line(p, t0, q, t0, "Edge.Cuts", 0.1)); panel.append(line(p, t1, q, t1, "Edge.Cuts", 0.1))
        k = int((t1 - t0) / PITCH)
        for edge in (p, q):
            pts = [(edge, t0 + PITCH / 2 + m * PITCH) for m in range(k)]
            nb += 1; panel.append(mousebite(nb, edge, (t0 + t1) / 2, pts))
    else:
        panel.append(line(t0, p, t0, q, "Edge.Cuts", 0.1)); panel.append(line(t1, p, t1, q, "Edge.Cuts", 0.1))
        k = int((t1 - t0) / PITCH)
        for edge in (p, q):
            pts = [(t0 + PITCH / 2 + m * PITCH, edge) for m in range(k)]
            nb += 1; panel.append(mousebite(nb, (t0 + t1) / 2, edge, pts))

X0, Y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
X1, Y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
panel += tail
open(out, "w", encoding="utf-8").write(dump(panel) + chr(10))
print("panneau %s : %.1f x %.1f mm, %d cartes, %d ponts sécables" % (out.split("/")[-1], X1 - X0, Y1 - Y0, len(boxes), len(tabs)))
