# Kalos batch 14a (11-30): Legends Z-A, five years later - Lumiose City's own region from the station, the bag thief and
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
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b14_{name}.png")


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
from src.world import kalos_royale as _kr; flags.update({'za_ticket_' + _f: True for _f in _kr.FLAGS})   # (the tickets held: kalos_g11 plays the Royale nights)
story.starting_region = "LUMIOSE"   # (Z-A is its own region from the start screen, 12-01: no Kalos game before it)
flags.update({"lumiose_active": True, "za_started": True})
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


print("1) the maps")
pl = _tm["LUMIOSE_PLAZAS"]
check({"hotel_z", "hotel_z_2f"} <= set(pl["rooms"]) and "xy_ground/" in json.dumps(pl["rooms"]["hotel_z"]["roofs"]),
      "Hotel Z: X's own hotel rooms behind a new door by Lysandre Cafe")
check("academie" in _tm["LUMIOSE_NORTH"]["rooms"], "Academie Etoile: Santalune's Trainer School behind a North Boulevard door")
check(pl["rooms"]["hotel_z"]["exits"].get("v", "").startswith("OUT:"), "Hotel Z's way out comes back to its Lumiose door")

print("2) the station, the bag thief, the starter")
check(flags.get("za_started") and not any(isinstance(c, dict) and c.get("text") == "Train attendant"
      for o in _tm["LUMIOSE_NORTH_EAST"]["rooms"]["station"]["people"] for c in (o if isinstance(o, list) else [o])),
      "Z-A begins at the station (its own region: no train from Kalos)")
meet("LUMIOSE_NORTH_EAST", None, "Taunie")
pk = g.current_state
if type(pk).__name__ == "PickListState":
    pk.pick(152); settle(200)
mine = [p for p in story.player_team if p and p.id == 152]
check(flags.get("za_starter") == 152 and mine and mine[0].level == 5, "Taunie lends you Chikorita, Lv. 5")
meet("LUMIOSE_NORTH_EAST", None, "Andi")
t = fight()
check(flags.get("za_mm01") and (674, 4) in t, f"Andi's Pancham (Z-A's Lv. 4): your bag back ({t})")
shot("01_station")

print("3) Hotel Z, Team MZ")
meet("LUMIOSE_PLAZAS", None, "Waitress Brigitte")
t = fight()
check(flags.get("za_brigitte") and (173, 4) in t, f"Brigitte in the Battle Zone ({t})")
st = town("LUMIOSE_PLAZAS", (6, 8), room="hotel_z")
settle(600)
check(flags.get("za_mm02"), "Floette, AZ and the Zygarde Cell; room 202")
st = town("LUMIOSE_PLAZAS", (6, 8), room="hotel_z")
settle(600)
check(flags.get("za_mm03a"), "Team MZ: the Z-A Royale")
shot("02_hotel_z")
meet("LUMIOSE_PLAZAS", "hotel_z", "Taunie")
t = fight()
check(flags.get("za_mm03b") and {158, 498} <= {s for s, _l in t}, f"Taunie's Totodile and Tepig (the two you didn't pick) ({t})")
meet("LUMIOSE_CITY", "lab_3f", "Mable")
settle(200)
check(flags.get("za_mm03"), "Mable directs the Research Lab")

print("4) Ranks Y to V")
for area, room_, who, flag, want in (("LUMIOSE_CITY", None, "Driver Zach", "za_mm04", (25, 9)),
                                     ("LUMIOSE_PLAZAS", None, "Josee", "za_josee", (307, 11)),
                                     ("LUMIOSE_PLAZAS", "vacant", "Emma", "za_mm05", (179, 15)),
                                     ("LUMIOSE_PLAZAS_SOUTH", None, "Office Worker Yvon", "za_mm06", (666, 16)),
                                     ("LUMIOSE_PLAZAS", "hotel_z", "Naveen", "za_naveen", (559, 17)),
                                     ("LUMIOSE_NORTH", "academie", "Xavi", "za_mm07", (676, 21)),
                                     ("LUMIOSE_PLAZAS", "hotel_z_2f", "Lida", "za_lida", (120, 23)),
                                     ("LUMIOSE_CITY", "le_nah", "Waiter Rintaro", "za_mm08", (514, 24))):
    meet(area, room_, who)
    t = fight()
    check(flags.get(flag) and want in t, f"{who}: {want} ({t})")
shot("03_ranks")

print("5) Zygarde's chase; the Mega meeting")
meet("LUMIOSE_CITY", None, "Black Pokemon")
t = fight()
check(flags.get("za_rogue_absol") and t and t[0][0] == 359 and t[0][1] >= 33, f"A black Pokemon (Zygarde) leads you to a Rogue Mega Absol, Lv. 33 (Z-A's 28 + 5) ({t})")
st = town("LUMIOSE_CITY", near("LUMIOSE_CITY", None, "Black Pokemon"))
settle(600)
check(story.inventory.get("ABSOLITE", 0) >= 1 and any(p and p.id == 359 for p in story.player_team),
      "the Absolite, and Absol joins you")
check(story.inventory.get("MEGA_RING", 0) >= 1, "AZ gives you a Mega Ring (a Lumiose City game has no other: the encyclopedia 12-01)")
meet("LUMIOSE_PLAZAS", "hotel_z", "Taunie")
t = fight()
check(flags.get("za_mm10a") and (310, 26) in t and 153 not in [p for p, _l in t], f"Taunie's Croconaw, Pignite and Mega Manectric ({t})")
meet("LUMIOSE_NORTH", None, "Dedenne")
fight()
check(flags.get("za_dedenne"), "two Dedenne at Quasartico's gate, side by side with Taunie")
meet("LUMIOSE_NORTH", "office2", "Vinnie")
t = fight()
check(flags.get("za_vinnie") and (780, 32) in t, f"Vinnie's Drampa ({t})")
st = town("LUMIOSE_PLAZAS", (6, 8), room="hotel_z")
settle(600)
check(flags.get("za_mm10_meet"), "the strategy meeting: three Rogue Megas")
settle(600)
check(story.inventory.get("MEGANIUMITE", 0) >= 1, "AZ's Mega Stone for your starter: the Meganiumite (Chikorita)")
for area, name, stone in (("LUMIOSE_PLAZAS_SOUTH", "Slowbro", "SLOWBRONITE"), ("LUMIOSE_SOUTH_WEST", "Camerupt", "CAMERUPTITE"),
                          ("LUMIOSE_NORTH", "Victreebel", "VICTREEBELITE")):
    meet(area, None, "Rogue Mega " + name)
    t = fight()
    st = town(area, near(area, None, "Rogue Mega " + name) or (0, 0))
    settle(600)
    check(flags.get("za_rogue_" + name.lower()) and story.inventory.get(stone, 0) >= 1, f"Rogue Mega {name}, then the {stone} ({t})")
meet("LUMIOSE_PLAZAS", None, "Zygarde")
t = fight()
check(flags.get("za_mm10") and (718, 33) in t, f"Zygarde's test outside Hotel Z; L watches ({t})")
shot("04_zygarde")

print(f"##### {len(fails)} failures")
