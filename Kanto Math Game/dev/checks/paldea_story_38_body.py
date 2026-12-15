# Paldea's walked story, part 38 (12-10): D5 part C, Loyalty Plaza and the morning after, from part 27's save - a side part
# like 28-37, it writes no save. The possessed crowd and Nemona (her team by your starter); Pecharunt, a catch battle
# (Jordan 12-10); the morning: pd_mochi_night cleared (the night tint off), pd_mochi_done; Nemona, Arven and Penny invitable to
# the League Club only now; the Journal's Mochi Mayhem complete; the old menu Pecharunt gone.
# Maps: dev/builders/town_maps/paldea.py ("D5 part C"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_38
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json
import time as _tm38
from src.states.overworld.common import _region_starter_id
from src.world import night_tint as _nt
from src.world import blueberry_club as bbc
_t0 = [_tm38.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm38.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm38.time()


AH = "APPLE_HILLS"
for _f in [f for f in list(flags) if f.startswith("pd_mochi_") or f.startswith("legend_rematch_pd_mochi")]:
    flags.pop(_f, None)
for _f in ("pd_kt_done", "beat_paldea_champion", "bb_league_champion", "pd_ud_done", "pd_ace_won", "pd_kt_carmine2", "pd_kt_festival",
           "pd_mochi_berry", "pd_mochi_start", "pd_mochi_party", "pd_mochi_trip", "pd_mochi_arrived", "pd_mochi_meet",
           "pd_mochi_result", "pd_mochi_carmine", "pd_mochi_night", "pd_mochi_remote", "pd_mochi_out", "pd_mochi_workers",
           "pd_mochi_grand_on", "pd_mochi_grand", "pd_mochi_peach", "pd_mochi_friends"):
    flags[_f] = True
_JM = {m["id"]: m for m in g.loader.area_data["JOURNAL_MISSIONS"]}
STEP = {s["done"]: s for s in _JM["indigo_m3"]["steps"]}
BBT = json.load(open("dev/builders/town_maps/blueberry_teams.json", encoding="utf-8"))["trainers"]


def shown(st, name):
    return [k for k, o in st.people.items() for c in (o.get("any") or [o]) if isinstance(c, dict) and c.get("text") == name and st._shown(c)]


print("137) Loyalty Plaza: the possessed crowd; Kieran cornered; Nemona guarding Pecharunt")
_pl = tuple(STEP["pd_mochi_done"]["at"])
st = town(AH, beside(town(AH, _pl), (_pl[0], _pl[1] + 1))); settle(500)
check(flags.get("pd_mochi_plaza") and "everywhere" in heard() and "guarding" in heard(), f"the crowd; Pecharunt; Nemona {said[-2:]}")
st = town(AH, beside(town(AH, _pl), (_pl[0], _pl[1] + 1))); settle(10)
check(len(shown(st, "Villager")) == 8, f"eight villagers crowd the plaza ({len(shown(st, 'Villager'))})")
check(not shown(st, "Pecharunt"), "Pecharunt not to be battled before Nemona")
lap("the plaza")

print("138) Nemona, possessed: her team by your starter")
_sid = str(_region_starter_id(g))
_want = {"906": "rival_02_01kusa", "909": "rival_02_01hono", "912": "rival_02_01mizu"}.get(_sid)
_n = tuple(STEP["pd_mochi_nemona"]["at"])
st = town(AH, beside(town(AH, _n), _n)); settle(30)
check(talk(st, "Nemona"), f"Nemona: battle! {said[-1:]}")
cur = until(BATTLES, 900)
check(_want and [s for s, _ in team_of(cur)] == BBT[_want]["team"] and team_of(cur)[-1][1] == 87,
      f"Nemona's team for starter {_sid} ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
check(flags.get("pd_mochi_nemona") and flags.get("pd_mochi_night"), "Nemona beaten; still night")
lap("Nemona")

print("139) Pecharunt: a catch battle (Lv 88)")
_p = tuple(STEP["pd_mochi_pecharunt"]["at"])
st = town(AH, beside(town(AH, _p), _p)); settle(10)
check(len(shown(st, "Pecharunt")) == 1, "Pecharunt, out of tricks")
check(talk(st, "Pecharunt"), f"Pecharunt flies at you {said[-1:]}")
cur = until(BATTLES, 900)
_foe = getattr(cur, "opponent_pokemon", None) or getattr(cur, "wild_pokemon", None)
check(type(cur).__name__ == "WildBattleState" and _foe is not None and int(_foe.id) == 1025 and _foe.level == 88
      and not getattr(cur, "no_catch", False), f"a wild battle you can catch it in ({type(cur).__name__}, {_foe and (_foe.id, _foe.level)})")
if type(cur).__name__ == "WildBattleState":   # (won, as part 26's Loyal Three: the boss win, then out)
    cur._record_boss_win(); cur.player_won = True; cur.exit_battle(); settle(300)
check(flags.get("pd_mochi_pecharunt"), "Pecharunt beaten")
check(len(shown(town(AH, beside(town(AH, _p), _p)), "Pecharunt")) == 0, "not back the same day")
lap("Pecharunt")

print("140) the morning: everyone themselves again; the night over")
st = town(AH, beside(town(AH, _pl), (_pl[0], _pl[1] + 1))); settle(600)
check(flags.get("pd_mochi_morning") and flags.get("pd_mochi_done") and not flags.get("pd_mochi_night"),
      f"morning: pd_mochi_done, pd_mochi_night cleared {said[-2:]}")
st = town(AH, beside(town(AH, _pl), (_pl[0], _pl[1] + 1))); settle(10)
check(_nt.of_state(st) is None and not shown(st, "Villager"), "no night tint; the crowd gone home")
st = town("MOSSUI_TOWN", open_tile("MOSSUI_TOWN")); settle(10)
check(_nt.of_state(st) is None and not shown(st, "Villager Chiyo"), "Mossui by day; the villagers home")
lap("the morning")

print("141) the League Club: Nemona, Arven and Penny only after Mochi Mayhem")
_bp = __import__("src.world.battle_points", fromlist=["bp"])
_bp.add_bp(story, 1000)
flags.pop("pd_mochi_done")
check("busy back in Paldea" in bbc.invite(story, "arven") and not flags.get("pd_bb_coach_arven"), "Arven busy before the epilogue")
check(bbc.ready(story, "katy") and not bbc.ready(story, "geeta"), "Katy any time, Geeta after eight trades (12-15)")
flags["pd_mochi_done"] = True
bbc.invite(story, "arven")
check(flags.get("pd_bb_coach_arven"), "Arven invited after it")
lap("the club")

print("142) the Journal's Mochi Mayhem complete; the old menu Pecharunt gone")
_m = _JM["indigo_m3"]
check(len(_m["steps"]) == 12 and all(flags.get(s["done"]) for s in _m["steps"]) and _m["completed_flag"] == "pd_mochi_done",
      f"twelve steps, all done ({[s['done'] for s in _m['steps'] if not flags.get(s['done'])]})")
_old = g.loader.area_data.get("KITAKAMI_LOYALTY_PLAZA") or {}
check(not _old.get("area_boss") and not any(o.get("action") == "BOSS" for o in _old.get("route_menu") or []), "no menu Pecharunt")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
