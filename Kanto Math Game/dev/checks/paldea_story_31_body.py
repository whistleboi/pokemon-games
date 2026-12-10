# Paldea's walked story, part 31 (12-10): D3 part F, the BB League, from part 27's save - a side part like 28-30, it writes
# no save. The menu-era League gone; the Elite Trials' desks (50 BP); Crispin's (his spicy sandwich: trades and three
# battles) and Amarys's (the canyon's flying course), their doubles and TMs; then Kieran at the front desk: the Champion's
# double, a Master Ball. (Lacey's and Drayton's trials: part 32 - split so each part runs under 90 s.)
# Maps: dev/builders/town_maps/paldea.py ("D3 part F"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_31
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json
from src.world import battle_points as bpl, blueberry_trials as bbt
from src.pokemon import tms as _tms
PLAZA = "TERARIUM_CENTRAL_PLAZA"
_BBT = json.load(open("dev/builders/town_maps/blueberry_teams.json", encoding="utf-8"))["trainers"]
for _f in [f for f in list(flags) if f.startswith("pd_bb") or f == "bb_league_champion"]:
    flags.pop(_f, None)
for _f in ("pd_kt_done", "beat_paldea_champion", "pd_bb_flown", "pd_bb_lacey1", "pd_bb_lacey1_on", "pd_bb_terarium", "pd_bb_class1",
           "pd_bb_carmine1", "pd_bb_club", "pd_bb_dorm", "pd_bb_cafe", "pd_bb_registered"):
    flags[_f] = True


def want(tid):
    return list(zip(_BBT[tid]["team"], _BBT[tid]["levels"]))


def at(area):
    """The biome's map: the one on the screen if it's that (a 500-tile map takes seconds to load), else loaded."""
    settle(10)
    st = g.current_state
    if getattr(st, "area_key", None) == area and hasattr(st, "people") and not getattr(st, "room", None):
        return st
    st = town(area, open_tile(area)); settle(20)
    return st


def owns_tm(n):
    return ("TM%03d" % n) in _tms.owned(story)


_SP = g.loader.area_data["STORY_PROGRESSION"]
print("107) the menu-era BB League gone: the Elite Four's biome buttons, the academy's League")
check(not any("BB Elite Four" in str(o.get("text")) for k in ("SAVANNA_BIOME", "COASTAL_BIOME", "CANYON_BIOME", "POLAR_BIOME")
              for o in (_SP.get(k) or {}).get("explore_options", []) if isinstance(o, dict)), "no menu-era Elite Four buttons")
check(not (_SP.get("BLUEBERRY_ACADEMY") or {}).get("gym"), "no menu-era League at the academy")

print("108) Crispin's Elite Trial: 50 BP, the spicy sandwich, then his double")
bpl.add_bp(story, 40 - bpl.bp(story))
st = at("SAVANNA_BIOME")
check(talk(st, "Trial Desk") and not flags.get("pd_bb_crispin_on") and bpl.bp(story) == 40, f"40 BP: not enough {said[-1:]}")
bpl.add_bp(story, 160)
st = at("SAVANNA_BIOME")
check(talk(st, "Trial Desk") and flags.get("pd_bb_crispin_on") and bpl.bp(story) == 150, f"50 BP paid: the trial begins ({bpl.bp(story)})")
st = at("SAVANNA_BIOME")
check(talk(st, "Crispin") and "jalapeno" in heard().lower(), f"Crispin: the ingredients {said[-1:]}")
check(talk(st, "Julienne"), "Julienne")
fight(want("honochallenge_02"), "Julienne (potato salad)")
st = at("SAVANNA_BIOME")
check(talk(st, "Student") and flags.get("pd_bb_cr_onion"), f"potato salad -> onion, cucumber, prosciutto {said[-1:]}")
check(talk(st, "Roux"), "Roux")
fight(want("honochallenge_03"), "Roux (a jalapeno)")
st = at("SAVANNA_BIOME")
check(talk(st, "Student") and flags.get("pd_bb_cr_chili"), "cucumber -> chili sauce")
check(talk(st, "Carmela"), "Carmela")
fight(want("honochallenge_01"), "Carmela (mayonnaise)")
st = at("SAVANNA_BIOME")
check(talk(st, "Riddle Student"), "the riddle")
picks("ketchup"); settle(60)
check(not flags.get("pd_bb_cr_eov"), "a wrong guess: nothing")
st = at("SAVANNA_BIOME")
talk(st, "Riddle Student"); picks("mayo"); settle(60)
check(flags.get("pd_bb_cr_eov"), f"mayonnaise: eggs, oil and vinegar {said[-1:]}")
for _ in range(3):
    st = at("SAVANNA_BIOME"); talk(st, "Student")
check(all(flags.get(f) for f in ("pd_bb_cr_chorizo", "pd_bb_cr_jal2", "pd_bb_cr_mustard")), "eggs -> chorizo, prosciutto + oil -> jalapeno, vinegar -> mustard")
check(bbt.condition(story, "sandwich"), "every ingredient for the sandwich")
st = at("SAVANNA_BIOME")
check(talk(st, "Crispin"), f"the sandwich for Crispin {said[-1:]}")
fight(want("hono4_02_01"), "Crispin, of the Elite Four")
check(flags.get("pd_bb_e4_crispin") and owns_tm(207), "Crispin beaten: TM207 Temper Flare")

print("109) Amarys's Elite Trial: the canyon's flying course")
st = at("CANYON_BIOME")
check(talk(st, "Trial Desk") and flags.get("pd_bb_amarys_on") and bpl.bp(story) == 100, f"50 BP ({bpl.bp(story)})")
st = at("CANYON_BIOME")
check(talk(st, "Amarys"), "Amarys explains the course")
_seen = False
for _ in range(4000):
    if type(g.current_state).__name__ == "RingFlightState":
        _seen = True
        _rs = g.current_state
        _rs.update(); _rs.draw()
    elif _seen:
        break
    else:
        settle(1)
settle(100)
check(_seen and flags.get("pd_bb_amarys_trial"), f"the course flown in time ({getattr(_rs, 'got', 0) if _seen else '-'} rings) {said[-1:]}")
st = at("CANYON_BIOME")
check(talk(st, "Amarys"), "Amarys")
fight(want("hagane4_02_01"), "Amarys, of the Elite Four")
check(flags.get("pd_bb_e4_amarys") and owns_tm(225), "Amarys beaten: TM225 Hard Press")

# (Lacey's and Drayton's trials are part 32's: here they count as beaten, for Kieran)
for _f in ("pd_bb_lacey_on", "pd_bb_lacey_trial", "pd_bb_e4_lacey", "pd_bb_drayton_on", "pd_bb_e4_drayton"):
    flags[_f] = True
print("112) Kieran, the Champion, at the front desk")
check(bbt.condition(story, "e4"), "all four of the Elite Four beaten")
_mb = story.inventory.get("MASTER_BALL", 0)
st = town(PLAZA, (47, 31), room="entrance"); settle(30)
check(talk(st, "Kieran"), f"Kieran waits at the front desk {said[-1:]}")
cur = fight(want("brother_02_01"), "Kieran, the Champion (Hydrapple Terastallizes: Fighting)")
check(flags.get("bb_league_champion"), "the BB League's new Champion (bb_league_champion)")
check(story.inventory.get("MASTER_BALL", 0) == _mb + 1, f"a Master Ball ({_mb} -> {story.inventory.get('MASTER_BALL', 0)})")
check(_BBT["brother_02_01"]["tera"][-1] == "FIGHTING", "Hydrapple's Tera Type: Fighting")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
