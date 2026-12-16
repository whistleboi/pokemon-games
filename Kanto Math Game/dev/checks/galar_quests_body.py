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


def _in_code(f):   # (J14 12-15: the side features' own flags and counts, set by their modules - played for real below)
    name = f[4:].rsplit(":", 1)[0].split(".")[0] if f.startswith("num:") else f
    mods = "".join(open("src/world/galar_%s.py" % m, encoding="utf-8").read() for m in
                   ("watts", "bike", "dig", "jobs", "curry", "camps", "sweets", "cram", "armorite", "dojo", "dynamax")) + open("src/world/story_events.py", encoding="utf-8").read()
    return '"%s"' % name in mods or name.startswith(("gl_visit_play_", "gl_cafe_"))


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
        elif f.startswith("has_item:DYNAMAX_CRYSTAL_") or _in_code(f):
            _how["module"] += 1
        elif f.startswith(("beat_", "defeated_")) and any(f in json.dumps(tmaps[k]) for k in GK):
            _how["battle"] += 1
        else:
            _no.append((m["id"], f))
check(not _no, f"every flag a side page waits on can be set on the walked maps ({dict(_how)}) {_no[:6]}")
_trades = [m for m in side if m["id"] == "galar_s8"]
check(bool(_trades) and all(any((o.get("event") or {}).get("trade") and (o.get("event") or {}).get("flag") == f
                                for k in GK for o in _people(k, lambda o: True)) for f in _flat(_trades[0]["completed_flag"])),
      "Trades Round Galar: each of its flags is a trader's")

# (J14, 12-15: Watts, the Cram-o-matic, Poke Jobs, camps and curry and the rest of Galar's newer side features. Each page
#  opened as the game opens it, led from way-point to way-point, the right person really standing there for this save, the
#  thing done with the game's own module, and the page closed by it.)
print("The newer side features, played from page to page")
import random
from src.pokemon.data import Pokemon
from src.world import (galar_armorite, galar_bike, galar_camps, galar_cram, galar_curry, galar_dig, galar_dojo, galar_dynamax,
                       galar_jobs, galar_sweets, galar_watts)
_G = {m["id"]: m for m in gm}
NEW = ["galar_s%d" % n for n in range(11, 22)] + ["galar_ioa%d" % n for n in range(5, 12)]
check(all(i in _G for i in NEW), f"{len(NEW)} pages ({[i for i in NEW if i not in _G]})")


class _Pick:
    """A map screen for the modules' events: what they say is heard, a list answered by PICK (a row's value, or a function)."""
    npc_active = False

    def __init__(self):
        self.game, self.said = g, []

    def show_message(self, lines, callback=None):
        self.said += lines
        if callback:
            callback()
    show_dialogue = show_message


def _do(ev, picks):
    """Run a person's event, answering its lists with picks in turn."""
    from src.states.systems import pick_list as _pl
    st, left, real, change = _Pick(), list(picks), _pl.PickListState, g.change_state

    class P:
        def __init__(self, game, back, title, rows, chose):
            self.rows, self.chose = rows, chose
    _pl.PickListState = P

    def to(s):
        if isinstance(s, P) and left:
            w = left.pop(0)
            s.chose(w(s.rows) if callable(w) else w)
    g.change_state = to
    try:
        import importlib
        importlib.import_module("src.world." + ev["world"]).event(st, ev, ev.get("lines") or [], lambda ls: st.said.extend(ls) or True)
    finally:
        _pl.PickListState, g.change_state = real, change
    return st.said


def _who(step):
    """The people on a way-point's tile, as this save sees them."""
    m = tmaps[step["area"]]
    m = m["rooms"][step["room"]] if step.get("room") else m
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for spot, o in zip(ns, m.get("people") or []):
        if spot == tuple(step["at"]):
            return [c for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict) and guide._ok(story, c.get("condition"), step["area"])]
    return []


def _mon(pid, lv=60):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=1.0)
    p.level = lv
    p.current_hp = p.get_max_hp()
    return p


def _fresh(*on):
    for k in [k for k in flags if str(k).startswith(("gl_", "visited_"))]:
        flags.pop(k)
    story.inventory.clear()
    story.starting_region = story.active_store = "GALAR"
    flags.update({f: True for f in ("gl_registered", "gl_moto_center", "gl_wa_met", "galar_version") + on})
    flags["galar_version"] = "SHIELD"
    story.current_area_key = "MOTOSTOKE"
    guide._CACHE.clear()


def _at_den(step, n):
    story.current_area_key = step["area"]
    flags.pop("gl_watts_dens", None)
    for _ in range(40):   # (a den a day)
        if galar_watts.watts(story) >= n:
            break
        galar_watts.at_den(story)
        flags.pop("gl_watts_dens", None)
    return galar_watts.watts(story) >= n


def _play(mid, act, on=()):
    """From its opening to its end: [what went wrong]. act(step, its person's event) does what the way-point is for."""
    m = _G[mid]
    _fresh()
    if story.check_requirements(m["condition"], region="GALAR"):
        early = set((m["condition"].get("flag") if isinstance(m["condition"].get("flag"), list) else [m["condition"].get("flag")])) - {None}
        if not early <= {"gl_registered", "gl_moto_center", "gl_wa_met"}:
            return ["open before its time"]
    _fresh(*on)
    if "item" in m["condition"]:
        story.inventory[m["condition"]["item"]] = 1
    if "when" in m["condition"] and "curry" in m["condition"]["when"]:
        galar_curry.record(story, 1, 2)
    if not story.check_requirements(m["condition"], region="GALAR"):
        return ["its page doesn't open"]
    for turn in range(80):
        if story.mission_flag_done(m):
            return []
        s = guide.current_step(g, m)
        if not s:
            return ["no way-point and not done"]
        if s["area"] != story.current_area_key and not guide.path_to(g, story.current_area_key, s["area"]):
            return ["no way to " + s["area"]]
        story.current_area_key = s["area"]
        den = "den" in s["label"].lower() or "Lair" in s["label"]
        ppl = _who(s)
        if not den and not ppl:
            return ["%s: nobody at %s %s" % (s["label"], s["area"], s["at"])]
        before = json.dumps([flags, story.inventory], default=str, sort_keys=True)
        act(s, (ppl[0].get("event") or {}) if ppl else {})
        if json.dumps([flags, story.inventory], default=str, sort_keys=True) == before:
            return ["%s: nothing happens there" % s["label"]]
    return ["still open after 80 way-points"]


def _set(s, ev):
    """An ordinary map event: its flags (a battle won), its item."""
    for f in [ev.get("flag")] + [(ev.get("battle") or {}).get("victory_flag")]:
        if f:
            flags[f] = True
    for k, n in (ev.get("gift_item") or {}).items():
        story.inventory[k] = story.inventory.get(k, 0) + n


def _report(mid, act, on=()):
    bad = _play(mid, act, on)
    check(not bad, f"{mid} {_G[mid]['title']} ({bad or 'opened, led and closed'})")


_team, _pc = list(story.player_team), list(story.pc_pokemon)
_first = lambda rows: rows[0][1]
_report("galar_s11", lambda s, ev: _at_den(s, 50) if not ev else galar_watts.buy(g, *galar_watts.stock(g, ev["trader"])[0]))
_report("galar_s12", lambda s, ev: _at_den(s, next(n for k, n in ((0, 1000), (1, 3000), (2, 5000)) if flags.get("gl_bike_up", 0) == k)) if not ev else
        [galar_watts.buy(g, *r[:2]) for r in galar_watts.stock(g, ev["trader"]) if r[0] == "ROTOM_BIKE_UPGRADE"])
check(not story.check_requirements(dict(_G["galar_s12"]["condition"]), region="GALAR") if flags.update(gl_bike_paint="white") is None else False,
      "the Bike Lady's paint job comes fully upgraded: the upgrades' page is put away")
_report("galar_s13", lambda s, ev: _at_den(s, 500) if not ev else _do(ev, [True]), ("visited_WILD_AREA_NORTH",))


def _jobs(s, ev):
    if galar_jobs.state(story)["out"]:
        _now = galar_jobs.NOW
        galar_jobs.NOW = lambda: _now() + 90000
        _do(ev, [])
        galar_jobs.NOW = _now
        return
    n = next(k for k in galar_jobs.board(story, g) if k not in galar_jobs.SEMINARS)
    want_ = galar_jobs.jobs(g)[n]["type"]
    pid = next(i for i in range(1, 800) if want_ is None or want_ in [str(t).upper() for t in (g.loader.fetch_specific(i).get("types") or [])])
    most = galar_jobs.MOST[galar_jobs.jobs(g)[n]["tier"]]
    story.pc_pokemon[:] = [_mon(pid, 20) for _ in range(most)]
    galar_jobs.send(story, n, 24, range(most), g)


_report("galar_s14", _jobs)
story.pc_pokemon[:] = _pc


def _curry(s, ev):
    from src.states.galar_camp import CampVisitState
    c = galar_camps.camp(g, ev)
    check(c is not None and "curry" in open("src/states/galar_camp.py", encoding="utf-8").read(), f"{ev.get('who')}'s camp is there to cook at")
    galar_curry.record(story, galar_curry.kind(c["key"], ["ORAN_BERRY"]), 2)


_report("galar_s15", _curry, ("visited_GALAR_ROUTE_3",))


def _king(s, ev):
    if ev["who"] == "king":
        return _do(ev, [])
    story.money = 9999999
    _do(ev, [_first])
    have = len(galar_curry.dex(story))
    for no in range(1, have + (10 if ev["who"] == "rolling" else 60)):
        galar_curry.record(story, min(no, 151), 2)


_fire = list(story.badges.get("GALAR") or [])
story.badges["GALAR"] = ["FIRE"]
_report("galar_s16", _king)
story.badges["GALAR"] = _fire


def _tent(s, ev):
    galar_camps.mark(story, galar_camps.camp(g, ev), "play")


_report("galar_s17", _tent, ("visited_GALAR_ROUTE_3",))
_report("galar_s18", lambda s, ev: galar_sweets.after_battle(g, {"cafe": ev["cafe"]}, True))
_report("galar_s19", _set, ("visited_HAMMERLOCKE",))
_report("galar_s20", _set, ("visited_WYNDON",))


def _gift(s, ev):
    if ev:
        galar_dynamax.TODAY = lambda d=galar_dynamax.TODAY(): d + __import__("datetime").timedelta(days=1)
        return galar_dynamax.gift(story)
    k = next((k for k in story.inventory if k.startswith("DYNAMAX_CRYSTAL_")), None)
    if k and not galar_dynamax.crystal_raid(story):
        ok_, _l = galar_dynamax.use_crystal(g, k[len("DYNAMAX_CRYSTAL_"):])
        story.inventory.pop(k)
    galar_dynamax.crystal_done(story)


_today = galar_dynamax.TODAY
_report("galar_s21", _gift, ("beat_galar_champion",))
galar_dynamax.TODAY = _today
_IOA = ("gl_ioa_arrived", "gl_ioa_door", "gl_ioa_mustard1")


def _dojo(s, ev):
    galar_watts.add(story, 500)
    if ev["world"] == "galar_cram":
        return _do(ev, ["pay"])
    _do(ev, ["dig"] if ev["who"] == "ma" else [_first])


_report("galar_ioa5", _dojo, _IOA)
_report("galar_ioa6", _dojo, _IOA)


def _regina(s, ev):
    story.player_team[:] = [_mon(galar_dojo.regina_ask(story)[0], 20)]
    _do(ev, ["yes"])


_report("galar_ioa7", _regina, _IOA + ("gl_bike_water",))


def _doctor(s, ev):
    from src.world import galar_marks
    _d = galar_marks.isle_dex_done
    galar_marks.isle_dex_done = lambda st: True
    for c in _who(s):
        _set(s, c.get("event") or {})
    galar_marks.isle_dex_done = _d


_report("galar_ioa8", _doctor, _IOA)
_LATE = _IOA + ("gl_ioa_trial1", "gl_ioa_soup", "gl_ioa_final")
_report("galar_ioa9", _set, _LATE)


def _spar(s, ev):
    if not galar_dojo.spar(story)["run"]:
        story.player_team[:] = [_mon(p) for p in (4, 37, 58)]
        galar_dojo.start(story, "FIRE", [0, 1, 2])
    galar_dojo.won(story)


_report("galar_ioa10", _spar, _LATE)


def _honey(s, ev):
    galar_watts.add(story, 10000)
    _do(ev, [10000])


_report("galar_ioa11", _honey, _LATE)
check([k for k, _p in galar_dojo.drinks(story)] == ["FRESH_WATER"], "and Honey's 30,000 W really is the vending machine")
story.player_team[:] = _team
_fresh()
check(guide._ok(story, "num:gl_none:1") is False and not guide._ok(story, "num:gl_none.x:1"), "a count nothing has kept yet is none")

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
