# Sinnoh's Town Map painted in Hisui's style (12-20, Jordan: "You paint it" ... "Wire it in"): its land and every place on Platinum's own
# Town Map grid, built by dev/builders/painted_map.py (painted_maps/sinnoh.py). From a Sinnoh save (read, never written): every place
# stands on land, can be pointed at, the legendary places keep their secret till you've been, the roaming Pokemon stand on their routes
# (the Poketch's old map keeps its own spots), and Fly picks a town you've been to.
#   bash dev/checks/run.sh sinnoh_painted_map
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
from src.world import poketch, roamers
SHOTS = os.path.join(S, "sinnoh_painted_map")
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
e = rm.map_data(g)["region_maps"]["SINNOH"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("sinnoh_painted.jpg") and W == 1920 and 1150 < H < 1300, f"Sinnoh's map is the painting ({e['file']}, {W}x{H})")
area_file = json.load(open(os.path.join(g.assets.assets_dir, "data", "sinnoh_area_data.json"), encoding="utf-8"))
areas = set(area_file.get("STORY_PROGRESSION", area_file))
none = {"GRAND_UNDERGROUND", "DISTORTION_WORLD", "HALL_OF_ORIGIN", "SPEAR_PILLAR_RIFT"}   # (under, beyond or above the map)
check(areas - set(e["points"]) == none and set(e["points"]) - areas == {"SINJOH_CABIN"}, f"every Sinnoh area has its point, but four off the map {sorted((areas ^ set(e['points'])) - none - {'SINJOH_CABIN'})}")
check(not [a for a in areas if rm.view_of(g, a) != "SINNOH"], "every area opens Sinnoh's map, those four too")


def share(x, y, n=20):   # (the sea is blue-green: more blue than red)
    dots = [pic.get_at((min(W - 1, max(0, int(x + dx))), min(H - 1, max(0, int(y + dy)))))[:3] for dx in range(-n, n + 1, 4) for dy in range(-n, n + 1, 4)]
    return sum(r > b + 12 for r, _g, b in dots) / len(dots)


built = {"LAKE_VERITY", "LAKE_VALOR", "LAKE_ACUITY", "TEAM_GALACTIC_HQ", "SPEAR_PILLAR", "SNOWPOINT_TEMPLE", "SENDOFF_SPRING", "ETERNA_GALACTIC_BUILDING",
         "SINNOH_POKEMON_LEAGUE", "SINNOH_ROUTE_216"}   # (lakes, a blue or grey building, the League's waterfall, Coronet's foot)
water = {"SINNOH_ROUTE_218", "SINNOH_ROUTE_219", "SINNOH_ROUTE_220", "SINNOH_ROUTE_223", "SINNOH_ROUTE_226", "SINNOH_ROUTE_230"}
wet = [k for k, p in e["points"].items() if k not in built | water and share(*p, n=20) < .55]
check(not wet, f"each place on land {wet}")
lake = [k for k in ("LAKE_VERITY", "LAKE_VALOR", "LAKE_ACUITY", "SINNOH_ROUTE_223", "SINNOH_ROUTE_230") if share(*e["points"][k], n=12) > .5]
check(not lake, f"the three lakes and the sea routes are water {lake}")
mean = lambda k: pygame.transform.average_color(pic, pygame.Rect(e["points"][k][0] - 30, e["points"][k][1] - 30, 60, 60))[:3]
north, south = mean("SINNOH_ROUTE_217"), mean("SINNOH_ROUTE_212")
check(min(north) > 170 and south[1] > south[2] + 25, f"Route 217 lies in snow, Route 212 in green {north} {south}")
at = roamers.MAP_AT
routes = [k for k in at if k.startswith("SINNOH_ROUTE_")]
off = [k for k in routes if k not in e["points"] or max(abs(at[k][0] - e["points"][k][0]), abs(at[k][1] - e["points"][k][1])) > 3]
check(len(routes) == 20 and not off, f"the roaming Pokemon's {len(routes)} routes sit on the map's own {off}")
old = pygame.image.load(os.path.join(g.assets.assets_dir, e["pixel_file"])).get_size()
far_ = [k for k, (x, y) in roamers.POKETCH_AT.items() if not (0 <= x < old[0] and 0 <= y < old[1])]
check(set(roamers.POKETCH_AT) == set(routes) and not far_, f"...and on the Poketch's old map {old} {far_}")

print("2) From a save: the map opens painted, pointing and Fly")
name = load("sinnoh_playthrough", "sinnoh_m15b")
check(name is not None, f"a Sinnoh save loads ({name})")
story = g.story_manager
SECRET = ("FULLMOON_ISLAND", "NEWMOON_ISLAND", "FLOWER_PARADISE", "SENDOFF_SPRING")   # (their names held back; TURNBACK_CAVE and SPEAR_PILLAR have none)
for k in SECRET + ("TURNBACK_CAVE", "SPEAR_PILLAR"):
    story.story_flags.pop("visited_" + k, None)
story.current_area_key = "JUBILIFE_CITY"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.view == "SINNOH" and m.map_img is not None, f"the Town Map opens on Sinnoh ({m.view})")
area_h = g.height - m.TOP - m.BAR_H - 2 * m.PAD
check(m.scale < 1 and abs(m.map_rect.h - area_h) <= 2, f"the whole painting fills the space under the title ({m.scale:.2f}, {m.map_rect.size})")
pt = lambda k: (round(m.map_rect.x + e["points"][k][0] * m.scale), round(m.map_rect.y + e["points"][k][1] * m.scale))
from src.states import map_names
from src.ui import book
said = map_names.place(g, e, m.map_rect, m.scale)
check(os.path.isfile(os.path.join(g.assets.assets_dir, "fonts", "Fondamento-Regular.ttf")) and any(k[0] == "Fondamento-Regular.ttf" for k in book._FONTS), "the names in Fondamento, written by the game")
want = [l for l in e["labels"] if not l[4] or g.story_manager.story_flags.get(f"visited_{l[4]}")]
check(len(said) == len(want) >= 24 and "Stark Mountain" in [l[0] for l in want], f"every name on the map ({len(said)})")
bodies = [r.inflate(-8, -10) for _i, r in said]
over = [(a, b) for a in range(len(bodies)) for b in range(a) if bodies[a].colliderect(bodies[b])]
want_ = [l[0] for l in sorted(want, key=lambda l: {"city": 0, "town": 1, "land": 2, "spot": 3}[l[3]])]
check(not over and all(m.map_rect.contains(r) for _i, r in said), f"no name over another, none off the map {[(want_[a], want_[b]) for a, b in over]}")
every = {f"visited_{k}": True for k in e["points"]}   # (late in the game, a marker on every place: still each name by its own town)
kept = dict(g.story_manager.story_flags)
g.story_manager.story_flags.update(every)
said = map_names.place(g, e, m.map_rect, m.scale)
tn = [l for l in e["labels"] if l[3] in ("city", "town")]
at_ = {l[0]: map_names.home(l, m.map_rect, m.scale) for l in tn}
lost = [n for n, p in at_.items() if min(at_, key=lambda o: map_names.far(map_names.NAMED[n], at_[o])) != n]
bodies = [r.inflate(-8, -10) for _i, r in said]
over = [(a, b) for a in range(len(bodies)) for b in range(a) if bodies[a].colliderect(bodies[b])]
check(not lost and not over, f"every place visited: each town's name nearest its own town, none over another {lost} {over}")
g.story_manager.story_flags.clear()
g.story_manager.story_flags.update(kept)
names = lambda: len(map_names.place(g, e, m.map_rect, m.scale))
before, shown = names(), dict(m.towns())
check(before == len(e["labels"]) - 4 and not [k for k in SECRET + ("TURNBACK_CAVE", "SPEAR_PILLAR") if k in shown], "the legendary places have no name and no marker till you've been")
for k in SECRET + ("TURNBACK_CAVE", "SPEAR_PILLAR"):
    story.story_flags["visited_" + k] = True
m = town_map(w)
check(names() == before + 4 and all(k in dict(m.towns()) for k in SECRET + ("TURNBACK_CAVE", "SPEAR_PILLAR")), "...then both")
real = roamers.loose, roamers.field_open
roamers.loose, roamers.field_open = (lambda *a, **k: {481: {"area": "SINNOH_ROUTE_205"}}), (lambda *a, **k: True)
big, small = roamers.markers(story, "SINNOH"), poketch.roamers_on_map(story)
roamers.loose, roamers.field_open = real
check(big == [(481, at["SINNOH_ROUTE_205"])] and small == [(481, roamers.POKETCH_AT["SINNOH_ROUTE_205"])], f"Mesprit on Route 205: on the Town Map {big}, on the Poketch {small}")
at = dict(m.towns())
sp = [(a, b) for a in at for b in at if a < b and (at[a][0] - at[b][0]) ** 2 + (at[a][1] - at[b][1]) ** 2 < 144]
bad = [k for k in at if m._hit(at[k]) != k]
check(not bad and not sp, f"every place can be pointed at, none on top of another {bad} {sp}")
move(pt("STARK_MOUNTAIN"))
check(m.hover == "STARK_MOUNTAIN", f"Stark Mountain under the pointer ({m.hover})")
shot("sinnoh_town_map")
f = town_map(w, fly=True)
been = [k for k in ("SANDGEM_TOWN", "ETERNA_CITY", "SUNYSHORE_CITY", "SNOWPOINT_CITY") if k in f.flyable]
check(f.view == "SINNOH" and been, f"Fly opens on Sinnoh: towns you've been to {been}")
tap(pt(been[0]))
check(f.selected == been[0] and f.btn_fly.visible, f"{been[0]} picked, FLY shown ({f.selected})")
nope = [k for k in e["points"] if k not in f.flyable]
stuck = []
for k in ("RESORT_AREA", nope[0], nope[-1]):
    tap(pt(k))
    stuck += [k] if f.btn_fly.visible else []   # (any place can be picked and seen; only a blue town flies - 12-21)
check(not stuck and "RESORT_AREA" in nope, f"a place you haven't been can't be flown to {stuck}")
shot("sinnoh_fly")

print(f"##### {fails} failures")
