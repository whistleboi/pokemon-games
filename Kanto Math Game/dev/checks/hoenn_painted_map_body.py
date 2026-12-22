# Hoenn's Town Map painted in Hisui's style (12-21, Jordan: "Wire it in"): traced from Emerald's own, drafted by Gemini, built by
# dev/builders/painted_map.py (painted_maps/hoenn.py). From an old Hoenn save (read, never written): every area with a fixed spot has it,
# and can be pointed at; the four that hide or move wait till you've been; no name covers a landmark; the roaming Eon Pokemon stand on
# their routes; soaring keeps the game's own 480 x 320 map; Fly picks every place with a Center you've been to.
#   bash dev/checks/run.sh hoenn_painted_map
import glob
import json
import os
fails = 0


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


from src.states import region_map as rm
from src.world import roamers
from src.states.overworld.walk_town import WalkTownState
SHOTS = os.path.join(S, "hoenn_painted_map")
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


def load(suite, mid):
    found = os.path.join("dev", "checks", "old_saves", suite, mid + ".json")
    sv = json.load(open(found, encoding="utf-8"))
    g.data.data = sv["data"]
    g.load_game_data()
    g.player_name = g.player_name or "RED"
    return os.path.basename(found)


print("1) The entry: the painted picture, every point on it")
e = rm.map_data(g)["region_maps"]["HOENN"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("hoenn_painted.jpg") and W == 1920 and 1150 < H < 1400, f"Hoenn's map is the painting ({e['file']}, {W}x{H})")
areas = json.load(open(os.path.join(g.assets.assets_dir, "data", "hoenn_area_data.json"), encoding="utf-8"))["STORY_PROGRESSION"]
every = rm.all_points(e)
MOVE = {"HOENN_" + k for k in ("CRESCENT_ISLE", "FABLED_CAVE", "GNARLED_DEN", "MIRAGE_CAVE", "MIRAGE_FOREST", "MIRAGE_ISLANDS", "MIRAGE_MOUNTAIN", "NAMELESS_CAVERN",
                               "PATHLESS_PLAIN", "SOARING_IN_THE_SKY", "SS_TIDAL", "TRACKLESS_FOREST")}   # (Omega Ruby's moving Mirage spots, the sky, the ship)
check(set(areas) - MOVE == set(every), f"every fixed Hoenn area has its spot ({len(e['points'])}) {sorted((set(areas) - MOVE) ^ set(every))}")
check(not [k for k in areas if k in every and rm.view_of(g, k) != "HOENN"], "every area opens Hoenn's map")
off = [k for k, (x, y) in every.items() if not (0 <= x < W and 0 <= y < H)]
check(not off, f"no spot off the picture {off}")


def share(x, y, n=20):   # (the sea is blue-green: more blue than red)
    dots = [pic.get_at((min(W - 1, max(0, int(x + dx))), min(H - 1, max(0, int(y + dy)))))[:3] for dx in range(-n, n + 1, 4) for dy in range(-n, n + 1, 4)]
    return sum(r > b + 12 for r, _g, b in dots) / len(dots)


SEA = {f"HOENN_ROUTE_{k}" for k in (105, 106, 107, 108, 109, 122, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134)}
wet = [k for k in SEA - {"HOENN_ROUTE_106", "HOENN_ROUTE_122"} if share(*e["points"][k], n=10) > .5]
check(not wet, f"the water routes are at sea {wet}")
dry = [(k, round(share(*e["points"][k]), 2)) for k in areas if k.startswith("HOENN_ROUTE_") and k not in SEA and share(*e["points"][k]) < .55]
check(not dry, f"the land routes are on land {dry}")
check(all(pic.get_at((x, y))[2] + 12 > pic.get_at((x, y))[0] for x, y in [(700, 12), (12, 520), (12, 600), (1908, 700)]), "Hoenn is an island: sea on every side")
check(all(roamers.MAP_AT[k] == tuple(e["points"][k]) for k in roamers.ROUTES["HOENN"] if k in every), "the roaming Eon Pokemon's routes stand where the map's do")
old = pygame.image.load(os.path.join(g.assets.assets_dir, e["pixel_file"]))
check(old.get_size() == (480, 320) and len(e["pixel_points"]) == 16, "soaring keeps the game's own map and its 16 towns")

print("2) From a save: the map opens painted, pointing")
name = load("hoenn", "hoenn_m23_ec4f4f0d5")
check(name is not None, f"a Hoenn save loads ({name})")
story = g.story_manager
SECRET = ("HOENN_SOUTHERN_ISLAND", "HOENN_MIRAGE_ISLAND", "HOENN_MARINE_CAVE", "HOENN_TERRA_CAVE")
for k in SECRET:
    story.story_flags.pop("visited_" + k, None)
story.current_area_key = "SLATEPORT_CITY"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.view == "HOENN" and m.map_img is not None, f"the Town Map opens on Hoenn ({m.view})")
area_h = g.height - m.TOP - m.BAR_H - 2 * m.PAD
check(m.scale < 1 and abs(m.map_rect.h - area_h) <= 2, f"the whole painting fills the space under the title ({m.scale:.2f}, {m.map_rect.size})")
pt = lambda k: (round(m.map_rect.x + every[k][0] * m.scale), round(m.map_rect.y + every[k][1] * m.scale))
from src.states import map_names


def names_clash():
    """(names over one another or off the map, towns whose name stands nearer another town, names over a landmark, how many names)"""
    said = map_names.place(g, e, m.map_rect, m.scale)
    bodies = [r.inflate(-8, -10) for _i, r in said]
    over = [(a, b) for a in range(len(bodies)) for b in range(a) if bodies[a].colliderect(bodies[b])] + [r for _i, r in said if not m.map_rect.contains(r)]
    at_ = {l[0]: map_names.home(l, m.map_rect, m.scale) for l in e["labels"] if l[3] in ("city", "town")}
    hid = []
    for a, b, c, d in e["pictures"]:
        box = pygame.Rect(m.map_rect.x + a * m.scale, m.map_rect.y + b * m.scale, (c - a) * m.scale, (d - b) * m.scale)
        hid += [(n, round(share_, 2)) for n, r in map_names.NAMED.items() if n in {l[0] for l in e["labels"]}
                for part in [r.inflate(-6, -10).clip(box)] for share_ in [part.w * part.h / max(1, box.w * box.h)] if share_ > .3]
    return over, [n for n in at_ if min(at_, key=lambda o: map_names.far(map_names.NAMED[n], at_[o])) != n], hid, len(said)


map_names.NAMED.clear(); map_names._PLACED.clear()
over, lost, hid, n = names_clash()
check(n == len(e["labels"]) - len(SECRET) and not over and not lost and not hid, f"{n} names (the four hidden places wait), none over another, a landmark or off the map, each by its own town {over} {lost} {hid}")
kept = dict(story.story_flags)
story.story_flags.update({f"visited_{k}": True for k in every})   # (late in the game: a marker on every place)
over, lost, hid, n = names_clash()
check(n == len(e["labels"]) and not over and not lost and not hid, f"every place visited: still so, {n} names {over} {lost} {hid}")
story.story_flags.clear(); story.story_flags.update(kept)
m = town_map(w)
m.goal = m.goal_at = None
check(not [k for k in SECRET if k in dict(m.towns())], "the four hidden places have no marker till you've been")
for k in SECRET:
    story.story_flags["visited_" + k] = True
m = town_map(w)
check(all(k in dict(m.towns()) for k in SECRET), "...and all of them once you've been")
at = dict(m.towns())
sp = [(a, b) for a in at for b in at if a < b and (at[a][0] - at[b][0]) ** 2 + (at[a][1] - at[b][1]) ** 2 < 144]
bad = [k for k in at if m._hit(at[k]) != k]
check(not bad and not sp, f"all {len(at)} places can be pointed at, none on top of another {bad} {sp}")
move(pt("HOENN_MT_PYRE"))
check(m.hover == "HOENN_MT_PYRE", f"Mt. Pyre under the pointer ({m.hover})")
move((2, 2))
shot("hoenn_town_map")

real = roamers.loose, roamers.field_open
roamers.loose, roamers.field_open = (lambda *a, **k: {380: {"area": "HOENN_ROUTE_119"}}), (lambda *a, **k: True)
eon = roamers.markers(story, "HOENN"); shot("hoenn_roamer")
roamers.loose, roamers.field_open = real
check(eon == [(380, tuple(e["points"]["HOENN_ROUTE_119"]))], f"Latias on Route 119 {eon}")

print("3) In Fortree's treetops, the Trick House, Sootopolis's cave")
for part, spot in (("FORTREE_CITY_UPPER", "FORTREE_CITY"), ("HOENN_TRICK_HOUSE_3", "HOENN_TRICK_HOUSE"), ("HOENN_CAVE_OF_ORIGIN", "HOENN_CAVE_OF_ORIGIN")):
    story.current_area_key = part
    m = town_map(w)
    check(m.view == "HOENN" and m.here_at == spot and m._picked()[2] in (part, spot), f"in {part}, you stand at {spot} ({m.here_at}, {m._picked()[2]})")

print("4) Fly")
story.current_area_key = "SLATEPORT_CITY"
f = town_map(w, fly=True)
from src.states.systems.fly_map import fly_ok
sites = [k for k in every if fly_ok(g, k)]
been = [k for k in sites if k in f.flyable]
print("     Fly sites", len(sites), "- floors with a Center:", [k for k in sites if k not in e["points"]])
check(f.view == "HOENN" and len(been) >= 3, f"Fly opens on Hoenn: places you've been to {been}")
tap(pt(been[0]))
check(f.selected == been[0] and f.btn_fly.visible, f"{been[0]} picked, FLY shown ({f.selected})")
stuck = []
nope = [k for k in e["points"] if k not in f.flyable]
for k in (nope[0], nope[-1], "HOENN_ROUTE_126"):
    tap(pt(k))
    stuck += [k] if f.btn_fly.visible else []   # (any place can be picked and seen; only a blue town flies - 12-21)
check(not stuck, f"a place without a Center or not visited can't be flown to {stuck}")
shot("hoenn_fly")

story.story_flags.update({f"visited_{k}": True for k in every})   # (every place visited: each one with a Center on the map can be picked)
f = town_map(w, fly=True)
miss = []
for k in sites:
    if k in e["points"]:
        f.selected = None; tap(pt(k)); miss += [] if f.selected == k else [(k, f.selected)]
check(not miss, f"all {len([k for k in sites if k in e['points']])} places with a Center can be picked for Fly {miss}")
for k in ("SOOTOPOLIS_CITY", "PACIFIDLOG_TOWN"):
    f = town_map(w, fly=True); tap(pt(k)); f.fly_now()
    for _ in range(400):
        frame(); g.state_changed_at = -10**6
        if story.current_area_key == k and type(g.current_state).__name__ == "WalkTownState":
            break
    check(story.current_area_key == k, f"Fly lands in {k} ({story.current_area_key}, {type(g.current_state).__name__})")
    w = g.current_state
    story.current_area_key = "SLATEPORT_CITY"

print(f"##### {fails} failures")
