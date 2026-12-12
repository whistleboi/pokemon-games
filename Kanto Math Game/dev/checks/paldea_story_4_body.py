# Paldea's walked story, part 4 (12-07): batch 3 - Artazon (Brassius's Gym Test: sign up at the lobby, find ten Sunflora
# round town, each falling in behind you, back to the staff, then Brassius on the windmill court for the Grass Badge and
# TM020), the Segin base (a grunt's Star Barrage: 30 of the base's Pokemon three at a time against the clock, then Giacomo
# and his Starmobile, Tera Dark, for TM062) and the Open Sky Titan (Bombirdier, twice, with Arven). From part 3's save.
# Maps: dev/builders/town_maps/paldea.py (Batch 3 story); events src/world/story_events.py (paldea_brassius, _giacomo,
# _starmobile, _bombirdier_1/2).
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_4
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(3)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
AZ, SB, WN = "PALDEA_ARTAZON", "PALDEA_SEGIN_BASE", "PALDEA_WEST_ONE_NORTH"
_B3 = json.load(open("dev/builders/town_maps/paldea_batch3_spots.json", encoding="utf-8"))


def no_evolve(n=300):
    """Past any evolution the battle's XP brought (the barrage's XP evolves your starter): not now, keep the story's teams."""
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ == "EvolutionState":
            st.evolve_no()
        settle(1)


def battle(want, n=900):
    cur = until(BATTLES, n)
    check(type(cur).__name__ in BATTLES and team_of(cur) == want, f"battle {want} ({type(cur).__name__} {team_of(cur)}) {said[-2:]}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve()
    return cur


def heal():
    for p in story.player_team:
        if p:
            p.current_hp = p.get_max_hp()


def shown_spots(st, text):
    return [k for k, o in st.people.items() for c in _opts(o)
            if isinstance(c, dict) and c.get("text") == text and st._shown(c)]


def run_barrage(n=40000):
    """Play the Star Barrage: every math problem answered right, till it's over."""
    for _ in range(n):
        st = g.current_state
        sw = getattr(st, "_sw", None)
        if sw and sw["phase"] == "ASK" and not st._wu_talking():
            st._sw_answer(st.options.index(st.correct_ans))
        settle(1)
        if not getattr(st, "_barrage", None) and not getattr(st, "_sw", None) and not getattr(st, "_wu", None) and st.mode == "MAP":
            return True
    return False


print("23) the maps: Artazon's Sunflora, the Segin base, the Open Sky den")
m = _tm.get(AZ) or {}
tf = m.get("trail_followers") or {}
check(tf.get("species") == 192 and len(tf.get("flags") or []) == 10 and tf.get("until") == "pd_sunflora_done",
      f"Artazon: ten Sunflora to find, each falls in behind you ({tf})")
check(len((_tm.get(SB) or {}).get("scenes") or []) == 4 and len((_tm.get(WN) or {}).get("scenes") or []) >= 2,
      "Giacomo's scenes at both gates; Bombirdier's two rounds")

print("23b) Brassius's court: a stage on stilts, walked on top (its stairs at the south-west corner), not under")


def _go(t, d, n=20):
    t.anim = 0; t.walk_goal = None
    t.step(*d)
    for _ in range(n):
        t.update()


check(len(m.get("walk_h") or {}) > 150, f"the stage's tiles walk at its own height ({len(m.get('walk_h') or {})})")
t = town(AZ, (56, 90)); settle(30)
_hs = [t._live_height(*t.player)]
for d in ((0, 1), (1, 0), (1, 0), (0, 1), (1, 0), (1, 0), (0, -1)):
    _go(t, d)
    _hs.append(t._live_height(*t.player))
check(tuple(t.player) == (60, 91) and all(b > a for a, b in zip(_hs, _hs[1:])) and _hs[-1] > _hs[0] + 1.5,
      f"up the stairs, a step at a time, onto the stage ({t.player}, {[round(h, 2) for h in _hs]})")
check(abs(t._live_height(62, 84) - t._live_height(60, 91)) < 0.3, "the court's grass is the stage's top")
t = town(AZ, (53, 84)); settle(30)
_go(t, (-1, 0)); _go(t, (-1, 0))
check(tuple(t.player) == (52, 84), f"no stepping off the stage's edge ({t.player})")
t = town(AZ, (51, 84)); settle(30)
_go(t, (1, 0))
check(tuple(t.player) == (51, 84), f"no stepping up onto it from the ground ({t.player})")
_cam = town(AZ, (62, 86))._live_cam()
check(_cam["eye"][1] > g.current_state._live_height(62, 86) + 2, f"the camera's over the stage, not under it ({[round(v, 2) for v in _cam['eye']]})")

print("24) Artazon: Brassius's Gym Test, the Sunflora hunt")
CRT = tuple(_B3["ARTAZON"]["court"])
t = town(AZ, (CRT[0], CRT[1] + 2)); settle(100)
check(type(t).__name__ == "WalkTownState", f"Artazon walks ({type(t).__name__})")
check(talk(t, "Brassius") and "Sunflora" in heard() and not flags.get("pd_brassius"), f"Brassius: the test first {said[:1]}")
check(talk(t, "Sunflora") and not flags.get("pd_sunflora_1") and not t.trail_followers(), f"a Sunflora, before signing up {said[:1]}")
t = town(AZ, (8, 10), room="gym"); settle(60)
check(talk(t, "Receptionist") and flags.get("pd_brassius_signup"), f"signed up at the lobby {said[:1]}")
t = town(AZ, (CRT[0], CRT[1] + 2)); settle(100)
spots = shown_spots(t, "Sunflora")
check(len(spots) == 10, f"ten Sunflora round town ({len(spots)})")
for i, sp in enumerate(spots, 1):
    said.clear(); t._talk(sp); settle(80)
    t = g.current_state
check(all(flags.get("pd_sunflora_%d" % i) for i in range(1, 11)) and not shown_spots(t, "Sunflora"), f"all ten found {said[-1:]}")
check(t.trail_followers() == [192] * 10, f"ten Sunflora in a line behind you ({len(t.trail_followers())})")
_p0 = tuple(t.player)
for _ in range(6):   # (a few steps: the line follows)
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        x, y = t.player
        if t._open((x + d[0], y + d[1])):
            t.step(*d); settle(14)
            break
check(tuple(t.player) != _p0 and len(getattr(t, "_ftrail", None) or []) == t.TRAIL_MAX, f"they follow as you walk ({_p0} -> {t.player})")
shot("p17_sunflora")
check(talk(t, "Gym Staff") and flags.get("pd_sunflora_done") and not t.trail_followers(), f"back to the staff: test cleared {said[:1]}")
t = town(AZ, (CRT[0], CRT[1] + 2)); settle(100)
talk(t, "Brassius")
cur = until(BATTLES, 900)
check(team_of(cur) == [(548, 16), (928, 16), (185, 17)], f"Brassius: Petilil, Smoliv, Sudowoodo ({team_of(cur)}) {said[:1]}")
_b = getattr(cur, "next_state", None) or cur
_sud = [p for p in (getattr(_b, "opponent_team", None) or []) if int(p.id) == 185]
check(_sud and getattr(_sud[0], "_story_tera", False) and _sud[0].tera_type == "GRASS", "his Sudowoodo Terastallizes: Grass")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_brassius") and "GRASS" in [str(b).upper() for b in (story.badges.get("PALDEA") or [])],
      f"the Grass Badge ({story.badges.get('PALDEA')})")
check(story.inventory.get("TM020"), "TM020 Trailblaze")
shot("p18_brassius")

print("25) the Segin base: the Star Barrage, Giacomo and the Starmobile")
heal()
_pl = tuple(_B3["SEGIN_BASE"]["gates"]["east"]["player"])
t = town(SB, _pl); settle(100)
check(type(t).__name__ == "WalkTownState", f"the base walks ({type(t).__name__})")
_gr = min(shown_spots(t, "Team Star Grunt"), key=lambda s: abs(s[0] - _pl[0]) + abs(s[1] - _pl[1]))
said.clear(); t._talk(_gr); settle(200)
t = g.current_state
left = t.barrage_left() if hasattr(t, "barrage_left") else None
check(left is not None and left[1] == 30 and left[2] > 590, f"the Star Barrage: 30 to knock out, ten minutes ({left}) {said[:2]}")
check(run_barrage() and flags.get("pd_segin_barrage"), f"Star Barrage cleared {said[-2:]}")
no_evolve(100)
t = g.current_state
settle(400)
battle([(624, 21)])
check(flags.get("pd_giacomo_1"), f"beat Giacomo's Pawniard {said[-2:]}")
cur = until(BATTLES, 900)
check(team_of(cur) == [(966, 20)], f"the Starmobile: Revavroom Lv20 ({team_of(cur)}) {said[:2]}")
_b = getattr(cur, "next_state", None) or cur
_rev = (getattr(_b, "opponent_team", None) or [None])[0]
check(_rev is not None and getattr(_rev, "_story_tera", False) and _rev.tera_type == "DARK", "the Starmobile Terastallizes: Dark")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_giacomo") and story.inventory.get("TM062"), f"Segin Squad beaten: TM062 Foul Play {said[-2:]}")
shot("p19_giacomo")
_m0 = flags.get("league_points", 0)   # (Cassiopeia's LP after the base, 12-08)
check(talk(g.current_state, "Giacomo") and flags.get("pd_segin_lp") and flags.get("league_points", 0) - _m0 == 5000, f"Giacomo: Cassiopeia's 5,000 LP ({flags.get('league_points', 0) - _m0}) {said[-1:]}")

print("26) the Open Sky Titan: Bombirdier, with Arven")
heal()
_bb = _B3["WEST_ONE_NORTH"]
t = walked(WN, tuple(_bb["battle_nushi_point"]["stand"])); settle(400)
cur = until(BATTLES, 900)
check(team_of(cur) == [(962, 20)] and "Bombirdier" in heard(), f"Arven below the cliff; Bombirdier Lv20 ({team_of(cur)}) {said[:2]}")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_bombirdier_1") and not flags.get("pd_bombirdier"), f"Bombirdier flies for its nest {said[-2:]}")
t = walked(WN, tuple(_bb["pos_event_nushi_hikou_020"]["stand"])); settle(400)
cur = until(BATTLES, 900)
_b = getattr(cur, "next_state", None) or cur
check(team_of(cur) == [(962, 20)] and getattr(_b, "totem", None), f"the Herba Mystica: Bombirdier again, with a Titan's aura ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve(400)
check(flags.get("pd_bombirdier"), f"Bombirdier beaten ({type(g.current_state).__name__}) {said[-2:]}")
shot("p20_bombirdier")
print("27) a livestream over the map (Iono's Gym Test's overlay, tried on Artazon with a test stream)")
import pygame as _pg
from src.states.overworld import stream_overlay as _so
_ST = {"while": ["st_on"], "until": "st_done", "title": "Test stream", "host": "Iono", "host_sprite": "iono.png",
       "flags": ["st_1", "st_2"], "hints": ["first hint", "second hint"], "chat": [["a", "one"], ["b", "two"], ["c", "three"]],
       "found_chat": [["a", "FOUND IT"]], "done": "all found"}
t = town(AZ, (CRT[0], CRT[1] + 2)); t.town_map["stream"] = _ST; settle(10)
check(_so.spec(t) is None, "off till its flag")
flags["st_on"] = True
for _ in range(_so.CHAT_EVERY * 3):
    t.update()
check(_so.spec(t) is not None and len(t._stream["chat"]) == 3 and _so.hint(t, _ST) == "first hint", f"on: the chat runs, the first hint ({t._stream['chat']})")
flags["st_1"] = True; t.update()
check(["a", "FOUND IT"] in t._stream["chat"] and t._stream["flash"] and _so.hint(t, _ST) == "second hint", f"a find: the chat cheers, the next hint ({t._stream}, {_so.hint(t, _ST)!r})")
t.draw()
_r = _so.rect(t, t._view())
t.handle_events([_pg.event.Event(_pg.MOUSEBUTTONDOWN, button=1, pos=_r.center)])
check(t._stream_small and _so.rect(t, t._view()).h < _r.h and t.walk_goal is None, "a tap folds it (and doesn't walk)")
flags["st_2"] = True; t.update()
check(_so.hint(t, _ST) == "all found", "all found: the done line")
flags["st_done"] = True; t.update()
check(_so.spec(t) is None, "off once its until flag is set")
for _f in ("st_on", "st_1", "st_2", "st_done"):
    flags.pop(_f, None)
t.town_map.pop("stream", None)
gs_write_save(4)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
