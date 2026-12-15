# Kalos canon gap G13 (12-14, ROADMAP_KALOS "Canon gaps", Jordan's every-region rule): Hyper Training - Bottle Caps work
# only traded to a Hyper Training master (src/world/hyper_training.py). X had none: a Hyper Trainer in the Battle Maison
# lobby once you're Champion; Legends: Z-A's own, the Justice Dojo's attendee, once the story's done. Lv. 100.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g13
import json

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.states.systems.pick_list import PickListState
from src.pokemon.data import Pokemon

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
inv = story.inventory


def spot(area, room, text):
    m = _tm[area]["rooms"][room]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    x, y = next((x, y) for (x, y), o in zip(ns, m["people"])
                if any(isinstance(c, dict) and c.get("text") == text for c in (o if isinstance(o, list) else [o])))
    return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")


def visit(area, room, text):
    said.clear()
    st = town(area, spot(area, room, text), room=room)
    ok = talk(st, text)
    settle(120)
    return ok


def train(area, room, text, label):
    """A Lv. 100 Pokemon, a Bottle Cap: its Attack to 31."""
    del story.player_team[:]
    p = Pokemon(g.loader.fetch_specific(658), g.assets, size_mult=2.5)
    p.level = 100
    p.ivs = {k: 5 for k in ("HP", "ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")}
    p.current_hp = p.get_max_hp()
    story.player_team.append(p)
    inv["BOTTLE_CAP"] = 1
    visit(area, room, text)
    pk = until(("PickListState",), 300)
    check(isinstance(pk, PickListState) and "POKEMON" in pk.title, f"{label}: which Pokemon? ({type(pk).__name__})")
    if isinstance(pk, PickListState):
        pk.pick(0); settle(60)
    pk = until(("PickListState",), 300)
    check(isinstance(pk, PickListState) and "STAT" in pk.title, f"{label}: which stat?")
    if isinstance(pk, PickListState):
        pk.pick("ATTACK"); settle(120)
    check(p.ivs.get("ATTACK") == 31 and inv.get("BOTTLE_CAP", 0) == 0, f"{label}: Attack to the top, the cap traded ({p.ivs.get('ATTACK')})")
    check(text in heard(), f"{label}: it's the {text} who trains ({heard()[:60]})")


print("1) X: the Battle Maison lobby's Hyper Trainer")
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "kalos_version": "X"})
visit("KILOUDE_CITY", "maison", "Hyper Trainer")
check("Champions" in heard() and type(g.current_state).__name__ != "PickListState", f"before the League: only words ({heard()[:60]})")
flags["beat_kalos_champion"] = True
train("KILOUDE_CITY", "maison", "Hyper Trainer", "X's Maison")

print("2) Z-A: the Justice Dojo's attendee")
story.starting_region = "LUMIOSE"
flags.update({"lumiose_active": True, "za_started": True})
flags.update({"za_mm%02d" % n: True for n in range(1, 37)})
visit("LUMIOSE_NORTH_EAST", "dojo", "Dojo Attendee")
check("seen Lumiose through" in heard(), f"before the story's end: only words ({heard()[:60]})")
flags["za_mm37"] = True
train("LUMIOSE_NORTH_EAST", "dojo", "Dojo Attendee", "Z-A's dojo")

print("3) a Bottle Cap does nothing from the Bag")
from src.pokemon import items
check(not items.info("BOTTLE_CAP").get("use") and not items.info("BOTTLE_CAP").get("usable"), "the Bag has no use for it")

print(f"##### {len(fails)} failures")
