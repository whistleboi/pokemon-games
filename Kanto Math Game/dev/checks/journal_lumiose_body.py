# Lumiose's newer Journal (J13, 12-15): the 21 side missions of Kalos G9, the whole Mega Dimension (Kalos G12) and Raging
# Lightning's new opening, each played from its first page: at every way-point the marker's place can be reached by the maps' own
# ways (the Wild Zone gates, Hyperspace's portal), somebody or a scene really stands there and does what the step waits on
# (on this save's flags), and the page closes. Then the marker itself on the real maps: the portal, a gate, a rift's core.
#   bash dev/checks/run.sh journal_lumiose
import json
import re

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town())
from src.world import donuts, guide, quest_book as qb, kalos_mega_dimension as zmd, kalos_wild_zones as wz

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
prog = g.loader.area_data["STORY_PROGRESSION"]
missions = {m["id"]: m for m in g.loader.area_data["JOURNAL_MISSIONS"]}
MAIN = ["kalos_zmd%02d" % n for n in range(1, 23)]
SIDE = ["kalos_za%d" % n for n in range(211, 232)] + ["kalos_zmd23", "kalos_zmd24"]
flags = story.story_flags
STARS = ("PINAP_BERRY", "WATMEL_BERRY", "BELUE_BERRY", "NANAB_BERRY", "DURIN_BERRY")


def fresh(*on):
    for k in [k for k in flags if str(k).startswith(("za_", "zmd_", "hyperspace_", "xy_")) or "kalos" in str(k)]:
        flags.pop(k)
    story.linked_regions = set(); story.region_stores.clear(); story.badges.clear()
    story.starting_region = "LUMIOSE"; story.active_store = "LUMIOSE"
    flags.update({"lumiose_active": True, "za_started": True, "received_starter_lumiose": True, "za_starter": 152, "move_offer_lumiose": True})
    for f in on:
        flags[f] = True
    story.tracked_mission = None
    story.current_area_key = "LUMIOSE_CITY"; story.last_area_key = None
    guide._CACHE.clear()


def opts(o):
    return o if isinstance(o, list) else [o]


def part_of(area, room):
    return (tm[area].get("rooms") or {})[room] if room else tm[area]


def all_set(ev, out):
    """Every flag an event (or its stages / battle / course) sets."""
    if isinstance(ev, dict):
        for k in ("flag", "victory_flag"):
            if isinstance(ev.get(k), str):
                out.add(ev[k])
        out.update(ev.get("also_flags") or [])
        for k, v in ev.items():
            if k not in ("condition", "until"):
                all_set(v, out)
    elif isinstance(ev, list):
        for v in ev:
            all_set(v, out)
    return out


def scenes(area, room):
    """The scenes that play here by themselves now, one after another."""
    again = True
    while again:
        again = False
        for s in part_of(area, room).get("scenes") or []:
            if s.get("flag") and not flags.get(s["flag"]) and guide._ok(story, s.get("condition"), area):
                out = (s.get("event") or {}).get("arena_out")
                flags[s["flag"]] = True
                for f in (s.get("event") or {}).get("also_flags") or []:
                    flags[f] = True
                again = True
                if out:
                    flags.pop(donuts.RUN, None)
                    story.current_area_key = out["to"]


def use(area, room, at, want):
    """Whoever stands on a tile, as this save sees them: their words had. -> what they are, or None."""
    m = part_of(area, room)
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for spot, o in zip(ns, m.get("people") or []):
        if spot != tuple(at):
            continue
        for c in opts(o):
            if not isinstance(c, dict) or not guide._ok(story, c.get("condition"), area):
                continue
            ev = c.get("event") or {}
            if c.get("action") == "DONUT":
                star = next((list(b) for k, (b, _n, need, done) in zmd.SPECIALS.items() if zmd.DN_WANT == k), None)
                flags[donuts.FLAG] = (zmd.special(story, star) if star else None) or donuts.bake(["PECHA_BERRY"] * 3)
                return "donut"
            if ev.get("distortion"):
                d, have = ev["distortion"], flags.get(donuts.FLAG)
                if not have or (d.get("donut") and have.get("special") != d["donut"]):
                    return None
                flags.pop(donuts.FLAG); flags[donuts.RUN] = {"theme": "x", "left": 600, "core": None, "arena": True}
                story.current_area_key = d["to"]
                return "distortion"
            if ev.get("travel"):
                story.current_area_key = ev["travel"]
                return "way"
            stages = [s for s in ev.get("stages") or [] if not flags.get(s.get("flag"))]
            for s in stages[:1]:
                if not all(guide._ok(story, r, area) or str(r).startswith("world:kalos_story:item:") for r in s.get("ready") or []):
                    return None
            got = all_set(stages[0] if ev.get("stages") and stages else ev, set())
            for f in got:
                flags[f] = True
            return "person" if got else None
    return None


def wanted(d):
    return [x for v in (d["any"] if isinstance(d, dict) else [d]) for x in [v]]


def play(mid):
    """A mission's way-points in turn, from its first page to its last: [what went wrong]."""
    m = missions[mid]
    bad, turns = [], 0
    if not story.check_requirements(m["condition"], region="LUMIOSE"):
        return ["its page doesn't open"]
    while not flags.get(m["completed_flag"]):
        turns += 1
        s = guide.current_step(g, m)
        if s is None or turns > 90:
            return bad + ["no way-point and not done (%s)" % turns]
        here = story.current_area_key
        if here != s["area"]:
            path = guide.path_to(g, here, s["area"])
            if not path:
                return bad + ["%s: no way from %s" % (s["label"], here)]
            story.current_area_key = s["area"]
        want = [w for w in wanted(s["done"]) if str(w).startswith("world:kalos_mega_dimension:donut:")]
        zmd.DN_WANT = want[0].rsplit(":", 1)[1] if want else None
        if s.get("rift_core"):
            flags.pop(donuts.RUN); zmd.add_core(story, 0); story.current_area_key = guide_hub
            did = "core"
        elif s["label"] == "The rifts":
            if not flags.pop(donuts.FLAG, None):
                return bad + ["at the rifts with no donut"]
            flags[donuts.RUN] = {"theme": "x", "left": 600, "core": ["HYPERSPACE_LUMIOSE_NORTH", 60, 40]}
            story.current_area_key = "HYPERSPACE_LUMIOSE_PLAZAS"
            did = "rift"
        else:
            before = dict(flags)
            scenes(s["area"], s.get("room"))
            did = "scene" if flags != before else use(s["area"], s.get("room"), s["at"], s["done"])
            if did != "distortion" and story.current_area_key == s["area"]:
                scenes(s["area"], s.get("room"))
        if not did:
            return bad + ["%s at %s %s: nothing there does it" % (s["label"], s["area"], s["at"])]
        if s["label"] == "Fossil dealer":   # (the fossil picked: in the Bag)
            story.inventory["OLD_AMBER"] = 1
    return bad


guide_hub = "HYPERSPACE_LUMIOSE"
zmd.DN_WANT = None
flags_mm = ["za_mm%02d" % n for n in range(1, 43)]

print("The pages")
chs = {c["mission"]: c for a in qb.table(g)["LUMIOSE"] for c in a["chapters"]}
check(all(i in missions and missions[i]["region"] == "LUMIOSE" for i in MAIN + SIDE), f"{len(MAIN)} Mega Dimension pages, {len(SIDE)} side pages")
check(all(i in chs for i in MAIN + SIDE), f"each has its Quest Book chapter ({[i for i in MAIN + SIDE if i not in chs]})")
check(all(missions[i].get("steps") for i in MAIN + SIDE), "and its way-points")
asked = {f for a in prog if a.startswith("LUMIOSE") for p in [tm.get(a) or {}] for r in [p] + list((p.get("rooms") or {}).values())
         for o in r.get("people") or [] for c in opts(o) if isinstance(c, dict) for f in all_set(c.get("event"), set())
         if re.fullmatch(r"za_sm\d{3}", f)}
told = {m["completed_flag"] for m in missions.values() if isinstance(m.get("completed_flag"), str)}
check(len(asked) >= 32 and not {f for f in asked if f not in told and f + "_trade" not in told},
      f"every side mission on the streets has a page ({len(asked)}; without: {sorted(f for f in asked if f not in told and f + '_trade' not in told)})")

print("The Mega Dimension, from Z-A's last mission to Rayquaza")
fresh(*flags_mm)
for i in MAIN:
    guide._CACHE.clear()
    led = (guide.tracked_mission(g) or {}).get("id")
    bad = ([] if led == i else ["the Journal leads to %s" % led]) + play(i)
    check(not bad, f"{i} {missions[i]['title']} ({bad or 'led to its end'})")
    if bad:
        flags[missions[i]["completed_flag"]] = True
        flags.pop(donuts.RUN, None); flags.pop(donuts.FLAG, None); story.current_area_key = "LUMIOSE_PLAZAS"
check(flags.get("zmd_rayquaza") and flags.get("zmd_darkrai"), "Darkrai, then Groudon, Kyogre and Rayquaza")

print("Raging Lightning opens after Rayquaza, and is led to Zeraora")
m = missions["kalos_zaex3"]
flags.update({"za_ex1": True, "za_ex2": True})
check(story.check_requirements(m["condition"], region="LUMIOSE"), "its page opens once Rayquaza's caught")
_ray = flags.pop("zmd_rayquaza")
check(not story.check_requirements(m["condition"], region="LUMIOSE"), "and not before (the boy isn't there yet)")
flags["zmd_rayquaza"] = _ray
seen = []
for f, d in (("za_ex3_candy", None), ("zmd_candy", None), (donuts.FLAG, {"special": "plasma", "name": "Plasma-Glazed Donut"}), ("za_ex3_rogue", None), ("za_zeraora", None)):
    seen.append((guide.current_step(g, m) or {}).get("label"))
    flags[f] = d or True
check(seen[0] == "Boy" and seen[1] == "Ansha" and seen[2].startswith("Ansha:") and seen[3:] == ["Portal", "Zeraora"], f"its way-points in turn ({seen})")

print("The side missions")
fresh(*flags_mm)
for i in SIDE:
    if i == "kalos_zmd23":
        flags.update({f: True for f in ("zmd_ansha", "zmd_butter", "zmd_shop", "zmd_hm0", "zmd_hm1", "zmd_hm3")})
    bad = play(i)
    check(not bad, f"{i} {missions[i]['title']} ({bad or 'led to its end'})")
    story.current_area_key = "LUMIOSE_CITY"

print("The four Wild Zone missions: through the gates")
fresh(*flags_mm, "za_mm40_mable")
for i, n in (("kalos_za92", 3), ("kalos_za93", 5), ("kalos_za94", 9)):
    check(bool(guide.path_to(g, "LUMIOSE_CENTRICO", wz.area(n))), f"{missions[i]['title']}: a way into Wild Zone {n} ({guide.path_to(g, 'LUMIOSE_CENTRICO', wz.area(n))})")
for f in ("za_alpha_steelix", "za_alpha_gallade", "za_alpha_pangoro", "za_mm40_report"):
    flags[f] = True
guide._CACHE.clear()
check(bool(guide.path_to(g, "LUMIOSE_CENTRICO", wz.area(11))), "Xerneas: a way into Wild Zone 11")

print("The marker on the real maps")


def near(area, at):
    r = tm[area]["art"]
    return next((x, y) for d in range(1, 9) for x in range(at[0] - d, at[0] + d + 1) for y in range(at[1] - d, at[1] + d + 1)
                if 0 <= y < len(r) and 0 <= x < len(r[y]) and r[y][x] == "." and abs(x - at[0]) + abs(y - at[1]) >= 2)


def aim(st, mid):
    guide._CACHE.clear()
    return st._guide_aim(missions[mid])


fresh(*flags_mm, "zmd_ansha", "zmd_butter", "zmd_shop", "zmd_hm0", "zmd_hm1")
flags[donuts.FLAG] = donuts.bake(["PECHA_BERRY"] * 3)
story.tracked_mission = "kalos_zmd03"
st = town("LUMIOSE_SOUTH_WEST", near("LUMIOSE_SOUTH_WEST", (48, 86)))
got = aim(st, "kalos_zmd03")
check(got and (None, (48, 86)) in got[0], f"with a donut: Hyperspace's portal ({got})")
st = town("HYPERSPACE_LUMIOSE", (6, 5))
got = aim(st, "kalos_zmd03")
check(got and got[1] == "The rifts", f"in the hub: the rifts ({got})")
flags.pop(donuts.FLAG)
got = aim(st, "kalos_zmd03")
check(got and (None, (2, 6)) in got[0], f"with none: the hub's own Ansha ({got})")
# (before Z-A's end, Yveltal's half done: the two halves open together and the Journal leads Yveltal's first)
fresh(*flags_mm[:39], "za_mm40a", "za_mm40_mable", "za_alpha_steelix", "za_alpha_gallade", "za_mm41_vinnie", "za_mm41_call", "za_yveltal", "za_mm41")
story.tracked_mission = "kalos_za94"
st = town("LUMIOSE_NORTH_EAST", near("LUMIOSE_NORTH_EAST", (52, 40)))
got = aim(st, "kalos_za94")
check(got and (None, (52, 40)) in got[0], f"Alpha Pangoro: the Wild Zone gate's staff ({got})")
fresh(*flags_mm, "zmd_ansha", "zmd_butter", "zmd_shop", "zmd_hm0", "zmd_hm1")
story.tracked_mission = "kalos_zmd03"
key = next(iter(donuts.themes(g)))
mon = mk(152); story.player_team = [mon]
flags[donuts.FLAG] = donuts.bake(["PECHA_BERRY"] * 3)
st = town("HYPERSPACE_LUMIOSE", (3, 3))
talk(st, "Rift 1")
cur = until(("HyperspaceState",), 1500)
core = (flags.get(donuts.RUN) or {}).get("core")
check(type(cur).__name__ == "HyperspaceState" and core, f"in a rift ({type(cur).__name__}, core {core})")
guide._CACHE.clear()
s = guide.current_step(g, missions["kalos_zmd03"])
check(s and s["label"] == "Rift core" and s["area"] == core[0] and s["at"] == core[1:], f"in a rift: its core ({s and (s['area'], s['at'])})")

print(f"##### {len(fails)} failures")
