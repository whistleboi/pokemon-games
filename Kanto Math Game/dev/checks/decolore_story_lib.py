# The Decolore Islands' story checks from D3 on (exec'd by decolore_scalchop_story and decolore_spectrala_story, 12-20): the body sets
# AREA (whose Journal it reads) and FLAGS (the story so far), then walks up to people and talks as a player does.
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
for f in ("beat_unova_champion", "move_offer_unova", "past_hall_of_fame", "visited_HONEY_ISLAND", "dc_ticket", "dc_honey_swarm", "dc_honey_miltank", "dc_honey_done", *globals().get("FLAGS", ())):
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
    story.current_area_key = AREA
    top = next((m for m in story.get_active_missions() if m["type"] == "MAIN"), None)
    m = next(q for q in D["JOURNAL_MISSIONS"] if q["id"] == mid)
    now = next((s["label"] for s in m["steps"] if not flags.get(s["done"])), None)
    check(top is not None and top["id"] == mid and now == step, "the Journal: %s - %s" % (top and top["title"], now))


def speak(area, text, room=None):
    """Talk to someone, walking up to them as a player does (a town's or a route's own way of it)."""
    at = beside(area, text, room)
    x, y = spot(area, text, room)
    if D["STORY_PROGRESSION"][area]["area_type"] == "town":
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


def floor_look(area, text, floor=1):
    """Talk to someone, or look at something, in a route's room you're in."""
    room = list(TM[area]["rooms"])[floor - 1]
    x, y = spot(area, text, room)
    st = g.current_state
    a = next((x + i, y + j) for i, j in ((0, 1), (-1, 0), (1, 0), (0, -1)) if st.run.floor.walkable(x + i, y + j))
    said.clear()
    st.run.player = a
    st.step(x - a[0], y - a[1])
    settle(90)
