# A Lumiose City game and nothing else (12-15, the encyclopedia's and the hub's blockers): no Kalos party, no region's storage
# linked - the harness links them all, which hid that a Wild Zone or Hyperspace sent you off to Kalos. Played here: through
# a gate and out again, Hyperspace's portal, a rift and its core, the same party and Bag all the way; then the story's own
# chain from its first flag: every Wild Zone opens, Zygarde and the Mega Dimension's last steps can be reached.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_za_trip
import json
import re

from src.states.overworld import CityState, PlayState, AreaTransitionState   # noqa: F401 (unova_lib's town() / walked())
from src.world import donuts, kalos_mega_dimension as zmd, kalos_wild_zones as wz

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_ad = json.load(open("assets/data/kalos_area_data.json", encoding="utf-8"))
AREAS = _ad["REGION_START"]["LUMIOSE"]["shares_areas"]["areas"]
WALK = ("CityState", "WalkTownState", "PlayState", "DungeonState", "HyperspaceState")


def opts(o):
    return o if isinstance(o, list) else [o]


def near(area, text):
    m = _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and c.get("text") == text for c in opts(o)):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


def arrive(area):
    """Play on until you're standing in area (or 30 seconds went by)."""
    for _ in range(40):
        settle(45)
        if story.current_area_key == area and type(g.current_state).__name__ in WALK:
            break
    settle(60)
    return g.current_state


def mine(where):
    """Still the Lumiose game's own party and Bag, its own region's clock."""
    ids = [int(p.id) for p in story.player_team if p]
    check(story.get_current_region() == "LUMIOSE" and story.active_store == "LUMIOSE" and ids == [152]
          and story.inventory.get("MOON_STONE", 0) == 7 and not story.story_flags.get("pending_starter")
          and not (story.region_stores.get("KALOS") or {}).get("team"),
          f"{where}: Lumiose's party and Bag ({story.current_area_key}, {story.active_store}, {ids})")


print("1) a Lumiose City game: no Kalos party, nothing linked")
mon = mk(152)
story.linked_regions = set()
story.region_stores.clear()
story.badges.clear()
flags = story.story_flags
for k in [k for k in flags if "kalos" in k or k.startswith("xy_")]:
    flags.pop(k)
story.starting_region = "LUMIOSE"
flags.update({"lumiose_active": True, "za_started": True, "received_starter_lumiose": True, "za_starter": 152, "move_offer_lumiose": True})
for _k, _m in _tm.items():   # (the streets' own scenes seen: a save after Main Mission 42)
    if _k in AREAS:
        for _part in [_m] + list((_m.get("rooms") or {}).values()):
            for _sc in _part.get("scenes") or []:
                if _sc.get("flag") and not str(_sc["flag"]).startswith("zmd_"):
                    flags[_sc["flag"]] = True
flags["za_mm02"] = True
story.current_area_key = "LUMIOSE_CITY"
story.player_team = [mon]
story.inventory["MOON_STONE"] = 7
mine("at the start")

print("2) a Wild Zone, in and out")
n = wz.today(story, 0)
st = town("LUMIOSE_CITY", near("LUMIOSE_CITY", "Wild Zone gate"))
talk(st, "Wild Zone gate")
arrive(wz.area(n))
check(story.current_area_key == wz.area(n), f"the gate opens on {wz.area(n)} ({story.current_area_key})")
mine("in the zone")
out = next(t if isinstance(t, str) else t[0] for t in _tm[wz.area(n)]["exits"].values())
g.change_state(AreaTransitionState(g, out))
arrive(out)
mine("out again")

print("3) Hyperspace: the portal, a rift, its core, and home")
flags["zmd_hm1"] = True
spot = near("LUMIOSE_SOUTH_WEST", "Hyperspace portal")
st = town("LUMIOSE_SOUTH_WEST", spot)
portal = [c for o in _tm["LUMIOSE_SOUTH_WEST"]["people"] for c in opts(o) if isinstance(c, dict) and c.get("text") == "Hyperspace portal"]
flags.pop("zmd_hm0", None)
check(portal and not any(st._shown(c) for c in portal), "no portal before Hyperspace Mission 0")
flags["zmd_hm0"] = True
check(any(st._shown(c) for c in portal), "after it: there, with no Voltage Badge")
st = town("LUMIOSE_SOUTH_WEST", spot)
talk(st, "Hyperspace portal")
arrive("HYPERSPACE_LUMIOSE")
mine("in the hub")
flags[donuts.FLAG] = donuts.bake(["PECHA_BERRY", "PECHA_BERRY", "PECHA_BERRY"])
st = town("HYPERSPACE_LUMIOSE", near("HYPERSPACE_LUMIOSE", "Rift 1"))
talk(st, "Rift 1")
cur = until(("HyperspaceState",), 1500)
check(type(cur).__name__ == "HyperspaceState", f"a donut opens Rift 1 ({type(cur).__name__})")
mine("in the rift")
core = (flags.get(donuts.RUN) or {}).get("core")
check(bool(core), "the rift has its core")
if core:
    story.current_area_key = core[0]
    g.dungeon_state = None
    cs = PlayState(g); g.change_state(cs); settle(10)
    cs.run.player = (core[1], core[2] + 1) if cs.run.floor.walkable(core[1], core[2] + 1) else (core[1], core[2])
    cs.anim = 0
    cs.update(); settle(5)
    check(zmd.points(story) > 0, f"the core: Survey Points for Corbeau ({zmd.points(story)})")
    arrive("HYPERSPACE_LUMIOSE")
    check(story.current_area_key == "HYPERSPACE_LUMIOSE", f"back at the hub ({story.current_area_key})")
st = town("HYPERSPACE_LUMIOSE", near("HYPERSPACE_LUMIOSE", "Portal to Lumiose"))
talk(st, "Portal to Lumiose")
arrive("LUMIOSE_SOUTH_WEST")
check(story.current_area_key == "LUMIOSE_SOUTH_WEST", f"home to the street ({story.current_area_key})")
mine("home")

print("4) the story's chain, from its first flag")
FLAG = re.compile(r"^(za|zmd)_[a-z0-9_]+$")
steps = []


def sets(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in ("condition", "until"):
                continue
            if k in ("flag", "victory_flag") and isinstance(v, str):
                out.add(v)
            elif k == "also_flags":
                out.update(v)
            sets(v, out)
    elif isinstance(o, list):
        for v in o:
            sets(v, out)
    return out


def walk(o, area):
    if isinstance(o, dict):
        if "action" in o or "trigger" in o:
            steps.append((area, o.get("text") or o.get("flag"), o.get("condition") or [], sets(o, set())))
        for k, v in o.items():
            if k != "condition":
                walk(v, area)
    elif isinstance(o, list):
        for v in o:
            walk(v, area)


def met(c, have):
    """A condition that can come true with these story flags: only za_ / zmd_ flags and badges count (a Lumiose game has none)."""
    if isinstance(c, list):
        return all(met(x, have) for x in c)
    if isinstance(c, dict):
        return any(met(x, have) for x in c["any"]) if "any" in c else True
    if c.startswith("not:"):
        return True
    if c.endswith("_badge") or c.startswith(("xy_", "beat_kalos")):
        return False
    return c in have if FLAG.match(c) else True


def way_in(area, have):
    """Can you get there: a zone once it's opened or pinned, Hyperspace through its portal or a distortion."""
    if area.startswith("WILD_ZONE_"):
        k = int(area.rsplit("_", 1)[1])
        return wz.OPENS[k] in have or (k in wz.PINS and all(f in have for f in wz.PINS[k][0]))
    if area == "HYPERSPACE_LUMIOSE":
        return any(met(c["condition"], have) for c in portal)
    return True


for a in AREAS:
    if a in _tm:
        walk(_tm[a], a)
have = {"lumiose_active", "za_started", "za_starter"}
while True:
    new = set().union(set(), *(s[3] for s in steps if way_in(s[0], have) and met(s[2], have))) - have
    if not new:
        break
    have |= new
need = set(wz.OPENS.values())
check(not need - have, f"every flag a Wild Zone waits on comes up in the story ({sorted(need - have)})")
check(all(way_in(wz.area(k), have) for k in wz.ZONES), "all twenty Wild Zones open")
for f, what in (("za_mm40", "Mable's Alphas and Xerneas"), ("za_zygarde", "Zygarde on Prism Tower"), ("za_mm42", "Z-A's last mission"),
                ("zmd_hm1_call", "the survey's first 7,000 points"), ("zmd_darkrai", "Darkrai"), ("zmd_groudon", "Groudon"),
                ("zmd_kyogre", "Kyogre"), ("zmd_rayquaza", "Rayquaza")):
    check(f in have, f"{what} can be reached ({f})")
stuck = sorted({f"{s[0]}: {s[1]}" for s in steps if any(isinstance(c, str) and FLAG.match(c) for c in s[2])
                and not (way_in(s[0], have) and met(s[2], have))})
check(not stuck, f"nothing of Z-A's waits on a flag nobody sets ({stuck[:6]})")
check(way_in("HYPERSPACE_LUMIOSE", have), "and Hyperspace's portal opens, where the survey's points come from")

print(f"##### {len(fails)} failures")
