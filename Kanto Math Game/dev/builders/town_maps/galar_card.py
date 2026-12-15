# Galar G9 (12-15): the boutiques' clerks run the fitting room (your Gym uniforms) and Ballonlea's artist by the
# southern house gives TM Acrobatics to someone in Fire colours (src/world/galar_card.py). Run by galar.py (exec).
def _g9_people(m):
    for o in m.get("people", []):
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, dict):
                yield c


_g9_n = 0
for _room in (WH["rooms"]["boutique"], MO["rooms"]["boutique"], HL["rooms"]["boutique"], CI["rooms"]["boutique"],
              WY["rooms"]["boutique"]):
    for _c in _g9_people(_room):
        if _c.get("text") == "Boutique clerk":
            _c["event"] = {"world": "galar_card", "fitting": True,
                           "lines": list((_c.get("event") or {}).get("lines") or []) + ["Clerk: Want to use the fitting room?"]}
            _g9_n += 1
assert _g9_n == 5, _g9_n
for _c in _g9_people(BL):
    if _c.get("text") == "Artist":
        _c["event"] = {"world": "galar_card", "acrobatics": True, "lines": list((_c.get("event") or {}).get("lines") or [])}
        _g9_n += 1
assert _g9_n == 6, _g9_n
