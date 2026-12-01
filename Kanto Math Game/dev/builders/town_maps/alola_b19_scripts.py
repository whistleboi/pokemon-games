# Alola batch 19, the zone scripts (12-01; Jordan chose "decode the scripts"). Run by alola.py near its end, in its own
# namespace (MAPS, GEO, _add_person, _say...). Ultra Moon's zone scripts (kanto_handoff/alola_rom_tools/smscripts.py) say
# which line each of the file's people shows; alola_townsfolk.json holds them rewritten in our own short words. Here every
# townsperson still silent on a walked map gets theirs, standing on the file's own spot:
#   - only where that spot is open floor ('.', '"', 's') - a spot alola.py already uses (an "N": someone it scripts by
#     number, a story character) or walls off is left alone;
#   - only where they block no way through (the floor stays in one piece with them standing there);
#   - only next to floor reached from the map's ways in (nobody stranded in a pocket the reach check would flag).
# Route trainers keep their walkthrough spots: the scripts hold no trainer battle ids (ALOLA_FINDINGS.md, Zone scripts),
# so alola_townsfolk.json's "trainers" is empty and nothing is moved.
_TF19 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "alola_townsfolk.json"), encoding="utf-8"))
_FLOOR19 = '."s'
_WALK19 = set('.=s"f<>^vwo+-buapedx%$/n,[]{}:|;1345689D')   # (build_town_maps OPEN, less N / X: people block a way)


def _maps19():
    """{scene picture: map} for every walked map and room (a room's geo key is its scene: "sm_ground/A_<key>.png")."""
    out = {}

    def walk(m):
        if not isinstance(m, dict):
            return
        pic = (m.get("roofs") or {}).get("_picture") if isinstance(m.get("roofs"), dict) else None
        if isinstance(pic, dict) and "art" in m:
            out.setdefault(pic.get("f"), m)
        for r in (m.get("rooms") or {}).values() if isinstance(m.get("rooms"), dict) else ():
            walk(r)
    for m in MAPS.values():
        walk(m)
    return out


def _flood19(art, starts, block=None):
    H, W = len(art), len(art[0])
    seen, todo = set(), [t for t in starts if t != block]
    while todo:
        x, y = todo.pop()
        if (x, y) in seen or not (0 <= x < W and 0 <= y < H) or (x, y) == block or art[y][x] not in _WALK19:
            continue
        seen.add((x, y))
        todo.extend(((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    return seen


def _ways_in19(m):
    art = m["art"]
    ch = set(c for c in (m.get("exits") or {}) if not c.isupper()) | set("+-1D")
    return [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c in ch]


def _stand19(m, x, y):
    """Can someone stand at (x, y) without walling anything off?"""
    art = m["art"]
    if not (0 <= y < len(art) and 0 <= x < len(art[0])) or art[y][x] not in _FLOOR19:
        return False
    starts = _ways_in19(m)
    if not starts:
        return False
    reach = _flood19(art, starts)
    if (x, y) not in reach:
        return False
    after = _flood19(art, starts, block=(x, y))
    return len(after) == len(reach) - 1


_by_scene19 = _maps19()
B19_LINES = {"given": 0, "places": set(), "taken": 0, "walled": 0, "no_map": 0}
for _key19, _ppl19 in sorted(_TF19["people"].items()):
    _m19 = _by_scene19.get("sm_ground/%s.png" % GEO[_key19]["scene"]) if _key19 in GEO else None
    if _m19 is None:
        B19_LINES["no_map"] += len(_ppl19)
        continue
    for _n19, _p19 in sorted(_ppl19.items(), key=lambda kv: int(kv[0])):
        _gp19 = next((p for p in GEO[_key19]["people"] if p["n"] == int(_n19)), None)
        if _gp19 is None:
            continue
        _x19, _y19 = _gp19["x"], _gp19["y"]
        if _m19["art"][_y19][_x19] == "N":
            B19_LINES["taken"] += 1
            continue
        if not _stand19(_m19, _x19, _y19):
            B19_LINES["walled"] += 1
            continue
        _add_person(_m19, _x19, _y19, _say(_p19["name"], *["%s: %s" % (_p19["name"], _l) for _l in _p19["lines"]],
                                           _look="sheet:" + _p19["look"], _file_person=[_key19, int(_n19)]))
        B19_LINES["given"] += 1
        B19_LINES["places"].add(_key19)
B19_LINES["places"] = sorted(B19_LINES["places"])
