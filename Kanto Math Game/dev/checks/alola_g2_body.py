# Alola gap G2 (12-14, Tip A): the Battle Royal Dome's ranks as Ultra Sun / Ultra Moon's (Bulbapedia's Battle Royal Dome
# page): Normal / Super / Hyper / Master, three Pokemon each at Lv. 50 (Normal: 30), BP by place, first place opens the
# next rank, the Masked Royal after five Master wins, the Master Ribbon, the three exchange counters. Glue after
# harness_head.py:
#   bash dev/checks/run.sh alola_g2
import json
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
flags = story.story_flags
from src.pokemon.data import Pokemon
from src.world import alola_gaps as ag, battle_points as bpl, alola_ribbons


def _opts_of(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]


def mon(pid, lv=70, item=None):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
    p.level, p.held_item = lv, item
    p.current_hp = p.get_max_hp()
    return p


def pick(value, n=200):
    st = until(["PickListState"], n)
    if type(st).__name__ != "PickListState":
        return False
    st.pick(value)
    settle(40)
    return True


print("1) The Dome's counter")
dome = _tm["ROYAL_AVENUE"]["rooms"]["dome"]
_rc = [c for c in _opts_of(dome["people"]) if (c.get("event") or {}).get("royal_rank")]
check(len(_rc) == 1 and _rc[0]["condition"] == ["al_battle_royal"]
      and any(c.get("text") == "Clerk" and c.get("condition") == ["not:al_battle_royal"] for c in _opts_of(dome["people"])),
      "the receptionist enters you once the practice round is done (before it, the clerk just talks)")
_shops = sorted(c.get("shop") for c in _opts_of(dome["people"]) if c.get("action") == "BP_SHOP")
check(_shops == ["usum_royal_1", "usum_royal_2", "usum_royal_4"], f"three exchange counters ({_shops})")
known = set(g.loader.item_data) if hasattr(g.loader, "item_data") else None
from src.pokemon import items as itemlib
_all = [k for s in _shops for k, _c in bpl.SHOPS[s][1]]
check(len(_all) == 33 and dict(bpl.SHOPS["usum_royal_1"][1])["ABILITY_CAPSULE"] == 100, f"the page's prizes, price for price ({len(_all)})")

print("2) Who may enter")
story.player_team[:] = [mon(25), mon(6)]
check(ag.royal_problem(g) and "exactly three" in ag.royal_problem(g)[0], "two Pokemon: turned away")
story.player_team[:] = [mon(25), mon(25), mon(6)]
check(ag.royal_problem(g) and "same Pokemon" in ag.royal_problem(g)[0], "two of one species: turned away")
story.player_team[:] = [mon(25, item="LEFTOVERS"), mon(9, item="LEFTOVERS"), mon(6)]
check(ag.royal_problem(g) and "same item" in ag.royal_problem(g)[0], "two holding the same item: turned away")
story.player_team[:] = [mon(25), mon(9), mon(150)]
check(ag.royal_problem(g) and "Special" in ag.royal_problem(g)[0], "a legend: turned away")
story.player_team[:] = [mon(25), mon(9), mon(6)]
check(ag.royal_problem(g) is None, "three different ones: in")

print("3) The foes")
for r, (name, lv, _bp) in enumerate(ag.RANKS):
    foes = ag.royal_foes(g, r)
    check(len(foes) == 3 and all(len(f["team"]) == 3 and f["levels"] == [lv] * 3 for f in foes)
          and len({f["name"] for f in foes}) == 3, f"{name} Rank: three Trainers, three Pokemon each, Lv. {lv}")
roy = ag.royal_foes(g, 3, royal=True)
check(roy[0]["name"] == "The Royal" and set(roy[0]["team"]) <= set(ag.ROYAL_TEAM) and roy[0]["held"][0], "the Masked Royal's own team, held items and all")

print("4) A round, from the receptionist")
flags["al_battle_royal"] = True
flags.pop(ag.RANK_FLAG, None); flags.pop(ag.STREAK_FLAG, None)
st = town("ROYAL_AVENUE", (17, 23), room="dome")
check(talk(st, "Receptionist") and [v for _l, v in g.current_state.choices] == [0], "only Normal Rank at first")
pick(0)
cur = until(["TrainerIntroState", "BattleRoyalState"], 400)
bt = getattr(cur, "next_state", None) or cur
check(type(bt).__name__ == "BattleRoyalState" and bt.battle_options.get("level_cap") == 30 and len(bt.foe_teams) == 3
      and all(len(t) == 3 for t in bt.foe_teams), f"a four-way round, three Pokemon each, yours at Lv. 30 ({type(bt).__name__})")
pygame.image.save(g.screen, "dev/checks/out/alola_g2_round.png")
check(bt.facility.get("royal") == 0, "the Dome reckons it after")
bp0 = bpl.bp(story)
g.change_state(bt); settle(2)
for p in bt.foe_teams[0]:   # (the round played out: one Trainer's three down, all to you)
    p.current_hp = 0
bt._kos[0] = 3
said.clear()
check(bt._end_check() and bt.royal_place == 1, f"the round ends with you first ({bt.ranking()})")
bt.player_won = True
bt.exit_battle(); settle(200)
check(bpl.bp(story) - bp0 == 2 and ag.ranks_open(story) == 2 and "Super Rank is open" in heard()
      and all(p.level == 70 for p in story.player_team), f"first place in Normal: 2 BP, Super Rank open, your levels back ({said[-6:]})")
bp0 = bpl.bp(story)
ag.after_battle(g, {"royal": 1, "place": 3}, True)
check(bpl.bp(story) - bp0 == 1 and ag.ranks_open(story) == 2, "third in Super: 1 BP, nothing opens")
for r in (1, 2):
    ag.after_battle(g, {"royal": r, "place": 1}, True)
check(ag.ranks_open(story) == 4, "Super, then Hyper won: Master Rank open")
for p in story.player_team:
    p.ribbons = []
bp0 = bpl.bp(story)
for _ in range(ag.ROYAL_EVERY):
    ag.after_battle(g, {"royal": 3, "place": 1}, True)
check(bpl.bp(story) - bp0 == 25 and int(flags[ag.STREAK_FLAG]) == 5
      and all("BATTLE_ROYAL_MASTER" in p.ribbons for p in story.player_team), "five Master wins: 5 BP each, the Master Ribbon")
st = town("ROYAL_AVENUE", (17, 23), room="dome")
talk(st, "Receptionist")
check([v for _l, v in g.current_state.choices] == [0, 1, 2, 3], "all four ranks to pick")
pick(3)
cur = until(["TrainerIntroState", "BattleRoyalState"], 400)
bt = getattr(cur, "next_state", None) or cur
check("Masked Royal" in heard() or "ME, cousin" in heard(), "the Royal steps in")
check(bt.facility.get("masked") and bt.battle_options.get("level_cap") == 50, "his round at Lv. 50")
ag.after_battle(g, dict(bt.facility, place=2), True)
check(int(flags[ag.STREAK_FLAG]) == 0, "after the Royal the streak starts again")
bp0 = bpl.bp(story)
ag.after_battle(g, {"royal": 3, "place": 4}, True)
check(bpl.bp(story) - bp0 == 1 and int(flags[ag.STREAK_FLAG]) == 0, "fourth in Master: 1 BP, no streak")
story.player_team[:] = [mon(25)]
st = town("ROYAL_AVENUE", (17, 23), room="dome")
talk(st, "Receptionist"); pick(0)
check("exactly three" in heard(), "one Pokemon in the party: the receptionist says why")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
