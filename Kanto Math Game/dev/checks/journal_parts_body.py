import json
# The Journal marker in places whose parts don't join (Journal branch J7, 11-24; Jordan: "build part-level reach").
#   bash dev/checks/run.sh journal_parts
# assets/journal_parts.json (dev/builders/journal_parts_body.py: the walker's own reach, per HM that changes a place) tells
# the marker which ways out of a place join which; the planner then never sends you in by a part that can't lead on.
import itertools
from src.world import guide
from src.states.overworld import CityState
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


story = g.story_manager
g.walk_towns = True
g.dungeon_routes = True
guide.WALKED_REGIONS |= {"SINNOH"}
inv = story.inventory
HM = ("HM_SURF", "HM_STRENGTH", "HM_ROCK_CLIMB", "HM_DIVE")


def kit(*have):
    for h in HM:
        inv.pop(h, None)
    for h in have:
        inv[h] = 1


print("The table")
groups = guide.place_groups
kit("HM_SURF", "HM_STRENGTH")
check(groups(g, "MT_CORONET_BASE") is not None, "Mt. Coronet is in parts")
nb = lambda area, came: set(guide.neighbours(g, area, True, came))
print("Mt. Coronet: Strength joins the Route 211 side to Route 216; the south rooms need Rock Climb")
check("SINNOH_ROUTE_216" not in nb("MT_CORONET_BASE", "SINNOH_ROUTE_207"), "in from Route 207 (south rooms), no way on to Route 216")
check("SINNOH_ROUTE_216" in nb("MT_CORONET_BASE", "SINNOH_ROUTE_211"), "in from Route 211 with Strength, Route 216 is the way on")
path = guide.path_to(g, "SINNOH_ROUTE_207", "SNOWPOINT_CITY")
check(path and "SINNOH_ROUTE_211" in path, f"from Route 207 to Snowpoint, the way goes round by Route 211 ({path})")
kit("HM_SURF", "HM_STRENGTH", "HM_ROCK_CLIMB")
check("SINNOH_ROUTE_216" in nb("MT_CORONET_BASE", "SINNOH_ROUTE_207"), "with Rock Climb too, the south rooms lead on")
kit("HM_SURF")
check("SINNOH_ROUTE_216" not in nb("MT_CORONET_BASE", "SINNOH_ROUTE_211"), "without Strength, the Route 211 side doesn't either")

print("Splits the same with every HM and none (story gates a new game sees shut) are left out: the planner keeps them whole")
check(groups(g, "KANTO_ROUTE_23") is None, "Kanto's Route 23 (its badge gates) isn't treated as a place in parts")

print("Route 213: Pastoria's sea edge lands in a part that can't reach Valor Lakefront; the gatehouse way can")
kit("HM_SURF", "HM_STRENGTH")
r213 = groups(g, "SINNOH_ROUTE_213") or []
bad = [grp for grp in r213 if {e[3] for e in grp} == {"PASTORIA_CITY"}]
good = [grp for grp in r213 if {"PASTORIA_CITY", "VALOR_LAKEFRONT"} <= {e[3] for e in grp}]
check(bad and good, "Route 213 has a Pastoria-only part and a part joining Pastoria to Valor Lakefront")
story.current_area_key = "PASTORIA_CITY"
exec(open("dev/checks/walk_lib.py", encoding="utf-8").read())
city = walk_town("PASTORIA_CITY", None, play=False)
tiles = {(None, t) for t, tg in city.exits.items() if tg == "SINNOH_ROUTE_213"}
fake = {"id": "_t", "target": "VALOR_LAKEFRONT"}
_mt = guide.mission_target
guide.mission_target = lambda game, m: "VALOR_LAKEFRONT" if m is fake else _mt(game, m)
kept = city._ways_on("SINNOH_ROUTE_213", tiles, fake)
guide.mission_target = _mt
check(0 < len(kept) < len(tiles), f"out of Pastoria toward Valor Lakefront, the marker keeps {len(kept)} of {len(tiles)} ways out to Route 213")

print("A way-point step with no floor, on a route with rooms, means the route's ground (Unova's Route 4, 11-24)")
guide.WALKED_REGIONS |= {"UNOVA"}
from src.states.overworld.dungeon import DungeonState
story.current_area_key = "UNOVA_ROUTE_4"
_m = dict(g.loader.area_data and next(m for m in g.loader.area_data["JOURNAL_MISSIONS"] if m["id"] == "b2_m19"))
for _v, _at in (("BLACK_2", (45, 104)), ("WHITE_2", (21, 98))):
    story.story_flags["unova_version"] = _v
    _ds = DungeonState(g)
    _hit = _ds._guide_step(_m)
    check(_hit is not None, f"{_v}: the marker leads to Colress's step on Route 4 ({_hit}, his spot {_at})")


print("Rides and lifts in a town's rooms (Unova's card, 11-24)")
story.story_flags.pop("unova_version", None)
co = walk_town("NIMBASA_CITY", None, room="coaster", play=False)
_rides, _sw = co._guide_rides("coaster")
for _f in _sw.values():
    story.story_flags.pop(_f, None)
co.player = (14, 44)
check(co._guide_walk({("coaster", (28, 5))}) is None, "Nimbasa's coaster: with the switches as they start, no walk reaches its back room")
_seen = []
for _i in range(30):   # (follow the marker from the entrance: ride where it says Ride, press where it says Switch)
    _hit = co._guide_toward({("coaster", (28, 5))}, "Elesa")
    if not _hit or _hit[1] == "Elesa":
        break
    _seen.append(_hit[1])
    if _hit[1] == "Ride":
        co.player = next(l for c, l in _rides[_hit[0]] if co._ride_ok(c, frozenset()))[1]
    elif _hit[1] == "Switch":
        co.player = _hit[0]
        story.story_flags[_sw[_hit[0]]] = not story.story_flags.get(_sw[_hit[0]])
    else:
        co.player = _hit[0]
check(_hit and _hit[1] == "Elesa" and "Switch" in _seen and "Ride" in _seen,
      f"from the entrance, the marker's rides and switches lead to the back room ({_seen}, then {_hit})")
print("Two years ago: BW's Gyms - rides told as a scene's room, one-shot switch scenes (11-29)")
def _follow(st, room, goal, who, n=40):
    """Follow the marker from where st stands: take each Ride, press each Switch, walk to anything else."""
    seen, hit = [], None
    for _i in range(n):
        hit = st._guide_toward({(room, goal)}, who)
        if not hit or hit[1] == who:
            break
        seen.append(hit[1])
        here = getattr(st, "room", None)
        rides, sw = st._guide_rides(here)
        if hit[1] == "Ride":
            to, xy = next(l for c, l in rides[hit[0]] if st._ride_ok(c, frozenset()))
            if to != here:
                st._go(to, "")
            st.player = xy
        elif hit[1] == "Switch":
            st.player = hit[0]
            story.story_flags[sw[hit[0]]] = True
            st._guide_parts = {}
        else:
            st.player = hit[0]
    return seen, hit
for _town, _room, _start, _goal, _who, _want in (("PAST_STRIATON_CITY", "gym", (13, 42), (12, 3), "Cilan", "Switch"),
                                                ("PAST_MISTRALTON_CITY", "gym", (15, 39), (15, 5), "Skyla", "Ride"),
                                                ("PAST_NIMBASA_CITY", "gym", (14, 44), (28, 4), "Elesa", "Ride")):
    _st = walk_town(_town, None, room=_room, play=False)
    for _f in _st._guide_rides(_room)[1].values():
        story.story_flags.pop(_f, None)
    _st._guide_parts = {}
    _st.player = _start
    _seen, _hit = _follow(_st, _room, _goal, _who)
    check(_hit and _hit[1] == _who and _want in _seen, f"{_town} Gym: from the door the marker leads to {_who} ({_seen}, then {_hit})")
_dv = walk_town("PAST_DRIFTVEIL_CITY", None, room="gym", play=False)
check(any(to == "mine" and kind == "car" for _t, to, kind in _dv._guide_passages("gym")),
      "past Driftveil Gym: its lift down to the mine (a scene's room) is a way to the mine room")
from src.states.overworld.dungeon import DungeonState as _DS0
for _b in ("trio", "basic", "insect", "bolt", "quake", "jet", "freeze", "legend"):
    story.story_flags["past_badge_" + _b] = True
story.current_area_key, story.last_area_key = "PAST_UNOVA_ROUTE_10", "PAST_OPELUCID_CITY"
_r10 = _DS0(g)
check("PAST_VICTORY_ROAD" in (_r10.run.recipe.get("exit_floors_all") or {}),
      f"past Route 10: the last Badge Check Gate (a room up the stairs) keeps its way out to Victory Road ({_r10.run.recipe.get('exit_floors_all')})")
for _b in ("trio", "basic", "insect", "bolt", "quake", "jet", "freeze", "legend"):
    story.story_flags.pop("past_badge_" + _b, None)
print("Past Twist Mountain: its floors are pockets; the marker looks ahead part by part (11-29)")
from src.world import seasons as _seas
import datetime as _dt
_seas._today = lambda: _dt.date(2026, 1, 15)   # (a spring day: in winter the snow tunnels join the pockets, Black 2 / White's winter map, 12-01)
guide.WALKED_REGIONS |= {"UNOVA"}
import datetime as _dt
from src.world import seasons as _seasons
_real_today = _seasons._today
_seasons._today = lambda: _dt.date(2026, 3, 15)   # (12-01: Unova's seasons turn by the month - these are the plain maps' pockets;
#                                                     the winter map is checked after them)
for _b in ("trio", "basic", "insect", "bolt", "quake", "jet"):
    story.story_flags["past_badge_" + _b] = True
_tracked = getattr(story, "tracked_mission", None)
story.tracked_mission = "w1_m9"
check(guide.place_groups(g, "PAST_TWIST_MOUNTAIN_MIDDLE") is not None, "the middle floor is in the table by its walls (no HM changes it)")
for _area, _came, _at, _want, _why in (
        ("PAST_TWIST_MOUNTAIN", "PAST_TWIST_MOUNTAIN_ENTRANCE", (5, 60), (17, 48), "in from the entrance: up into the middle floor's pocket"),
        ("PAST_TWIST_MOUNTAIN_MIDDLE", "PAST_TWIST_MOUNTAIN", (14, 45), (33, 52), "in the pocket: the far way down, not back where you came up"),
        ("PAST_TWIST_MOUNTAIN", "PAST_TWIST_MOUNTAIN_MIDDLE", (36, 51), (53, 36), "below it: on east to the middle floor's far side, not back up")):
    story.current_area_key, story.last_area_key = _area, _came
    _tw = _DS0(g)
    _tw.run.player = _at
    _hit = _tw._guide_spot()
    check(_hit and tuple(_hit[0]) == _want, f"{_why} ({_hit})")
story.tracked_mission = _tracked
_seasons._today = lambda: _dt.date(2026, 12, 15)   # (winter: the middle floor's own winter walls, journal_parts "seasons")
_wg = guide.place_groups(g, "PAST_TWIST_MOUNTAIN_MIDDLE")
check(_wg is not None and _wg != guide._GROUPS["table"]["PAST_TWIST_MOUNTAIN_MIDDLE"]["sets"][""] and any(
    [0, 33, 52, "PAST_TWIST_MOUNTAIN"] in grp and [0, 13, 45, "PAST_TWIST_MOUNTAIN"] in grp for grp in _wg),
    f"in winter the middle floor goes by its winter walls: both ways down join ({len(_wg or [])} parts)")
_seasons._today = lambda: _dt.date(2026, 3, 15)
story.story_flags["past_badge_freeze"] = story.story_flags["w1_dt_reshiram"] = True   # (w1_m10: back south to Relic Castle)
story.tracked_mission = "w1_m10"
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))
_area, _came, _at, _went = "PAST_TWIST_MOUNTAIN_NORTH", "PAST_ICIRRUS_CITY", (60, 14), []
for _i in range(24):
    story.current_area_key, story.last_area_key = _area, _came
    _tw = _DS0(g)
    _tw.run.player = _at
    _hit = _tw._guide_spot()
    _to = _hit and _tw.run.made(0).exits.get(tuple(_hit[0]))
    _land = _hit and (_tm.get(_area, {}).get("edge_to") or {}).get("%d,%d" % tuple(_hit[0]))
    _went.append(_area[19:] or "TWIST")
    if not isinstance(_to, str) or not _to.startswith("PAST_TWIST") or not _land:
        break
    _came, _area, _at = _area, _to, tuple(_land)
check(_to == "PAST_UNOVA_ROUTE_7" or _area == "PAST_TWIST_MOUNTAIN_ENTRANCE", f"back south from Icirrus (w1_m10), the marker leads through every pocket to the entrance, not round a dead end or home by the C-Gear ({len(_went)} floors: {_went}, then {_to})")
story.story_flags.pop("past_badge_freeze", None); story.story_flags.pop("w1_dt_reshiram", None)
_seasons._today = _real_today
_cas = walk_town("PAST_CASTELIA_CITY", None, play=False)
_cas.player = (31, 68)
_hit = _cas._guide_toward({("gym_street", (23, 48))}, "Cheren")
check(_hit and _hit[0] == (29, 39), f"past Castelia: east of Unity Pier's ring of steps, the marker goes up the avenue to Gym Street, not in and out of the pier (where you come out, as the game puts you; {_hit})")
for _b in ("trio", "basic", "insect", "bolt", "quake", "jet"):
    story.story_flags.pop("past_badge_" + _b, None)
lob = walk_town("DRIFTVEIL_CITY", None, room="gym_lobby", play=False)
_hit = lob._guide_toward({("gym", (10, 87))}, "Clay")
check(_hit and _hit[1].startswith("Lift to") and (getattr(lob, "_lift_plan", None) or [None, None])[1] == "gym",
      f"Driftveil Gym's lobby: the marker leads to the lift and picks the Gym floor ({_hit}, {getattr(lob, '_lift_plan', None)})")
lux = walk_town("DRIFTVEIL_CITY", None, room="luxury", play=False)
_hit = lux._guide_toward({("luxury_23", (3, 4))}, "Up top")
check(_hit and (getattr(lux, "_lift_plan", None) or [None, None])[1] == "luxury_23",
      f"the Luxury Suites: the lift, to 23F ({_hit})")

lea = walk_town("UNOVA_POKEMON_LEAGUE", None, room="plaza", play=False)
_e4 = ("b2_e4_shauntal", "b2_e4_grimsley", "b2_e4_caitlin", "b2_e4_marshal")
for _f in _e4:
    story.story_flags.pop(_f, None)
check(not lea._guide_lifts("plaza"), "the League statue's lift is no way yet with the Elite Four unbeaten (its 'requires')")
for _f in _e4:
    story.story_flags[_f] = True
lea._guide_parts = {}
check(list(lea._guide_lifts("plaza").values()) == [[["Down to the Champion", "chamber", 30, 84]]],
      "with all four beaten, it goes down to the Champion")
for _f in _e4:
    story.story_flags.pop(_f, None)

print("Team Galactic HQ before the Galactic Key: the marker goes by the pads to the west door, not back the way you came (Sinnoh, 11-25)")
from src.states.overworld.dungeon import DungeonState as _DS
guide.WALKED_REGIONS |= {"SINNOH"}
for _f in ("galactic_lake_acuity_cleared", "sinnoh_storage_door_open"):
    story.story_flags[_f] = True
_m11 = next(m for m in g.loader.area_data["JOURNAL_MISSIONS"] if m["id"] == "sinnoh_m11")
story.current_area_key, story.last_area_key = "TEAM_GALACTIC_HQ", "GALACTIC_WAREHOUSE"
_hq = _DS(g)
_hq.run.index, _hq.run.player = 0, (47, 3)
check(_hq._guide_step(_m11) is None, "the HQ's own way-point (Cyrus) waits while the warehouse's Galactic Key is the step")
_sp = _hq._guide_spot()
check(_sp and _sp[0] != (46, 2), f"and the marker isn't the door you came in by ({_sp})")
for _f in ("galactic_lake_acuity_cleared", "sinnoh_storage_door_open"):
    story.story_flags.pop(_f, None)

print("Way-points sharing one done flag are one leg: any of its places leads (Hoenn's sail to Sky Pillar, 11-25)")
guide.WALKED_REGIONS |= {"HOENN"}
_d1 = next(m for m in g.loader.area_data["JOURNAL_MISSIONS"] if m["id"] == "hoenn_d1")
_shared = [s_ for s_ in _d1.get("steps") or [] if s_.get("area") == "HOENN_ROUTE_128"]
if _shared and any(o is not _shared[0] and o.get("done") == _shared[0].get("done") for o in _d1["steps"]):
    story.story_flags["delta_matt_mossdeep"] = True
    inv["HM_SURF"] = 1
    story.current_area_key, story.last_area_key = "HOENN_ROUTE_128", "HOENN_ROUTE_127"
    _r128 = _DS(g)
    check(_r128._guide_step(_d1) is not None, f"on Route 128 the marker takes its way-point though Route 127's, under the same flag, isn't done ({_r128._guide_step(_d1)})")
else:
    check(True, "(hoenn_d1 has no shared-flag legs any more: nothing to test)")

print(f"##### {fails} failures")
