# Kalos batch 14c (11-30): Legends Z-A's Main Missions 30-37 - Rank B (Jacinthe's tournament at Hotel Richissime,
# Zygarde 50%), Vinnie's summons, the Rogue Mega Dragonite / Tyranitar / Starmie (Philippe), Rank A (Emma, Mable,
# Griselle at Lysandre Cafe, Lysandre Labs' power zones and Aegislash, AZ's confession, Grisham), Prism Tower's dark turn
# (your partner) and Operation Protect Lumiose (six street waves beside the crews, Ange Floette with Zygarde, the
# Zygardite). Built beside 14b: its start, za_mm26 (the Jacinthe Zone's end), is set by hand here.
# Screenshots: dev/checks/out/kalos_b14c_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b14c
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b14c_{name}.png")


def ZL(lv):
    return int(lv)   # (Z-A's own levels: Lumiose is its own region, 12-01)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
from src.world import kalos_royale as _kr; flags.update({'za_ticket_' + _f: True for _f in _kr.FLAGS})   # (the tickets held: kalos_g11 plays the Royale nights)
story.starting_region = "LUMIOSE"   # (Z-A is its own region from the start screen, 12-01: no Kalos game before it)
flags.update({"lumiose_active": True, "za_started": True, "received_starter_lumiose": True, "lysandre_labs_cleared": True,
              "za_started": True, "za_starter": 152, "za_mm10": True, "za_mm26": True})   # (14a done; 14b's end by hand)
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
AREAS = g.loader.area_data["STORY_PROGRESSION"]


def near(area, room, text):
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
    settle(200)
    return t


def meet(area, room, text):
    at = near(area, room, text)
    if at is None:
        check(False, f"{text} stands in {area} {room or ''}")
        return None
    st = town(area, at, room=room)
    talk(st, text)
    return st


def enter(area, room, at=None):
    """Walk into a room (its enter scenes play) and let any whole-map scene run."""
    m = _tm[area]["rooms"][room] if room else _tm[area]
    at = at or next((x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == ".")
    town(area, at, room=room)
    settle(900)


print("1) the Journal")
ms = {m["id"]: m for m in json.load(open("assets/data/kalos_area_data.json", encoding="utf-8"))["JOURNAL_MISSIONS"]}
za = [k for k in ("kalos_za%d" % i for i in range(50, 80))]
check(all(k in ms for k in za), f"missions kalos_za50-79 ({sum(k in ms for k in za)} of 30)")
qb = json.load(open("assets/data/quest_book.json", encoding="utf-8"))["LUMIOSE"]   # (Z-A's own book since Lumiose City became a region, 12-01)
arcs = [a["title"] for a in qb]
check(arcs.index("Rank B") > arcs.index("The Rogue Megas") and {"The Last Rogue Megas", "The Truth of Ange", "Operation Protect Lumiose"} <= set(arcs),
      "Quest Book arcs after The Rogue Megas")
check(not any("!" in c["title"] + c["say"] for a in qb for c in a["chapters"] if c["mission"] in za), "no '!' in any title or line")

print("2) MM30 Rank B: Jacinthe's tournament")
for who, flag, want in (("Canari", "za_mm30_canari", (604, ZL(55))), ("Ivor", "za_mm30_ivor", (870, ZL(55))),
                        ("Corbeau", "za_mm30_corbeau", (545, ZL(56))), ("Zygarde", "za_mm30_zygarde", (718, ZL(57))),
                        ("Jacinthe", "za_mm30", (36, ZL(59)))):
    meet("LUMIOSE_NORTH_EAST", "hotel_2f", who)
    t = fight()
    check(flags.get(flag) and want in t, f"{who}: {want} ({t})")
enter("LUMIOSE_NORTH_EAST", "hotel_2f")
check(story.inventory.get("TM127", 0) >= 1, "Rank B, and TM Play Rough (TM127 here)")
shot("01_tournament")

print("3) MM31-34: Vinnie, the three Rogue Megas")
enter("LUMIOSE_PLAZAS", "hotel_z", (6, 8))
check(flags.get("za_mm31a"), "AZ: Floette answers only the strongest Mega user")
meet("LUMIOSE_NORTH", "office2", "Jett")
settle(200)
check(flags.get("za_mm31"), "Jett and Vinnie: three new Rogue cases")
for area, name, stone in (("LUMIOSE_PLAZAS_SOUTH", "Dragonite", "DRAGONINITE"), ("LUMIOSE_SOUTH_WEST", "Tyranitar", "TYRANITARITE")):
    meet(area, None, "Rogue Mega " + name)
    t = fight()
    enter(area, None, near(area, None, "Rogue Mega " + name))
    check(flags.get("za_rogue_" + name.lower()) and story.inventory.get(stone, 0) >= 1 and t and t[0][1] >= ZL(58),
          f"Rogue Mega {name}, then the {stone} ({t})")
meet("LUMIOSE_PLAZAS", None, "Philippe")
t = fight()
check(flags.get("za_philippe") and (227, ZL(57)) in t, f"Philippe's cordon: Mega Skarmory ({t})")
meet("LUMIOSE_PLAZAS", None, "Rogue Mega Starmie")
t = fight()
check(flags.get("za_rogue_starmie") and t and t[0][0] == 121 and t[0][1] == 63, f"Rogue Mega Starmie Lv. 63 (Z-A's 58 + 5) in Bleu District, Lida beside you ({t})")
shot("02_rogues")

print("4) MM35 Rank A")
enter("LUMIOSE_PLAZAS", "hotel_z", (6, 8))
check(flags.get("za_mm35a"), "AZ: a man called Grisham")
meet("LUMIOSE_PLAZAS", "vacant", "Emma")
t = fight()
check(flags.get("za_mm35_emma") and (687, ZL(58)) in t, f"Emma's Mega Malamar; Grisham founded Team Flare Nouveau ({t})")
meet("LUMIOSE_CITY", "lab_3f", "Mable")
settle(200)
check(flags.get("za_mm35_mable"), "Mable: ex-Team Flare; the Nouveau Cafe truck")
meet("LUMIOSE_PLAZAS", "lysandre_cafe", "Griselle")
t = fight()
check(flags.get("za_mm35_griselle") and (668, ZL(61)) in t, f"Griselle at Lysandre Cafe ({t})")
for rm, flag in (("lab_ne", "za_card_a"), ("reports", "za_card_b"), ("rest", "za_card_c")):
    meet("LYSANDRE_LABS", rm, "Power panel")
    settle(200)
    check(flags.get(flag), f"Lysandre Labs: the {rm} zone's power, {flag[-1].upper()} key card")
meet("LYSANDRE_LABS", "reports", "Something sparkling")
settle(200)
check(story.inventory.get("DAWN_STONE", 0) >= 1, "a Dawn Stone among the reports")
meet("LYSANDRE_LABS", "defenders", "Aegislash")
t = fight()
check(flags.get("za_aegislash") and t and t[0][0] == 681, f"the Alpha Aegislash and two Honedge ({t})")
enter("LYSANDRE_LABS", "b3")
check(flags.get("za_mm35_labs"), "B3F: AZ's machine; Lysandre and Zygarde")
enter("LUMIOSE_PLAZAS", "hotel_z_2f")
check(flags.get("za_mm35_az"), "on Hotel Z's roof AZ tells of Ange")
meet("LUMIOSE_PLAZAS", None, "Grisham")
t = fight()
check(flags.get("za_mm35") and len(t) == 6 and (6, ZL(63)) in t, f"Grisham's six, Mega Charizard X last ({t})")
shot("03_grisham")

print("5) MM36 Prism Tower's dark turn")
enter("LUMIOSE_PLAZAS", "hotel_z", (6, 8))
check(flags.get("za_mm36a"), "the tower glows pink")
meet("LUMIOSE_CENTRICO", None, "Taunie")
t = fight()
check(flags.get("za_mm36_partner") and (160, ZL(63)) in t and (500, ZL(64)) in t,
      f"Taunie (Chikorita pick): Feraligatr and Mega Emboar ({t})")
enter("LUMIOSE_CENTRICO", "tower")
check(flags.get("za_mm36"), "Floette merges with Ange; the tower calms")

print("6) MM37 Operation Protect Lumiose")
enter("LUMIOSE_CENTRICO", None, near("LUMIOSE_CENTRICO", None, "Taunie"))
check(flags.get("za_mm37a"), "Ange fights back; L's plan")
for n, (area, who, foe) in enumerate((("LUMIOSE_PLAZAS", "Lida", 214), ("LUMIOSE_NORTH", "Ivor", 445),
                                      ("LUMIOSE_SOUTH_WEST", "Canari", 9), ("LUMIOSE_NORTH_EAST", "Lebanne", 306),
                                      ("LUMIOSE_PLAZAS_SOUTH", "Corbeau", 282), ("LUMIOSE_CITY", "Grisham", 142)), 1):
    meet(area, None, who)
    t = fight()
    check(flags.get("za_mm37_%d" % n) and any(s == foe for s, _l in t), f"wave {n}: beside {who} ({t})")
enter("LUMIOSE_CENTRICO", None, near("LUMIOSE_CENTRICO", None, "Ange Floette"))
check(flags.get("za_mm37_cell"), "your Cell is the hundredth: Zygarde's Complete Forme")
meet("LUMIOSE_CENTRICO", None, "Ange Floette")
t = fight()
check(flags.get("za_mm37") and t and t[0][0] == 670, f"Ange Floette, with Zygarde beside you ({t})")
enter("LUMIOSE_CENTRICO", None, near("LUMIOSE_CENTRICO", None, "Ange Floette"))
check(story.inventory.get("ZYGARDITE", 0) >= 1 and story.inventory.get("MAX_REVIVE", 0) >= 1, "the Zygardite and a Max Revive")
shot("04_finale")

print(f"##### {len(fails)} failures")
