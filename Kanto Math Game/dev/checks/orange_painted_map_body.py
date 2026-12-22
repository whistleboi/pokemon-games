# The Orange Islands' Town Map painted in Hisui's style (12-20, Jordan: "You paint it" ... "Wire it in"): Orange Islands 5.7's own Town
# Map and place grid, built by dev/builders/painted_map.py (painted_maps/orange.py). From an Orange save (read, never written): every
# place stands on its island or its water route, can be pointed at, and Fly picks a town you've been to.
#   bash dev/checks/run.sh orange_painted_map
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
from src.states.systems import pokedex
SHOTS = os.path.join(S, "orange_painted_map")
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
e = rm.map_data(g)["region_maps"]["ORANGE"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("orange_painted.jpg") and W == 1920 and 1150 < H < 1300, f"Orange's map is the painting ({e['file']}, {W}x{H})")
area_file = json.load(open(os.path.join(g.assets.assets_dir, "data", "orange_area_data.json"), encoding="utf-8"))
areas = set(area_file.get("STORY_PROGRESSION", area_file))
none = {"NEW_ISLAND", "LAWRENCE_SHIP", "ORANGE_PALLET"}   # (not on 5.7's map: an island of the story, an airship, Kanto's Pallet Town)
check(areas - set(e["points"]) == none and set(e["points"]) <= areas, f"every Orange area has its point, but three off the map {sorted((areas ^ set(e['points'])) - none)}")
check(not [a for a in e["points"] if rm.view_of(g, a) != "ORANGE"], "every one of them opens Orange's map")


def land(x, y):   # (the sea is blue-green: more blue than red)
    r, gg, b = pic.get_at((min(W - 1, max(0, int(x))), min(H - 1, max(0, int(y)))))[:3]
    return r > b + 12


def share(x, y, n=20):
    dots = [(x + dx, y + dy) for dx in range(-n, n + 1, 4) for dy in range(-n, n + 1, 4)]
    return sum(land(*p) for p in dots) / len(dots)


ON_LAND = {"ORANGE_ROUTE_63", "ORANGE_ROUTE_64", "ORANGE_ROUTE_65"}   # (Mandarin's three)
sea = {k for k in e["points"] if k.startswith("ORANGE_ROUTE_")} - ON_LAND
small = {"FIRE_ISLAND", "ICE_ISLAND", "LIGHTNING_ISLAND", "SEVEN_GRAPEFRUITS"}   # (islets)
wet = [k for k, p in e["points"].items() if k not in sea and k != "MT_NAVEL" and share(*p, n=8 if k in small else 20) < .6]
check(not wet, f"each land place on its island {wet}")
r, gg, b = pic.get_at(tuple(e["points"]["MT_NAVEL"]))[:3]
check(min(r, gg, b) > 120 and abs(r - b) < 40, f"Navel Mountain on its snowy peak ({r}, {gg}, {b})")


def lane(x, y):   # (the pale dashes)
    return any(min(pic.get_at((int(x + dx), int(y + dy)))[:3]) > 175 for dx in range(-14, 15) for dy in range(-14, 15))


lost = [k for k in sea if not lane(*e["points"][k])]
check(len(sea) == 22 and not lost, f"each of the {len(sea)} water routes on its dashed lane {lost}")

print("2) From a save: the map opens painted, pointing and Fly")
name = load("orange_playthrough", "orange_m12a")
check(name is not None, f"an Orange save loads ({name})")
story = g.story_manager
story.current_area_key = "NAVEL_ISLAND"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.view == "ORANGE" and m.map_img is not None, f"the Town Map opens on Orange ({m.view})")
area_h = g.height - m.TOP - m.BAR_H - 2 * m.PAD
check(m.scale < 1 and abs(m.map_rect.h - area_h) <= 2, f"the whole painting fills the space under the title ({m.scale:.2f}, {m.map_rect.size})")
pt = lambda k: (round(m.map_rect.x + e["points"][k][0] * m.scale), round(m.map_rect.y + e["points"][k][1] * m.scale))
from src.states import map_names
from src.ui import book
said = map_names.place(g, e, m.map_rect, m.scale)
check(os.path.isfile(os.path.join(g.assets.assets_dir, "fonts", "Fondamento-Regular.ttf")) and ("Fondamento-Regular.ttf", map_names.SIZE["town"]) in book._FONTS, "the names in Fondamento, written by the game")
want = [l for l in e["labels"] if not l[4] or g.story_manager.story_flags.get(f"visited_{l[4]}")]
check(len(said) == len(want) >= 20 and "Trovitopolis" in [l[0] for l in want], f"every name on the map ({len(said)})")
bodies = [r.inflate(-8, -10) for _i, r in said]
over = [(a, b) for a in range(len(bodies)) for b in range(a) if bodies[a].colliderect(bodies[b])]
check(not over and all(m.map_rect.contains(r) for _i, r in said), f"no name over another, none off the map {over}")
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
at = dict(m.towns())
sp = [(a, b) for a in at for b in at if a < b and (at[a][0] - at[b][0]) ** 2 + (at[a][1] - at[b][1]) ** 2 < 144]
bad = [k for k in at if m._hit(at[k]) != k]
check(not bad and not sp, f"every place can be pointed at, none on top of another {bad} {sp}")
move(pt("FIRE_ISLAND"))
check(m.hover == "FIRE_ISLAND", f"Fire Island under the pointer ({m.hover})")
shot("orange_town_map")
f = town_map(w, fly=True)
been = [k for k in ("VALENCIA_ISLAND", "TANGELO_ISLAND", "MIKAN_ISLAND", "SUNBURST_ISLAND") if k in f.flyable]
check(f.view == "ORANGE" and been, f"Fly opens on Orange: towns you've been to {been}")
tap(pt(been[0]))
check(f.selected == been[0] and f.btn_fly.visible, f"{been[0]} picked, FLY shown ({f.selected})")
nope = [k for k in e["points"] if k not in f.flyable]
stuck = []
for k in ("ORANGE_ROUTE_55", nope[0], nope[-1]):
    tap(pt(k))
    stuck += [k] if f.btn_fly.visible else []   # (any place can be picked and seen; only a blue town flies - 12-21)
check(not stuck and "ORANGE_ROUTE_55" in nope, f"a route, or a place you haven't been, can't be flown to {stuck}")
shot("orange_fly")

print(f"##### {fails} failures")
