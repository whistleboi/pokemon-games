# The Journal's side pages for the newer side features outside Galar (J14, 12-15): 57 pages from Kanto to Paldea, each played
# from closed to done on a new game of its region. The page stays shut until what opens it; at every way-point a way leads
# there by the maps' own roads and the right person, desk or place is really there on that save; the page closes at the end
# and only then. Then the features that kept no record: the real code run, and its page's mark set.
#   bash dev/checks/run.sh journal_sides
exec(open("dev/checks/quest_book_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True

from src.world import paldea_teachers as teachers
W = {}
# region: (where its walk starts, the pages)
PAGES = {
    "KANTO": ("VIRIDIAN_CITY", ["kanto_s_powder", "kanto_s_numbers", "sevii_s_tower"]),
    "JOHTO": ("CHERRYGROVE_CITY", ["johto_s_week", "johto_s_pots", "johto_s_seals", "johto_s_athlon", "johto_s_safari", "johto_s_frontier"]),
    "HOENN": ("OLDALE_TOWN", ["hoenn_s_ash", "hoenn_s_tents", "hoenn_s_cosplay", "hoenn_s_lisia", "hoenn_s_hill", "hoenn_s_maison"]),
    "SINNOH": ("JUBILIFE_CITY", ["sinnoh_s_honey", "sinnoh_s_underground", "sinnoh_s_spiritomb", "sinnoh_s_contest", "sinnoh_s_press", "sinnoh_s_scarves",
                                  "sinnoh_s_frontier", "sinnoh_s_villa", "sinnoh_s_ramanas"]),
    "UNOVA": ("NIMBASA_CITY", ["b2_s_harlequins", "b2_s_pokestar", "b2_s_radar"]),
    "ORRE": ("PHENAC_CITY", ["orre_s12", "orre_s13", "orre_s14", "orre_s15", "orre_s16"]),
    "KALOS": ("LUMIOSE_CITY", ["kalos_s16", "kalos_s17", "kalos_s18", "kalos_s19"]),
    "ALOLA": ("HEAHEA_CITY", ["alola_s3", "alola_s4", "alola_s5", "alola_s6", "alola_s7", "alola_s8", "alola_s9", "alola_s10"]),
    "HISUI": ("HISUI_JUBILIFE", ["hisui_s_post", "hisui_s_distortion", "hisui_s_charm"]),
    "PALDEA": ("PALDEA_MESAGOZA_WEST", ["paldea_s1", "paldea_s2", "paldea_s3", "paldea_s4", "paldea_s5", "paldea_s6", "paldea_s7", "paldea_s8", "paldea_s9", "paldea_s10"])}
NO_STEPS = {"b2_s_radar", "alola_s4", "alola_s5", "hisui_s_distortion"}   # (from the C-Gear, the MENU, or out in the wilds)
STARTS = {"b2_s_pokestar": "VIRBANK_CITY"}
# Tiles that are a place and not a person: the dome's door, a honey tree, Spiritomb's tower
PLACES = {("POKEATHLON_DOME", 40, 13), ("FLOAROMA_MEADOW", 36, 44), ("SINNOH_ROUTE_209", 54, 43)}
# What a save has by then besides the page's own opening (what else the person there waits for)
ALSO = {"kanto_s_numbers": ["misty_date_done"], "orre_s14": ["xd_le_c5"], "alola_s10": ["al_olivia_trial"],
        "kalos_s17": []}
ITEMS = {"kalos_s17": "TMV_PASS"}   # (the train to Kiloude City)
BADGES = {"KANTO": ["BOULDER", "CASCADE", "THUNDER", "RAINBOW", "SOUL", "MARSH", "VOLCANO", "EARTH"], "JOHTO": ["ZEPHYR", "HIVE", "PLAIN"]}
DAY, DAYS, _special = [0], ("mon", "tue", "wed", "thu", "fri", "sat", "sun"), type(story).special_condition
FORCE = {}   # (a "world:" condition met by hand: 32 talks in the Underground, 20 Totem Stickers)


def special(self, c):
    if isinstance(c, str):
        if c.startswith("weekday:"):
            return DAYS[DAY[0]] in c[8:].split(",")
        if c in FORCE:
            return FORCE[c]
        if c.startswith("world:leader_phone:can:SURGE"):   # (he wants to see a Pikachu: not this check's party)
            return not flags.get("kanto_phone_SURGE")
    return _special(self, c)


type(story).special_condition = special
_visited0 = {k for k in flags if str(k).startswith("visited_")}
_linked0, _store0 = set(story.linked_regions or ()), story.active_store   # (Kanto and Johto: one save)
_flags0 = {k: v for k, v in flags.items() if k not in _visited0}


def fresh(region):
    flags.clear()
    flags.update({k: v for k, v in _flags0.items() if not str(k).startswith(("beat_", "received_"))})
    story.inventory.clear()
    story.linked_regions = set(_linked0) if region in ("KANTO", "JOHTO") else set()
    story.region_stores.clear()
    story.badges.clear()
    story.starting_region = region
    story.active_store = _store0 if region in ("KANTO", "JOHTO") else region
    for r in BADGES:
        story.badges[r] = []
    story.badges[region] = []
    story.tracked_mission = None
    story.current_area_key, story.last_area_key = PAGES[region][0], None
    FORCE.clear()
    guide._CACHE.clear()


def put(c):
    """Make a done / opening condition true, as the game would have left it."""
    if isinstance(c, list):
        return [put(x) for x in c]
    if isinstance(c, dict):
        return put(c["any"][0])
    c = str(c)
    if c.startswith("num:"):
        path, n = c[4:].rsplit(":", 1)
        _put(path, int(n))
    elif c.startswith("in:"):
        path, what = c[3:].rsplit(":", 1)
        v = _get(path) or []
        _put(path, v + [what])
    elif c.startswith("has_item:"):
        story.inventory[c[9:]] = 1
    elif c.startswith("has_") and c.endswith("_badge"):
        story.badges.setdefault(story.starting_region, []).append(c[4:-6].upper())
    elif c.startswith("world:hisui_story:rank:"):
        story.badges["HISUI"] = ["STAR_%d" % n for n in range(1, int(c.rsplit(":", 1)[1]) + 1)]
    elif c.startswith("weekday:"):
        DAY[0] = DAYS.index(c[8:])
    elif c.startswith("world:"):
        FORCE[c] = True
    else:
        flags[c] = True


def _get(path):
    v = flags
    for k in path.split("."):
        v = v.get(k) if isinstance(v, dict) else None
    return v


def _put(path, val):
    ks, v = path.split("."), flags
    for k in ks[:-1]:
        v = v.setdefault(k, {})
    v[ks[-1]] = val


def there(s):
    """Who or what a way-point stands on, as this save sees it (None: nothing)."""
    if not s.get("at"):
        return "the place"
    if (s["area"], *s["at"]) in PLACES:
        return "the place"
    m = tmaps[s["area"]]
    m = m["rooms"][s["room"]] if s.get("room") else m["floors"][s["floor"]] if s.get("floor") is not None else m
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for spot, o in zip(ns, m.get("people") or []):
        if spot != tuple(s["at"]):
            continue
        for c in (o if isinstance(o, list) else [o]):
            if isinstance(c, str):
                return c
            for d in (c["any"] if "any" in c else [c]):
                if guide._ok(story, d.get("condition"), s["area"]) and guide._flag_ok(story, d["flag_condition"] if d.get("flag_condition") else "not x_none"):
                    return d.get("text")
    return None


def opens(region, m):
    """The page shut, then open."""
    c = m["condition"]
    fresh(region)
    if story.check_requirements(c, region=region):
        return "open on a new game"
    for k, v in c.items():
        for f in (v if isinstance(v, list) else [v]):
            if k in ("flag", "when"):
                put(f)
            elif k == "visited":
                flags["visited_" + f] = True
            elif k == "item":
                story.inventory[f] = 1
            elif k == "region_badges_min":
                story.badges[region] = ["B%d" % n for n in range(f)] + story.badges[region]
    if not story.check_requirements(c, region=region):
        return "doesn't open"
    if any(k in c for k in ("flag",)) and str(c["flag"]).startswith(("beat_", "['beat_")) or m["id"] in ("orre_s16",):
        story.badges[region] = BADGES.get(region) or ["B%d" % n for n in range(8)]
    if region == "PALDEA":   # (its roads open with its story: a save that has been through it)
        for x in missions.values():
            if x.get("type") == "MAIN" and x["id"].startswith("paldea_") or x["id"].startswith(("kitakami_", "indigo_")):
                put([t["done"] for t in x.get("steps") or [] if t.get("done")] + [x["completed_flag"]])
    if m["id"] in ITEMS:
        story.inventory[ITEMS[m["id"]]] = 1
    for f in ALSO.get(m["id"], ()):
        flags[f] = True
    return None


def play(region, i):
    m = missions[i]
    bad = opens(region, m)
    if bad:
        return [bad]
    story.current_area_key = STARTS.get(i, PAGES[region][0])
    if not m.get("steps"):
        put(m["completed_flag"])
        return [] if i in NO_STEPS and story.mission_flag_done(m) else ["no way-points, or it doesn't close"]
    seen, idle = [], 0
    for turn in range(300):
        if story.mission_flag_done(m):
            if len({x[0] for x in seen}) < len({json.dumps([s["area"], s.get("room"), s.get("at")]) for s in m["steps"]}):
                return ["closed before every way-point was led to (%s)" % len(seen)]
            return []
        s = guide.current_step(g, m)
        if s is None:   # (another day; or what the next one waits for)
            idle += 1
            if idle > 8:
                w = next((x for x in m["steps"] if not guide._ok(story, x["done"])), None)
                if w is None or not w.get("when") or idle > 9:
                    return ["no way-point and not done"]
                put(w["when"])
                idle = 0
            DAY[0] = (DAY[0] + 1) % 7
            continue
        idle = 0
        here = story.current_area_key
        if here != s["area"]:
            path = guide.path_to(g, here, s["area"])
            if not path:
                return ["%s: no way from %s to %s" % (s["label"], here, s["area"])]
        story.current_area_key = s["area"]
        flags["visited_" + s["area"]] = True
        who = there(s)
        if not who:
            return ["%s: nobody at %s %s %s" % (s["label"], s["area"], s.get("room") or s.get("floor"), s["at"])]
        seen.append((json.dumps([s["area"], s.get("room"), s.get("at")]), who))
        W.setdefault(i, []).append(who)
        if i == "paldea_s2":   # (one story step at a time: the teacher moves on)
            w = s["done"].split(".")[1].split(":")[0]
            flags.setdefault("pd_teachers", {})[w] = flags["pd_teachers"].get(w, 0) + 1
            continue
        put(s["done"])
    return ["still open after 300 way-points"]


print("Each page, from closed to done")
for region, (start, ids) in PAGES.items():
    print(" ", region)
    check(start in tmaps and all(i in missions and missions[i].get("region") == region for i in ids), f"{len(ids)} pages, listed under their region")
    for i in ids:
        _met = teachers.met
        if i == "paldea_s2":   # (every lesson had: each teacher's next step open)
            teachers.met = lambda story, need: True
        bad = play(region, i)
        teachers.met = _met
        check(not bad, f"{i} {missions[i]['title']} ({bad or ', '.join(dict.fromkeys(W.get(i, ['no way-points'])))})")
_all = [i for _s, ids in PAGES.values() for i in ids]
check(len(_all) == len(set(_all)) == 57, f"57 pages in all ({len(_all)})")
check(all(all(not missions[i].get(k) for k in ("steps",)) == (i in NO_STEPS) for i in _all), "only the Dream Radar, the plaza's two and the distortions go without way-points")

# ------------------------------------------------------------------ the features that kept no record: the real code
print("The marks the features leave")
from src.pokemon.data import Pokemon
from src.states.systems import pick_list as _pl
import random

said = []


class _St:
    """Enough of a town's screen: what's said, and what comes after it."""
    game, area_key, is_resuming = g, "X", False

    def show_message(self, ls, callback=None, **k):
        said.extend(ls)
        if callback:
            callback()

    def _remember(self):
        pass


def run(fn, picks=()):
    """fn() with its lists answered by picks (each: rows -> the value)."""
    from src.states.overworld import common
    left, real, change, say = list(picks), _pl.PickListState, g.change_state, common._say_then

    class P:
        def __init__(self, game, back, title, rows, chose, *a, **k):
            self.rows, self.chose = rows, chose

    def to(s):
        if isinstance(s, P) and left:
            s.chose(left.pop(0)(s.rows))
    _pl.PickListState, g.change_state = P, to
    common._say_then = lambda st, ls, then=None, *a, **k: (said.extend(ls or []), then and then())[0]
    try:
        fn()
    finally:
        _pl.PickListState, g.change_state, common._say_then = real, change, say


def mark(flag, what, fn, picks=()):
    fresh("KANTO")
    said.clear()
    fn0 = fn()   # (sets the scene; gives the act back)
    if flags.get(flag):
        return check(False, f"{what}: marked before anything's done")
    err = None
    try:
        run(fn0, picks)
    except Exception as e:
        err = repr(e)
    check(bool(flags.get(flag)), f"{what} ({err or flag}{'' if flags.get(flag) else ' ' + str(said[-2:])})")


show = lambda ls, *a, **k: said.extend(ls or []) or True
st = _St()
first = lambda rows: rows[0][1]
_team = list(story.player_team)


def mon(pid, lv=30):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=1.0)
    p.level, p.current_hp = lv, p.get_max_hp()
    return p


def _powder():
    from src.world import berry_powder as b
    story.inventory["POWDER_JAR"] = 1
    flags["got_powder_jar"] = True
    flags["berry_powder"] = 5000
    return lambda: b.event(st, {}, [], show)


def _ash():
    from src.world import ash
    story.inventory["SOOT_SACK"] = 1
    ash.add(story, 5000)
    return lambda: ash.trade(g, "BLUE_FLUTE", 250)


def _press():
    from src.world import news_press as n
    story.player_team[:] = [mon(25)]
    flags["news_press"] = {"want": 25, "day": n._today()}
    return lambda: n.event(st, {}, [], show)


def _honey():
    from src.world import honey_trees as h
    story.inventory["HONEY"] = 1
    _p, h.pick = h.pick, lambda *a, **k: None

    def go():
        try:
            h.slather(st, [36, 44, 20])
        finally:
            h.pick = _p
    return go


def _post():
    from src.world import hisui_village as v
    flags[v.MP] = 100000
    return lambda: v.event(st, {"trade_shop": True}, [], show)


def _chef():
    from src.world import paldea_tera_chef as c
    from src.pokemon import zpower
    p = mon(25)
    story.player_team[:] = [p]
    story.inventory["FIRE_TERA_SHARD"] = zpower.SHARDS_TO_CHANGE
    return lambda: said.extend(c.cook(story, p, "FIRE"))


mark("berry_powder_traded", "Berry Powder swapped for medicine", _powder, [first])
mark("ash_glass", "a flute blown from ash", _ash)
mark("news_press_done", "the News Press's picture brought in", _press)
mark("honey_tree_used", "Honey on a tree", _honey)
mark("hi_post_traded", "something off the Trading Post's shelf", _post, [first])
mark("pd_tera_meal", "a meal of Tera Shards", _chef)
story.player_team[:] = _team
# (the long ones - a tower climbed, a card cleared, a Contest won, an auction, a distortion - are marked on the line that gives their
#  prize: the same block that already kept the record beside it)
for f, path, beside in (("tt_cleared", "src/world/trainer_tower.py", "tt_best_"), ("th_cleared", "src/world/trainer_hill.py", "th_beaten_"), ("bingo_any", "src/world/battle_bingo.py", "bingo_card_"),
                        ("sc_won_any", "src/states/super_contest.py", "flags[key]"), ("pd_auction_won", "src/world/paldea_auction.py", "story.money = purse - top"), ("hi_distortion_met", "src/world/hisui_distortions.py", "next_wave")):
    ls = open(path, encoding="utf-8").read().splitlines()
    at_ = [n for n, l in enumerate(ls) if '"%s"' % f in l]
    check(len(at_) == 1 and any(beside in l for l in ls[max(0, at_[0] - 1):at_[0] + 2]), f"{f} is set beside its feature's own record ({path})")

print("The Journal's new conditions")
fresh("KALOS")
flags["xy_opower"] = {"have": ["exp"]}
check(guide._ok(story, "in:xy_opower.have:exp") and not guide._ok(story, "in:xy_opower.have:pp") and not guide._ok(story, "in:nothing.have:pp"), "in:<list>:<key>")
check(not story.mission_flag_done({"completed_flag": "has_item:SEAL_CASE"}), "has_item: as a page's end: not yet")
story.inventory["SEAL_CASE"] = 1
check(story.mission_flag_done({"completed_flag": "has_item:SEAL_CASE"}), "and once you have it")
from src.world import paldea_teachers as _te
fresh("PALDEA")
_w = next(iter(_te.STORIES))
_home = _te.HOME[_w]
check(_te.condition(story, f"{_w}:{_home}") and not _te.condition(story, f"ready:{_w}:{_home}"), "a teacher with nothing new to say stands at home, without a marker")
print(f"##### {fails} failures")
