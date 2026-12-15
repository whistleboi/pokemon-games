# Paldea's walked story, part 30 (12-10): D3 parts D and E, from part 27's save - a side part like 28-29, it writes no save.
# Blueberry Quests (the Entrance Hall's Quest Desk, the Club Room's board: three at a time, BP when done), the Club Room's
# computer (biome upgrades at Scarlet's 3,000 BP, special coaches at 200 BP), the coaches' doubles (Nemona's team by your
# starter), Director Cyrano after ten trades (src/world/paldea_coaches.py: 12-15), the TM seller (The Indigo Disk's TMs for BP).
# Maps: dev/builders/town_maps/paldea.py ("D3 parts D and E"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_30
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json
from src.world import blueberry_club as bbc, battle_points as bpl, feats as _feats
PLAZA = "TERARIUM_CENTRAL_PLAZA"
_BBT = json.load(open("dev/builders/town_maps/blueberry_teams.json", encoding="utf-8"))["trainers"]
for _f in [f for f in list(flags) if f.startswith("pd_bb")]:
    flags.pop(_f, None)
for _f in ("pd_kt_done", "beat_paldea_champion", "pd_bb_flown", "pd_bb_lacey1", "pd_bb_lacey1_on", "pd_bb_terarium", "pd_bb_class1",
           "pd_bb_carmine1", "pd_bb_club", "pd_bb_dorm", "pd_bb_cafe", "pd_bb_registered"):
    flags[_f] = True
_club = tuple(_tm[PLAZA]["rooms"]["club"]["landings"][0])

print("103) the Club Room's computer: biome upgrades at 3,000 BP, special coaches at 200 BP")
check([c for _, _, c in bbc.UPGRADES] == [3000] * 4, "each biome's upgrade is 3,000 BP (Scarlet's price)")
bpl.add_bp(story, -bpl.bp(story) + 2999)
check("needs 3000" in bbc.buy(story, "pd_bb_up_coastal_biome") and not flags.get("pd_bb_up_coastal_biome"), "2,999 BP: not enough")
bpl.add_bp(story, 1)
bbc.buy(story, "pd_bb_up_coastal_biome")
check(flags.get("pd_bb_up_coastal_biome") and bpl.bp(story) == 0, f"3,000 BP: the Coastal Biome upgraded ({bpl.bp(story)} BP left)")
check(len(bbc.COACHES) == 23 and all((t if isinstance(t, str) else list(t.values())[0]) in _BBT for _, _, t, _ in bbc.COACHES),
      "23 special coaches, each with the file's team")
st = town(PLAZA, _club, room="club"); settle(30)
_pc = next(k for k, e in (_tm[PLAZA]["rooms"]["club"].get("sign_events") or {}).items() if (e.get("event") or {}).get("club_pc"))
said.clear(); st._read(tuple(int(v) for v in _pc.split(","))); settle(40)
check(type(g.current_state).__name__ == "PickListState" and [v for _, v in g.current_state.choices] == ["up", "coach"],
      f"the computer: upgrades or coaches ({type(g.current_state).__name__})")
picks("coach"); settle(20)
check(type(g.current_state).__name__ == "PickListState" and len(g.current_state.choices) == 23, "the coach list")
bpl.add_bp(story, 2000)
flags.pop("pd_mochi_done", None)
picks("nemona"); settle(80)
check(not flags.get("pd_bb_coach_nemona") and "busy back in Paldea" in heard(), f"Nemona only after Mochi Mayhem {said[-1:]}")
flags["pd_mochi_done"] = True
st = town(PLAZA, _club, room="club"); settle(30)
said.clear(); st._read(tuple(int(v) for v in _pc.split(","))); settle(40)
picks("coach"); settle(20)
picks("nemona"); settle(80)
check(flags.get("pd_bb_coach_nemona") and bpl.bp(story) == 1800, f"Nemona invited for 200 BP {said[-1:]} ({bpl.bp(story)})")

print("104) the coaches battle in doubles; Nemona's team by your starter; Cyrano after ten trades")
st = town(PLAZA, _club, room="club"); settle(30)
check(talk(st, "Nemona"), "Nemona in the Club Room")
from src.states.overworld.common import _region_starter_id
_sid = str(_region_starter_id(g))
_tid = dict(next(t for k, _, t, _ in bbc.COACHES if k == "nemona")).get(_sid)
fight(list(zip(_BBT[_tid]["team"], _BBT[_tid]["levels"])) if _tid else [], f"Nemona's coach team for starter {_sid} ({_tid})")
check(flags.get("pd_bb_cbeat_nemona"), "Nemona beaten")
_cl = [c for o in _tm[PLAZA]["rooms"]["club"]["people"] for c in _opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("battle")]
check(len(_cl) >= 25 and all(c["event"]["battle"].get("double") for c in _cl), f"every coach's battle is a double ({len(_cl)})")
st = town(PLAZA, _club, room="club"); settle(30)
check(not talk(st, "Director Cyrano"), "Cyrano not yet (no trades)")
for k, *_ in bbc.COACHES[1:9]:
    flags[bbc.coach_flag(k)] = True
bpl.add_bp(story, 200)
_line = bbc.invite(story, "rika")
check(len(bbc.invited(story)) == 9 and "trades" in _line, f"Rika waits for five trades: {_line}")
flags["pd_coaches"] = {k: {"n": 3, "traded": 1} for k, *_ in bbc.COACHES[:10]}
st = town(PLAZA, _club, room="club"); settle(30)
check(talk(st, "Director Cyrano"), "Director Cyrano comes to the Club Room")
fight(list(zip(_BBT["shiano"]["team"], _BBT["shiano"]["levels"])), "Cyrano")
check(flags.get("pd_bb_cyrano"), "Cyrano beaten")

print("105) Blueberry Quests: the Quest Desk, the board, three quests, BP when done")
from src.pokemon.data import Pokemon
from src.pokemon import catching
_m = Pokemon(g.loader.fetch_specific(7), g.assets, size_mult=3.125)
_c0 = dict(story.feat_counts.get(story.get_current_region()) or {})
catching.after_catch(g, _m, "POKE_BALL")
_c1 = story.feat_counts.get(story.get_current_region()) or {}
check(_c1.get("caught_WATER", 0) == _c0.get("caught_WATER", 0) + 1, "a catch counts by its type too (Squirtle: Water)")
flags.pop("pd_bbq", None)
q = bbc.quests(story)
check(len(q["active"]) == 3 and len({x["kind"] for x in q["active"]}) == 3, f"three quests at a time {[x['text'] for x in q['active']]}")
check(min(b for *_, b in bbc.QUESTS) >= 200, "each pays 200 BP or more")
_q0 = q["active"][0]
_feats.note(story, _q0["kind"], _q0["goal"] - 1)
st = town(PLAZA, (47, 31), room="entrance"); settle(30)
check(talk(st, "Quest Desk") and type(g.current_state).__name__ == "PickListState", f"the Entrance Hall's Quest Desk shows the board ({type(g.current_state).__name__})")
_rows = [lbl for lbl, _ in getattr(g.current_state, "choices", [])]
check(len(_rows) == 3 and f"({_q0['goal'] - 1}/{_q0['goal']})" in _rows[0], f"its progress {_rows[:1]}")
picks(None); settle(30)
_b0 = bpl.bp(story)
_feats.note(story, _q0["kind"], 1)
st = town(PLAZA, (47, 31), room="entrance"); settle(30)
check(talk(st, "Quest Desk"), "back to the Quest Desk")
settle(100)
check(bpl.bp(story) == _b0 + _q0["bp"] and any("Quest complete" in s for s in said), f"done: {_q0['bp']} BP paid {said[-2:]}")
check(len(bbc.quests(story)["active"]) == 3 and bbc.quests(story)["done"] == 1 and _q0 not in bbc.quests(story)["active"],
      "a new quest in its place")
picks(None); settle(20)
_k = bbc.quests(story)["active"][1]["kind"]
bbc.swap(story, 1)
check(bbc.quests(story)["active"][1]["kind"] != _k, "a quest can be swapped for another")
check("15,14" in (_tm[PLAZA]["rooms"]["club"].get("sign_events") or {}), "the Club Room's quest board")   # (on the carpet since F13 tip 1)

print("106) the TM seller: The Indigo Disk's TMs for BP")
st = town(PLAZA, _club, room="club"); settle(30)
check(talk(st, "TM Seller"), "the TM seller in the Club Room")
settle(80)
cur = g.current_state
_items = [k for _, k, _ in getattr(cur, "list", [])]
check(type(cur).__name__ == "BPShopState" and "TM169" in _items and "TM229" in _items and len(_items) == 63,
      f"Draco Meteor to Upper Hand ({type(cur).__name__}, {len(_items)})")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
