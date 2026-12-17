# Paldea's soundtrack and battle backgrounds (F14, 12-12): Scarlet's own tracks (dev/builders/paldea_music.py from
# kanto_handoff/paldea_rom_tools/svmusic.py) picked by src/core/music.py as a player meets them - places, the silent ones,
# the wild theme by province, each Trainer's own, a Leader's as their team goes down - and a shot of each walked place
# behind its battles (dev/builders/paldea_battle_bg.py). Data and lookups; no map is walked.
#   bash dev/checks/run.sh paldea_music
import json
import os
from types import SimpleNamespace as _NS
from src.core import music as _music
from src.world import battle_bg as _bg

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


T = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
P = g.loader.area_data["STORY_PROGRESSION"]
PALDEA = [k for k, a in P.items() if isinstance(a, dict) and str(a.get("region", "")).upper() == "PALDEA" and k in T]


def walk(o):
    """Every dict inside o."""
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


story.enter_region("PALDEA")
story.story_flags.update({"paldea_version": "SCARLET", "starter_paldea": 906})
M = g.music if getattr(g, "music", None) else _music.MusicManager(g)
DIR = "assets/audio/music/paldea"
TABLE = json.load(open(DIR + "/music.json", encoding="utf-8"))
stem = lambda p: p if p in (None, _music.SILENCE) else os.path.splitext(os.path.basename(p))[0]


def at(area, room=None):
    story.current_area_key = area
    g.walk_town_pos = None
    g.walk_town_room = (area, room) if room else None
    g.current_state = _NS(area_key=area, room=room)


def place(area, room=None):
    at(area, room)
    return stem(M.region_track("town", "PALDEA"))


def wild(area):
    at(area)
    return stem(M.region_track("wild", "PALDEA"))


def foe(name, cls="PKMN_TRAINER", area="PALDEA_AREA_TWO", flag="", what="trainers"):
    at(area)
    return stem(M._region_own(_NS(trainer_name=name, trainer_class=cls, victory_flag=flag, battle_options={}), what))


_was = g.current_state
print("1) the files")
names = set()
for _z in (TABLE.get("zones") or {}).values():
    names.update(z["track"] for z in _z)
for key in ("areas", "rooms", "kinds", "wild_areas", "flags", "trainers", "trainer_classes", "trainer_areas", "legends", "classes", "eyes", "phases"):
    for v in (TABLE.get(key) or {}).values():
        names.update(v.values() if isinstance(v, dict) else [v])
names.discard(_music.SILENCE)
gone = sorted(n for n in names if not os.path.isfile(f"{DIR}/{n}.ogg"))
check(len(names) > 70 and not gone, f"every track music.json names is there ({len(names)}; missing {gone})")
bare = [k for k in PALDEA if k not in TABLE["areas"]]
check(not bare, f"every one of the {len(PALDEA)} walked maps has its track ({bare or 'all'})")

print("2) places, as Scarlet's areas set them")
for area, room, want in (("KITAKAMI", None, "kitakami"), ("MOSSUI_TOWN", None, "kitakami_town"), ("SAVANNA_BIOME", None, "savanna"),
                         ("CHARGESTONE_CAVERN", None, "canyon"), ("TERARIUM_CENTRAL_PLAZA", "cafe", "blueberry"),
                         ("TERARIUM_CENTRAL_PLAZA", "dorm_1", "blueberry_dorm"), ("PALDEA_LEAGUE", "elite", "league_rooms"),
                         ("PALDEA_AREA_ZERO_UPPER", None, "area_zero"), ("UNDERDEPTHS_LOWER", None, "underdepths"),
                         ("PALDEA_NORTH_SEA_2", None, "north_normal"), ("PALDEA_ZERO_LAB", None, _music.SILENCE),
                         ("PALDEA_ROUTE_1", "lighthouse", _music.SILENCE)):
    got = place(area, room)
    check(got == want, f"{area}{' ' + room if room else ''}: {want} ({got})")

story.current_area_key = "PALDEA_AREA_TWO"


def spot(area, xy):   # (a part of a map with its own track: music.json "zones", sign-off 12-15)
    at(area)
    g.current_state.player = xy
    return stem(M.region_track("town", "PALDEA"))


for area, xy, want in (("PALDEA_AREA_TWO", (102, 330), "south_town"), ("PALDEA_AREA_TWO", (300, 100), "south_normal"),
                       ("INFERNAL_PASS", (202, 141), "crystal_pool"), ("INFERNAL_PASS", (20, 20), "kitakami")):
    got = spot(area, xy)
    check(got == want, f"{area} at {xy}: {want} ({got})")
_fso = dict(story.story_flags)
story.story_flags.pop("pd_kt_festival", None); story.story_flags.pop("pd_kt_fest_on", None)
_off = spot("KITAKAMI_HALL", (40, 40)); story.story_flags["pd_kt_fest_on"] = True
_on = spot("KITAKAMI_HALL", (40, 40)); story.story_flags["pd_kt_festival"] = True
_after = spot("KITAKAMI_HALL", (40, 40))
check((_off, _on, _after) == ("kitakami", "mask_festival", "kitakami"), f"Kitakami Hall: the festival's music while it's on ({_off}, {_on}, {_after})")
story.story_flags.clear(); story.story_flags.update(_fso)

print("3) wild Pokemon, by province")
for area, want in (("INLET_GROTTO", "wild_start"), ("PALDEA_AREA_TWO", "wild_south"), ("PALDEA_EAST_TWO", "wild_east"), ("PALDEA_WEST_TWO", "wild_west"),
                   ("PALDEA_CASSEROYA", "wild_north"), ("PALDEA_AREA_ZERO_LOWER", "wild_zero"), ("APPLE_HILLS", "wild_kitakami"),
                   ("POLAR_BIOME", "wild_terarium")):
    got = wild(area)
    check(got == want, f"{area}: {want} ({got})")

print("4) who plays what (each Trainer's class in Scarlet's trtype)")
for args, want in ((("Nemona",), "vs_nemona"), (("Champion Nemona", "CHAMPION"), "vs_nemona_last"), (("Arven",), "vs_arven"),
                   (("Katy", "GYM_LEADER"), "vs_gym"), (("Iono", "GYM_LEADER"), "vs_gym_late"), (("Elite Four Larry", "ELITE_FOUR"), "vs_elite"),
                   (("Top Champion Geeta", "CHAMPION"), "vs_geeta"), (("Mela", "BOSS"), "vs_star_boss"), (("Klawf", "POKEMON"), "vs_titan"),
                   (("Kieran", "PKMN_TRAINER", "MOSSUI_TOWN", "pd_kt_kieran1"), "vs_kieran"),
                   (("Kieran", "PKMN_TRAINER", "ONI_MOUNTAIN", "pd_kt_kieran5"), "vs_kieran_2"),
                   (("Kieran", "BB_CHAMPION", "TERARIUM_CENTRAL_PLAZA", "bb_league_champion"), "vs_kieran_champion"),
                   (("Kieran", "PKMN_TRAINER", "UNDERDEPTHS_CHAMBER", "pd_ud_kieran"), "vs_terapagos"),
                   (("Lacey", "BB_ELITE_FOUR", "TERARIUM_CENTRAL_PLAZA", "pd_bb_lacey1"), "vs_bb_trainer"),
                   (("Lacey", "BB_ELITE_FOUR", "COASTAL_BIOME", "pd_bb_e4_lacey"), "vs_bb_elite"),
                   (("Kieran", "PKMN_TRAINER", "MOSSUI_TOWN", "pd_mochi_workers"), "vs_possessed"), (("Elian", "YOUNGSTER"), None)):
    got = foe(*args)
    check(got == want, f"{args[0]} ({args[-1] if len(args) > 3 else 'anywhere'}): {want or 'the Trainer theme'} ({got})")
at("SAVANNA_BIOME")
check(stem(M.region_track("trainer", "PALDEA")) == "vs_bb_trainer", "a Blueberry student in the Terarium: Blueberry's own Trainer theme")
at("PALDEA_AREA_TWO")
check(stem(M.region_track("trainer", "PALDEA")) == "vs_trainer", "a Trainer in Paldea: the Trainer theme")

print("5) a Leader's theme as their team goes down")
_played = []
_real_load, M._load_play = M._load_play, lambda path, loops=-1: _played.append(stem(path))
_init, _music.pygame.mixer.get_init = _music.pygame.mixer.get_init, lambda: (44100, -16, 2)
try:
    M.path, M.phase_of = f"{DIR}/vs_gym_late.ogg", None
    team = [_NS(current_hp=10) for _ in range(4)]
    b = _NS(opponent_team=team)
    M.foe_out(b)
    check(not _played, "their first Pokemon: the theme as it starts")
    team[0].current_hp = 0; M.foe_out(b)
    team[1].current_hp = 0; M.foe_out(b)
    check(_played == ["vs_gym_next"], f"the next ones: its second piece, not started over ({_played})")
    team[2].current_hp = 0; M.foe_out(b)
    check(_played == ["vs_gym_next", "vs_gym_last"], f"their last: the crowd's ({_played})")
finally:
    M._load_play, _music.pygame.mixer.get_init = _real_load, _init
    M.path = None

print("6) the battle backgrounds")
ix = _bg.index(g, "PALDEA")
flat = [f for e in ix["areas"].values() for f in (e.values() if isinstance(e, dict) else [e])
        for f in (f.values() if isinstance(f, dict) else [f])] + list(ix["terrain"].values())
lost = [f for f in flat if not os.path.isfile("assets/graphics/battle_bg/PALDEA/" + f)]
check(not lost and len(flat) > 110, f"every picture the index names is there ({len(flat)}; missing {lost})")
check(not [k for k in PALDEA if k not in ix["areas"]], f"every walked map has one ({[k for k in PALDEA if k not in ix['areas']] or 'all'})")
at("PALDEA_ARTAZON")
pick = lambda *a, **k: os.path.basename(_bg.pick(g, *a, water=k.pop("water", False), **k) or "")
check(pick("PALDEA_ARTAZON") == "PALDEA_ARTAZON.jpg" and pick("PALDEA_ARTAZON", trainer=True, gym=True, leader=True) == "PALDEA_ARTAZON_leader.jpg",
      "Artazon: the town, and Brassius's court for him")
at("PALDEA_CASSEROYA")
check(pick("PALDEA_CASSEROYA", water=True) == "PALDEA_CASSEROYA_water.jpg", "Casseroya Lake: its water when you're on it")
g.current_state = _was
g.walk_town_room = None

print(f"\n##### {len(fails)} failures")
