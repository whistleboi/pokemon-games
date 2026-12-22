# Unova's Town Map painted in Hisui's style (12-21, Jordan: "Wire in"): its land from the games' own artwork, its places compared with
# Black 2's world grid, built by dev/builders/painted_map.py (painted_maps/unova.py). From Unova saves (read, never written): every place
# stands on land, can be pointed at, a cave's floor shows you at the cave, two years ago shows that time's places, Black City or White
# Forest whichever stands, and Fly picks a town you've been to.
#   bash dev/checks/run.sh unova_painted_map
import glob
import json
import os
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


from src.states import region_map as rm
from src.states.overworld.walk_town import WalkTownState
from src.world import unova_city
SHOTS = os.path.join(S, "unova_painted_map")
os.makedirs(SHOTS, exist_ok=True)
g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True


def frame(n=1):
    for _ in range(n):
        g._frame()


def ready(n=240):
    for _ in range(n):
        frame(); g.state_changed_at = -10**6
        if type(g.current_state).__name__ in ("WalkTownState", "DungeonState") and getattr(g, "area_wipe", None) is None:
            if g.pad.walking():
                return True
            if g.pad._text() is not None:
                g.keyboard._select()
    return False


def move(pos):
    pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=pos, rel=(0, 0), buttons=(0, 0, 0))); frame()


def tap(pos):
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)); frame()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos)); frame()


def shot(n):
    frame(2); pygame.image.save(g.screen, os.path.join(SHOTS, n + ".png"))


def town_map(back, fly=False):
    m = rm.RegionMapState(g, back, fly=fly); g.change_state(m)
    for _ in range(30):
        frame()
    g.state_changed_at = -10**6
    return m


def saves_dir():
    d = os.path.abspath(os.getcwd())
    for _ in range(8):
        if os.path.isdir(os.path.join(d, "kanto_handoff")):
            return os.path.join(d, "kanto_handoff", "playthrough_saves")
        d = os.path.dirname(d)
    return None


def load(suite, mid):
    found = sorted(glob.glob(os.path.join(saves_dir() or "", suite, mid + ".*.json")), key=os.path.getmtime)
    if not found:
        return None
    sv = json.load(open(found[-1], encoding="utf-8"))
    g.data.data = sv["data"]
    g.load_game_data()
    g.player_name, g.player_character = sv["player"]
    return os.path.basename(found[-1])


print("1) The entry: the painted picture, every point on it")
e = rm.map_data(g)["region_maps"]["UNOVA"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("unova_painted.jpg") and W == 1920 and 1150 < H < 1350, f"Unova's map is the painting ({e['file']}, {W}x{H})")
areas = json.load(open(os.path.join(g.assets.assets_dir, "data", "unova_area_data.json"), encoding="utf-8"))["STORY_PROGRESSION"]
every, past = rm.all_points(e), e["eras"]["past"]
check(set(areas) == set(every), f"every Unova area has its spot: {len(e['points'])} places, {len(past)} of two years ago, {len(e['same'])} floors {sorted(set(areas) ^ set(every))}")
check(not [k for k in areas if rm.view_of(g, k) != "UNOVA"], "every area opens Unova's map")
wrong = [k for k in areas if (areas[k].get("era") == "past") != (k in past or e["same"].get(k) in past)]
check(not wrong and not (set(past) & set(e["points"])), f"two years ago and today kept apart {wrong}")
off = [k for k, (x, y) in every.items() if not (0 <= x < W and 0 <= y < H)]
check(not off, f"no spot off the picture {off}")


def share(x, y, n=20):   # (the sea is blue-green: more blue than red)
    dots = [pic.get_at((min(W - 1, max(0, int(x + dx))), min(H - 1, max(0, int(y + dy)))))[:3] for dx in range(-n, n + 1, 4) for dy in range(-n, n + 1, 4)]
    return sum(r > b + 12 for r, _g, b in dots) / len(dots)


water = {"UNDELLA_BAY", "ABYSSAL_RUINS", "MARINE_TUBE", "UNOVA_ROUTE_17", "UNOVA_ROUTE_21", "SKYARROW_BRIDGE", "DRIFTVEIL_DRAWBRIDGE", "TUBELINE_BRIDGE",
         "VILLAGE_BRIDGE", "MARVELOUS_BRIDGE", "DRAGONSPIRAL_TOWER", "MOOR_OF_ICIRRUS"}   # (at sea, over a river, or in a pool)
built = {"CASTELIA_CITY", "BLACK_CITY", "WHITE_FOREST", "OPELUCID_CITY", "NIMBASA_CITY", "UNOVA_POKEMON_LEAGUE", "PWT", "UNITY_TOWER", "LIBERTY_GARDEN",
         "VIRBANK_COMPLEX", "SEASIDE_CAVE", "HUMILAU_CITY", "P2_LABORATORY", "UNOVA_ROUTE_18",
         "STRANGE_HOUSE", "REVERSAL_MOUNTAIN", "UNOVA_ROUTE_15"}   # (grey or blue walls, a small isle, Reversal Mountain's grey rock, the river bank)
wet = [(k, round(share(*p), 2)) for k, p in e["points"].items() if k not in water | built and share(*p) < .55]
check(not wet, f"each place on land {wet}")
dry = [k for k in ("UNDELLA_BAY", "ABYSSAL_RUINS", "UNOVA_ROUTE_21") if share(*e["points"][k], n=12) > .5]
check(not dry, f"the bay, the ruins under it and Route 21 are sea {dry}")

print("2) From a save: the map opens painted, pointing and Fly")
name = load("unova_playthrough", "b2_m46")
check(name is not None, f"a Unova save loads ({name})")
story = g.story_manager
SECRET = ("NATURE_PRESERVE", "N_CASTLE", "PLASMA_FRIGATE", "CAVE_OF_BEING")
for k in SECRET:
    story.story_flags.pop("visited_" + k, None)
story.current_area_key = "NIMBASA_CITY"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.view == "UNOVA" and m.map_img is not None, f"the Town Map opens on Unova ({m.view})")
area_h = g.height - m.TOP - m.BAR_H - 2 * m.PAD
check(m.scale < 1 and abs(m.map_rect.h - area_h) <= 2, f"the whole painting fills the space under the title ({m.scale:.2f}, {m.map_rect.size})")
pt = lambda k: (round(m.map_rect.x + every[k][0] * m.scale), round(m.map_rect.y + every[k][1] * m.scale))
from src.states import map_names


def names_clash():
    """(names over one another or off the map, towns whose name stands nearer another town, how many names)"""
    said = map_names.place(g, e, m.map_rect, m.scale)
    bodies = [r.inflate(-8, -10) for _i, r in said]
    over = [(a, b) for a in range(len(bodies)) for b in range(a) if bodies[a].colliderect(bodies[b])] + [r for _i, r in said if not m.map_rect.contains(r)]
    at_ = {unova_city.map_name(story, l[0]): map_names.home(l, m.map_rect, m.scale) for l in e["labels"] if l[3] in ("city", "town")}
    return over, [n for n in at_ if min(at_, key=lambda o: map_names.far(map_names.NAMED[n], at_[o])) != n], len(said)


over, lost, n = names_clash()
check(n == len(e["labels"]) >= 30 and not over and not lost, f"{n} names, none over another or off the map, each by its own town {over} {lost}")
kept = dict(story.story_flags)
story.story_flags.update({f"visited_{k}": True for k in every})   # (late in the game: a marker on every place)
over, lost, n = names_clash()
check(not over and not lost, f"every place visited: still so {over} {lost}")
story.story_flags.clear(); story.story_flags.update(kept)
check(not [k for k in SECRET if k in dict(m.towns())], "the secret places have no marker till you've been")
for k in SECRET:
    story.story_flags["visited_" + k] = True
m = town_map(w)
at = dict(m.towns())
check(all(k in at for k in SECRET), "...then they have")
sp = [(a, b) for a in at for b in at if a < b and (at[a][0] - at[b][0]) ** 2 + (at[a][1] - at[b][1]) ** 2 < 144]
bad = [k for k in at if m._hit(at[k]) != k]
check(not bad and not sp, f"all {len(at)} places can be pointed at, none on top of another {bad} {sp}")
move(pt("DRAGONSPIRAL_TOWER"))
check(m.hover == "DRAGONSPIRAL_TOWER", f"Dragonspiral Tower under the pointer ({m.hover})")
move((2, 2))
shot("unova_town_map")

print("3) Black City or White Forest")
rec = story.story_flags.get("hall_of_fame_records")
for version, wins, stands, away, said_ in (("BLACK_2", 1, "BLACK_CITY", "WHITE_FOREST", "Black City"), ("BLACK_2", 2, "WHITE_FOREST", "BLACK_CITY", "White Forest"),
                                           ("WHITE_2", 0, "WHITE_FOREST", "BLACK_CITY", "White Forest")):
    old = story.story_flags.get("unova_version")
    story.story_flags["unova_version"], story.story_flags["hall_of_fame_records"] = version, [{"region": "UNOVA"}] * wins
    map_names.NAMED.clear(); map_names._PLACED.clear(); map_names.place(g, e, m.map_rect, m.scale)
    now = dict(m.towns())
    from src.states.systems.fly_map import fly_ok
    check(stands in now and away not in now and said_ in map_names.NAMED and not fly_ok(g, away), f"{version}, {wins} League wins: {said_} stands, named and on the map; no Fly to the other")
    story.story_flags["unova_version"] = old
if rec is None:
    story.story_flags.pop("hall_of_fame_records", None)
else:
    story.story_flags["hall_of_fame_records"] = rec

print("4) Fly")
f = town_map(w, fly=True)
been = [k for k in ("ASPERTIA_CITY", "CASTELIA_CITY", "NIMBASA_CITY", "OPELUCID_CITY") if k in f.flyable]
check(f.view == "UNOVA" and len(been) >= 3, f"Fly opens on Unova: towns you've been to {been}")
tap(pt(been[0]))
check(f.selected == been[0] and f.btn_fly.visible, f"{been[0]} picked, FLY shown ({f.selected})")
stuck = []
nope = [k for k in e["points"] if k not in f.flyable]
for k in (nope[0], nope[-1], "DRAGONSPIRAL_TOWER"):
    tap(pt(k))
    stuck += [k] if f.btn_fly.visible else []   # (any place can be picked and seen; only a blue town flies - 12-21)
check(not stuck, f"a place without a Center or not visited can't be flown to {stuck}")
shot("unova_fly")

print("5) On a cave's floor, and two years ago")
story.current_area_key = "VICTORY_ROAD_TUNNEL"
m = town_map(w)
check(m.here_at == "VICTORY_ROAD_UNOVA" and m._picked()[2] == "VICTORY_ROAD_UNOVA", f"in a floor of Victory Road, you stand at Victory Road ({m.here_at})")
shot("unova_floor")
name = load("unova_playthrough", "w1_m9")
story = g.story_manager
here = story.current_area_key
check(name is not None and here.startswith("PAST_"), f"a save two years ago ({name}, {here})")
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
at = dict(m.towns())
bad = [k for k in at if m._hit(at[k]) != k]
check(set(at) <= set(past) and here in at and len(at) >= 50 and not bad, f"the map shows that time's {len(at)} places, you at {here} {bad}")
check("PAST_WHITE_FOREST" in at and "PAST_BLACK_CITY" not in at, "a Black 2 player's past has White Forest")
check(m.goal is None or m.goal_at in at, f"the goal is on it ({m.goal})")
shot("unova_past")
f = town_map(w, fly=True)
been = [k for k, _p in f.towns() if k in f.flyable]
check(f.view == "UNOVA" and been and all(k.startswith("PAST_") for k in been), f"Fly stays two years ago {been}")
tap(dict(f.towns())[been[0]])
check(f.selected == been[0] and f.btn_fly.visible, f"{been[0]} picked, FLY shown")
shot("unova_past_fly")

print(f"##### {fails} failures")
