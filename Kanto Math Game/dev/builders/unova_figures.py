"""python dev/builders/unova_figures.py : give Unova's walkable towns' people their own Black 2 / White 2 walking sheets.

Reads dev/builders/town_maps/unova.py (each person's "_look": "sheet:b2_<who>.png", from the game file's sprite code via
kanto_handoff/unova_map_tools/rmxp_import.py) and writes assets/data/dungeon_sprites.json "figures" {"AREA:TEXT": {"sheet"}}:
the town screen looks people up there. Only Unova's own entries are added or replaced; the file's layout is kept (text
edit). Run after the importer, whenever people change.
    python dev/builders/unova_figures.py kalos   (11-30: Kalos's people too - its "_look"s, the fan sheets kx_<who>.png
                                                  and "mon:<n>" Pokemon, were never in the table, so its towns drew stand-ins)"""
import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))


def looks(region="unova"):
    maps = importlib.import_module("town_maps." + region).MAPS
    out = {}
    for key, m in maps.items():
        places = [m] + list((m.get("rooms") or {}).values())
        for sm in m.get("story_maps") or []:   # (a story map's people and rooms too: the frigate's later visits, 11-24)
            if isinstance(sm.get("map"), dict):
                places += [sm["map"]] + list((sm["map"].get("rooms") or {}).values())
        for place in places:
            for p in place.get("people", []):
                for o in (p if isinstance(p, list) else [p]):
                    if isinstance(o, dict) and str(o.get("_look", "")).startswith("sheet:"):
                        out[f"{key}:{o['text']}"] = {"sheet": o["_look"][6:]}
                    elif isinstance(o, dict) and str(o.get("_look", "")).startswith("pokemon:"):   # (a Pokemon: its follower sheet; the grottoes, 11-23)
                        out[f"{key}:{o['text']}"] = {"pokemon": int(o["_look"][8:])}
                    elif isinstance(o, dict) and str(o.get("_look", "")).startswith("mon:"):   # (Kalos's spelling of the same)
                        _pid, _sep, _form = o["_look"][4:].partition(":")   # ("mon:901:bloodmoon": a form's own sheet, 12-09)
                        out[f"{key}:{o['text']}"] = dict({"pokemon": int(_pid)}, **({"form": _form} if _form else {}))
                    elif isinstance(o, dict) and o.get("_look") == "none":   # (nothing drawn: the map draws it itself - Hisui's
                        out[f"{key}:{o['text']}"] = {"draw": "none"}            #  distortions, 12-03)
    return out


def many_looks(region):
    """Names more than one person on a map goes by, each with a look of their own (a crowd's "Passerby", "Student"): the table
    holds one look a name, so theirs is marked "own": whoever carries a "_look" is drawn by it (Paldea F10, 12-13:
    Levincia's crowd all wore one face)."""
    maps, out = importlib.import_module("town_maps." + region).MAPS, set()
    for key, m in maps.items():
        seen = {}
        for place in [m] + list((m.get("rooms") or {}).values()):
            for p in place.get("people", []):
                for o in (p if isinstance(p, list) else [p]):
                    if isinstance(o, dict) and o.get("text"):
                        seen.setdefault(o["text"], set()).add(str(o.get("_look") or ""))
        out |= {f"{key}:{t}" for t, s in seen.items() if len(s) > 1 and all(v.startswith(("sheet:", "mon:", "pokemon:")) for v in s)}
    return out


def main():
    region = sys.argv[1] if len(sys.argv) > 1 else "unova"
    want = looks(region)
    p = os.path.join(HERE, "..", "..", "assets", "data", "dungeon_sprites.json")
    text = open(p, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in text else "\n"
    for k in want:          # (an entry already there: taken out, to be written again)
        text = re.sub(r'%s\s*%s: \{[^{}]*\},' % (re.escape(nl), re.escape(json.dumps(k))), "", text)
    if region == "paldea":
        own = many_looks(region)
        want = {k: dict(v, own=True) if k in own else v for k, v in want.items()}
        print(len(own), "names drawn by each person's own look")
    anchor = '"figures": {'
    i = text.index(anchor) + len(anchor)
    text = text[:i] + "".join(f"{nl}    {json.dumps(k)}: {json.dumps(v)}," for k, v in sorted(want.items())) + text[i:]
    json.loads(text)
    open(p, "w", encoding="utf-8", newline="").write(text)
    print(len(want), region.title(), "people given their own sheets")


if __name__ == "__main__":
    main()
