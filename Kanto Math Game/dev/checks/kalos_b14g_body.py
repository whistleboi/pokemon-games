# Kalos batch 14g (11-30): the Infinite Royale's twenty reward matches (Bulbapedia Part 27) and the extra missions EX1
# Diancie, EX2 Mewtwo (Project M), EX3 Zeraora (Raging Lightning).   bash dev/checks/run.sh kalos_b14g
# (14a's header follows.)
# Kalos batch 14a (11-30): Legends Z-A, five years later - the train to Lumiose after the Champion, the bag thief and
# Z-A's starter, Hotel Z (X's hotel rooms) and AZ, Team MZ, Ranks Z to V (Zach, Yvon, Xavi at Academie Etoile, Rintaro),
# Emma at the Bureau, Zygarde's chase, the Mega meeting, Vinnie at Quasartico and Zygarde's test. Levels lifted to the
# post-League range (Jordan 11-30); the Rogue Mega battles wait for the Z-A Megas (their flags are set by hand here).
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
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b14g_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
from src.world import kalos_royale as _kr; flags.update({'za_ticket_' + _f: True for _f in _kr.FLAGS})   # (the tickets held: kalos_g11 plays the Royale nights)
story.starting_region = "LUMIOSE"   # (Z-A is its own region from the start screen, 12-01: no Kalos game before it)
flags.update({"lumiose_active": True, "za_started": True, "received_starter_lumiose": True,
              "za_started": True, "za_starter": 152, "za_mm38": True})
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def near(area, room, text):
    """An open tile beside the person called text (in a room of area, or on area itself)."""
    m = _tm[area]["rooms"][room] if room else _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and c.get("text") == text for c in (o if isinstance(o, list) else [o])):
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


from src.states.overworld.common import _run_story_event   # noqa: F401
print("1) the reward matches")
for n in [k for k in range(1, 21) if k != 15]:
    if n == 16:
        flags["za_mm39"] = True
    meet("LUMIOSE_CENTRICO", None, "Royale desk")
    t = fight()
    check(flags.get("za_royale_%d" % n) and t, f"reward match {n} ({t[-1:] if t else t})")
shot("01_royale")

print("2) EX1: Diancie")
flags["za_zygarde"] = True
meet("LUMIOSE_PLAZAS", "vacant", "Mimi"); settle(300)
check(flags.get("za_ex1_go") and story.inventory.get("DIANCITE", 0) >= 1, "Mimi's psychic hunch; the Diancite")
meet("LUMIOSE_PLAZAS", None, "Carbink")
t = fight()
check(flags.get("za_ex1_carbink") and (703, 66) in t, f"two Carbink ({t})")
meet("LUMIOSE_PLAZAS", None, "Diancie")
cur = until(("WildBattleState",), 800)
check(type(cur).__name__ == "WildBattleState" and getattr(cur, "victory_flag", "") == "za_diancie", "Diancie: a catchable battle")

print("3) EX2: Mewtwo")
st = town("LYSANDRE_LABS", (6, 22), room="b3", face=(0, -1))
talk(st, "Big screen"); settle(300)
check(flags.get("za_ex2_go") and story.inventory.get("MEWTWONITE_X", 0) >= 1 and story.inventory.get("MEWTWONITE_Y", 0) >= 1,
      "Project M: the Mewtwonite X and Y")
st = town("LYSANDRE_LABS", (6, 22), room="b3", face=(0, -1))
talk(st, "Mewtwo")
cur = until(("WildBattleState",), 800)
check(type(cur).__name__ == "WildBattleState" and getattr(cur, "victory_flag", "") == "za_mewtwo", "Mewtwo: a catchable battle")

print("4) EX3: Zeraora")
flags.update({"za_ex1": True, "za_ex2": True, "za_mm42": True, "zmd_rayquaza": True,
              "move_offer_lumiose": True})   # (12-15 G12: after Hyperspace Mission 12)
meet("LUMIOSE_NORTH_EAST", None, "Boy"); settle(300)
check(flags.get("za_ex3_candy"), "the boy by the station, his Popping Candy")
flags["zmd_candy"] = True   # (the candy to Ansha, the Plasma-Glazed Donut baked: kalos_g12 plays those)
from src.world import kalos_mega_dimension as _zmd, donuts as _dn
flags[_dn.FLAG] = _zmd.special(story, ["BELUE_BERRY", "DURIN_BERRY", "PINAP_BERRY"])
meet("LUMIOSE_NORTH_EAST", None, "Portal")
t = fight()
check(flags.get("za_ex3_rogue") and t and t[0][0] == 807, f"the Rogue Zeraora ({t})")
meet("LUMIOSE_NORTH_EAST", None, "Zeraora")
cur = until(("WildBattleState",), 800)
check(type(cur).__name__ == "WildBattleState" and getattr(cur, "victory_flag", "") == "za_zeraora", "Zeraora: a catchable battle")

print(f"##### {len(fails)} failures")
