# Land and sea, shared (Checks 12-06; Jordan 12-06 to Kanto: "swimming trainers and pokemon cannot be on land, and vice
# versa"). kanto_maps, orange_maps, sinnoh_maps, hisui_b9 and unova_b13 each had their own copy of this scan; Kalos and
# Alola use this one too. Run it in the suite's globals after check() and mk() are set:
#     exec(open("dev/checks/land_sea_lib.py", encoding="utf-8").read())
# then e.g.
#     _wrong, _n = ls_trainers(KEYS, town_maps, ls_pool_classes())
#     check(not _wrong, f"...: every Swimmer in the water, every other trainer on land ({_n}) {_wrong[:6]}")
#     _mw, _nm = ls_mons(KEYS, town_maps)
#     check(not _mw, f"...: no sea Pokemon on land, no land Pokemon out on the sea {_mw[:6]}")
# A figure's own tile (X a trainer, N a person or Pokemon) hides its ground, so its four neighbours decide.
#   rule="most" (default): what most of the four are - "sea", "land" or "edge" (a tie: never wrong).
#   rule="none_beside" (Orange: 5.7's Fishermen stand on a sandbar's edge): wrong only with none of the right ground beside.

LS_SEA = "o[]{}:~q"   # (the art's water tiles)
LS_SWIM = ("SWIMMER", "TUBER", "SIS_AND_BRO", "SIS AND BRO")   # (in the water: a head in the waves, a child in a float ring)
LS_SEA_ONLY = {72, 73, 90, 91, 116, 117, 118, 119, 120, 121, 129, 130, 131, 170, 171, 211, 222, 223, 224, 226, 230, 318, 319,
               320, 321, 349, 350, 366, 367, 368, 369, 370, 382, 456, 457, 458, 489, 490, 550, 902, 904}
# (fish, jellyfish, shells, Lapras, Corsola, Finneon, Mantyke, Phione, Manaphy, Basculin and its Hisui forms: none walks on land)
LS_FLOAT = {201}   # (Unown float: anywhere)


def ls_sides(a, x, y, rocks=()):
    """(sea, land) among the four tiles around (x, y); doors, figures and walls (c X # N) count for neither. rocks: the
    map's "rock_spots" (a rock out at sea: land; Alola 12-06). A figure standing on one is on land: (0, 4)."""
    if (x, y) in rocks:
        return 0, 4
    s = l = 0
    for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if 0 <= v < len(a) and 0 <= u < len(a[v]):
            c = a[v][u]
            s, l = (s, l + 1) if (u, v) in rocks else (s + 1, l) if c in LS_SEA else (s, l + 1) if c not in "cX#N" else (s, l)
    return s, l


def ls_ground(a, x, y, rocks=()):
    s, l = ls_sides(a, x, y, rocks)
    return "sea" if s > l else "land" if l > s else "edge"


def _ls_rocks(m):
    return {tuple(p) for p in (m.get("rock_spots") or [])}


def _ls_wrong(a, x, y, in_sea, rule, rocks=()):
    s, l = ls_sides(a, x, y, rocks)
    if rule == "none_beside":
        return (l and not s) if in_sea else (s and not l)
    return (l > s) if in_sea else (s > l)


def ls_parts(key, m):
    """A map's walked parts: itself, its rooms, its floors, its story maps."""
    m = m if isinstance(m, dict) else {}
    return ([(key, m)] + [(f"{key}@{rn}", r) for rn, r in (m.get("rooms") or {}).items()]
            + [(f"{key}#{i}", f) for i, f in enumerate(m.get("floors") or [])]
            + [(f"{key}~{i}", sm.get("map") or {}) for i, sm in enumerate(m.get("story_maps") or []) if isinstance(sm, dict)])


def ls_pool_classes():
    """{area: {trainer name: CLASS}} from every trainer_pool in the loaded area data."""
    out = {}
    for sec in g.loader.area_data.values():
        for k, a in (sec.items() if isinstance(sec, dict) else []):
            for t in ((a.get("trainer_pool") or []) if isinstance(a, dict) else []):
                if isinstance(t, dict) and t.get("name"):
                    out.setdefault(k, {})[t["name"]] = str(t.get("class") or "").upper()
    return out


def _ls_battlers(m, a):
    """People (N) who battle: (x, y, name, CLASS) for an option with event.battle.class (Alola's Natasha, Route 8's
    Karate Family)."""
    ns = [(x, y) for y, r in enumerate(a) for x, c in enumerate(r) if c == "N"]
    for (x, y), p in zip(ns, m.get("people") or []):
        for o in (p if isinstance(p, list) else [p]):
            b = ((o.get("event") or {}).get("battle") or {}) if isinstance(o, dict) else {}
            if isinstance(b, dict) and b.get("class") and str(b["class"]).upper() != "POKEMON":   # (a wild battle: ls_mons)
                yield x, y, str(o.get("text") or b.get("name") or ""), str(b["class"]).upper()
                break


def ls_trainers(keys, tm, classes=None, cls=None, swim=LS_SWIM, free=(), rule="most", people=False):
    """Trainers on the wrong ground: (["MAP name (x, y)", ...], how many looked at). A trainer's class is cls(key, name)
    if given, else classes[key][name]; none = not looked at. swim: classes that belong in the water; free: classes
    that may stand either way (Platinum's Tubers walk the beaches). people=True: battling people (N with
    event.battle.class, not POKEMON - a wild one is ls_mons's) are looked at too: cls(key, name) if it gives a class,
    else their own (Alola 12-06: a cls that knows only trainer_spots no longer hides them).
    A map's "rock_spots" count as land."""
    wrong, seen = [], 0
    for key in keys:
        for nm, m in ls_parts(key, tm.get(key)):
            a, rocks = m.get("art") or [], _ls_rocks(m)
            xs = [(x, y) for y, r in enumerate(a) for x, c in enumerate(r) if c == "X"]
            todo = []
            for (x, y), w in zip(xs, m.get("trainer_spots") or []):
                w = w if isinstance(w, str) else str((w or {}).get("name", "")) if isinstance(w, dict) else ""
                todo.append((x, y, w, cls(key, w) if cls else (classes or {}).get(key, {}).get(w, "")))
            if people:
                todo += [(x, y, w, (cls(key, w) if cls else "") or c) for x, y, w, c in _ls_battlers(m, a)]
            for x, y, w, c in todo:
                if not c:
                    continue
                seen += 1
                if any(k in c for k in free):
                    continue
                if _ls_wrong(a, x, y, any(k in c for k in swim), rule, rocks):
                    wrong.append(f"{nm} {w} ({x}, {y}) on {ls_ground(a, x, y, rocks)}")
    return wrong, seen


def ls_mons(keys, tm, rule="most", sea_only=None):
    """Pokemon standing on maps (a person whose look is mon:<id>) on the wrong ground: no sea-only kind on land, no land
    kind out on the sea (Water and Flying kinds, and Unown, may be over it). sea_only: a region's own list in place of
    LS_SEA_ONLY (Hisui's: Legends: Arceus puts its Phione on Seaside Hollow's dry floor). (wrong list, how many looked at)."""
    sea_only = LS_SEA_ONLY if sea_only is None else sea_only
    wrong, seen = [], 0
    for key in keys:
        for nm, m in ls_parts(key, tm.get(key)):
            a, rocks = m.get("art") or [], _ls_rocks(m)
            ns = [(x, y) for y, r in enumerate(a) for x, c in enumerate(r) if c == "N"]
            for (x, y), p in zip(ns, m.get("people") or []):
                for o in (p if isinstance(p, list) else [p]):
                    lk = str(o.get("_look") or "") if isinstance(o, dict) else ""
                    i = lk[4:].split(":")[0].split("_")[0]
                    if not lk.startswith("mon:") or not i.isdigit():
                        continue
                    i, seen = int(i), seen + 1
                    if i in LS_FLOAT:
                        continue
                    ty = {str(t).lower() for t in (mk(i).types or [])}
                    if (i in sea_only and _ls_wrong(a, x, y, True, rule, rocks)) or \
                       (i not in sea_only and not {"water", "flying"} & ty and _ls_wrong(a, x, y, False, rule, rocks)):
                        wrong.append(f"{nm} {o.get('text')} #{i} ({x}, {y}) on {ls_ground(a, x, y, rocks)}")
    return wrong, seen
