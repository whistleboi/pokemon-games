# Kalos batch 14e (11-30): Legends Z-A after the credits, Main Missions 38-39 - Team MZ at Hotel Z, your wish at Prism
# Tower, your partner's Infinite Royale battle (Mega Floette), Jett and Emma's news, Floette for you. bash dev/checks/run.sh kalos_b14e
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
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b14e_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "KALOS"
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT", "VOLTAGE", "FAIRY", "PSYCHIC", "ICEBERG"]
flags.update({"received_starter_kalos": True, "kalos_version": "X", "beat_kalos_champion": True, "xy_home_champion": True,
              "xy_tower_lit": True, "kalos_power_plant_cleared": True, "move_offer_kalos": True,
              "za_started": True, "za_starter": 152, "za_mm37": True, "za_got_zygardite": True})
_tm = json.load(open("assets/town_maps.json", encoding="utf-8"))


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


print("1) MM38: the future of Lumiose")
town("LUMIOSE_PLAZAS", (6, 8), room="hotel_z"); settle(600)
check(flags.get("za_mm38a") and any(p and p.id == 448 for p in story.player_team), "AZ's Lucario is yours; AZ's will leaves Hotel Z to Team MZ")
meet("LUMIOSE_CENTRICO", None, "Jett"); settle(300)
check(flags.get("za_mm38"), "your wish at Prism Tower: the Infinite Royale")

print("2) MM39: the Infinite Royale")
flags.update({"za_royale_%d" % n: True for n in range(1, 15)})   # (the reward matches: kalos_b14g)
meet("LUMIOSE_PLAZAS", None, "Taunie")
t = fight()
check(flags.get("za_mm39_battle") and (670, 80) in t and (160, 80) in t and (500, 80) in t,
      f"Taunie's six at Lv. 80 (Z-A's 70-72): Feraligatr, Emboar, Mega Floette ({t})")
st = town("LUMIOSE_PLAZAS", near("LUMIOSE_PLAZAS", None, "Taunie") or (0, 0)); settle(900)
check(flags.get("za_mm39") and any(p and p.id == 670 for p in story.player_team) and story.inventory.get("FLOETTITE", 0) >= 1,
      "Jett is Taunie's grandmother; Taunie takes over Quasartico and gives you Floette and the Floettite")
shot("01_floette")

print(f"##### {len(fails)} failures")
