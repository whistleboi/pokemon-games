# Paldea's walked story, part 32 (12-10): D3 part F's second half, the BB League, from part 27's save - a side part like 28-30, it writes
# no save. Lacey's Elite Trial (her quiz: a wrong answer, a student's battle) and Drayton's (free; three students who
# battle only Pokemon caught in the Terarium), their doubles and TMs. (Part 31: Crispin's, Amarys's and Kieran's; split
# so each part runs under 90 s - every battle reloads a 500-tile biome map.)
# Maps: dev/builders/town_maps/paldea.py ("D3 part F"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_32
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


bpl.add_bp(story, 100 - bpl.bp(story))
print("110) Lacey's Elite Trial: the quiz (a wrong answer: a student battles you)")
st = at("COASTAL_BIOME")
check(talk(st, "Trial Desk") and flags.get("pd_bb_lacey_on") and bpl.bp(story) == 50, f"50 BP ({bpl.bp(story)})")
st = at("COASTAL_BIOME")
check(talk(st, "Lacey"), "Lacey's quiz")
def quiz(*answers):
    """Lacey's questions answered, each on its board (None: the right place after the shuffle)."""
    for a in answers:
        st_ = until(("LaceyQuizState",), 300)
        if type(st_).__name__ != "LaceyQuizState":
            return False
        if st_.shuffle:
            st_.pick(st_.choices[0])
            if g.current_state is not st_:   # (not before the shuffle's over)
                return False
            st_.clock = 99.0
        st_.draw()
        st_.pick(a or st_.right); settle(80)
    return True


quiz("Its tail"); settle(30)
fight(want("fairychallenge_01"), "a wrong answer: the student who set it")
check(not flags.get("pd_bb_lq1"), "question 1 still to answer")
st = at("COASTAL_BIOME")
talk(st, "Lacey")
check(quiz("Its cheeks", "Its eyes", None, None, "Its tummy"), "five answers, the cups and the Minior followed through their shuffles")
settle(60)
check(flags.get("pd_bb_lacey_trial"), f"full marks {said[-1:]}")
st = at("COASTAL_BIOME")
check(talk(st, "Lacey"), "Lacey")
fight(want("fairy4_02_02"), "Lacey, of the Elite Four")
check(flags.get("pd_bb_e4_lacey") and owns_tm(227), "Lacey beaten: TM227 Alluring Voice")

print("111) Drayton's Elite Trial: free, three students, Terarium Pokemon only")
st = at("POLAR_BIOME")
check(talk(st, "Trial Desk") and flags.get("pd_bb_drayton_on") and bpl.bp(story) == 50, f"free: Drayton pays ({bpl.bp(story)}) {said[-2:]}")
_areas = [(p, getattr(p, "caught_area", None)) for p in story.player_team if p]
for p, _ in _areas:
    p.caught_area = "SAVANNA_BIOME"
_areas[0][0].caught_area = "PALDEA_MESAGOZA"
st = at("POLAR_BIOME")
check(talk(st, _BBT["dragonchallenge_01"]["name"]) and "Terarium" in heard() and type(g.current_state).__name__ not in BATTLES,
      f"a Pokemon from outside the Terarium: no battle {said[-1:]}")
_pl = until(("PickListState",), 300)   # (those caught elsewhere stay in the PC, if you like: F10)
_n, _pc = len([p for p in story.player_team if p]), sum(1 for p in story.pc_pokemon if p)
if type(_pl).__name__ == "PickListState":
    _pl.pick(True); settle(80)
check(bbt.condition(story, "terarium_party") and _areas[0][0] in story.pc_pokemon and sum(1 for p in story.pc_pokemon if p) + len([p for p in story.player_team if p]) == _n + _pc,
      f"swapped for Terarium Pokemon, none lost ({_n}, {_pc}) {said[-1:]}")
_areas[0][0].caught_area = None   # (no catch place noted: by its kind)
check(bbt.from_terarium(story, _areas[0][0]) == (str(_areas[0][0].id) in bbt._lives) and len(bbt._lives) > 100, f"an older catch counts if its kind lives there ({len(bbt._lives)} kinds)")
_areas[0][0].caught_area = "POLAR_BIOME"
st = at("POLAR_BIOME")
check(talk(st, _BBT["dragonchallenge_01"]["name"]), _BBT["dragonchallenge_01"]["name"])
fight(want("dragonchallenge_01"), f"{_BBT['dragonchallenge_01']['name']} (Terarium Pokemon only)")
_po = [c for o in _tm["POLAR_BIOME"]["people"] for c in _opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("battle")]
for _t in ("dragonchallenge_02", "dragonchallenge_03"):   # (the other two from the map's data: each battle reloads the biome, 12 s)
    _b = next((c["event"]["battle"] for c in _po if c["event"].get("flag") == "pd_bb_dr_" + _t), {})
    check(list(zip(_b.get("team", []), _b.get("levels", []))) == want(_t) and _b.get("double")
          and "world:blueberry_trials:terarium_party" in next(c for c in _po if c["event"].get("flag") == "pd_bb_dr_" + _t)["condition"],
          f"{_BBT[_t]['name']}: {want(_t)}, a double, Terarium Pokemon only")
    flags["pd_bb_dr_" + _t] = True
for p, a in _areas:
    p.caught_area = a
st = at("POLAR_BIOME")
check(talk(st, "Drayton"), "Drayton")
fight(want("dragon4_02_01"), "Drayton, of the Elite Four")
check(flags.get("pd_bb_e4_drayton") and owns_tm(226), "Drayton beaten: TM226 Dragon Cheer")

if not GS_MAKING:
    print(f"##### {len(fails)} failures")
