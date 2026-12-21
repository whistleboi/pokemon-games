# The Decolore Islands, D2 (12-20): the way there, played in order - Castelia's Prime Pier, the TV crew's free tickets, the
# locked cabin of the shabby fake ferry and the battle on its deck, the real ticket, Porter and the Decolore Queen; the liner's
# doors (lounge, cabins, the stairs up to the sun deck), its trainers and people within reach, Porter's stops opening island by
# island, and the blimp to and from Vermilion City. (kanto_handoff/decolore_map_tools/ship.py made both ships)
#   bash dev/checks/run.sh decolore_queen
import json

import pygame
from src.states.overworld import CityState, PlayState

fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
BATTLES = ("TrainerIntroState", "TrainerBattleState", "BattleState", "RivalBattleState")
flags = story.story_flags
g.live3d_headless = g.dungeon_routes = g.walk_towns = True
story.starting_region = "UNOVA"
story.autosave = False
for f in ("beat_unova_champion", "move_offer_unova", "past_hall_of_fame"):
    flags[f] = True
flags["unova_version"] = "BLACK_2"
TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
D = json.load(open("assets/data/decolore_area_data.json", encoding="utf-8"))


def spot(area, text, room=None):
    m = TM[area]["rooms"][room] if room else TM[area]
    ps = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    return next(q for q, o in zip(ps, m["people"]) if any(w["text"] == text for w in (o if isinstance(o, list) else [o])))


def beside(area, text, room=None):
    m = TM[area]["rooms"][room] if room else TM[area]
    x, y = spot(area, text, room)
    return next((x + a, y + b) for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1)) if m["art"][y + b][x + a] in '."s')


def journal(mid, step):
    story.current_area_key = "CASTELIA_CITY"
    top = next((m for m in story.get_active_missions() if m["type"] == "MAIN"), None)
    m = next(q for q in D["JOURNAL_MISSIONS"] if q["id"] == mid)
    now = next((s["label"] for s in m["steps"] if not flags.get(s["done"])), None)
    check(top is not None and top["id"] == mid and now == step, "the Journal: %s - %s" % (top and top["title"], now))


def speak(area, text, room=None):
    """Talk to someone, walking up to them as a player does (a town's or a route's own way of it)."""
    at = beside(area, text, room)
    x, y = spot(area, text, room)
    if room and area == "CASTELIA_CITY":
        st = town(area, at, room)
        return talk(st, text)
    st = walked(area, at)
    st.step(x - at[0], y - at[1])
    settle(80)
    return True


def fight(want, flag, what):
    cur = until(BATTLES, 900)
    t = team_of(cur)
    check(type(cur).__name__ in BATTLES and [s for s, _ in t] == want, "%s: %s" % (what, t))
    if type(cur).__name__ in BATTLES:
        win(cur)
    check(flags.get(flag), "%s won (%s)" % (what, flag))


def where(st):
    return tuple(getattr(getattr(st, "run", None), "player", None) or getattr(st, "player", None) or (0, 0))


def near(st, t):
    """On that tile or the next one."""
    return abs(where(st)[0] - t[0]) + abs(where(st)[1] - t[1]) <= 1


def at_floor():
    st = g.current_state
    return type(st).__name__, story.current_area_key, getattr(getattr(st, "run", None), "index", None), where(st)


def step_on(st, frm, to, n=80):
    st.run.player = tuple(frm)
    st.step(to[0] - frm[0], to[1] - frm[1])
    settle(n)


def choices():
    """The rows of a pick list on screen, words and values."""
    cur = until(("PickListState",), 600)
    return cur if type(cur).__name__ == "PickListState" else None


print("1) the wrong boat")
journal("decolore_m0", "Free VIP tickets")
speak("CASTELIA_CITY", "Porter ", "prime_pier")
check("ticket" in heard().lower() and story.current_area_key == "CASTELIA_CITY", "Porter: no ticket, no cruise")
speak("CASTELIA_CITY", "Show assistant", "prime_pier")
until(("DungeonState",), 1500)
settle(200)
print("  ", at_floor())
check(story.current_area_key == "DECOLORE_OLD_FERRY" and g.current_state.run.index == 1, "the VIP boat: shut in its cabin")
check(flags.get("dc_ferry_locked") and "locked in" in heard(), "the door slams: they're filming")

print("2) out of the cabin")
R = TM["DECOLORE_OLD_FERRY"]["rooms"]["cabin"]


def look(text):
    """Look at something in the cabin."""
    st = g.current_state
    x, y = spot("DECOLORE_OLD_FERRY", text, "cabin")
    a = next((x + i, y + j) for i, j in ((-1, 0), (1, 0), (0, 1), (0, -1)) if st.run.floor.walkable(x + i, y + j))
    step_on(st, a, (x, y))
    settle(60)


look("Cabin door")
check("locked from the outside" in heard() and not flags.get("dc_ferry_free"), "the door: locked")
look("Life ring")
check(not flags.get("dc_ferry_key"), "the life ring gives nothing away yet")
look("Old bunk")
check(flags.get("dc_ferry_note"), "a note under the pillow")
look("Life ring")
check(flags.get("dc_ferry_key"), "the spare key behind the life ring")
look("Cabin door")
check(flags.get("dc_ferry_free"), "the door is open")
journal("decolore_m0", "The TV crew")
story.current_area_key = "DECOLORE_OLD_FERRY"
st = g.current_state
step_on(st, (5, 6), (4, 6), 120)
print("  ", at_floor())
fight([677, 667], "dc_ferry_crew", "the crew, on the deck")
settle(120)
speak("DECOLORE_OLD_FERRY", "Ferry owner")
until(("CityState", "WalkTownState"), 1500)
settle(120)
check(flags.get("dc_ticket") and story.inventory.get("DECOLORE_TICKET") == 1, "the real ticket, first class")
check(story.current_area_key == "CASTELIA_CITY", "back on Castelia's pier: %s" % (at_floor(),))

print("3) all aboard")
journal("decolore_m0", "Porter of the Decolore Queen")
speak("CASTELIA_CITY", "Porter  ", "prime_pier")
until(("DungeonState",), 1500)
settle(120)
print("  ", at_floor())
check(story.current_area_key == "DECOLORE_FERRY" and g.current_state.run.index == 0, "on the Decolore Queen's stern deck")
Q = TM["DECOLORE_FERRY"]
doors = {r: [tuple(int(v) for v in d.split(",")) for d, n in Q["inside"].items() if n == r] for r in ("lounge", "your_cabin")}
for room, d in (("lounge", doors["lounge"][0]), ("your_cabin", doors["your_cabin"][0])):
    st = walked("DECOLORE_FERRY", (d[0], d[1] + 1))
    step_on(st, (d[0], d[1] + 1), d, 120)
    st = g.current_state
    print("  ", room, at_floor())
    check(st.run.index > 0, "%s: walked in" % room)
    out = next((x, y) for y, r in enumerate(st.run.floor.grid if hasattr(st.run.floor, "grid") else Q["rooms"][room]["art"]) for x, c in enumerate(Q["rooms"][room]["art"][y]) if c == "v")
    b = next((out[0] + i, out[1] + j) for i, j in ((0, -1), (0, 1), (-1, 0), (1, 0)) if st.run.floor.walkable(out[0] + i, out[1] + j) and (out[0] + i, out[1] + j) != out)
    if room == "lounge":
        step_on(st, (19, 6), (19, 5), 120)
        sun = doors["lounge"][1]
        check(g.current_state.run.index == 0 and near(g.current_state, (sun[0], sun[1] + 1)), "up the lounge's stairs: the sun deck %s" % (at_floor(),))
    else:
        step_on(st, b, out, 120)
        check(g.current_state.run.index == 0 and near(g.current_state, (d[0], d[1] + 1)), "and out again %s" % (at_floor(),))

print("4) Porter's stops")
journal("decolore_m0", "Porter, by the stern rail")
for seen, want in (((), 2), (("HONEY_ISLAND",), 3), (("HONEY_ISLAND", "SCALCHOP_ISLAND"), 4)):
    for a in ("HONEY_ISLAND", "SCALCHOP_ISLAND"):
        flags.pop("visited_" + a, None)
    flags.update({"visited_" + a: True for a in seen})
    speak("DECOLORE_FERRY", "Porter")
    cur = choices()
    rows = [r for r in (getattr(cur, "choices", None) or [])]
    check(len(rows) in (want, want + 1), "after %d islands: %s" % (len(seen), [r[0] for r in rows]))
for a in ("HONEY_ISLAND", "SCALCHOP_ISLAND"):
    flags.pop("visited_" + a, None)

print("5) the blimp")
V = json.load(open("assets/data/pokemon_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]["VERMILLION_CITY"]
opt = next((o for k in V if isinstance(V[k], list) for o in V[k] if isinstance(o, dict) and o.get("target_area") == "DECOLORE_FERRY"), None)
check(bool(opt) and set(opt["condition"]) == {"beat_champion", "beat_unova_champion", "dc_ticket"}, "Vermilion Harbor's blimp: both titles and the ticket")
from src.states.overworld.area_transition import AreaTransitionState, ride_scene
check(bool(ride_scene(g, "oi_blimp")), "the blimp's own ride scene")
story.current_area_key = story.last_area_key = "VERMILLION_CITY"
flags["beat_champion"] = True
g.change_state(AreaTransitionState(g, "DECOLORE_FERRY"))
until(("DungeonState",), 1500)
settle(60)
check(where(g.current_state) == (19, 56), "off the blimp: on the sun deck %s" % (at_floor(),))
h = TM["VERMILLION_CITY"]["rooms"]["harbor"]["art"]
pil = next(o for w in Q["people"] for o in (w if isinstance(w, list) else [w]) if o["text"] == "Blimp pilot")
land = pil["event"]["travel_choices"][0]["land"]
check(h[land[2]][land[1]] == ".", "and back: set down on Vermilion's dock")

print("6) everyone within reach, the deck under every tile")
from src.dungeon import live3d as _l3
for a in ("DECOLORE_FERRY", "DECOLORE_OLD_FERRY"):
    m = TM[a]
    sc = _l3.scene_of(g, m["roofs"]["_picture"]["f"], (0, 0))
    bare = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c != "c" and not sc.covers([(x, y)])]
    check(not bare, "%s: a deck drawn under every open tile %s" % (a, bare[:4]))
words = json.dumps([TM["DECOLORE_FERRY"], TM["DECOLORE_OLD_FERRY"], TM["CASTELIA_CITY"]["rooms"]["prime_pier"]])
check("flare" not in words.lower().replace("flareon", ""), "who the crew really are is never said")
print("##### %d failures" % len(fails))
