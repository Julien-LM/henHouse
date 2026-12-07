"""Chargement des symboles des bibliothèques KiCad (avec résolution de « extends »)."""
import copy, os, re
from sexpr import parse, find, findall, Sym

KICAD = os.path.join(os.environ["LOCALAPPDATA"], "Programs", "KiCad", "10.0", "share", "kicad")
SYMDIR = os.path.join(KICAD, "symbols")
_cache = {}

def _lib(name):
    if name not in _cache:
        path = name if os.path.isfile(name) else os.path.join(SYMDIR, name + ".kicad_sym")
        _cache[name] = parse(open(path, encoding="utf-8").read())
    return _cache[name]

def _raw(lib, name):
    for s in findall(_lib(lib), "symbol"):
        if s[1] == name:
            return s
    raise KeyError(lib + ":" + name)

def load(lib_id, libfile=None):
    """Renvoie le symbole aplati, renommé « lib_id », prêt pour lib_symbols."""
    lib, name = lib_id.split(":", 1)
    s = copy.deepcopy(_raw(libfile or lib, name))
    ext = find(s, "extends")
    if ext:
        parent = load(lib + ":" + ext[1], libfile)
        pname = ext[1]
        props = {p[1]: p for p in findall(s, "property")}
        out = [Sym("symbol"), lib_id]
        for item in parent[2:]:
            if isinstance(item, list) and item[0] == "property" and item[1] in props:
                out.append(props.pop(item[1]))
            elif isinstance(item, list) and item[0] == "symbol":
                sub = copy.deepcopy(item)
                sub[1] = re.sub("^" + re.escape(pname.split(":")[-1]), name, sub[1])
                out.append(sub)
            else:
                out.append(item)
        for p in props.values():
            out.append(p)
        return out
    s[1] = lib_id
    return s

def pins(sym):
    """Liste des broches : dict(unit, number, name, x, y, angle, type)."""
    base = sym[1].split(":")[-1]
    res = []
    for sub in findall(sym, "symbol"):
        m = re.match(re.escape(base) + r"_(\d+)_(\d+)$", sub[1])
        unit, style = (int(m.group(1)), int(m.group(2))) if m else (0, 1)
        if style not in (0, 1):
            continue
        for p in findall(sub, "pin"):
            at = find(p, "at")
            res.append(dict(unit=unit, number=find(p, "number")[1], name=find(p, "name")[1],
                            x=float(at[1]), y=float(at[2]), angle=int(float(at[3])) if len(at) > 3 else 0,
                            type=str(p[1])))
    return res
