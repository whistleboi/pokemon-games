# Kalos batch 14b (11-30): Legends Z-A, Main Missions 14-26 - Canari's quiz at Racine Construction, three Rogue Megas,
# Ivor, Gwynn and the sewers, the Rust Syndicate's debt and its jobs, Corbeau, Lida and Naveen on the court, Asami, the
# SBC's dinner, three more Rogue Megas, the Jacinthe Zone (ends at za_mm26: batch 14c's start). Levels as 14a's (ZL).
# Screenshots: dev/checks/out/kalos_b14b_*.png.   bash dev/checks/run.sh kalos_b14b
# (14a's header follows.)
# Kalos batch 14a (11-30): Legends Z-A, five years later - the train to Lumiose after the Champion, the bag thief and
# Z-A's starter, Hotel Z (X's hotel rooms) and AZ, Team MZ, Ranks Z to V (Zach, Yvon, Xavi at Academie Etoile, Rintaro),
# Emma at the Bureau, Zygarde's chase, the Mega meeting, Vinnie at Quasartico and Zygarde's test. Z-A's own levels (Lumiose
# City is its own region, 12-01); the Rogue Mega battles wait for the Z-A Megas (their flags are set by hand here).
# Screenshots: dev/checks/out/kalos_b14_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b14
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b14b_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
from src.world import kalos_royale as _kr; flags.update({'za_ticket_' + _f: True for _f in _kr.FLAGS})   # (the tickets held: kalos_g11 plays the Royale nights)
story.starting_region = "LUMIOSE"   # (Z-A is its own region from the start screen, 12-01: no Kalos game before it)
flags.update({"lumiose_active": True, "za_started": True, "received_starter_lumiose": True,
              "za_started": True, "za_starter": 152, "za_mm10": True})
story.player_team[0].level = max(story.player_team[0].level, 50)
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def _shown_any(c):
    """A person's plain flag conditions met (world: ones skipped) - which of several same-named people stands now."""
    for f in c.get("condition") or []:
        if not isinstance(f, str) or f.startswith("world:"):
            continue
        if (not flags.get(f[4:])) if f.startswith("not:") else flags.get(f):
            continue
        return False
    return True


def near(area, room, text):
    """An open tile beside the person called text (in a room of area, or on area itself)."""
    m = _tm[area]["rooms"][room] if room else _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and str(c.get("text", "")).rstrip() == text.rstrip() and _shown_any(c) for c in (o if isinstance(o, list) else [o])):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


def fight():
    cur = until(BATTLES, 1500)
    t = team_of(cur)
    if type(cur).__name__ in BATTLES:
        win(cur)
    return t


def meet(area, room, text):
    at = near(area, room, text)
    if at is None:
        check(False, f"{text} stands in {area} {room or ''}")
        return None
    st = town(area, at, room=room)
    talk(st, text)
    return st




def rogue(area, name, stone, lv):
    meet(area, None, "Rogue Mega " + name)
    t = fight()
    st = town(area, near(area, None, "Rogue Mega " + name) or (0, 0))
    settle(600)
    check(flags.get("za_rogue_" + name.lower()) and story.inventory.get(stone, 0) >= 1 and (t[:1] and t[0][1] == lv),
          f"Rogue Mega {name} Lv. {lv}, then the {stone} ({t})")


def duel(area, room_, who, flag, want):
    meet(area, room_, who)
    t = fight()
    check(flags.get(flag) and want in t, f"{who}: {want} ({t})")


print("1) the maps")
for area, rm in (("LUMIOSE_SOUTH_WEST", "racine"), ("LUMIOSE_NORTH_EAST", "dojo"), ("LUMIOSE_CITY", "rust"), ("LUMIOSE_PLAZAS_SOUTH", "sewers")):
    r = _tm[area]["rooms"].get(rm) or {}
    check("xy_ground/" in json.dumps(r.get("roofs") or {}) and str(r.get("exits", {}).get("v", "")).startswith("OUT:"),
          f"{rm}: one of X's rooms behind a new {area} door")

print("2) MM14: Canari")
duel("LUMIOSE_PLAZAS", "hotel_z", "Naveen", "za_mm14_naveen", (559, 33))
duel("LUMIOSE_SOUTH_WEST", "racine", "Canari fan", "za_mm14_fan", (26, 34))
duel("LUMIOSE_SOUTH_WEST", "racine", "Tarragon", "za_mm14_tarragon", (530, 37))
duel("LUMIOSE_SOUTH_WEST", "racine", "Canari", "za_mm14", (604, 39))
shot("01_racine")

print("3) MM15-18: three Rogue Megas")
town("LUMIOSE_PLAZAS", (6, 8), room="hotel_z"); settle(600)
check(flags.get("za_mm15_meet"), "the meeting: Beedrill, Hawlucha, Banette")
for area, name, stone in (("LUMIOSE_PLAZAS", "Beedrill", "BEEDRILLITE"), ("LUMIOSE_NORTH_EAST", "Hawlucha", "HAWLUCHANITE"),
                          ("LUMIOSE_CITY", "Banette", "BANETTITE")):
    rogue(area, name, stone, 46)

print("4) MM19: Ivor, Gwynn, the sewers")
duel("LUMIOSE_NORTH_EAST", "dojo", "Josee", "za_mm19_josee", (308, 43))
duel("LUMIOSE_SOUTH_WEST", "racine", "Canari", "za_mm19_canari", (604, 44))
duel("LUMIOSE_PLAZAS_SOUTH", "sewers", "Gwynn", "za_mm19_gwynn", (609, 45))
shot("02_sewers")
duel("LUMIOSE_NORTH_EAST", "dojo", "Ivor", "za_mm19", (870, 47))

print("5) MM20-24: the Rust Syndicate")
duel("LUMIOSE_CITY", "rust", "Rust Syndicate Grunt", "za_mm20_grunt", (569, 44))
duel("LUMIOSE_CITY", "rust", "Philippe", "za_mm20_philippe", (227, 47))
rogue("LUMIOSE_SOUTH_WEST", "Mawile", "MAWILITE", 53)
rogue("LUMIOSE_PLAZAS_SOUTH", "Barbaracle", "BARBARACITE", 53)
duel("LUMIOSE_PLAZAS", None, "Gwynn", "za_mm23_gwynn", (94, 46))
rogue("LUMIOSE_PLAZAS", "Ampharos", "AMPHAROSITE", 53)
duel("LUMIOSE_CENTRICO", None, "Connoisseur Francois", "za_mm20_francois", (705, 47))
duel("LUMIOSE_CENTRICO", None, "Connoisseur Vivica", "za_mm20_vivica", (685, 48))
duel("LUMIOSE_CENTRICO", None, "Safety Group Rep", "za_mm20", (362, 48))
duel("LUMIOSE_CITY", "rust", "Corbeau", "za_mm24", (545, 52))
shot("03_rust")

print("6) MM25-26: the court, the SBC")
town("LUMIOSE_PLAZAS", (6, 8), room="hotel_z"); settle(600)
check(flags.get("za_mm25_tip"), "Corbeau's tip pays the debt; AZ's Mega Stones for Lida and Naveen")
duel("LUMIOSE_PLAZAS", None, "Lida", "za_mm25_lida", (120, 48))
duel("LUMIOSE_PLAZAS", None, "Naveen", "za_mm25", (560, 50))
duel("LUMIOSE_PLAZAS_SOUTH", "couture", "Asami", "za_mm26_asami", (671, 50))
town("LUMIOSE_NORTH_EAST", (8, 8), room="hotel_5f"); settle(600)
check(flags.get("za_mm26_dinner"), "Jacinthe's dinner at Hotel Richissime")
for area, name, stone in (("LUMIOSE_NORTH", "Froslass", "FROSLASSITE"), ("LUMIOSE_CENTRICO", "Altaria", "ALTARIANITE"),
                          ("LUMIOSE_SOUTH_WEST", "Venusaur", "VENUSAURITE")):
    rogue(area, name, stone, 58)
duel("LUMIOSE_PLAZAS", None, "SBC member", "za_mm26_sbc1", (707, 52))
duel("LUMIOSE_PLAZAS", None, "SBC member", "za_mm26_sbc2", (372, 52))
duel("LUMIOSE_PLAZAS", None, "Lebanne", "za_mm26", (691, 54))
shot("04_jacinthe_zone")

print(f"##### {len(fails)} failures")
