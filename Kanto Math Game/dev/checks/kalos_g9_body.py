# Kalos canon gap G9 (12-14, ROADMAP_KALOS "Canon gaps", Tip D): more of Legends: Z-A's side missions in Lumiose - the
# gift-Pokemon ones (002 Heracross trade, 007 Feisty Chespin's three rounds, 008 Fennekin's twig, 009 Froakie's chase,
# 017 the Shiny Mareep, 021 the museum's twelve Spewpa, 022 Mable's Kanto three, 024 Riolu trade, 027 Reg's fossils,
# 039 Galarian Slowpoke trade, 072 Galarian Stunfisk, 108 Alolan Raichu) and the named Trainers (Sommi, Distan, Vivace,
# Roco, Seizi, Andi beside you, Glace, Josee and her Pangoro, Gwynn), each with Bulbapedia's team and reward.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_g9
import json

from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib's town() uses them)
from src.pokemon.data import Pokemon

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True; g.player_character = "calem"
g.data.save = lambda *a, **k: None
said = []
BATTLES = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState", "TagBattleState")
exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
flags = story.story_flags
story.starting_region = "LUMIOSE"   # (Z-A is its own region from the start screen)
flags.update({"lumiose_active": True, "za_started": True})
flags.update({"za_mm%02d" % n: True for n in range(1, 39)})   # (not 42: the story's end sends you to pick a region)
story.badges["KALOS"] = ["BUG", "CLIFF", "RUMBLE", "PLANT"]
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
inv = story.inventory


def part(area, room=None):
    return _tm[area]["rooms"][room] if room else _tm[area]


def spot(area, room, text, nth=0):
    """Where to stand to talk to the nth of them on this map."""
    m = part(area, room)
    ns = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    hits = [(x, y) for (x, y), o in zip(ns, m["people"])
            if any(isinstance(c, dict) and str(c.get("text", "")).strip() == text for c in (o if isinstance(o, list) else [o]))]
    if len(hits) <= nth:
        return None
    x, y = hits[nth]
    return next(((a, b) for a, b in ((x, y + 1), (x - 1, y), (x + 1, y), (x, y - 1))
                 if 0 <= b < len(m["art"]) and 0 <= a < len(m["art"][b]) and m["art"][b][a] in ".,"), None)


def visit(area, room, text, nth=0):
    at = spot(area, room, text, nth)
    if at is None:
        check(False, f"{text} stands in {area} {room or ''}")
        return None
    said.clear()
    st = town(area, at, room=room)
    ok = talk(st, text)
    settle(200)
    return ok


def give(pid, lv=50):
    p = Pokemon(g.loader.fetch_specific(int(pid)), g.assets, size_mult=2.5)
    p.level = lv; p.current_hp = p.get_max_hp()
    story.player_team.append(p)
    return p


def has(pid):
    return any(p and int(p.id) == int(pid) for p in list(story.player_team) + [q for q in story.pc_pokemon if q])


def trim():
    """Keep the party small, so gifts join it."""
    del story.player_team[2:]


def arrive(area, room=None):
    """Walk onto a map again: its whole-map scenes run (the rewards handed over)."""
    m = part(area, room)
    xy = next((x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == ".")
    st = town(area, xy, room=room)
    settle(200)
    return st


def fight(area, room, text, want, n_wins=1):
    """Talk, check the foe's team, win (n_wins battles in a row: a course)."""
    visit(area, room, text)
    got = []
    for _ in range(n_wins):
        cur = until(BATTLES, 800)
        t = team_of(cur)
        got.append(t)
        if type(cur).__name__ not in BATTLES:
            break
        win(cur)
    check(got and [s for s, _l in got[0]] == list(want), f"{text}: the team ({got[0] if got else None})")
    return got


trim()
give(25, 20)   # (Pikachu for 002)
print("1) the trades: 002 Heracross, 024 Riolu, 039 Galarian Slowpoke")
visit("LUMIOSE_CITY", None, "Trader Remy")
check(has(214) and not has(25) and flags.get("za_sm002"), f"002: your Pikachu for Remy's Heracross ({heard()[:60]})")
visit("LUMIOSE_PLAZAS", None, "Girl")
check(not has(447) and "Abra" in heard(), "024: no Abra, no trade - she asks again")
give(63, 20); visit("LUMIOSE_PLAZAS", None, "Girl")
check(has(447) and flags.get("za_sm024"), "024: an Abra for her Riolu")
give(79, 20); visit("LUMIOSE_SOUTH_WEST", None, "Traveller")
check(has(2022) and flags.get("za_sm039"), "039: a Slowpoke for the Galarian Slowpoke")
trim()

print("2) 007 the Feisty Chespin: three rounds, then it joins you")
got = fight("LUMIOSE_CITY", None, "Feisty Chespin", [650], 3)
check(len(got) == 3 and all(t == [(650, 14)] for t in got) and flags.get("za_sm007"), f"three rounds of Chespin Lv 14 ({got})")
arrive("LUMIOSE_CITY")
check(has(650) and flags.get("za_sm007_got"), "Chespin joins you")
trim()

print("3) 008 Fennekin and the herbalist's twig")
visit("LUMIOSE_PLAZAS_SOUTH", None, "Woman with Fennekin")
check(flags.get("za_sm008_ask") and "herbalist" in heard(), f"the woman asks for a Revitalizing Twig ({heard()[:60]})")
visit("LUMIOSE_PLAZAS_SOUTH", None, "Woman with Fennekin")
check(not has(653), "no twig yet: no Fennekin")
visit("LUMIOSE_PLAZAS_SOUTH", "herboriste", "Old herbalist")
check(flags.get("za_sm008_twig"), "the herbalist's twig")
visit("LUMIOSE_PLAZAS_SOUTH", None, "Woman with Fennekin")
check(has(653) and flags.get("za_sm008"), "the twig cures it - Fennekin joins you")
trim()

print("4) 009 Froakie's chase")
visit("LUMIOSE_SOUTH_WEST", None, "Climber")
for area in ("LUMIOSE_SOUTH_WEST", "LUMIOSE_PLAZAS", "LUMIOSE_PLAZAS_SOUTH"):
    visit(area, None, "Froakie")
check(has(656) and flags.get("za_sm009") and flags.get("za_sm009_2"), "caught up three times: Froakie joins you")
trim()

print("5) 017 the Shiny Mareep")
visit("LUMIOSE_NORTH", None, "Woman")
check(flags.get("za_sm017_ask"), "the woman asks")
visit("LUMIOSE_NORTH", None, "Mareep")
cur = until(("WildBattleState",), 400)
mon = getattr(cur, "wild_pokemon", None) or getattr(cur, "opponent", None) or (getattr(cur, "opponent_team", None) or [None])[0]
check(type(cur).__name__ == "WildBattleState" and mon is not None and int(mon.id) == 179 and mon.is_shiny,
      f"a wild Mareep, Shiny ({type(cur).__name__}, {getattr(mon, 'id', None)}, {getattr(mon, 'is_shiny', None)})")
check(flags.get("za_sm017_met"), "met once only")
money = story.money
visit("LUMIOSE_NORTH", None, "Woman")
check(flags.get("za_sm017") and story.money == money + 500, "she gives $500")

print("6) 021 the museum's twelve Spewpa")
visit("LUMIOSE_NORTH_EAST", "museum", "Couple")
for room in ("museum", "museum_2f"):
    for i in range(12):
        if spot("LUMIOSE_NORTH_EAST", room, "Spewpa", 0) is None:
            break
        visit("LUMIOSE_NORTH_EAST", room, "Spewpa", 0)
check(all(flags.get("za_sm021_%d" % k) for k in range(1, 13)), "all twelve found")
visit("LUMIOSE_NORTH_EAST", "museum", "Couple")
check(has(665) and flags.get("za_sm021"), "a Spewpa of your own")
trim()

print("7) 022 Mable's Kanto three")
from src.states.systems.pick_list import PickListState
visit("LUMIOSE_CITY", "lab_3f", "Kanto Pokemon")
pk = until(("PickListState",), 300)
check(isinstance(pk, PickListState) and len(pk.rows) == 3, "Bulbasaur, Charmander or Squirtle")
if isinstance(pk, PickListState):
    pk.pick(4); settle(80)
check(has(4) and flags.get("za_sm022") == 4, "Charmander chosen")
trim()

print("8) 027 Reg's fossils")
money = story.money
visit("LUMIOSE_CITY", "lab", "Reg")
check(story.money == money + 20000, "Reg's $20,000")
visit("LUMIOSE_PLAZAS_SOUTH", "stones", "Fossil dealer")
pk = until(("PickListState",), 300)
if isinstance(pk, PickListState):
    pk.pick("JAW_FOSSIL"); settle(80)
check(inv.get("JAW_FOSSIL") == 1 and story.money == money, "a Jaw Fossil for $20,000")
visit("LUMIOSE_CITY", "lab", "Reg")
check(has(696) and not inv.get("JAW_FOSSIL") and flags.get("za_sm027"), "Reg brings back Tyrunt")
arrive("LUMIOSE_CITY", "lab")
check(inv.get("HARD_STONE", 0) >= 1, "and a Hard Stone")
trim()

print("9) 072 Galarian Stunfisk")
visit("LUMIOSE_PLAZAS_SOUTH", None, "Terri")
visit("LUMIOSE_PLAZAS_SOUTH", None, "Poke Ball?")
check(has(2038) and flags.get("za_sm072"), "the Poke Ball was Stunfisk")
trim()

print("10) 108 Alolan Raichu: a battle, then a trade")
fight("LUMIOSE_NORTH_EAST", None, "Raichu Fan", [2003])
check(flags.get("za_sm108"), "beaten")
visit("LUMIOSE_NORTH_EAST", None, "Raichu Fan")
check(not has(2003) and "Raichu" in heard(), "no Raichu, no trade")
give(26, 50); visit("LUMIOSE_NORTH_EAST", None, "Raichu Fan")
check(has(2003) and flags.get("za_sm108_trade"), "Raichu for her Alolan Raichu")
trim()

print("11) the named Trainers")
for area, room, text, want, flag, item in (
        ("LUMIOSE_CITY", None, "Worker", [16, 587, 406], "za_sm004", "EXP_CANDY_S"),
        ("LUMIOSE_SOUTH_WEST", None, "Backpacker", [688, 661, 672], "za_sm006", "NUGGET"),
        ("LUMIOSE_PLAZAS", None, "Fairy Tale Girl", [670] * 5, "za_sm051", "RARE_CANDY"),
        ("LUMIOSE_NORTH", None, "Punk", [15, 319, 123], "za_sm054", "SCOPE_LENS"),
        ("LUMIOSE_NORTH_EAST", None, "Veteran", [660, 95, 450], "za_sm068", "LEFTOVERS"),
        ("LUMIOSE_PLAZAS_SOUTH", None, "Ace Trainer", [362, 460, 478], "za_sm102", "NEVER_MELT_ICE")):
    inv.pop(item, None)
    fight(area, room, text, want)
    arrive(area, room)
    check(flags.get(flag) and inv.get(item), f"{text}: {flag}, and {item}")
inv.pop("LEMONADE", None)
visit("LUMIOSE_SOUTH_WEST", None, "Courier Andi")
cur = until(BATTLES, 800)
b = getattr(cur, "next_state", None) or cur
opts = getattr(b, "battle_options", None) or {}
check(type(cur).__name__ in BATTLES, f"Andi: a battle ({type(cur).__name__})")
if type(cur).__name__ in BATTLES:
    win(cur)
arrive("LUMIOSE_SOUTH_WEST")
check(flags.get("za_sm081") and inv.get("LEMONADE"), "Andi: beaten beside her, and the Lemonade")
inv.pop("EXPERT_BELT", None)
got = fight("LUMIOSE_NORTH_EAST", "dojo", "Josee", [68, 308, 560, 701], 2)
check(len(got) == 2 and [s for s, _l in got[1]] == [675, 675] and all(l == 65 for _s, l in got[1]), f"then two Alpha Pangoro, Lv 65 ({got[1:] })")
arrive("LUMIOSE_NORTH_EAST", "dojo")
check(flags.get("za_sm117") and inv.get("EXPERT_BELT"), "Josee: the Expert Belt")
got = fight("LUMIOSE_NORTH_EAST", "dojo", "Gwynn", [354, 711, 94, 478, 609])
check(got and got[0][-1] == (609, 70), f"Gwynn's Chandelure, Lv 70 ({got[0][-1] if got else None})")
arrive("LUMIOSE_NORTH_EAST", "dojo")
check(flags.get("za_sm118") and inv.get("EXP_CANDY_XL"), "Gwynn: the Exp. Candy")

print("12) none of them in X's Lumiose (no Z-A flags)")
for k in [k for k in flags if k.startswith("za_")] + ["lumiose_active"]:
    flags.pop(k)
story.starting_region = "KALOS"
flags.update({"received_starter_kalos": True, "kalos_version": "X"})
for area, room, text in (("LUMIOSE_CITY", None, "Trader Remy"), ("LUMIOSE_NORTH_EAST", "museum", "Couple"),
                         ("LUMIOSE_NORTH_EAST", "dojo", "Josee"), ("LUMIOSE_PLAZAS_SOUTH", "stones", "Fossil dealer")):
    at = spot(area, room, text)
    st = town(area, at, room=room)
    shown = any(isinstance(c, dict) and str(c.get("text", "")).strip() == text and st._shown(c) for o in st.people.values() for c in _opts(o))
    check(not shown, f"X's Lumiose: no {text}")
print(f"##### {len(fails)} failures")
