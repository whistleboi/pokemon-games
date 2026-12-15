# Kalos canon gaps G2 (12-14, Jordan's picks - ROADMAP_KALOS "Canon gaps"): Reflection Cave B2F's west pocket (X's zone
# 308, its pool of light with the Alakazite and its own ball, TM Gyro Ball), the Elite Four chambers' entrance scenes, and
# the Holo Caster (you start with it, as X; it lists the Holo Clips you've had and plays them again). Glue after
# harness_head.py:
#   bash dev/checks/run.sh kalos_g2
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)
from src.states.overworld import dungeon as _dg

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG"]
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "kalos_version": "X", "move_offer_kalos": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def here():
    return tuple(g.current_state.run.player)


def shot(name):
    import pygame
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_g2_{name}.png")


def by(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) <= 1


print("1) Reflection Cave's west pocket")
rf = _dg.with_rooms(_tm["REFLECTION_CAVE"])["room_floors"]
check("pocket" in rf, f"X's zone 308 is a floor of the cave ({sorted(rf)})")
st = walked("REFLECTION_CAVE", (17, 3), floor=rf["b2f"])
go(0, 1)
settle(120)
st = g.current_state
shot("01_passage")
check(getattr(st, "run", None) and st.run.index == rf["pocket"] and by(here(), (7, 1)), f"B2F's top walkway, down X's door at 17,4: into the passage ({here()})")
st.run.player = (7, 16)
go(0, 1)
settle(120)
st = g.current_state
shot("02_pocket")
check(st.run.index == rf["b2f"] and by(here(), (17, 25)), f"the passage's far door: out into the pocket at 17,25 ({here()})")
f = st.run.floor
seen, todo = {here()}, [here()]
while todo:
    x, y = todo.pop()
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        n = (x + dx, y + dy)
        if n not in seen and f.inside(*n) and f.walkable(*n):
            seen.add(n); todo.append(n)
check(any((6 + dx, 23 + dy) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))), "the pool of light (6,23) can be walked to")
gl = [c for o in _tm["REFLECTION_CAVE"]["rooms"]["b2f"]["people"] for c in (o if isinstance(o, list) else [o])
      if isinstance(c, dict) and "ALAKAZITE" in json.dumps(c)]
art = _tm["REFLECTION_CAVE"]["rooms"]["b2f"]["art"]
ns = [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == "N"]
at = [t for t, o in zip(ns, _tm["REFLECTION_CAVE"]["rooms"]["b2f"]["people"]) if "ALAKAZITE" in json.dumps(o)]
check(gl and at == [(6, 23)], f"the Alakazite glints at X's own spot, the pool of light ({at})")
pk = json.dumps(_tm["REFLECTION_CAVE"]["rooms"]["pocket"]["people"])
check("TM180" in pk, "the passage's own ball (X's): TM Gyro Ball")
st.run.player = (17, 25)
st.run.player = (17, 25)
go(0, -1)
settle(120)
check(g.current_state.run.index == rf["pocket"] and by(here(), (7, 16)), f"and back up the passage ({here()})")

print("2) the Elite Four chambers' entrances")
lg = _tm["KALOS_POKEMON_LEAGUE"]["rooms"]
words = {"malva": "fire", "siebold": "water", "wikstrom": "steel", "drasna": "dragons"}
for n, w in words.items():
    sc = [s for s in lg[n].get("scenes") or [] if s.get("trigger") == "enter" and s.get("every")]
    check(len(sc) == 2 and all(w in json.dumps(s) for s in sc), f"{n.title()}'s chamber: its entrance, the first time round and each rematch round ({len(sc)})")
door = next((x, y + 1) for y, r in enumerate(lg["malva"]["art"]) for x, c in enumerate(r) if c == "v")
door = (door[0], door[1] - 2)
flags.pop("xy_e4_malva", None)
st = town("KALOS_POKEMON_LEAGUE", door, room="malva", face=(0, -1))
settle(60)
shot("03_malva_entrance")
settle(600)
check("chamber of fire" in heard(), f"into Malva's chamber: the lift rises, the flames roar up ({heard()[:80]})")
said.clear()
st = town("KALOS_POKEMON_LEAGUE", door, room="malva", face=(0, -1))
settle(600)
check("chamber of fire" in heard(), "again on the next try, till she's beaten")
flags["xy_e4_malva"] = True
said.clear()
st = town("KALOS_POKEMON_LEAGUE", door, room="malva", face=(0, -1))
settle(600)
check("chamber of fire" not in heard(), f"once she's beaten, no more ({heard()[:60]})")

print("3) the Holo Caster")
from src.world import kalos_story, story as _story_mod
from src.pokemon import items as _items
rs = story.get_region_start("KALOS")
check((rs.get("start_items") or {}).get("HOLO_CASTER") == 1, "a new Kalos game starts with the Holo Caster, as X")
check("HOLO_CASTER" in _items.FIELD and _items.FIELD["HOLO_CASTER"].get("holo"), "it's a key item you use from the Bag")
check("HOLO_CASTER" not in open("src/world/story.py", encoding="utf-8").read().split('"KALOS": [', 1)[1].split("]", 1)[0],
      "no longer handed over with the Fairy Badge")
for f, *_r in kalos_story.HOLO_CLIPS:
    flags.pop(f, None)
st = town("KALOS_POKEMON_LEAGUE", door, room="malva")
got = []
kalos_story.holo_caster(st, lambda lines=None: got.append(list(lines or [])))
check(got and "no Holo Clips yet" in " ".join(got[-1]), f"no clips yet: it says so ({got[-1:]})")
for f, *_r in kalos_story.HOLO_CLIPS:
    lines = kalos_story.clip_lines(g, f, _r[1])
    check(len(lines) >= 1 and lines != ["(The clip has faded.)"], f"clip {f}: its lines are found ({lines[0][:50] if lines else ''})")
flags["xy_holo_clip"] = True
flags["xy_r15_clip"] = True
got.clear()
kalos_story.holo_caster(st, lambda lines=None: got.append(list(lines or [])))
cur = g.current_state
check(type(cur).__name__ == "PickListState" and len(cur.choices) == 2, f"two clips had: two on the list ({[c[0] for c in getattr(cur, 'choices', [])]})")
if type(cur).__name__ == "PickListState":
    cur.pick(cur.choices[0][1])
    settle(30)
check(got and "Sycamore" in " ".join(got[-1]) and "chime" not in " ".join(got[-1]), f"picked: Sycamore's clip plays again ({(got[-1] if got else [])[:2]})")
print(f"##### {len(fails)} failures")
