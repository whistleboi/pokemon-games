# Kalos batch 15 (12-01): the Gym puzzles, as X plays them - Shalour's rails rising as each roller skater falls (and the
# shortcut rail once all four are down), Coumarine's vines swung from platform to platform up Ramos's tree (and the slide
# down after his Badge), Snowbelle's four turning platforms, each turned by its switch (and the icy slide after Wulfric).
# Each puzzle: shut before, open after the right move, the Leader reached and beaten, the Journal's marker finds the way.
#   bash dev/checks/run.sh kalos_b15gym
import json
from collections import deque
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "xy_lab_done": True, "kalos_version": "X", "move_offer_kalos": True,
              "xy_tower_rival_battled": True, "xy_mega_ring_got": True, "kalos_power_plant_cleared": True,
              "pokeball_factory_cleared": True, "frost_cavern_cleared": True, "lysandre_labs_cleared": True,
              "geosenge_flare_cleared": True, "xy_wulfric_met": True, "xy_coumarine_rival_battled": True})
story.inventory["HM_SURF"] = 1
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
from src.states.overworld import gym_lobby as _gl   # noqa: E402


def rebar(st):
    st.barred = {tuple(t): b for b in st._bar_list if not st._bar_met(b) and st._bar_here(b) for t in b.get("tiles", [])}
    st.barred.update(st._rot_bars())


def reach(st, goal, frm=None):
    """Can you walk from frm (default: where you stand) to goal - or beside it, when someone stands there - as the bars
    stand now (rides and switches not taken)."""
    rebar(st)
    start = tuple(frm or st.player)
    goals = {tuple(goal)} | ({(goal[0] + dx, goal[1] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
                             if tuple(goal) in st._people() else set())
    seen, q = {start}, deque([start])
    while q:
        t = q.popleft()
        if t in goals:
            return True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (t[0] + dx, t[1] + dy)
            if n not in seen and (st._open(n) or n in goals):
                seen.add(n)
                q.append(n)
    return False


def place(area, at):
    """Stand at a spot of the Gym room. Already in it: moved there (a fresh visit would put you back at the door when the
    spot has no walk out as the platforms stand - the game's own guard against a save made on a cut-off spot)."""
    st = g.current_state
    if getattr(st, "area_key", None) == area and getattr(st, "room", None) == "gym" and not st._busy():
        st.player = st.anim_from = st.partner = st.partner_from = tuple(at)
        st.anim, st.facing = 0, (0, -1)
        settle(5)
        return g.current_state
    return town(area, at, room="gym", face=(0, -1))


def ride(st, frm, way):
    """Stand on frm, step way onto a vine / slide / switch tile; let its scene play. -> where you end up."""
    st = place(st.area_key, frm)
    go(*way, n=10)
    for _ in range(20):   # (till the ride is over: a long swing or slide is many steps)
        settle(60)
        if not getattr(g.current_state, "_scene_lock", False) and not g.current_state.anim:
            break
    return g.current_state


def leader(area, badge):
    st = g.current_state
    flags[_gl.minigames.done_flag(area)] = True   # (the Gym's own game, won: our part is the battle)
    ok = talk(st, "Gym")
    for _ in range(4):
        cur = until(BATTLES, 400)
        if type(cur).__name__ in BATTLES:
            break
        settle(60)
    check(ok and type(cur).__name__ in BATTLES, f"{area}: the Leader's battle starts ({type(cur).__name__}; {said[-1:]})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(400)
    check(badge in (story.badges.get("KALOS") or []), f"{area}: the {badge} Badge won")


def fight_skater(st, name):
    talk(st, name)
    cur = until(BATTLES, 800)
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(200)


# ------------------------------------------------------------------------------------------------ 1) Shalour
print("1) Shalour Gym: Korrina's rails rise as the roller skaters fall")
story.badges["KALOS"] = ["BUG", "CLIFF"]
SG = _tm["SHALOUR_CITY"]["rooms"]["gym"]
KORRINA, DOOR = (31, 24), (58, 60)
st = town("SHALOUR_CITY", DOOR, room="gym", face=(0, -1))
check(st.gym_closed() is None, "Korrina's Gym is open after the tower")
check(not reach(st, KORRINA), "before any skater is beaten, no rail reaches Korrina's island")
check(all((x, 26) in st.barred for x in range(9, 25)) and all((x, 26) in st.barred for x in range(38, 54)),
      "the west rail's four sections and the east rail are all down")
names = ["Roller Skater Shun", "Roller Skater Rolanda", "Roller Skater Dash", "Roller Skater Kate"]
for k, nm in enumerate(names):
    st = town("SHALOUR_CITY", DOOR, room="gym", face=(0, -1))
    check(reach(st, next(t for t, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == nm)),
          f"{nm} can be walked to on the ring")
    fight_skater(st, nm)
    check(flags.get("gym_trainer_SHALOUR_CITY_%d" % (k + 1)), f"{nm} beaten")
    st = town("SHALOUR_CITY", DOOR, room="gym", face=(0, -1))
    up = [all((x, 26) not in st.barred for x in range(9 + 4 * j, 13 + 4 * j)) for j in range(4)]
    check(up == [j <= k for j in range(4)], f"{k + 1} beaten: {k + 1} rail section(s) up from the ring ({up})")
    check(reach(st, KORRINA) == (k == 3), f"Korrina {'reached' if k == 3 else 'still out of reach'} with {k + 1} beaten")
check(all((x, 26) not in st.barred for x in range(38, 54)) and reach(st, DOOR, frm=(37, 26)),
      "all four down: the east rail runs from the island back to the entrance")
check(st._guide_walk({("gym", (31, 25))}) is not None, "the Journal's marker finds the way to Korrina")
st = place("SHALOUR_CITY", (31, 25))
leader("SHALOUR_CITY", "RUMBLE")

# ------------------------------------------------------------------------------------------------ 2) Coumarine
print("2) Coumarine Gym: up Ramos's tree by its vines")
CG = _tm["COUMARINE_CITY"]["rooms"]["gym"]
RAMOS, ENT = (60, 69), (60, 81)
st = town("COUMARINE_CITY", ENT, room="gym", face=(0, -1))
check(st.gym_closed() is None, "Ramos's Gym is open with the Rumble Badge")
check(not reach(st, RAMOS) and not reach(st, (66, 73)), "from the entrance hall, no walking way up to the Rangers or Ramos")
check(st._guide_walk({("gym", (60, 70))}) is not None, "the Journal's marker finds the way up by the vines")
spots = {c.get("text"): t for t, o in st.people.items() for c in _opts(o) if isinstance(c, dict)}
plan = [((62, 81), (1, 0), (70, 74), ["Pokemon Ranger Chaise", "Pokemon Ranger Twiggy"]),
        ((75, 68), (1, 0), (76, 66), ["Pokemon Ranger Brooke"]),
        ((78, 63), (0, -1), (76, 52), ["Pokemon Ranger Maurice"]),
        ((71, 46), (-1, 0), (58, 71), ["Gym"])]
for frm, way, land, who in plan:
    st = ride(st, frm, way)
    check(tuple(st.player) == land, f"the vine from {frm} swings you to {land} (at {tuple(st.player)})")
    for w in who:
        check(reach(st, spots[w]), f"from there, {w} can be walked to")
st = ride(st, (76, 66), (1, 0))
check(tuple(st.player) == (75, 68), f"vines swing back down too (at {tuple(st.player)})")
st = place("COUMARINE_CITY", (60, 70))
leader("COUMARINE_CITY", "PLANT")
st = ride(st, (63, 73), (1, 0))
check(tuple(st.player) == ENT, f"with the Plant Badge, the slide by Ramos takes you down to the entrance (at {tuple(st.player)})")

# ------------------------------------------------------------------------------------------------ 3) Snowbelle
print("3) Snowbelle Gym: turn the platforms till the paths line up")
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC"]
WULF, ENT = (11, 6), (10, 74)
st = town("SNOWBELLE_CITY", ENT, room="gym", face=(0, -1))
check(st.gym_closed() is None, "Wulfric's Gym is open")
check(not reach(st, WULF) and not reach(st, (11, 43)), "at first no walk leads past the first platforms")
check(reach(st, (2, 49)) and not reach(st, (2, 49), frm=(11, 46)), "the south-west platform points south: on from the entrance's side")
tg = st._guide_toward({("gym", (11, 7))}, "Wulfric")
check(tg and tg[0] == (1, 49), f"the Journal's marker points at the platform's switch first ({tg})")
st = ride(st, (2, 49), (-1, 0))
check(flags.get("xy_snowbelle_turn_0") and (3, 51) in st.barred and (3, 47) not in st.barred,
      "its switch turns the platform: now it points north, the south arm gone")
check(reach(st, (11, 43)) and not reach(st, ENT), "across it to the middle walkway (and not back the way you came)")
check(not reach(st, WULF), "the north platforms still to turn")
st = ride(st, (2, 49), (-1, 0))
check(not flags.get("xy_snowbelle_turn_0") and reach(st, ENT), "step on the switch again: it turns back")
st = ride(st, (2, 49), (-1, 0))
check(reach(st, (18, 37)), "from the middle, the north-east platform points your way")
st = ride(st, (18, 37), (-1, 0))
check(flags.get("xy_snowbelle_turn_3") and reach(st, WULF), "its switch turns it north: the way to Wulfric")
spots = {c.get("text"): t for t, o in st.people.items() for c in _opts(o) if isinstance(c, dict)}
check(all(reach(st, spots[n], frm=(11, 43)) or reach(st, spots[n]) for n in ("Ace Trainer Viktor", "Ace Trainer Shannon"))
      and reach(st, spots["Ace Trainer Imelda"], frm=(3, 49)) and reach(st, spots["Ace Trainer Theo"], frm=(3, 37)),
      "each Ace Trainer stands on a platform, beside its switch")
flags.pop("xy_snowbelle_turn_3", None); flags.pop("xy_snowbelle_turn_0", None)
st = town("SNOWBELLE_CITY", ENT, room="gym", face=(0, -1))
tg = st._guide_walk({("gym", (11, 7))}, frozenset({"xy_snowbelle_turn_0", "xy_snowbelle_turn_3"}))
check(tg is not None, "the marker's search sees the switches' way through")
flags.update({"xy_snowbelle_turn_0": True, "xy_snowbelle_turn_3": True})
st = place("SNOWBELLE_CITY", (11, 7))
leader("SNOWBELLE_CITY", "ICEBERG")
st = ride(st, (14, 15), (1, 0))
check(tuple(st.player) == (13, 74), f"with the Iceberg Badge, the icy slide takes you back to the entrance (at {tuple(st.player)})")

print(f"##### {len(fails)} failures")
