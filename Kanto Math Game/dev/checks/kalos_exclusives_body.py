# Kalos version exclusives in both versions (Jordan 12-01): Cyllage's Gentleman (Whipped Dream / Sachet, the other after the
# Voltage Badge), the Tower of Mastery guru's other bug stone after the Mega Ring, Sycamore's other Charizardite once a
# Charizard is in a Kalos Hall of Fame team (SIDE kalos_s15). Played in X and in Y. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_exclusives
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def spot(area, room, has):
    """An open tile beside the person whose options include one matching has(option)."""
    m = _tm[area]["rooms"][room]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        opts = [c for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
        if any(has(c) for c in opts):
            return opts[0]["text"], next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None, None


def visit(area, room, has):
    who, at = spot(area, room, has)
    if at is None:
        check(False, f"someone in {area} {room}")
        return
    st = town(area, at, room=room)
    ok = talk(st, who)
    settle(300)
    print(f"      ({who!r} talked={ok}: {said[-2:]} | {type(g.current_state).__name__} | {[k for k in inv if k in ('WHIPPED_DREAM', 'SACHET')]})")


def gives(item):
    return lambda c: item in json.dumps(c)


inv = story.inventory
for ver in ("X", "Y"):
    print(f"== version {ver}")
    for k in [k for k in flags if k.startswith(("xy_", "beat_kalos", "hall_of_fame"))]:
        flags.pop(k)
    flags.update({"received_starter_kalos": True, "kalos_version": ver})
    for k in ("WHIPPED_DREAM", "SACHET", "PINSIRITE", "HERACRONITE", "CHARIZARDITE_X", "CHARIZARDITE_Y", "MEGA_RING"):
        inv.pop(k, None)
    story.badges["KALOS"] = ["BUG", "CLIFF"]
    mine, other = ("WHIPPED_DREAM", "SACHET") if ver == "X" else ("SACHET", "WHIPPED_DREAM")
    visit("CYLLAGE_CITY", "house_cream", gives("WHIPPED_DREAM"))
    check(inv.get(mine, 0) >= 1 and not inv.get(other, 0), f"Cyllage: {mine} first")
    visit("CYLLAGE_CITY", "house_cream", gives("WHIPPED_DREAM"))
    check(not inv.get(other, 0), f"Cyllage: no {other} before the Voltage Badge")
    story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE"]
    visit("CYLLAGE_CITY", "house_cream", gives("WHIPPED_DREAM"))
    check(inv.get(other, 0) >= 1, f"Cyllage: the {other} after the Voltage Badge")

    bug = "HERACRONITE" if ver == "X" else "PINSIRITE"
    flags["xy_tower_rival_battled"] = True
    visit("SHALOUR_CITY", "guru", gives(bug))
    check(not inv.get(bug, 0), f"guru: no {bug} before the Mega Ring")
    flags["xy_mega_ring_got"] = True; inv["MEGA_RING"] = 1
    visit("SHALOUR_CITY", "guru", gives(bug))
    check(inv.get(bug, 0) >= 1, f"guru: the {bug} after the Mega Ring")

    zard = "CHARIZARDITE_Y" if ver == "X" else "CHARIZARDITE_X"
    flags.update({"move_offer_kalos": True, "xy_home_champion": True, "beat_kalos_champion": True, "xy_kanto_starter": True, "xy_kanto_others": True, "xy_lab_done": True,
                  "hall_of_fame_records": [{"region": "KALOS", "team": [{"id": 658}, {"id": 3}]}]})
    visit("LUMIOSE_CITY", "lab_3f", gives(zard))
    check(not inv.get(zard, 0), f"Sycamore: no {zard} without a Charizard in the Hall of Fame")
    flags["hall_of_fame_records"].append({"region": "KALOS", "team": [{"id": 6}, {"id": 658}]})
    visit("LUMIOSE_CITY", "lab_3f", gives(zard))
    check(inv.get(zard, 0) >= 1 and flags.get("xy_charizardite_other"), f"Sycamore: the {zard} with a Charizard in the Hall of Fame (kalos_s15)")

# 12-14 gap G1: Santalune Forest's ball holds X's Potion again; the version's stone glints there after the League (as X)
_sf = [c for o in _tm["SANTALUNE_FOREST"]["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
_ball = [c for c in _sf if c.get("text") == "Poke Ball near the way in"]
check(len(_ball) == 1 and (_ball[0]["event"].get("gift_item") or {}) == {"POTION": 1},
      f"Santalune: the ball near the way in holds a Potion ({[c['event'].get('gift_item') for c in _ball]})")
_gl = {k: c.get("condition") for c in _sf if c.get("text") == "Something sparkling" for k in (c["event"].get("gift_item") or {})}
check(set(_gl) == {"PINSIRITE", "HERACRONITE"} and all("xy_mega_ring_power" in v for v in _gl.values())
      and "world:kalos_story:version_x" in _gl["PINSIRITE"] and "world:kalos_story:version_y" in _gl["HERACRONITE"],
      f"Santalune: the Pinsirite (X) / Heracronite (Y) glints after the Mega Ring's power-up ({_gl})")
print(f"##### {len(fails)} failures")
