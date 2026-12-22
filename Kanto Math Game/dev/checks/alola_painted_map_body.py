# Alola's Town Map painted in Hisui's style (12-21, Jordan): its islands from Ultra Moon's own Town Map pictures, built by
# dev/builders/painted_map.py (painted_maps/alola.py). From Alola saves (read, never written): every place on the islands has its spot,
# on land, and can be pointed at; Ultra Space and Festival Plaza have none (they aren't on Alola's map) and the map still opens there;
# Exeggutor Island waits till you've been or the story sends you; no name covers a landmark; Fly picks a town you've been to.
#   bash dev/checks/run.sh alola_painted_map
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
SHOTS = os.path.join(S, "alola_painted_map")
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
e = rm.map_data(g)["region_maps"]["ALOLA"]
pic = pygame.image.load(os.path.join(g.assets.assets_dir, e["file"]))
W, H = pic.get_size()
check(e.get("look") == "painted" and e["file"].endswith("alola_painted.jpg") and W == 1920 and 1200 < H < 1400, f"Alola's map is the painting ({e['file']}, {W}x{H})")
areas = json.load(open(os.path.join(g.assets.assets_dir, "data", "alola_area_data.json"), encoding="utf-8"))["STORY_PROGRESSION"]
every = rm.all_points(e)
OFF = {k for k in areas if k.startswith("ULTRA_")} | {"MEGALO_TOWER", "FESTIVAL_PLAZA", "ROCKET_CASTLE"}
check(set(areas) - OFF == set(every), f"every place on the islands has its spot ({len(e['points'])}), Ultra Space and Festival Plaza none ({len(OFF)}) {sorted((set(areas) - OFF) ^ set(every))}")
check(not [k for k in areas if rm.view_of(g, k) != "ALOLA"], "every area opens Alola's map")
off = [k for k, (x, y) in every.items() if not (0 <= x < W and 0 <= y < H)]
check(not off, f"no spot off the picture {off}")


def share(x, y, n=20):   # (the sea is blue-green: more blue than red)
    dots = [pic.get_at((min(W - 1, max(0, int(x + dx))), min(H - 1, max(0, int(y + dy)))))[:3] for dx in range(-n, n + 1, 4) for dy in range(-n, n + 1, 4)]
    return sum(r > b + 12 for r, _g, b in dots) / len(dots)


other = {"MELEMELE_SEA", "KALAE_BAY", "SEAFOLK_VILLAGE", "AETHER_PARADISE", "MOUNT_LANAKILA", "ALOLA_POKEMON_LEAGUE", "HOKULANI_OBSERVATORY", "ROYAL_AVENUE",
         "HANO_GRAND_RESORT", "BROOKLET_HILL", "PO_TOWN", "LAKE_OF_THE_SUNNE_MOONE", "MALIE_GARDEN", "ALTAR_SUNNE_MOONE", "AETHER_HOUSE"}   # (at sea, on the shore, in snow, or blue and white walls)
wet = [(k, round(share(*p), 2)) for k, p in e["points"].items() if k not in other and share(*p) < .55]
check(not wet, f"each place on land {wet}")
check(share(*e["points"]["MELEMELE_SEA"], n=12) < .5, "Melemele Sea is sea")

print("2) From a save: the map opens painted, pointing")
name = load("alola_playthrough", "alola_m22")
check(name is not None, f"an Alola save loads ({name})")
story = g.story_manager
SECRET = ("EXEGGUTOR_ISLAND",)
for k in SECRET:
    story.story_flags.pop("visited_" + k, None)
story.current_area_key = "PANIOLA_TOWN"
w = WalkTownState(g); g.change_state(w); ready()
w = g.current_state
m = town_map(w)
check(m.view == "ALOLA" and m.map_img is not None, f"the Town Map opens on Alola ({m.view})")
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
check(n == len(e["labels"]) - 1 and not over and not lost and not hid, f"{n} names (Exeggutor Island's waits), none over another, a landmark or off the map, each by its own town {over} {lost} {hid}")
kept = dict(story.story_flags)
story.story_flags.update({f"visited_{k}": True for k in every})   # (late in the game: a marker on every place)
over, lost, hid, n = names_clash()
check(n == len(e["labels"]) and not over and not lost and not hid, f"every place visited: still so, {n} names {over} {lost} {hid}")
for side, want in (("SUN", {"Altar of the Sunne", "Lake of the Moone"}), ("MOON", {"Altar of the Moone", "Lake of the Sunne"})):   # (hub 12-21)
    story.story_flags["alola_version"] = side
    map_names.NAMED.clear(); map_names._PLACED.clear()
    over, lost, _hid, _n = names_clash()
    got = {k for k in map_names.NAMED if "unne" in k or "oone" in k}
    check(got == want and not over and not lost, f"the {side} side's altar and lake: {sorted(got)} {over} {lost}")
story.story_flags.clear(); story.story_flags.update(kept)
m.goal = m.goal_at = None
check(not [k for k in SECRET if k in dict(m.towns())], "the secret island has no marker till you've been")
m.goal_at = "EXEGGUTOR_ISLAND"
check([k for k in SECRET if k in dict(m.towns())] == ["EXEGGUTOR_ISLAND"], "...but one the story sends you to shows")
for k in SECRET:
    story.story_flags["visited_" + k] = True
m = town_map(w)
at = dict(m.towns())
check(all(k in at for k in SECRET), "...and it does once you've been")
sp = [(a, b) for a in at for b in at if a < b and (at[a][0] - at[b][0]) ** 2 + (at[a][1] - at[b][1]) ** 2 < 144]
bad = [k for k in at if m._hit(at[k]) != k]
check(not bad and not sp, f"all {len(at)} places can be pointed at, none on top of another {bad} {sp}")
move(pt("LUSH_JUNGLE"))
check(m.hover == "LUSH_JUNGLE", f"Lush Jungle under the pointer ({m.hover})")
move((2, 2))
shot("alola_town_map")

print("3) In Ultra Space, at Festival Plaza, on the other lake, inside the League")
for part in sorted(OFF):
    story.current_area_key = part
    m = town_map(w)
    if m.view != "ALOLA" or m.here_at in dict(m.towns()):
        check(False, f"in {part} ({m.view}, {m.here_at})")
check(True, f"the map opens on Alola from all {len(OFF)} places it doesn't show")
shot("alola_plaza")
for part, where in (("LAKE_OF_THE_MOONE", "LAKE_OF_THE_SUNNE_MOONE"), ("ALOLA_POKEMON_LEAGUE", "ALOLA_POKEMON_LEAGUE")):
    story.current_area_key = part
    m = town_map(w)
    check(m.view == "ALOLA" and m.here_at == where and m._picked()[2] == where, f"in {part}, you stand at {where} ({m.here_at})")

print("4) Fly")
story.current_area_key = "PANIOLA_TOWN"
f = town_map(w, fly=True)
been = [k for k in ("HAUOLI_CITY", "HEAHEA_CITY", "KONIKONI_CITY", "MALIE_CITY", "SEAFOLK_VILLAGE") if k in f.flyable]
check(f.view == "ALOLA" and len(been) >= 3, f"Fly opens on Alola: towns you've been to {been}")
tap(pt(been[0]))
check(f.selected == been[0] and f.btn_fly.visible, f"{been[0]} picked, FLY shown ({f.selected})")
stuck = []
nope = [k for k in e["points"] if k not in f.flyable]
for k in (nope[0], nope[-1], "LUSH_JUNGLE"):
    tap(pt(k))
    stuck += [k] if f.btn_fly.visible else []   # (any place can be picked and seen; only a blue town flies - 12-21)
check(not stuck, f"a place without a Center or not visited can't be flown to {stuck}")
shot("alola_fly")

print(f"##### {fails} failures")
