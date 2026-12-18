# Alola's walkable pilot (11-30, being built): Ultra Moon's own walk area and 3D scenes (alola_geo.json, assets/3d/alola).
# So far: Iki Town walks, drawn live by Ultra Moon's own models with Jordan's camera (questions/ALOLA.md 12).
# Screenshots: dev/checks/out/alola_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_pilot
import json
import os as _os
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
story.starting_region = "ALOLA"
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_geo = json.load(open("dev/builders/town_maps/alola_geo.json", encoding="utf-8"))

print("1) the maps: Ultra Moon's own walk area, drawn by its own 3D scenes")
for key in ("IKI_TOWN", "ALOLA_ROUTE_1"):
    m = _tm.get(key) or {}
    pic = (m.get("roofs") or {}).get("_picture", {}).get("f", "")
    check(len(m.get("art", [])) == _geo[key]["h"] and pic == "sm_ground/A_%s.png" % key
          and _os.path.exists("assets/3d/alola/A_%s.npz" % key),
          f"{key}: world {_geo[key]['world']}, {_geo[key]['w']} x {_geo[key]['h']}, its scene {pic}")
from src.dungeon import live3d as _l3
_sc = _l3.scene_of(g, "sm_ground/A_IKI_TOWN.png", at=(0, 0))
check(_sc is not None and [round(float(v), 2) for v in _sc.cam[:3]] == [18.0, 13.0, 30.0], "Iki Town draws from Ultra Moon's own 3D scene, with Sun/Moon's own camera (12-17: measured from its frames)")
_open = sum(r.count(".") + r.count('"') for r in _tm["IKI_TOWN"]["art"])
check(_open > 1000, f"Iki Town's walk area from the game's floor and walls ({_open} open tiles)")

# (12-06, Checks' review: ONE live-scene test for all of Alola - every town map with Ultra Moon's scene and every room of
#  it: the scene has ground under every walked tile, else the place drops to its flat picture. Was copied in b5, b10,
#  b13, b14 x4, b15, b16. Also the check that Scene.holes' vectorised rewrite answers as before.)
_gaps, _n3d = [], 0
for _key, _mm in _tm.items():
    for _rk, _m in [(_key, _mm)] + [(_key + "/" + r, v) for r, v in (_mm.get("rooms") or {}).items()]:
        _p = (_m.get("roofs") or {}).get("_picture") or {}
        if not str(_p.get("f") or "").startswith("sm_ground/"):
            continue
        _n3d += 1
        _was3 = story.current_area_key; story.current_area_key = "_pilot:" + _rk   # (Checks 12-14, memory: each place its own
        _s3 = _l3.scene_of(g, _p.get("f"), _p.get("at"))                     #  area, so live3d._keep lets the old scenes go -
        story.current_area_key = _was3                                       #  337 stayed loaded before)
        _h = _s3.holes([(x, y) for y, r in enumerate(_m["art"]) for x, c in enumerate(r) if c in '.",s1']) if _s3 else ["no scene"]
        if _h:
            _gaps.append((_rk, _h[:4]))
check(_n3d > 300 and not _gaps, f"every Alola place and room ({_n3d}) has its scene's ground under every walked tile ({_gaps[:5]})")
_sc = _l3.scene_of(g, "sm_ground/A_IKI_TOWN.png", at=(0, 0))   # (Iki Town's again: let go in the loop above, loaded as before)
# (12-06: an Alola scene shows the sky past its edge, not the dark gap SoulSilver's block seams need)
_cam = _l3.play_cam(40.0, 0.0, 30.0, _sc)
_img = _sc.render((96, 64), _cam)
check(any(tuple(_img.get_at((x, y)))[:3] == (150, 190, 235) for x in range(0, 96, 4) for y in range(0, 32, 2))
      or _sc.sky_pic, "the sky behind Alola's 3D view, not the gap colour")
# (12-07, Jordan: "sky and cloud textures" - Ultra Moon's own sky dome baked to assets/3d/alola/_sky.png, drawn round the
#  camera: the top of the view is the game's sky blue with its clouds, not the flat colour; the edge tests still see it)
_px = [tuple(_img.get_at((x, y)))[:3] for x in range(0, 96, 2) for y in range(0, 20, 2)]
_blue = [p for p in _px if p[2] > 180 and p[2] > p[0] + 60 and p != (150, 190, 235)]
_white = [p for p in _px if min(p) > 170]
check(_sc.sky_pic and len(_blue) > 40 and (150, 190, 235) not in _px,
      f"Alola's sky: the game's own sky picture behind the scene, not the flat colour ({len(_blue)} / {len(_px)} sky blue, {len(_white)} cloud)")
_flat = _sc.render((96, 64), _cam, backdrop=False)
check(any(tuple(_flat.get_at((x, y)))[:3] == (150, 190, 235) for x in range(0, 96, 4) for y in range(0, 32, 2)),
      "the edge tests still see the flat sky colour (backdrop=False)")

# (12-06, Jordan via the hub: swimmers in the water and everyone else on land - the shared scan, dev/checks/land_sea_lib.py.
#  Alola's own: a Surfer is USUM's beach class (either ground); Poni Breaker Coast's Swimmer Derek stays ashore (that
#  coast's sea isn't walked) - not looked at; rock_spots (Francis's, the Karate Family's) are land; battling people too; Wishiwashi, Bruxish and Dhelmise are sea-only too.)
exec(open("dev/checks/land_sea_lib.py", encoding="utf-8").read())
KEYS = [k for k, m in _tm.items() if str(((m.get("roofs") or {}).get("_picture") or {}).get("f", "")).startswith("sm_ground/")]
_cls12 = ls_pool_classes()
_cls12.get("PONI_BREAKER_COAST", {}).pop("Swimmer Derek", None)   # (ashore: not looked at; Francis's rock is in rock_spots)
_wrong, _n = ls_trainers(KEYS, _tm, _cls12, free=("TUBER", "SURFER", "POKEMON"), people=True)   # (POKEMON: a wild one met on the map - ls_mons looks at those)
check(not _wrong, f"Alola: every Swimmer in the water, every other trainer on land ({_n}) {_wrong[:6]}")
_mw, _ = ls_mons(KEYS, _tm, sea_only=LS_SEA_ONLY | {746, 779, 781})
check(not _mw, f"Alola: no sea Pokemon on land, no land Pokemon out on the sea {_mw[:6]}")
# (12-07, Jordan: trainers in sensible spots, not bunched up or facing a wall - alola_open's _tidy_trainers; the pairs are
#  Bulbapedia's double battles, Team Skull's two at Po Town's gate stand together on purpose)
_PAIRS12 = {frozenset(p) for p in (("Preschooler Isa", "Preschooler Nico"), ("Rising Star Lauren", "Rising Star Justin"),
                                   ("Black Belt Douglas", "Dancer Cara"), ("Veteran Tsunekazu", "Veteran Nobuko"),
                                   ("Team Skull Grunt 4", "Team Skull Grunt 5"))}
_bunch, _wall, _nt = [], [], 0
for _k in KEYS:
    _a = _tm[_k]["art"]
    _xs = [(x, y) for y, r in enumerate(_a) for x, c in enumerate(r) if c == "X"]
    _sp = list(zip(_xs, _tm[_k].get("trainer_spots") or []))
    _mv = _tm[_k].get("moves") or {}
    _nt += len(_sp)
    for _i, ((x, y), n) in enumerate(_sp):
        for (u, v), o in _sp[_i + 1:]:
            if abs(u - x) + abs(v - y) < 4 and frozenset((n, o)) not in _PAIRS12:
                _bunch.append((_k, n, o))
        _f = (_mv.get("%d,%d" % (x, y)) or {}).get("d")
        if not any(0 <= y + v < len(_a) and 0 <= x + u < len(_a[y + v]) and _a[y + v][x + u] in '."soX' for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            _wall.append((_k, n, (x, y), "walled in"))
        _dx, _dy = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}.get(_f, (0, 0))
        _q = (x + _dx, y + _dy)
        if _f and _k not in ("ALOLA_ROUTE_1", "ALOLA_ROUTE_2", "HAUOLI_CEMETERY") and not n.startswith(("Worker ", "Team Skull Grunt")) and not (0 <= _q[1] < len(_a) and 0 <= _q[0] < len(_a[_q[1]])
                                                                       and _a[_q[1]][_q[0]] in '."soX'):
            _wall.append((_k, n, (x, y), _f))
check(not _bunch, f"Alola: no trainers bunched up (only the double-battle pairs side by side) - {_nt} trainers {_bunch[:6]}")
check(not _wall, f"Alola: no trainer stands facing a wall or walled in {_wall[:6]}")
# (12-15, G7 closed: nobody who battles stands in the one way to somewhere - they stay there once beaten)
def _cut_off(a, p):
    """The smaller side's size when standing on p cuts the open ground in two, else 0."""
    op = lambda t: 0 <= t[1] < len(a) and 0 <= t[0] < len(a[t[1]]) and t != p and a[t[1]][t[0]] not in "cb#Tr"
    sides, seen = [], set()
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s = (p[0] + d[0], p[1] + d[1])
        if not op(s) or s in seen:
            continue
        todo, n = [s], 0
        seen.add(s)
        while todo:
            x, y = todo.pop()
            n += 1
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if op(q) and q not in seen:
                    seen.add(q)
                    todo.append(q)
        sides.append(n)
    return min(sides) if len(sides) > 1 else 0


_shut_in = []
for _k in KEYS:
    for _rk, _m in [("", _tm[_k])] + list((_tm[_k].get("rooms") or {}).items()):
        _a = _m["art"]
        _who = list(zip([(x, y) for y, r in enumerate(_a) for x, c in enumerate(r) if c == "X"], _m.get("trainer_spots") or []))
        for _p, _o in zip([(x, y) for y, r in enumerate(_a) for x, c in enumerate(r) if c == "N"], _m.get("people") or []):
            _who += [(_p, _c["event"]["battle"].get("name")) for _c in (_o if isinstance(_o, list) else [_o])
                     if isinstance(_c, dict) and (_c.get("event") or {}).get("battle")][:1]
        _shut_in += [(_k, _rk, n, p) for p, n in _who if _cut_off(_a, p) >= 8]
check(not _shut_in, f"Alola: no trainer stands in the only way to a part of a map {_shut_in[:6]}")

print("2) walking Iki Town")
t = town("IKI_TOWN", (48, 48), face=(0, -1))
check(isinstance(t, _WTS) and t.area_key == "IKI_TOWN" and t.own_map, f"in Iki Town on its own map ({type(t).__name__})")
if isinstance(t, _WTS):
    start = tuple(t.player)
    for _ in range(6):
        t.step(0, -1); settle(20)
    check(tuple(t.player) != start, f"you walk north from the Route 1 gate ({start} -> {tuple(t.player)})")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_01_iki_town.png")
    t.player = (34, 28); t.anim = 0; settle(10); t.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/alola_02_iki_plaza.png")
    _sc_ok = t._live() is not None
    check(_sc_ok, "the walker draws Iki Town live (ground under every open tile), not the flat tiles")

print("3) south through the gate onto Route 1")
_iki = _tm["IKI_TOWN"]
gate = next((x, y) for y, r in enumerate(_iki["art"]) for x, c in enumerate(r) if c == "v")
_to = _iki["edge_to"]["%d,%d" % gate]
t = town("IKI_TOWN", (gate[0], gate[1] - 1), face=(0, 1))
t.step(0, 1); settle(40); t.step(0, 1); settle(60)
t = g.current_state
check(getattr(t, "area_key", None) == "ALOLA_ROUTE_1", f"Iki Town's south gate leads onto Route 1 ({getattr(t, 'area_key', None)}, {getattr(t, 'player', None)}, edge_to {_to})")
if getattr(t, "area_key", None) == "ALOLA_ROUTE_1":
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_03_route1.png")

print("4) the rooms: the file's own interiors behind the doors")
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
check(set(_tm["IKI_TOWN"].get("rooms", {})) >= {"hala", "hala_40", "hala_41", "hala_42", "house_43", "house_44", "house_45"},
      f"Iki Town's rooms ({sorted(_tm['IKI_TOWN'].get('rooms', {}))})")
check(set(_tm["HAUOLI_OUTSKIRTS"].get("rooms", {})) >= {"home", "bedroom", "home_37", "home_38", "lab", "lab_b1"},
      f"the Hau'oli Outskirts' rooms: your house, Kukui's lab ({sorted(_tm['HAUOLI_OUTSKIRTS'].get('rooms', {}))})")
for _k, _r in (("IKI_TOWN", "hala"), ("IKI_TOWN", "house_44")):
    t = town(_k, (1, 1), room=_r)
    check(getattr(t, "room", None) == _r and t._live() is not None, f"{_k} {_r}: walked inside, live from its own scene")
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_04_{_r}.png")

print("5) the opening from a new game: the Sun / Moon pick, home, Mom")
from src.states.menus import StarterSelectionState as _SSS, region_opening_state
BATTLES = ("TrainerIntroState", "TrainerBattleState")
flags = story.story_flags
for _f in [k for k in flags if k.startswith("sm_") or k.endswith("_alola") or k == "alola_version"]:
    flags.pop(_f, None)
story.player_team = []
story.current_area_key = None
g.walk_town_pos = None; g.walk_town_room = None
st = region_opening_state(g, "ALOLA")
g.change_state(st)
from src.states.version_pick import VersionState
check(isinstance(st, VersionState) and st.region == "ALOLA", f"first: the Sun side or the Moon side ({type(st).__name__})")
if isinstance(st, VersionState):
    st.choose("SUN")
from src.world import alola_version as _av
check(flags.get("alola_version") == "SUN" and _av.words(story)["legend"] == "Solgaleo", "the Sun side picked: Solgaleo's story")
until(("WalkTownState",), 1500); settle(200)
t = g.current_state
check(getattr(t, "area_key", None) == "HAUOLI_OUTSKIRTS" and getattr(t, "room", None) == "bedroom",
      f"you wake in your bedroom at home on the Hau'oli Outskirts ({getattr(t, 'area_key', None)}, {getattr(t, 'room', None)})")
check(flags.get("sm_home_morning") and any("Meowth" in x for x in said), f"Meowth wakes you; Mom sends you out ({said[:1]})")
if isinstance(t, _WTS):
    t.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_05_home.png")


def _open_in(key, rows, cols=None):
    art = _tm[key]["art"]
    for y in rows:
        for x in (cols or range(len(art[0]))):
            if art[y][x] == ".":
                return x, y
    return None


print("6) the outskirts' hill: the Yungoos, Kukui, your partner")
said.clear()
st = town("HAUOLI_OUTSKIRTS", (90, 7), face=(0, -1))
for _ in range(6):
    if isinstance(g.current_state, _SSS):
        break
    if hasattr(g.current_state, "step"):
        go(0, -1)
    until(("StarterSelectionState",), 300)
s = g.current_state
check(isinstance(s, _SSS) and s.region == "ALOLA" and any("Kukui" in x for x in said),
      f"a Yungoos, three Pokemon, then Kukui's starter screen ({type(s).__name__}; {said[:2]})")
if isinstance(s, _SSS):
    s.load_starters(); s.selected_idx = [p.id for p in s.starters].index(725); s.complete_selection()
    check(flags.get("received_starter_alola") and story.player_team and story.player_team[0].id == 725, "you choose Litten")
    s.dialogue_box.callback()
said.clear()
settle(400)
check(flags.get("sm_kukui_iki"), f"Kukui sends you on to Iki Town ({said[:1]})")

print("7) Route 1: Hau's first battle at Iki Town's stairs")
st = walked("ALOLA_ROUTE_1", (16, 8))
cur = g.current_state
for _ in range(8):
    if type(g.current_state).__name__ in BATTLES:
        break
    if hasattr(g.current_state, "step"):
        go(0, -1)
    cur = until(BATTLES, 200)
cur = g.current_state
check(type(cur).__name__ in BATTLES and team_of(cur) == [(722, 5)], f"Hau battles you with Rowlet, Lv. 5 - weak to your Litten ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("sm_hau_battled"), "Hau's battle won")

print("8) Iki Town: no kahuna; up Mahalo Trail; Plank Bridge")
said.clear()
t = town("IKI_TOWN", (48, 48), face=(0, -1)); settle(200)
check(flags.get("sm_iki_arrived") and any("Mahalo" in x for x in said), f"Kukui: the kahuna's away - try Mahalo Trail ({said[:1]})")
check(_tm["IKI_TOWN"]["exits"].get("^") == "MAHALO_TRAIL" and _tm["MAHALO_TRAIL"]["exits"].get("^") == "MAHALO_BRIDGE",
      "Iki Town's north stairs lead up Mahalo Trail to Plank Bridge")
_m = _open_in("MAHALO_TRAIL", range(49, 52))
said.clear()
t = town("MAHALO_TRAIL", _m, face=(0, -1))
for _ in range(4):
    if flags.get("sm_lillie_seen"):
        break
    go(0, -1); settle(60)
check(flags.get("sm_lillie_seen"), f"a girl hurries up the trail ahead, whispering to her bag ({said[:1]})")
said.clear()
t = town("MAHALO_BRIDGE", (19, 66), face=(0, -1)); settle(300)
check(flags.get("sm_bridge_plea") and any("Nebby" in x for x in said), f"on Plank Bridge the girl begs you to help Nebby ({said[:1]})")
t = town("MAHALO_BRIDGE", (18, 59), face=(0, -1))
for _ in range(4):
    if type(g.current_state).__name__ in BATTLES:
        break
    go(0, -1); until(BATTLES, 200)
cur = g.current_state
check(type(cur).__name__ in BATTLES and team_of(cur) == [(21, 4)], f"a Spearow dives at you: Lv. 4 ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
said.clear()
t = town("MAHALO_BRIDGE", (18, 49), face=(0, -1))
for _ in range(4):
    if flags.get("sm_tapu_koko"):
        break
    go(0, -1); settle(80)
settle(300)
check(flags.get("sm_tapu_koko") and flags.get("sm_sparkling_stone") and any("Tapu Koko" in x for x in said),
      f"the bridge breaks; Tapu Koko saves you; Lillie gives you the Sparkling Stone ({said[:2]})")
if isinstance(g.current_state, _WTS):
    g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_06_bridge.png")

print("9) back in Iki Town: Hala, the Pokedex; home")
said.clear()
t = town("IKI_TOWN", (48, 48), face=(0, -1)); settle(600)
check(flags.get("sm_hala_met") and flags.get("received_pokedex_alola") and any("Hala" in x for x in said),
      f"Hala comes home; Kukui gives you the Pokedex ({said[:2]})")
said.clear()
t = town("HAUOLI_OUTSKIRTS", (15, 9), room="home"); settle(300)
check(flags.get("sm_day1_done"), f"home to Mom and Meowth: the end of the first day ({said[:1]})")

print("10) day 2: Kukui's catching lesson, the strangers, the festival, the Z-Ring")
said.clear()
t = town("HAUOLI_OUTSKIRTS", (15, 9), room="home"); settle(400)
check(flags.get("sm_day2_start") and any("Kukui" in x for x in said), f"the next morning Kukui lets himself in ({said[:2]})")
balls, pots = story.balls_left, story.inventory.get("POTION", 0)
said.clear()
t = town("HAUOLI_OUTSKIRTS", (107, 8), face=(0, 1)); settle(500)
check(flags.get("sm_catch_lesson") and story.balls_left == balls + 10 and story.inventory.get("POTION", 0) == pots + 5,
      f"Kukui and Rockruff show you how to catch: 10 Poke Balls, 5 Potions ({story.balls_left - balls}, {story.inventory.get('POTION', 0) - pots})")
said.clear()
st = walked("ALOLA_ROUTE_1", (16, 8))
for _ in range(4):
    if flags.get("sm_strangers"):
        break
    if hasattr(g.current_state, "step"):
        go(0, -1)
    settle(60)
check(flags.get("sm_strangers") and any("Blinding" in x for x in said), f"two strangers at the top of Route 1 ({said[:1]})")
said.clear()
t = town("IKI_TOWN", (48, 48), face=(0, -1))
cur = until(BATTLES, 2000)
check(type(cur).__name__ in BATTLES and team_of(cur) == [(172, 6), (722, 7)],
      f"the festival: Hau on the stage with Pichu Lv. 6 and Rowlet Lv. 7 ({team_of(cur)}; {said[:1]})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
print("   ..  after the festival battle:", type(g.current_state).__name__, flags.get("sm_hau_battled2"), getattr(g.current_state, "player", None))
for _ in range(3):
    if flags.get("sm_z_ring"):
        break
    if hasattr(g.current_state, "step"):
        go(0, -1)
    settle(200)
check(flags.get("sm_z_ring") and story.inventory.get("Z_RING"), f"Tapu Koko approves; Hala gives you the Z-Ring ({said[-2:]})")

print("11) day 3: Lillie at the door; Kukui's lab and the Rotom Dex")
said.clear()
t = town("HAUOLI_OUTSKIRTS", (15, 9), room="home"); settle(500)
check(flags.get("sm_day2_done"), f"home for the night: Mom sees the Z-Ring ({said[:1]})")
said.clear()
t = town("HAUOLI_OUTSKIRTS", (107, 8), face=(0, 1)); settle(100)
t = town("HAUOLI_OUTSKIRTS", (15, 9), room="home"); settle(500)
check(flags.get("sm_lillie_guide") and any("Lillie" in x for x in said),
      f"the next morning Lillie comes to take you to the lab ({said[:2]})")
said.clear()
t = town("HAUOLI_OUTSKIRTS", (107, 8), face=(0, 1)); settle(500)
check(flags.get("sm_cosmog_secret") and any("Cosmog" in x for x in said), f"Lillie tells you Nebby is a Cosmog ({said[:1]})")
said.clear()
t = town("HAUOLI_OUTSKIRTS", (11, 17), room="lab"); settle(600)
check(flags.get("sm_rotom_dex") and any("Rotom" in x for x in said), f"Kukui turns your Pokedex into the Rotom Dex ({said[:2]})")
if isinstance(g.current_state, _WTS):
    g.current_state.draw(); pygame.image.save(pygame.display.get_surface(), f"{S}/alola_07_lab.png")
check(flags.get("sm_mom_money"), "Mom gives you money for your travels as Lillie arrives")
said.clear()
t = town("HAUOLI_OUTSKIRTS", (1, 1), room="center"); settle(400)
check(flags.get("sm_center_tour") and any("Pokemon Center" in x for x in said), f"Lillie shows you round the Pokemon Center ({said[:1]})")

print("12) Route 1's and the outskirts' trainers and wild Pokemon, from the file")
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_ad = g.loader.area_data
check(_tm["ALOLA_ROUTE_1"].get("trainer_spots") == ["Lass Audrey", "Youngster Jimmy", "Preschooler Oliver"]
      and [t_["team"] for t_ in _ad["STORY_PROGRESSION"]["ALOLA_ROUTE_1"]["trainer_pool"]] == [[427], [10], [2001]],
      "Route 1's trainers: Audrey (Buneary), Jimmy (Caterpie), Oliver (Alolan Rattata), Lv. 3 - Ultra Moon's own")
_o = [o for p_ in _tm["HAUOLI_OUTSKIRTS"]["people"] for o in (p_ if isinstance(p_, list) else [p_])
      if isinstance(o, dict) and (o.get("event") or {}).get("battle")]
check(sorted(o["event"]["battle"]["team"][0] for o in _o) == [278, 686, 734],
      "the outskirts' trainers: Kevin (Inkay), Madison (Yungoos), Natasha (Wingull)")
_r1d, _r1n = _ad["ALOLA_ROUTE_1_DAY_PERCENTAGES"], _ad["ALOLA_ROUTE_1_NIGHT_PERCENTAGES"]
check(set(_r1d) == {"734", "10", "427"} and set(_r1n) == {"2001", "10", "427"},
      f"Route 1's grass: Yungoos by day, Alolan Rattata by night, Caterpie, Buneary ({_r1d}, {_r1n})")
_os = _ad["STORY_PROGRESSION"]["HAUOLI_OUTSKIRTS"]["grass_pool_percentages"]
check(_os == "HAUOLI_OUTSKIRTS_PERCENTAGES" and {"731", "736", "172"} <= set(_ad[_os]),
      f"the outskirts' grass: Pikipek, Grubbin, Pichu and the rest ({_ad[_os]})")



# (12-06, Checks' review: folded in from alola_open, the after-close cards' suite, now gone - each place's checks
#  in the suite that owns it)
def _fold_looks():
    import json
    import pygame
    T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
    FIG = json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8"))["figures"]


    def opts(m):
        for o in m.get("people") or []:
            for c in (o if isinstance(o, list) else [o]):
                if isinstance(c, dict):
                    yield c


    def gifts(m):
        return [k for o in opts(m) for k in ((o.get("event") or {}).get("gift_item") or {})]
    print("12-06) looks: Alola's people sized as people, item balls as balls")
    from src.states.overworld import dungeon as _dg
    check(_dg.person_scale("al_lillie.png", 64, 64) == _dg.PERSON_H / 44, "Alola's fan sheets (al_) scale to one adult height, as Kalos's")
    _bare = [(k, rk) for k, m in T.items() for rk, r in [(None, m)] + list((m.get("rooms") or {}).items())
             if str(((r.get("roofs") or {}).get("_picture") or {}).get("f", "")).startswith("sm_ground/")
             for o in opts(r) if o.get("text") == "Poke Ball" and not o.get("_look")]
    check(not _bare and FIG.get("ROCKET_CASTLE:Poke Ball", {}).get("sheet") == "b2_item_ball.png",
          f"every Alola item ball wears the item-ball look, not a stand-in person ({_bare[:3]})")


_fold_looks()

print(f"\n##### {len(fails)} failures")
