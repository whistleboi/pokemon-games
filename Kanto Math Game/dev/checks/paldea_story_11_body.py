# Paldea's walked story, part 11 (12-08): batch 7's Alfornada - Nemona's battle before the seventh Gym (Max Potions),
# Tulip's Emotional Spectrum Practice (Dendra's two halves, a wrong pose, Emily and Rafael) and Tulip. From part 10's save.
# Maps: dev/builders/town_maps/paldea.py ("Batch 7 story"); events src/world/story_events.py, paldea_story._secret_menu.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_11
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
import time as _tm11
_t0 = [_tm11.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm11.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm11.time()


_gs_from = gs_load_save(10)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
AF = "PALDEA_ALFORNADA"


def spot_of(st, label):
    """Where someone stands on the map (shown now or not)."""
    return next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == label), None)


def beside(st, at):
    return next(((at[0] + dx, at[1] + dy) for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1), (0, 2), (2, 0))
                 if st._open((at[0] + dx, at[1] + dy))), at)


def no_evolve(n=300):
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ == "EvolutionState":
            st.evolve_no()
        settle(1)


def heal():
    for p in story.player_team:
        if p:
            p.current_hp = p.get_max_hp()


def battle(want, n=900):
    cur = until(BATTLES, n)
    check(type(cur).__name__ in BATTLES and team_of(cur) == want, f"battle {want} ({type(cur).__name__} {team_of(cur)}) {said[-2:]}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve()
    return cur


def tera_of(cur, pid):
    _b = getattr(cur, "next_state", None) or cur
    return [p.tera_type for p in (getattr(_b, "opponent_team", None) or []) if int(p.id) == pid and getattr(p, "_story_tera", False)]


def picks(*vals, n=200):
    """Answer a pick-list's questions, one pick each."""
    for v in vals:
        for _ in range(n):
            st = g.current_state
            if type(st).__name__ == "PickListState":
                st.pick(v); settle(80)
                break
            settle(1)
        else:
            return False
    return True


def open_tile(area):
    return next((x, y) for y, r in enumerate(_tm[area]["art"]) for x, c in enumerate(r) if c == ".")


def go_to(area, label):
    t = town(area, open_tile(area))
    k = spot_of(t, label)
    t = town(area, beside(t, k)) if k else t
    settle(40)
    return t, k


print("42) Alfornada: Nemona before the seventh Gym")
heal()
t = town(AF, (8, 10), room="gym"); settle(60)
check(talk(t, "Receptionist") and not flags.get("pd_tulip_signup") and "outside" in heard().lower(),
      f"the lobby sends you to Nemona first {said[:1]}")
t, k = go_to(AF, "Nemona")
check(k is not None and talk(t, "Nemona"), f"Nemona by the Gym ({k}) {said[:2]}")
cur = until(BATTLES, 900)
tm = team_of(cur)
check(len(tm) == 4 and tm[:3] == [(745, 42), (705, 42), (923, 42)] and tm[3][1] == 43, f"Nemona's team {tm}")
check(tera_of(cur, tm[-1][0]) if tm else False, f"her own starter Terastallizes ({tm[-1:] if tm else None})")
_mp = story.inventory.get("MAX_POTION", 0)
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_nemona_7") and story.inventory.get("MAX_POTION", 0) >= _mp + 3, f"Max Potion x3 ({story.inventory.get('MAX_POTION')})")
shot("p33_nemona")

lap("Nemona")
print("43) Tulip's Emotional Spectrum Practice: sign up, Dendra's two halves, Emily and Rafael")
heal()
t = town(AF, (8, 10), room="gym"); settle(60)
check(talk(t, "Receptionist") and flags.get("pd_tulip_signup") and "dendra" in heard().lower(), f"the lobby signs you up {said[:2]}")
from src.states.dendra_practice import FEELINGS as _FEEL


def practice(slips=()):
    """Copy Dendra's poses to the beat; slips: "wrong" / "late" for the first ones. The feelings she showed, in order."""
    st, seen, slips = until(("PracticeState",), 300), [], list(slips)
    if type(st).__name__ != "PracticeState":
        return None
    st.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, unicode=" ", mod=0)])
    for _ in range(40):
        if g.current_state is not st:
            break
        if st.phase == "pose":
            want = st.todo[0][1]
            seen.append(want)
            i = [f[0] for f in _FEEL].index(want)
            how = slips.pop(0) if slips else None
            if how == "late":
                st.t = st.seconds
                st.update()
            else:
                st.answer((i + 1) % 4 if how == "wrong" else i)
            if len(seen) == 2:
                g.current_state.draw()
        st.t = 9.0   # (your pose held)
        settle(1)
    settle(80)
    return seen


t, k = go_to(AF, "Dendra")
check(k is not None and talk(t, "Dendra"), f"Dendra in the field ({k}) {said[:1]}")
_st = until(("PracticeState",), 300)
if type(_st).__name__ == "PracticeState":
    _st.leave(False); settle(80)
check(not flags.get("pd_tulip_1") and "take your time" in heard().lower(), f"left half way: come back when you're ready {said[-1:]}")
said.clear()
check(talk(t, "Dendra") and practice(("wrong", "late")) == ["Joy", "Anger", "Surprise", "Excitement", "Joy", "Anger"] and flags.get("pd_tulip_1"),
      f"the first half: a wrong one and a late one come round again {said[-1:]}")
t, k = go_to(AF, "Emily")
check(k is not None and talk(t, "Emily"), f"Emily ({k}) {said[:1]}")
battle([(575, 43), (281, 43)])
check(flags.get("pd_tulip_2"), "beat Emily")
heal()
t, k = go_to(AF, "Dendra")
check(talk(t, "Dendra") and practice() == ["Excitement", "Surprise", "Joy", "Anger", "Joy"] and flags.get("pd_tulip_3"),
      f"the second half: copied {said[-1:]}")
t, k = go_to(AF, "Rafael")
check(k is not None and talk(t, "Rafael"), f"Rafael ({k}) {said[:1]}")
battle([(326, 43), (876, 43), (308, 43)])
check(flags.get("pd_tulip_4"), "beat Rafael: the test passed")
shot("p34_practice")

lap("the practice")
print("44) Tulip at the observatory")
heal()
t, k = go_to(AF, "Tulip")
check(k is not None and talk(t, "Tulip"), f"Tulip ({k}) {said[:1]}")
cur = until(BATTLES, 900)
check(team_of(cur) == [(981, 44), (282, 44), (956, 44), (671, 45)] and tera_of(cur, 671) == ["PSYCHIC"],
      f"Tulip's team, Florges Tera Psychic ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_tulip") and "PSYCHIC" in [str(b).upper() for b in (story.badges.get("PALDEA") or [])],
      f"the Psychic Badge ({story.badges.get('PALDEA')})")
check(story.inventory.get("TM120"), "TM120 Psychic")
shot("p35_tulip")

lap("Tulip")
gs_write_save(11)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
