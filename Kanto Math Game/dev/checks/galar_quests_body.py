# Galar's Quest Book side pages and Feats (12-07, the Region Checklist's Journal / Quest Book row, Galar's card): every side
# page names steps on the walked maps, and every flag a page waits on (its start, its steps, its end) is one the walked maps
# can really set - an event there, a world hook that counts what the maps hand out, or the game's own code. Also Galar's
# own Feats (Max Raids, Dynamax, Gigantamax, Dynamax Adventures, the wilds) and the counts that feed them.
#   bash dev/checks/run.sh galar_quests
import collections
import os

exec(open("dev/checks/quest_book_lib.py", encoding="utf-8").read())

GK = [k for k, m in tmaps.items() if str(((m.get("roofs") or {}).get("_picture") or {}).get("f", "")).startswith("sw_")]
gm = [m for m in g.loader.area_data["JOURNAL_MISSIONS"] if "GALAR" in ((m.get("condition") or {}).get("required_region"),
                                                                       (m.get("condition") or {}).get("start_region"))]
side = [m for m in gm if str(m.get("type")).upper() == "SIDE"]

print("Galar's side pages")
check(len(side) >= 23, f"Galar has its side pages ({len(side)})")
_titles = " | ".join(m["title"] for m in side)
_want = ["The Battle Tower", "The Isle of Armor", "Diglett Wanted", "The Crown Tundra", "The Galarian Star Tournament",
         "The Wild Area", "The Pokemon Nursery", "Fossils from the Wild Area", "Ball Guy", "Trades Round Galar"]
check(all(t in _titles for t in _want), f"the side content each has its page ({[t for t in _want if t not in _titles]})")
_ids = [m["id"] for m in gm]
check(len(_ids) == len(set(_ids)), "no two Galar pages share an id")
_done = [json.dumps(m.get("completed_flag")) for m in side]
check(len(_done) == len(set(_done)), f"no two side pages end on the same flag ({sorted({d for d in _done if _done.count(d) > 1})})")
_bad = []
for m in side:
    for s in m.get("steps") or []:
        mm = tmaps.get(s.get("area"))
        if mm is None or s.get("area") not in GK:
            _bad.append((m["id"], s.get("area"), "not a walked Galar map"))
            continue
        if s.get("room"):
            mm = (mm.get("rooms") or {}).get(s["room"])
            if mm is None:
                _bad.append((m["id"], s["area"], s["room"], "no such room"))
                continue
        x, y = (s.get("at") or [None, None])[:2]
        if x is None or not (0 <= y < len(mm["art"]) and 0 <= x < len(mm["art"][y])):
            _bad.append((m["id"], s.get("label"), s.get("at"), "off the map"))
check(not _bad, f"every step is on a walked Galar map or room, at a tile ({_bad[:4]})")

# (what the walked maps set: an event's flag / quiz_flag / the like, anywhere on Galar's maps and in their rooms; and
#  visited_<place> for every walked place)
SETK = {"flag", "quiz_flag", "victory_flag", "catch_flag", "set_flag", "set_flags", "flags", "set", "done_flag", "also_flag"}
setters = collections.defaultdict(set)


def _walk(o, k):
    if isinstance(o, dict):
        for kk, v in o.items():
            if kk in ("condition", "lines"):
                continue
            if kk in SETK:
                for x in (v if isinstance(v, list) else [v]):
                    if isinstance(x, str):
                        setters[x].add(k)
            _walk(v, k)
    elif isinstance(o, list):
        for v in o:
            _walk(v, k)


for _k in GK:
    _walk(tmaps[_k], _k)
for _k in GK:
    setters["visited_" + _k].add(_k)
_src = {p: open(p, encoding="utf-8").read() for p in ("src/world/max_lair.py", "src/world/galar_cup.py", "src/states/systems/town_services.py",
                                                      "src/states/overworld/town_menu.py", "src/world/galar_story.py")}


def _people(key, pred):
    """Everyone on a walked map (and its rooms) that pred likes."""
    out = []

    def w(o):
        if isinstance(o, dict):
            if pred(o):
                out.append(o)
            for v in o.values():
                w(v)
        elif isinstance(o, list):
            for v in o:
                w(v)
    w(tmaps.get(key) or {})
    return out


def _gives(item):
    return any(item in json.dumps(tmaps[k]) for k in GK)


# (the flags the game's own code sets, each with the proof it's reached from the walked maps)
CODE = {
    "gl_ct_adventure1": lambda: '"gl_ct_adventure1"' in _src["src/world/max_lair.py"] and "flags[ADVENTURE1] = True" in _src["src/world/max_lair.py"]
                                and bool(_people("CROWN_TUNDRA", lambda o: "max_lair" in json.dumps(o.get("event") or {}))),
    "gl_ct_clue4": lambda: "flags[CLUE4] = True" in _src["src/world/max_lair.py"],
    "gl_cup_wins": lambda: 'f["gl_cup_wins"]' in _src["src/world/galar_cup.py"],
    "gl_ct_tomb_wins": lambda: any('"count_wins": "gl_ct_tomb_wins"' in json.dumps(tmaps[k]) for k in GK),
    "revived_fossil_STOW_ON_SIDE": lambda: 'revival_flag = f"revived_fossil_{story.current_area_key}"' in _src["src/states/systems/town_services.py"]
                                           and '"fossil_lab"' in _src["src/states/overworld/town_menu.py"]
                                           and bool(_people("STOW_ON_SIDE", lambda o: o.get("text") == "Cara Liss" and o.get("target") == "fossil_lab"))
                                           and all(_gives(f) for f in ("FOSSILIZED_BIRD", "FOSSILIZED_DRAKE", "FOSSILIZED_FISH", "FOSSILIZED_DINO")),
}


def _world(arg):
    """A world:galar_story condition a page waits on, and that what it counts is on the maps."""
    if arg.startswith("count:"):
        pre, n = arg[6:].rsplit(":", 1)
        return sum(1 for f in setters if f.startswith(pre)) >= int(n)
    if arg.startswith("diglett_"):
        return sum(1 for f in setters if f.startswith("gl_ioa_dig_") and f[11:].isdigit()) >= int(arg[8:])
    if arg.startswith("items:"):
        item, n = arg[6:].rsplit(":", 1)
        return _gives(item)
    if arg.startswith("wins_since:"):
        name, n = arg[11:].rsplit(":", 1)
        return CODE.get(name, lambda: False)()
    return False


def _flat(c):
    if isinstance(c, dict) and "any" in c:
        return [y for x in c["any"] for y in _flat(x)]
    if isinstance(c, (list, tuple)):
        return [y for x in c for y in _flat(x)]
    return [c] if isinstance(c, str) else []


_how, _no = collections.Counter(), []
for m in side:
    _need = _flat(m.get("completed_flag")) + _flat((m.get("condition") or {}).get("flag")) \
        + [y for s in m.get("steps") or [] for y in _flat(s.get("done"))]
    for f in _need:
        if f in setters:
            _how["maps"] += 1
        elif f.startswith("world:galar_story:") and _world(f[len("world:galar_story:"):]):
            _how["world"] += 1
        elif f in CODE and CODE[f]():
            _how["code"] += 1
        elif f.startswith(("beat_", "defeated_")) and any(f in json.dumps(tmaps[k]) for k in GK):
            _how["battle"] += 1
        else:
            _no.append((m["id"], f))
check(not _no, f"every flag a side page waits on can be set on the walked maps ({dict(_how)}) {_no[:6]}")
_trades = [m for m in side if m["id"] == "galar_s8"]
check(bool(_trades) and all(any((o.get("event") or {}).get("trade") and (o.get("event") or {}).get("flag") == f
                                for k in GK for o in _people(k, lambda o: True)) for f in _flat(_trades[0]["completed_flag"])),
      "Trades Round Galar: each of its flags is a trader's")

print("Galar's Feats")
_gf = {f["id"]: f for f in ft["GALAR"]}
check({"raids", "dynamax", "gmax", "lair", "wilds"} <= set(_gf), f"Galar's own Feats: Max Raids, Dynamax, Gigantamax, Dynamax Adventures, the wilds ({sorted(_gf)})")
check(all(p in GK for p in _gf["wilds"]["places"]), "Into the Wilds: every place is a walked Galar map")
_given = [t for f in ft["GALAR"] for tier in f["tiers"] for t in ([tier[1]["tm"]] if isinstance(tier[1].get("tm"), str) else (tier[1].get("tm") or []))]
check(all(t in tms for t in _given) and len(_given) == len(set(_given)), "Galar's Feat TMs: real TMs, none twice")
_used = set(re.findall(r"TM\d{3}", json.dumps([tmaps[k] for k in GK]) + open("assets/data/galar_area_data.json", encoding="utf-8").read()))
_new = [t for i in ("raids", "dynamax", "gmax", "lair", "wilds") for tier in _gf[i]["tiers"] for t in ([tier[1]["tm"]] if tier[1].get("tm") else [])]
check(not (set(_new) & _used), f"the new Feats' TMs aren't handed out on Galar's maps ({sorted(set(_new) & _used)})")
story.starting_region = "GALAR"
story.enter_region("GALAR")
_tt = set(tutors.tutor_tms(g, "GALAR"))   # (Galar's own: with no area set the current region reads as Hoenn, 12-14)
check(not (set(_new) & _tt), f"nor taught by Galar's tutors ({sorted(set(_new) & _tt)})")
_code = {"raids": ("src/states/battle.py", '"raids"'), "gmax_caught": ("src/states/battle.py", '"gmax_caught"'),
         "dynamax": ("src/states/battle_gimmicks.py", '"dynamax"'), "lair_runs": ("src/world/max_lair.py", '"lair_runs"')}
check(all(("_feats.note(" in open(p, encoding="utf-8").read() and w in open(p, encoding="utf-8").read()) for p, w in _code.values()),
      "each new count is noted where it happens (the raid catch, the Dynamax button, a Dynamax Adventure's end)")
story.current_area_key = "WYNDON"
for _f in ("raids", "dynamax", "gmax_caught", "lair_runs"):
    feats.note(story, _f, 50)
_vals = {f["id"]: feats.value(story, f, "GALAR") for f in ft["GALAR"] if f["id"] in ("raids", "dynamax", "gmax", "lair")}
check(all(v >= 50 for v in _vals.values()), f"the counts feed their Feats ({_vals})")
_paid = feats.pay(story)
check(any("Max Raider" in l for l in _paid) and any("Dynamax Adventurer" in l for l in _paid), f"and they pay ({len(_paid)} lines)")
for _p in _gf["wilds"]["places"]:
    flags["visited_" + _p] = True
check(feats.value(story, _gf["wilds"], "GALAR") == len(_gf["wilds"]["places"]), "Into the Wilds counts every part once visited")

print(f"\n##### {fails} failures")
