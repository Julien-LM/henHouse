"""Classes de nets pour le routage des 5 cartes HenHouse (modifie les .kicad_pro)."""
import json, copy, sys, os
BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")).replace("\\", "/") + "/"
PATTERNS = [("Puissance", n) for n in ("/+12V", "/VLOG", "/MOT_A", "/MOT_B", "/MOT_LOW")] + \
           [("Alim", n) for n in ("/GND", "/+5V", "/+3V3")]
for n in ["henhouse", "henhouse_moteur", "henhouse_voyants", "henhouse_ds1631", "henhouse_passerelle", "henhouse_facade", "henhouse_camir"]:
    f = BASE + n + "/" + n + ".kicad_pro"
    p = json.load(open(f, encoding="utf-8"))
    ns = p["net_settings"]
    cls = {c["name"]: c for c in ns["classes"]}
    d = cls["Default"]
    d.update(track_width=0.3, clearance=0.25, via_diameter=0.8, via_drill=0.4)
    pw = cls.get("Puissance") or copy.deepcopy(d)
    pw.update(name="Puissance", track_width=1.0, clearance=0.3, via_diameter=1.2, via_drill=0.6, priority=0)
    al = cls.get("Alim") or copy.deepcopy(d)
    al.update(name="Alim", track_width=0.6, clearance=0.25, via_diameter=1.0, via_drill=0.5, priority=1)
    d["priority"] = 2147483647
    ns["classes"] = [d, pw, al]
    ns["netclass_patterns"] = [{"netclass": c, "pattern": pat} for c, pat in PATTERNS]
    json.dump(p, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(n, "ok")
