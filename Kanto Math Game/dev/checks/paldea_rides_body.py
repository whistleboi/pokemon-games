# Koraidon / Miraidon's abilities, each from its own Titan (F11, 12-12; src/world/paldea_rides.py), Kitakami's water from the
# start, Scarlet's prize money (src/world/paldea_prizes.py), the coaches' daily rematch, the Champion Ribbon and Sporty Cap.
#   bash dev/checks/run.sh paldea_rides
import json
import pygame
fails, said = [], []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m, flush=True)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
from src.states.overworld import CityState, PlayState
from src.states.overworld import dungeon as dn
from src.world import hms, paldea_prizes, paldea_rides as pr, rides
g.live3d_headless = g.dungeon_routes = g.walk_towns = True
T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
R = json.load(open("assets/data/paldea_rides.json", encoding="utf-8"))
story = g.story_manager
flags = story.story_flags
flags.update(paldea_version="SCARLET", received_starter_paldea=True)


def ride(**kw):
    for f in list(pr.FLAGS.values()) + [pr.RIDE]:
        flags.pop(f, None)
    if kw:
        flags[pr.RIDE] = True
    for k, v in kw.items():
        if v and k in pr.FLAGS:
            flags[pr.FLAGS[k]] = True


def at(area, t):
    story.current_area_key = area
    g.walk_town_pos = None
    g.arrive_floor = (area, 0, list(t))
    g.change_state(PlayState(g))
    s = g.current_state
    s.run.floor.movers = []
    s.run.player = s.anim_from = s.partner = s.partner_from = tuple(t)
    s.anim = 0
    return s


def ends(area, key):
    x, y, w = key.split(",")
    x, y = int(x), int(y)
    dx, dy = (1, 0) if w[0] == "e" else (0, 1)
    a, b = (x - dx, y - dy), (x, y)
    while T[area]["art"][b[1]][b[0]] == "/":
        b = (b[0] + dx, b[1] + dy)
    return a, b, dx, dy


print("1) the faces the ride crosses are the maps' own", flush=True)
bad = [(k, key) for k, L in R.items() for key in L if T[k]["art"][int(key.split(",")[1])][int(key.split(",")[0])] != "/"]
check(not bad and sum(len(v) for v in R.values()) > 2000, f"every line in paldea_rides.json starts on a steep face ({len(bad)} don't) {bad[:3]}")
import importlib.util
_sp = importlib.util.spec_from_file_location("pd_rides_builder", "dev/builders/paldea_rides.py")
_b = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(_b)
_new = json.loads(json.dumps(_b.build()))
check(_new == R, f"the file fits the maps (if not: python dev/builders/paldea_rides.py) {[k for k in _new if _new[k] != R.get(k)][:5]}")
AREA = "PALDEA_AREA_THREE"
low = next(k for k, v in R[AREA].items() if 1.0 < v <= pr.JUMP and not k.endswith("!"))
high = next(k for k, v in R[AREA].items() if v < -5 and not k.endswith("!"))
dead = next(k for k, v in R[AREA].items() if v < -5 and k.endswith("!"))

print("2) on foot, then High Jump, Glide and Climb", flush=True)


def go(s, d, n=40):
    s.step(*d)
    top = 0
    for _ in range(n):
        if pr.air(s):
            top = max(top, s._dl_height(*s._dl_feet()) if s._dl_live() else 0)
        s.update()
    return tuple(s.run.player), top


a, b, dx, dy = ends(AREA, low)
ride(none=True)
s = at(AREA, a)
check(go(s, (dx, dy))[0] == a, "no ability: the low face stops you")
s._read_sign()
check("Koraidon could climb" in " ".join(getattr(s.dialogue_box, "messages", None) or getattr(s.dialogue_box, "dialogues", None) or [str(vars(s.dialogue_box))]),
      "Space at it: your ride could climb it")
ride(jump=True)
s = at(AREA, a)
p, top = go(s, (dx, dy))
check(p == b and s.anim == 0 and not s._air, f"High Jump: up the low face {a} -> {p}")
if s._dl_live():
    check(top > max(s._dl_height(*a), s._dl_height(*b)), f"through the air, over the edge (top {top:.1f}, ground {s._dl_height(*b):.1f})")
check(go(s, (-dx, -dy))[0] == a, "and back down it")
ha, hb, hx, hy = ends(AREA, high)
s = at(AREA, ha)
check(go(s, (hx, hy))[0] == ha, "High Jump won't take you off a high face")
ride(glide=True)
s = at(AREA, ha)
check(go(s, (hx, hy))[0] == hb, f"Glide: off the high face {ha} -> {hb}")
check(go(s, (-hx, -hy))[0] == hb, "but not back up it")
da, db, ddx, ddy = ends(AREA, dead)
s = at(AREA, da)
check(go(s, (ddx, ddy))[0] == da, "no gliding into a pocket you couldn't leave")
ride(climb=True, jump=True, glide=True)
s = at(AREA, hb)
s.step(-hx, -hy)
check(not pr.air(s) and tuple(s.run.player) == (hb[0] - hx, hb[1] - hy), "Climb: up the high face a step at a time")

print("3) nobody is left in a pocket: from every landing, a way out by the same abilities", flush=True)


def stuck(area, jump, glide):
    ride(jump=jump, glide=glide)
    pr._links.clear()
    art = T[area]["art"]
    L = pr.links(story, area, art)
    H, W = len(art), len(art[0])
    shut = set("c/o~Tr#q")
    piece, out, size = {}, set(), {}
    for y in range(H):
        for x in range(W):
            if (x, y) in piece or art[y][x] in shut:
                continue
            n = len(size)
            piece[(x, y)], q, size[n] = n, [(x, y)], 0
            while q:
                cx, cy = q.pop()
                size[n] += 1
                if art[cy][cx] in "^v<>":
                    out.add(n)
                for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    t = (cx + ddx, cy + ddy)
                    if 0 <= t[0] < W and 0 <= t[1] < H and t not in piece and art[t[1]][t[0]] not in shut:
                        piece[t] = n
                        q.append(t)
    out.add(max(size, key=size.get))
    links = {(piece[(x, y)], piece[b]) for (x, y, _dx, _dy), (b, _k) in L.items() if (x, y) in piece and b in piece}
    good = set(out)
    while True:
        more = {p for p, q in links if q in good} - good
        if not more:
            break
        good |= more
    reach = set(out)
    while True:
        more = {q for p, q in links if p in reach} - reach
        if not more:
            break
        reach |= more
    return reach - good


lost = [(k, j, gl) for k in R for j, gl in ((True, False), (False, True), (True, True)) if stuck(k, j, gl)]
check(not lost, f"{len(R)} maps, with High Jump, Glide, or both: every landing leads back out {lost[:3]}")

print("4) the ride under you, Dash, and the water", flush=True)
ride(none=True)
s = at(AREA, ha)
_held = rides._running
rides._running = lambda: True
_old = dn.running
dn.running = lambda: True
check(rides.active(s) == "koraidon" and dn._run_pace(s, True) == 2, f"running in the wild you ride Koraidon ({rides.active(s)})")
ride(dash=True)
check(dn._run_pace(s, True) == 3 and dn._run_pace(s, False) == 1, "Dash: half as fast again")
flags["paldea_version"] = "VIOLET"
check(rides.active(s) == "miraidon", "Miraidon in Violet")
flags["paldea_version"] = "SCARLET"
flags.pop(pr.RIDE)
check(rides.active(s) is None and dn._run_pace(s, True) == 2, "on foot before the Treasure Hunt")
for n in ("koraidon", "miraidon", "koraidon_water"):
    check(rides._sheet(g, n) is not None and rides._sheet(g, n).get_width() == 256, f"{n}'s picture")
rides._running, dn.running = _held, _old
ride(none=True)
story.current_area_key = "APPLE_HILLS"
check(hms.usable(story, "HM_SURF") and hms.field(story, "HM_SURF"), "Kitakami: it swims from the start")
story.current_area_key = "PALDEA_AREA_FOUR"
check(not hms.usable(story, "HM_SURF"), "Paldea: not before Bombirdier")
ride(swim=True)
check(hms.usable(story, "HM_SURF"), "Bombirdier beaten: Paldea's water too")

print("5) flying, after The Indigo Disk", flush=True)
check(pr.fly_to((0, 0), 1, 0, lambda t: t[0] >= 5, (9, 1)) == (5, 0) and pr.fly_to((0, 0), 1, 0, lambda t: True, (9, 1)) is None
      and pr.fly_to((0, 0), 1, 0, lambda t: t[0] > pr.FLY + 5, (99, 1)) is None, "over what's in the way to the first open tile, not past its reach")
ride(climb=True)
s = at(AREA, ha)
f = s.run.floor
spot = next(((x, y, d) for y in range(60, 300) for x in range(60, 500) for d in ((1, 0), (0, 1)) if f.walkable(x, y)
             and not f.walkable(x + d[0], y + d[1]) and not f.walkable(x + 2 * d[0], y + 2 * d[1])
             and pr.fly_to((x, y), *d, lambda t: f.walkable(*t), (f.w, f.h))), None)
s = at(AREA, spot[:2])
s.facing = spot[2]
check(s._ride_fly() is None, "not before Amarys's herbs")
ride(climb=True, fly=True)
act = s._act_here()
check(act and act[0] == "FLY", f"facing a wall: FLY ({act and act[0]})")
want = s._ride_fly()
act[1]()
for _ in range(70):
    s.update()
check(tuple(s.run.player) == tuple(want) and s.anim == 0, f"over it, {spot[:2]} -> {tuple(s.run.player)}")
room = T["TERARIUM_CENTRAL_PLAZA"]["rooms"]["class_2"]
am = [c for v in room["people"] for c in (v if isinstance(v, list) else [v]) if c.get("text") == "Amarys"]
check(any((c.get("event") or {}).get("flag") == "pd_ride_fly" and "pd_ud_done" in c["condition"] for c in am), "Amarys waits in Classroom 3-2 after the Indigo Disk's story")

print("6) Scarlet's prize money", flush=True)
for who, cls, lv, pay in (("Daniela", "HIKER", 44, 7040), ("Tulip", "GYM_LEADER", 45, 8100), ("Team Star Grunt", "GRUNT", 8, 416),
                          ("Gym Trainer Emily", "GYM_TRAINER", 43, 6020), ("Aitor", "BACKPACKER", 40, 2400), ("Klawf", "POKEMON", 16, 0),
                          ("Director Cyrano", "PKMN_TRAINER", 87, 20880), ("Top Champion Geeta", "CHAMPION", 62, 14880)):
    got = paldea_prizes.prize(story, who, cls, lv)
    check(got == pay, f"{who} Lv. {lv}: ${got}")
check(paldea_prizes.prize(story, "Ekans", "WILD", 20) is None, "wild Pokemon: the shared rule")
_r = story.get_current_region
story.get_current_region = lambda: "KANTO"
check(paldea_prizes.prize(story, "Brock", "GYM_LEADER", 14) is None, "other regions: the shared rates")
story.get_current_region = _r

print("7) the coaches again each day; the Ribbon and the Cap", flush=True)
club = T["TERARIUM_CENTRAL_PLAZA"]["rooms"]["club"]
co = [c for v in club["people"] for c in (v if isinstance(v, list) else [v]) if str((c.get("event") or {}).get("flag", "")).startswith("pd_bb_cday_")]
check(len({c["text"] for c in co}) == 23 and all(c["event"]["daily"] and c["event"]["battle"]["team"] for c in co), f"23 coaches battle again once a day ({len(co)})")
from src.world import paldea_ace as ace, alola_ribbons
from src.pokemon.contest import ribbon_label
flags.pop("pd_ace_won", None)
story.inventory.pop("SPORTY_CAP", None)
for p in story.player_team:
    p.ribbons = []
flags["pd_ace_run"] = {"round": 4, "opponents": ["geeta"] * 4, "first": True}
ace.after_battle(g, {}, True)
check(flags.get("pd_ace_won") and story.inventory.get("SPORTY_CAP") == 1, "the first tournament: the Sporty Cap is in the Bag")
check(all("PALDEA_CHAMPION" in p.ribbons for p in alola_ribbons.team(story)) and ribbon_label("PALDEA_CHAMPION") == "Paldea Champion Ribbon",
      "each Pokemon has the Paldea Champion Ribbon")
from src.states.hall_of_fame import HallOfFameState
for p in story.player_team:
    p.ribbons = []
HallOfFameState(g, "PALDEA", lambda lines: None, call=False)
check(all("PALDEA_CHAMPION" in p.ribbons for p in alola_ribbons.team(story)), "and after Geeta, on the League's register")
print(f"##### {len(fails)} failures")
