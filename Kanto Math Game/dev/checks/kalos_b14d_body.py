# Kalos batch 14d (11-30): Legends Z-A after the credits, Main Missions 40-42 (Serebii's mission pages) - L's return,
# Mable and the three Anomalous Alphas, Xerneas; Grisham, Vinnie's simulator (Rogue Mega Victreebel / Hawlucha /
# Tyranitar), Yveltal by the Galerie de la Lune; L's six and Zygarde at Prism Tower. The legends are catchable bosses
# with their own victory flags, back until caught. Built beside MM38-39: its start, za_mm39, is set by hand here.
# Screenshots: dev/checks/out/kalos_b14d_*.png. Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_b14d
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() / walked() use them)

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def shot(name):
    g.current_state.draw()
    pygame.image.save(pygame.display.get_surface(), f"{S}/kalos_b14d_{name}.png")


def ZL(lv):
    return int(lv)   # (Z-A's own levels: Lumiose is its own region, 12-01)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState", "WildBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "LUMIOSE"   # (Z-A is its own region from the start screen, 12-01: no Kalos game before it)
flags.update({"lumiose_active": True, "za_started": True, "received_starter_lumiose": True, "lysandre_labs_cleared": True,
              "za_started": True, "za_starter": 152, "za_mm10": True, "za_mm26": True, "za_mm37": True,
              "za_mm39": True})   # (14a-c done; MM38-39's end by hand)
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def opts(o):
    return o if isinstance(o, list) else [o]


def person(area, room, text):
    m = _tm[area]["rooms"][room] if room else _tm[area]
    return next((c for o in m["people"] for c in opts(o) if isinstance(c, dict) and c.get("text") == text), None)


def near(area, room, text):
    m = _tm[area]["rooms"][room] if room else _tm[area]
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    for (x, y), o in zip(ns, m["people"]):
        if any(isinstance(c, dict) and c.get("text") == text for c in opts(o)):
            return next((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1)) if m["art"][b][a] == ".")
    return None


def fight():
    cur = until(BATTLES, 1500)
    t = team_of(cur)
    if not t and hasattr(cur, "opponent_pokemon") and cur.opponent_pokemon:
        t = [(int(cur.opponent_pokemon.id), int(cur.opponent_pokemon.level))]
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(300)
    return t


def meet(area, room, text):
    at = near(area, room, text)
    if at is None:
        check(False, f"{text} stands in {area} {room or ''}")
        return None
    st = town(area, at, room=room)
    talk(st, text)
    return st


def zone(area, text):
    """Someone in a Wild Zone (a route map, gap G10): there, their event run."""
    from src.states.overworld.common import _run_story_event
    st = walked(area, near(area, None, text))
    said.clear()
    _run_story_event(st, person(area, None, text)["event"], lambda c: True, lambda lines: said.extend(lines))
    settle(60)
    return st


def enter(area, room, at=None):
    m = _tm[area]["rooms"][room] if room else _tm[area]
    at = at or next((x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == ".")
    town(area, at, room=room)
    settle(900)


print("1) the Journal")
ms = {m["id"]: m for m in json.load(open("assets/data/kalos_area_data.json", encoding="utf-8"))["JOURNAL_MISSIONS"]}
za = ["kalos_za%d" % i for i in range(90, 102)]
check(all(k in ms for k in za), f"missions kalos_za90-101 ({sum(k in ms for k in za)} of 12)")
qb = json.load(open("assets/data/quest_book.json", encoding="utf-8"))["LUMIOSE"]   # (Z-A's own book since Lumiose City became a region, 12-01)
arcs = [a["title"] for a in qb]
check("The One That Gives, the One That Takes" in arcs and arcs.index("The One That Gives, the One That Takes") > arcs.index("Operation Protect Lumiose"),
      "its own Quest Book arc, after 14c's")
check(not any("!" in c["title"] + c["say"] for a in qb for c in a["chapters"] if c["mission"] in za), "no '!' in any title or line")
for area, room, name, pid, lv, flag in (("WILD_ZONE_11", None, "Xerneas", 716, 75, "za_xerneas"),
                                        ("LUMIOSE_PLAZAS", None, "Yveltal", 717, 75, "za_yveltal"),
                                        ("LUMIOSE_CENTRICO", "roof", "Zygarde", 718, 84, "za_zygarde")):
    c = person(area, room, name) or {}
    b = (c.get("event") or {}).get("legend") or {}
    check(c.get("action") == "EVENT" and b.get("id") == pid and b.get("level") == ZL(lv) and b.get("victory_flag") == flag
          and any(isinstance(x, dict) and "legend_back:" + flag in x.get("any", []) for x in c.get("condition", [])),
          f"{name}: a boss you can catch, Z-A's Lv. {lv} -> {ZL(lv)}, its own flag {flag}, back until caught")

print("2) MM40 The One That Gives")
enter("LUMIOSE_PLAZAS", "hotel_z", (6, 8))
check(flags.get("za_mm40a"), f"L at Hotel Z: the one that gives, the one that takes ({said[-1:]})")
meet("LUMIOSE_CITY", "lab_3f", "Mable")
settle(200)
check(flags.get("za_mm40_mable"), "Mable: three Alphas acting oddly")
for area, nm, pid in (("WILD_ZONE_3", "Steelix", 208), ("WILD_ZONE_5", "Gallade", 475), ("WILD_ZONE_9", "Pangoro", 675)):
    zone(area, "Alpha " + nm)   # (in their Wild Zones since gap G10)
    t = fight()
    check(flags.get("za_alpha_" + nm.lower()) and (pid, ZL(70)) in t, f"Alpha {nm} calmed ({t})")
meet("LUMIOSE_CITY", "lab_3f", "Mable ")
settle(200)
check(flags.get("za_mm40_report"), "Mable: Xerneas's place")
zone("WILD_ZONE_11", "Xerneas")
t = fight()
walked("WILD_ZONE_11", near("WILD_ZONE_11", None, "Xerneas")); settle(900)
check(flags.get("za_xerneas") and flags.get("za_mm40") and (716, ZL(75)) in t, f"Xerneas, Lv. {ZL(75)}; Mable's thanks ({t})")
shot("01_xerneas")

print("3) MM41 The One That Takes")
meet("LUMIOSE_PLAZAS", None, "Grisham ")
settle(200)
meet("LUMIOSE_NORTH", "office2", "Vinnie ")
settle(200)
check(flags.get("za_mm41_vinnie"), "Grisham sends you to Vinnie: something flying at Lumiose")
for n, (pid, nm) in enumerate(((71, "Victreebel"), (701, "Hawlucha"), (248, "Tyranitar")), 1):
    meet("LUMIOSE_NORTH", "office2", "Simulator %d" % n)
    t = fight()
    check(flags.get("za_sim_%d" % n) and t and t[0][0] == pid, f"the simulator's Rogue Mega {nm} ({t})")
enter("LUMIOSE_NORTH", "office2")
check(flags.get("za_mm41_call"), "Vinnie: Yveltal, heading for the Galerie de la Lune")
meet("LUMIOSE_PLAZAS", None, "Yveltal")
t = fight()
enter("LUMIOSE_PLAZAS", None, near("LUMIOSE_PLAZAS", None, "Yveltal"))
check(flags.get("za_yveltal") and flags.get("za_mm41") and (717, ZL(75)) in t, f"Yveltal by the Galerie; Grisham's coffee break ({t})")
shot("02_yveltal")

print("4) MM42 To Keep the World in Balance")
meet("LUMIOSE_PLAZAS", "hotel_z", "L")
t = fight()
check(flags.get("za_mm42_l") and len(t) == 6 and (130, ZL(80)) in t, f"L's six, Gyarados last ({t})")
enter("LUMIOSE_CENTRICO", "roof")
check(flags.get("za_mm42_rise"), "Prism Tower's top: Zygarde, 10% to 50% to Complete")
meet("LUMIOSE_CENTRICO", "roof", "Zygarde")
t = fight()
enter("LUMIOSE_CENTRICO", "roof")
check(flags.get("za_zygarde") and flags.get("za_mm42") and (718, 84) in t, f"Zygarde, Lv. 84; L says goodbye ({t})")
shot("03_zygarde")

print(f"##### {len(fails)} failures")
