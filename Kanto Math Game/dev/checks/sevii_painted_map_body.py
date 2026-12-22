# The Sevii Islands' Town Map painted in Hisui's style (12-20, Gemini's start, Jordan: "You fix it" ... "Wire it in"): FireRed's own
# land and water, built by dev/builders/painted_map.py (painted_maps/sevii.py). From a Kanto save (read, never written) set on Sevii:
# every area opens this map, stands on land or on its own water route, can be pointed at; the secret islands wait till you've been.
#   bash dev/checks/run.sh sevii_painted_map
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
SHOTS = os.path.join(S, "sevii_painted_map")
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
data = rm.map_data(g)
e = data["region_maps"]["SEVII"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("sevii_painted.jpg") and (W, H) == (1920, 1275), f"Sevii's map is the painting ({e['file']}, {W}x{H})")
towns = [n + "_ISLAND" for n in ("ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN")]
area_file = json.load(open(os.path.join(g.assets.assets_dir, "data", "sevii_area_data.json"), encoding="utf-8"))
areas = set(area_file.get("STORY_PROGRESSION", area_file))
check(areas - set(e["points"]) == {"FARAWAY_ISLAND"} and set(e["points"]) <= areas, f"every Sevii area has its point, but Faraway Island (on no FireRed map) {sorted(areas ^ set(e['points']))}")
check(not [a for a in areas if rm.view_of(g, a) != "SEVII"], f"every Sevii area opens Sevii's map {[a for a in areas if rm.view_of(g, a) != 'SEVII']}")


def land(x, y):   # (the sea is blue-green: more blue than red)
    r, gg, b = pic.get_at((int(x), int(y)))[:3]
    return r > b + 12


def share(x, y, n=22):
    dots = [(x + dx, y + dy) for dx in range(-n, n + 1, 4) for dy in range(-n, n + 1, 4)]
    return sum(land(*p) for p in dots) / len(dots)


SEA = {"WATER_PATH", "WATER_LABYRINTH", "GREEN_PATH", "TANOBY_RUINS", "BOND_BRIDGE"}   # (water routes: on their dashed lane)
wet = [k for k, p in e["points"].items() if k not in SEA and share(*p) < .6]
check(not wet, f"each land place on its island {wet}")


def lane(x, y):   # (the pale dashes)
    return any(min(pic.get_at((int(x + dx), int(y + dy)))[:3]) > 175 for dx in range(-14, 15) for dy in range(-14, 15))


lost = [k for k in SEA if not lane(*e["points"][k])]
check(not lost, f"each water route on its dashed lane {lost}")
r, gg, b = pic.get_at(tuple(e["points"]["MT_EMBER"]))[:3]
check(r > gg > b, f"Mt. Ember on its volcano ({r}, {gg}, {b})")

print("2) From a save, set on Sevii: the map opens painted, pointing and Fly")
name = load("kanto_playthrough", "k_ssanne")
check(name is not None, f"a Kanto save loads ({name})")
story = g.story_manager
story.story_flags.update({"visited_ONE_ISLAND": True, "visited_TWO_ISLAND": True, "visited_MT_EMBER": True})
for k in ("NAVEL_ROCK", "BIRTH_ISLAND", "SEVEN_ISLAND"):
    story.story_flags.pop(f"visited_{k}", None)
story.current_area_key = "ONE_ISLAND"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.view == "SEVII" and m.map_img is not None, f"the Town Map opens on Sevii ({m.view})")
area_h = g.height - m.TOP - m.BAR_H - 2 * m.PAD
check(m.scale < 1 and abs(m.map_rect.h - area_h) <= 2, f"the whole painting fills the space under the title ({m.scale:.2f}, {m.map_rect.size})")
pt = lambda k: (round(m.map_rect.x + e["points"][k][0] * m.scale), round(m.map_rect.y + e["points"][k][1] * m.scale))
from src.states import map_names
from src.ui import book
said = map_names.place(g, e, m.map_rect, m.scale)
check(os.path.isfile(os.path.join(g.assets.assets_dir, "fonts", "Fondamento-Regular.ttf")) and ("Fondamento-Regular.ttf", map_names.SIZE["town"]) in book._FONTS, "the names in Fondamento, written by the game")
want = [l for l in e["labels"] if not l[4] or g.story_manager.story_flags.get(f"visited_{l[4]}")]
check(len(said) == len(want) >= 20 and "Mt. Ember" in [l[0] for l in want], f"every name on the map ({len(said)})")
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
check(not {"NAVEL_ROCK", "BIRTH_ISLAND"} & set(at) and len(said) < len(e["labels"]) + 1 and len(want) == len(e["labels"]) - 2, "Navel Rock and Birth Island: no marker, no name yet")
story.story_flags["visited_NAVEL_ROCK"] = True
m2 = town_map(w)
check("NAVEL_ROCK" in dict(m2.towns()) and "BIRTH_ISLAND" not in dict(m2.towns()) and len(map_names.place(g, e, m2.map_rect, m2.scale)) == len(want) + 1, "Navel Rock marked and named once you've been")
story.story_flags.pop("visited_NAVEL_ROCK")
m = town_map(w)
move(pt("MT_EMBER"))
check(m.hover == "MT_EMBER", f"Mt. Ember under the pointer ({m.hover})")
shot("sevii_town_map")
story.current_area_key = "MT_EMBER"
check(town_map(w).view == "SEVII", "in Mt. Ember the Town Map opens on Sevii, not Kanto")
story.current_area_key = "ONE_ISLAND"
f = town_map(w, fly=True)
check(f.view == "SEVII", f"Fly opens on Sevii ({f.view})")
tap(pt("TWO_ISLAND"))
check(f.selected == "TWO_ISLAND" and f.btn_fly.visible, f"Two Island picked, FLY shown ({f.selected})")
for k, why in (("SEVEN_ISLAND", "not been"), ("MT_EMBER", "no Pokemon Center")):
    tap(pt(k))
    check(f.selected == k and not f.btn_fly.visible, f"{k} ({why}): seen up close, can't be flown to ({f.selected})")
shot("sevii_fly")

print(f"##### {fails} failures")
