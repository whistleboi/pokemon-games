# Alola batch 18 (12-01): the post-game's extras. Glue after harness_head.py:
#   bash dev/checks/run.sh alola_b18
# Each part below is self-contained (its own setup); 18a / 18b's checks go beside 18c's.
import json
import time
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

print("18a) the Ride Pager's obstacles")
from src.world import hms as _hms
_tm18 = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_rs = json.load(open("dev/builders/town_maps/alola_ride_spots.json", encoding="utf-8"))
_n0 = sum(r.count("0") for m in _tm18.values() for a in [m] + list((m.get("rooms") or {}).values())
          if str((a.get("roofs") or {}).get("_picture", {}).get("f", "")).startswith("sm_ground/") for r in a.get("art", []))
_nb = sum(r.count("b") for m in _tm18.values() for a in [m] + list((m.get("rooms") or {}).values())
          if str((a.get("roofs") or {}).get("_picture", {}).get("f", "")).startswith("sm_ground/") for r in a.get("art", []))
check(len(sum(_rs["rocks"].values(), [])) == 34 and _n0 >= 25, f"Ultra Moon's ride rocks stand on the maps ({_n0} of 34)")
check(_nb >= 18, f"the boulders (Ultra Moon's {len(sum(_rs['boulders'].values(), []))} + the two ruin halls' lanes): {_nb}")
_r12 = [b for b in _tm18["ALOLA_ROUTE_12"].get("barred", []) if b["until"]["condition"] == ["al_ride_mudsdale"]]
check(len(_r12) == 1 and len(_r12[0]["tiles"]) > 500, "Route 12's rough ground, barred till Mudsdale Gallop")
_saved = dict(story.story_flags)
_rg = story.get_current_region
story.get_current_region = lambda: "ALOLA"
story.story_flags.pop("al_ride_tauros", None); story.story_flags.pop("al_ride_machamp", None)
check(not _hms.field(story, "HM_ROCK_SMASH") and not _hms.field(story, "HM_STRENGTH"), "no rides yet: the rocks and boulders stay")
story.story_flags.update(al_ride_tauros=True, al_ride_machamp=True)
check(_hms.field(story, "HM_ROCK_SMASH") and _hms.field(story, "HM_STRENGTH")
      and "Tauros" in " ".join(_hms.ride_words(story, "HM_ROCK_SMASH")), "Tauros Charge smashes, Machamp Shove pushes (Alola's words)")
story.get_current_region = _rg
story.story_flags.clear(); story.story_flags.update(_saved)
# (12-09) you ride Mudsdale across the rough ground; Tauros's rocks are Ultra Moon's own model, gone once smashed
from src.world import rides as _rides
import src.dungeon.live3d as _l3
_rough = {tuple(t) for t in _tm18["ALOLA_ROUTE_12"]["ride_ground"]["mudsdale"]}
check(_rough == {tuple(t) for t in _r12[0]["tiles"]} and os.path.exists("assets/graphics/dungeon/rides/mudsdale.png"),
      "Route 12's rough ground is Mudsdale's (ride_ground)")
story.story_flags["al_ride_mudsdale"] = True
_on = sorted(_rough)[len(_rough) // 2]
st = town("ALOLA_ROUTE_12", _on)
_ride_on = (tuple(st.player), _rides.active(st))
st.player = next((x, y) for y, r in enumerate(st.grid) for x, c in enumerate(r) if c == "." and (x, y) not in _rough
                 and st._open((x, y)))
st.anim = 0
check(_ride_on == (_on, "mudsdale") and _rides.active(st) != "mudsdale",
      f"on the rough ground you ride Mudsdale, off it not ({_ride_on}, {_rides.active(st)})")
story.story_flags.pop("al_ride_mudsdale", None)
_seen = []
_orig_render = _l3.Scene.render
_l3.Scene.render = lambda self, *a, **k: (_seen.append([p[1] for p in (getattr(self, "props", None) or [])]), _orig_render(self, *a, **k))[1]
story.story_flags.pop("al_ride_tauros", None)
st = town("IKI_TOWN", (33, 46), face=(0, -1)); _seen.clear(); st.draw()
_before = [p for p in _seen[-1] if abs(p[0] - 33.5) < 0.1 and abs(p[2] - 44.5) < 0.1 and p[1] > 1]
story.story_flags["al_ride_tauros"] = True
st = town("IKI_TOWN", (33, 46), face=(0, -1)); _seen.clear(); st.draw()
_after = [p for p in _seen[-1] if abs(p[0] - 33.5) < 0.1 and abs(p[2] - 44.5) < 0.1]
_l3.Scene.render = _orig_render
check(os.path.exists("assets/3d/unova/prop_sm_ride_rock.npz") and len(_before) == 1 and not _after,
      f"Iki Town's ride rock: Ultra Moon's own model on its floor, gone with Tauros Charge ({_before}, {_after})")
story.story_flags.clear(); story.story_flags.update(_saved)

print("18b) side people and gifts")
def _opts18(people):
    return [c for o in people for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
_r3 = _opts18(_tm18["ALOLA_ROUTE_3"]["people"])
check(any((c.get("event") or {}).get("gift_item") == {"SOOTHE_BELL": 1} for c in _r3), "Route 3's Breeder: the Soothe Bell")
check(any((c.get("event") or {}).get("berry_pile") for c in _r3), "Route 3's Berry pile (a Berry a day, its Crabrawler)")
check(sum(1 for c in _r3 if (c.get("event") or {}).get("wild")) == 4, "Route 3's flying shadows (Spearow + Rufflet / Vullaby by side)")
_hn = _opts18(_tm18["HANO_GRAND_RESORT"]["people"]) + _opts18(_tm18["HANO_GRAND_RESORT"]["rooms"]["lobby"]["people"])
for _f, _what in (("al_hano_rita", "Reporter Rita"), ("al_pikanium", "Chuuster's Pikanium Z"), ("al_hano_incense", "the boy's Rose Incense"),
                  ("al_hano_golf", "Golf Buddies Tara & Tina"), ("al_hano_attract", "the Machamp costume's TM Attract"),
                  ("al_hano_kiara", "Veteran Kiara"), ("al_hano_ronda", "Dancer Ronda (daily)")):
    check(any((c.get("event") or {}).get("flag") == _f for c in _hn), f"the Hano Grand Resort: {_what}")
check(any((c.get("event") or {}).get("tutor", {}).get("move") == "VOLT-TACKLE" for c in _hn), "the Gentleman's Volt Tackle")
_ko = _opts18(_tm18["KONIKONI_CITY"]["people"])
check(any("ROSE_INCENSE" in ((c.get("event") or {}).get("stock") or []) for c in _ko)
      and any("REVIVAL_HERB" in ((c.get("event") or {}).get("stock") or []) for c in _ko)
      and any((c.get("event") or {}).get("salon") for c in _ko), "Konikoni's market: incense, herbal medicine, the massage")

print("18c 1) the Battle Tree's Multi Battles: the counters")
from src.world import frontier as _fr, battle_tree as _bt
from src.states.systems.pick_list import PickListState as _PL
_tm18c = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_bt_ppl = [c for o in _tm18c["BATTLE_TREE"]["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict)]
_multi = [c for c in _bt_ppl if (c.get("event") or {}).get("world") == "battle_tree" and (c.get("event") or {}).get("multi")]
check(len(_multi) == 1 and _multi[0]["event"].get("multi") and _multi[0]["condition"] == ["al_tree_met"],
      f"the Battle Tree's Multi Battle counter, open once you've met Red and Blue ({[c.get('text') for c in _multi]})")
check(sorted(c.get("facility") for c in _bt_ppl if c.get("action") == "FRONTIER") == ["tree", "tree_double"],
      "the Single and Double Battle counters as they were")
check("tree_multi" in _fr.TREE and _fr.NAMES.get("tree_multi") and _fr.goal(g, "tree_multi") == _fr.FIRST,
      "frontier.py: the Multi streak is the Tree's (5 to the Battle Legends, then 10)")

story.story_flags.update(beat_alola_champion=True, move_offer_alola=True, al_tree_met=True)
for _k in [k for k in story.story_flags if k.startswith("frontier_tree") or k.startswith("al_tree_")]:
    if _k != "al_tree_met":
        story.story_flags.pop(_k, None)
story.player_team = [mk(724), mk(745), mk(784)]
for _p in story.player_team:
    _p.level = 70; _p.current_hp = _p.get_max_hp()
_sc = _bt.scouted(g)
check([t["key"] for t in _sc] == ["Rada", "Red", "Blue"], f"scouted at the start: Rada (batch 19), Red and Blue ({[t['key'] for t in _sc]})")

print("18c 2) a Single Battle win: the Trainer asks to be scouted")
from src.world import seasons as _sea18c
story.story_flags["last_season"] = _sea18c.current_season()   # (no new-season notice on the way back: it would say over the result)
_BATTLES18c = ("TrainerIntroState", "TrainerBattleState", "DoubleBattleState")
st = town("BATTLE_TREE", (20, 20))
check(type(st).__name__ == "WalkTownState" and st._get_callback_for_option({"action": "FRONTIER", "facility": "tree"}) is not None,
      f"a town's FRONTIER counter starts its streak (it did nothing on the walked Tree before) ({type(st).__name__})")
_ok = talk(st, "Single Battles")
cur = until(_BATTLES18c, 600)
_foe = story.story_flags.get(_bt.LAST_FOE) or {}
_b = getattr(cur, "next_state", None) or cur
check(_ok and type(cur).__name__ in _BATTLES18c and getattr(_b, "frontier", None) == "tree" and _foe.get("name"),
      f"Single Battles: the streak's first battle ({type(cur).__name__}, {_foe.get('name')})")
if type(cur).__name__ in _BATTLES18c:
    said.clear()
    story.story_flags["battle_points"] = 0   # (batch 20: scouting costs SCOUT_BP - a win's BP isn't enough)
    from src.world import battle_points as _bp18
    _bp18.add_bp(story, _bt.SCOUT_BP)
    win(cur)
_pick = until(("PickListState",), 400)
check(isinstance(_pick, _PL) and "SCOUT" in _pick.title and _fr.wins(g, "tree") == 1 and "BP" in heard(),
      f"won: the BP said, then asked to scout {_foe.get('name')} ({type(_pick).__name__}, {getattr(_pick, 'title', '')}; {_fr.wins(g, 'tree')} win)")
if isinstance(_pick, _PL):
    _pick.pick(True)
    settle(60)
_sc = _bt.scouted(g)
check(len(_sc) == 4 and _sc[3]["name"] == _foe.get("name") and len(_sc[3]["team"]) == 2,
      f"scouted: on the partner list with their two Pokemon ({[t['name'] for t in _sc]})")
check(_bt.scout_then(g, "tree", True, g.current_state) is None, "the same Trainer isn't asked twice")
story.story_flags[_bt.LAST_FOE] = {"name": "Ace Trainer Test", "team": [1, 4]}
check(_bt.scout_then(g, "tree", False, g.current_state) is None and not story.story_flags.get(_bt.LAST_FOE),
      "a loss: no one to scout")
story.story_flags[_bt.LAST_FOE] = {"name": "Ace Trainer Test", "team": [1, 4]}
check(_bt.scout_then(g, "tree_multi", True, g.current_state) is None, "the Multi Battles don't scout")
for _i in range(_bt.SCOUT_KEEP + 3):
    _bt.scout(g, {"name": "Trainer %d" % _i, "team": [1, 4]})
check(len(story.story_flags[_bt.SCOUTED]) == _bt.SCOUT_KEEP and _bt.scouted(g)[3]["name"] == "Trainer %d" % (_bt.SCOUT_KEEP + 2),
      f"the newest {_bt.SCOUT_KEEP} kept, newest first after Rada, Red and Blue")

print("18c 3) the Multi counter: pick a partner, then a tag battle")
story.story_flags[_bt.SCOUTED] = [{"name": _foe.get("name") or "Ace Trainer Test", "class": _foe.get("class"),
                                   "sprite": _foe.get("sprite"), "team": (_foe.get("team") or [1, 4])[:2]}]
story.player_team = story.player_team[:2]   # (batch 20: the Multi Battles take exactly two)
for _p in story.player_team:
    _p.current_hp = _p.get_max_hp()
st = town("BATTLE_TREE", (20, 20))
_ok = talk(st, "Multi Battles")
_pick = until(("PickListState",), 300)
_keys = [v for _l, v in getattr(_pick, "choices", [])]
check(_ok and isinstance(_pick, _PL) and _keys == ["Rada", "Red", "Blue", _foe.get("name") or "Ace Trainer Test"],
      f"pick a partner: Rada, Red, Blue and the scouted Trainer ({_keys})")
if isinstance(_pick, _PL):
    _pick.pick(_keys[-1])
cur = until(_BATTLES18c, 600)
_b = getattr(cur, "next_state", None) or cur
check(type(_b).__name__ == "DoubleBattleState" and getattr(_b, "frontier", None) == "tree_multi"
      and [int(p.id) for p in _b.partner_team] == [int(x) for x in story.story_flags[_bt.SCOUTED][0]["team"]]
      and [len(t) for t in _b.foe_teams] == [2, 2],
      f"a Multi Battle: your scouted partner's two beside you, two Trainers with two each ({type(_b).__name__}, "
      f"{[int(p.id) for p in getattr(_b, 'partner_team', [])]}, {[len(t) for t in getattr(_b, 'foe_teams', [])]})")
if type(cur).__name__ in _BATTLES18c:
    win(cur)
settle(100)
check(_fr.wins(g, "tree_multi") == 1 and not isinstance(g.current_state, _PL), f"won: the Multi streak goes on ({_fr.wins(g, 'tree_multi')})")

story.story_flags["frontier_tree_multi_wins"] = _fr.goal(g, "tree_multi")
story.story_flags[_bt.PARTNER] = {"key": _keys[-1]}
_lg = _bt.next_multi(g)
_o = _lg["battle_options"]
check(_lg["name"] == "Battle Legend Red" and _o["second_trainer"]["name"] == "Battle Legend Blue" and _o["partner"]["team"]
      and _lg["is_boss_battle"] and len(_lg["team"]) == 2, "the streak's end: Red and Blue together, two Pokemon each")
story.story_flags[_bt.PARTNER] = {"key": "Red"}
_lg = _bt.next_multi(g)
check(_lg["name"] == "Battle Legend Blue" and _lg["battle_options"]["partner"]["name"] == "Battle Legend Red"
      and "Legend" not in _lg["battle_options"]["second_trainer"]["name"], "Red as your partner: Blue and a Tree Trainer instead")
_lines = _fr.after_battle(g, "tree_multi", True)
check(story.story_flags.get("frontier_tree_multi_silver") and _fr.wins(g, "tree_multi") == 0 and any("Tree" in l for l in _lines),
      f"the Legends beaten: your name on the Tree's board, BP ({_lines[:2]})")

print("18c 4) a Hall of Fame entry for every title defense")
from src.world import alola_title as _at18c
_L18c = _tm18c["ALOLA_POKEMON_LEAGUE"]
_cs = _L18c["rooms"]["champion"]
_cxy = next((x, y + 1) for y, r in enumerate(_cs["art"]) for x, c in enumerate(r) if c == "N")
for _n in range(5):
    story.story_flags.pop(f"al_title_won_{_n}", None)
story.story_flags.update({"al_title_won_0": True, "al_title_counted": 0, "al_hall_of_fame": True,
                          "hall_of_fame_due_ALOLA_POKEMON_LEAGUE": True, **{"al_e4r_" + e: True for e in _at18c.E4}})
_before = len(story.story_flags.get("hall_of_fame_records") or [])
st = town("ALOLA_POKEMON_LEAGUE", _cxy, room="champion", face=(0, -1))
_hof = until(("HallOfFameState",), 200)
check(type(_hof).__name__ == "HallOfFameState" and not getattr(_hof, "call", True),
      f"back in the chamber after a defense: the Hall of Fame, no call from Mom ({type(_hof).__name__})")
_recs = story.story_flags.get("hall_of_fame_records") or []
check(len(_recs) == _before + 1 and _recs[-1]["region"] == "ALOLA" and _recs[-1].get("defense") == 1
      and len(_recs[-1]["team"]) == len(story.player_team), f"the team saved as a Hall of Fame entry, defense 1 ({_recs[-1:] and _recs[-1].get('defense')})")
_t0 = time.time()
while type(g.current_state).__name__ == "HallOfFameState" and time.time() - _t0 < 20:
    settle(1)
settle(80)
check(type(g.current_state).__name__ == "WalkTownState" and _at18c.counted(story) == 1 and "Hall of Fame" in heard()
      and not g.current_state.__dict__.get("rang"),
      f"then back in the chamber: the defense counted, said so ({type(g.current_state).__name__}; {heard()[-120:]})")

print("20) the Battle Tree's own Trainers, the shops, prizes, rules, Lillie (batch 20)")
from src.world import battle_points as _bp20, alola_version as _av20
from src.pokemon import items as _it20, breeding as _br20
_td = _bt.tree_data(g)
check(len(_td["sets"]) == 999 and _td["sets"][0][0] == 689 and len(_td["trainers"]) == 190 and len(_td["special"]) == 12
      and _td["lillie"], "assets/data/alola_tree.json: Ultra Moon's 999 sets (set 0 Rada's Barbaracle), 190 Trainers, 12 special")
story.player_team = [mk(724), mk(745), mk(784)]
for _k in [k for k in story.story_flags if k.startswith("frontier_tree")]:
    story.story_flags.pop(_k, None)
_ok20 = True
for _i in range(30):
    _t = _fr.next_trainer(g, "tree")
    _sp = [_bt._species(g, p) for p in _t["team"]]
    _hd = [h for h in _t.get("held") or [] if h]
    _ok20 &= (len(_t["team"]) == 3 and len(set(_sp)) == 3 and len(set(_hd)) == len(_hd)
              and all(str(p) in _t["movesets"] for p in _t["team"]) and _t["name"] in {x["name"] for x in _td["trainers"]})
check(_ok20, f"a Single Battle foe: one of the Tree's Trainers, three of their sets, no two alike ({_t['name']}, {_t['team']})")
_t = _fr.next_trainer(g, "tree_double")
check(len(_t["team"]) == 4 and _t.get("double"), f"a Double Battle foe brings four ({_t['name']})")
_weak = {x["name"] for x in _td["trainers"][:len(_td["trainers"]) // 4]}
check(all(_bt.tree_trainer(g, "tree")["name"] in _weak for _ in range(20)), "a new streak draws from the weakest Trainers")
story.story_flags["alola_version"] = "MOON"
story.story_flags["frontier_tree_super_wins"] = 1
_sps = {_bt.tree_trainer(g, "tree_super")["name"] for _ in range(60)}
check(_sps and all(n.split()[-1] in _td["special"] for n in _sps) and not {"Kiawe", "Plumeria", "Sina"} & {n.split()[-1] for n in _sps},
      f"the Super course's special Trainers, the Moon side's ({sorted(_sps)[:4]})")
story.story_flags["frontier_tree_super_wins"] = 0
story.story_flags["frontier_tree_wins"] = _fr.goal(g, "tree")
_lg20 = _fr.next_trainer(g, "tree")
check(_lg20["name"] == "Battle Legend Red" and _lg20["class"] == "BATTLE_LEGEND", "Red at the top: the Battle Legend class")
story.story_flags.pop("al_tree_megastones", None)
for _st20 in ("CHARIZARDITE_X", "CHARIZARDITE_Y", "VENUSAURITE", "BLASTOISINITE"):
    story.inventory.pop(_st20, None)
_l20 = _fr.after_battle(g, "tree", True)
check(all(story.inventory.get(k) == 1 for k in ("CHARIZARDITE_X", "CHARIZARDITE_Y", "VENUSAURITE", "BLASTOISINITE"))
      and any("Red handed you" in l for l in _l20), "Red's four Mega Stones after the first Battle Legend")
story.story_flags["frontier_tree_wins"] = _fr.goal(g, "tree")
_fr.after_battle(g, "tree", True)
check(story.inventory.get("CHARIZARDITE_X") == 1, "...only once")

story.player_team = [mk(724), mk(745), mk(784), mk(25)]
check(_bt.rule_problem(g, "tree") and "exactly 3" in _bt.rule_problem(g, "tree")[0], "Single Battles: exactly three Pokemon")
check(_bt.rule_problem(g, "tree_double") is None, "Double Battles: four")
story.player_team = [mk(724), mk(724), mk(784)]
check(_bt.rule_problem(g, "tree") and "same Pokemon" in _bt.rule_problem(g, "tree")[0], "no two of the same Pokemon")
story.player_team = [mk(724), mk(745), mk(784)]
story.player_team[0].held_item = story.player_team[1].held_item = "LEFTOVERS"
check(_bt.rule_problem(g, "tree") and "same item" in _bt.rule_problem(g, "tree")[0], "no two of the same held item")
story.player_team = [mk(150), mk(745), mk(784)]
check(_bt.rule_problem(g, "tree") is None and _bt.rule_problem(g, "tree_super"), "legends: the normal course yes, the Super course no")
story.player_team = [mk(724), mk(745)]
check(_bt.rule_problem(g, "tree_multi") is None, "Multi Battles: two")

_shops = {c.get("shop") for c in _bt_ppl if c.get("action") == "BP_SHOP"}
check(_shops == {"usum_tree_left", "usum_tree_middle", "usum_tree_right"}
      and [len(_bp20.stock(g, k)) for k in ("usum_tree_left", "usum_tree_middle", "usum_tree_right")] == [12, 21, 42],
      f"the three exchange counters, stocked as Ultra Sun / Ultra Moon's ({sorted(_shops)})")
_tut = [c for c in _bt_ppl if (c.get("event") or {}).get("tutor")]
check(len(_tut) == 1 and len(_tut[0]["event"]["tutor"]["choices"]) == 18 and _tut[0]["event"]["tutor"]["bp_costs"]["LIQUIDATION"] == 16,
      "the Move Tutor: USUM's 18 moves for BP")

story.story_flags.pop(_bt.PRIZE_FLAG, None)
for _k in [k for k in story.story_flags if k.startswith("frontier_tree") and k.endswith("_best")]:
    story.story_flags.pop(_k, None)
story.story_flags["frontier_tree_double_best"] = 5
for _k in ("MOOMOO_MILK", "PP_UP", "RARE_CANDY", "BOTTLE_CAP"):
    story.inventory.pop(_k, None)
_pz = _bt.give_prizes(g)
check([story.inventory.get(k, 0) for k in ("MOOMOO_MILK", "PP_UP", "RARE_CANDY", "BOTTLE_CAP")] == [1, 1, 1, 0]
      and "8" in _pz[-1], f"the receptionist's prizes for a 5-win streak ({_pz})")
check(story.inventory.get("MOOMOO_MILK") == 1 and "Reach 8" in _bt.give_prizes(g)[0], "...each once")

_said20 = []
story.story_flags["eggs_hatched"] = 3
_bt.event(st, {"world": "battle_tree", "judge": True}, [], _said20.extend)
check(_said20 and "21" in _said20[0] and "3" in _said20[0], f"the IV judge: not before 21 Eggs ({_said20[:1]})")
_said20.clear()
story.story_flags["eggs_hatched"] = 21
_bt.event(st, {"world": "battle_tree", "judge": True}, [], _said20.extend)
check(len(_said20) >= 3 and "potential" in _said20[1], f"...then he judges your lead ({_said20[1:2]})")
_egg = mk(25)
_br20.make_unhatched(g, _egg, steps=_br20.HATCH_TRAVELS - 1)
story.player_team = [mk(724), _egg]
_br20.on_travel(g)
check(story.story_flags["eggs_hatched"] == 22, "an Egg ready to hatch counts")

_cap = mk(25)
_cap.ivs = {k: 3 for k in ("HP", "ATTACK", "DEFENSE", "SPATK", "SPDEF", "SPEED")}
from src.world import hyper_training as _ht20   # (12-14: caps work only at Hyper Training, never from the Bag)
check(not _it20.use_more(g, _cap, "GOLD_BOTTLE_CAP")[0] and _ht20.train(story, _cap, "ALL") and set(_cap.ivs.values()) == {31},
      "the Gold Bottle Cap: every IV to the top (at Hyper Training, not from the Bag)")

_lab20 = _tm18c["HAUOLI_OUTSKIRTS"]["rooms"]["lab"]
_lil = [c for o in _lab20["people"] for c in (o if isinstance(o, list) else [o]) if c.get("text") == "Lillie"]
check(len(_lil) == 2 and _lil[0]["condition"] == ["al_rr_end", "not:al_tree_lillie"], "Lillie in Kukui's lab after Episode RR")
story.story_flags.pop(_bt.LILLIE_FLAG, None)
check("Lillie" not in [t["key"] for t in _bt.scouted(g)], "...not a partner before")
_bt.event(st, _lil[0]["event"], _lil[0]["event"]["lines"], lambda l: None)
_lp = [t for t in _bt.scouted(g) if t["key"] == "Lillie"]
check(bool(_lp) and len(_lp[0]["team"]) == 2,
      f"...then on the Tree's partner list with her two ({_lp and _lp[0]['team']})")

print(f"\n##### {len(fails)} failures")
