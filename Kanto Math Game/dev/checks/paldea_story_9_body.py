# Paldea's walked story, part 9 (12-08): batch 6's story - Larry's Gym Test (the secret menu at the Treasure Eatery),
# Larry, Nemona's battle with Geeta watching, Jacq's Lucky Egg, Ryme's three Double Battles and Ryme. From part 8's save.
# Maps: dev/builders/town_maps/paldea.py ("Batch 6 story"); events src/world/story_events.py, paldea_story._secret_menu.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_9
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
import time as _tm9
_t0 = [_tm9.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm9.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm9.time()


_gs_from = gs_load_save(8)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
MD, MV = "PALDEA_MEDALI", "PALDEA_MONTENEVERA"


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


def order(*picks, n=200):
    """Answer the waiter's four questions, one pick each."""
    for v in picks:
        for _ in range(n):
            st = g.current_state
            if type(st).__name__ == "PickListState":
                st.pick(v); settle(80)
                break
            settle(1)
        else:
            return False
    return True


def dbl(cur):
    return type(getattr(cur, "next_state", None) or cur).__name__ == "DoubleBattleState"


def eatery():
    m = _tm[MD]
    return next(k for k, r in m["rooms"].items() if (r.get("shop") or {}).get("name") == "Treasure Eatery")


def go_to(area, label, room=None, at=None):
    t = town(area, at or (1, 1), room=room) if room else g.current_state
    if not room:
        t = town(area, at)
    k = spot_of(t, label)
    t = town(area, beside(t, k), room=room) if k else t
    settle(40)
    return t, k


print("38) Larry's Gym Test: sign up, the students, the clues, the secret order")
heal()
t = town(MD, (8, 10), room="gym"); settle(60)
check(talk(t, "Receptionist") and flags.get("pd_larry_signup") and "secret" in heard().lower(), f"the lobby signs you up {said[:2]}")
t, k = go_to(MD, "Santiago", at=(46, 70))
check(k is not None and talk(t, "Santiago"), f"Santiago ({k}) {said[:1]}")
battle([(206, 34)])
check(flags.get("pd_larry_hint_1"), f"beat Santiago for his hint {said[-2:]}")
for who, spot, word in (("Menu board", (63, 35), "rice balls"), ("Squawkabilly", (78, 43), "medium"),
                        ("Grate", (35, 38), "fire blast")):
    t, k = go_to(MD, who, at=spot)
    check(k is not None and talk(t, who) and word in heard().lower(), f"the clue at {who} ({k}): {word} {said[-2:]}")
ek = eatery()
t = town(MD, (12, 33), room=ek); settle(60)
check(talk(t, "Regular") and "lemon" in heard().lower(), f"the regular at the counter: lemon {said[-2:]}")
check(talk(t, "Larry") and not flags.get("pd_larry"), f"Larry before the order: just eating {said[-1:]}")
check(talk(t, "Waiter") and order("Steak", "Small serving", "Lightly charred, Ember style", "Nothing, thanks")
      and not flags.get("pd_larry_menu") and "not on our secret menu" in heard(), f"a wrong order: not on the menu {said[-2:]}")
check(talk(t, "Waiter") and order("Grilled rice balls", "Medium serving", "Extra crispy, Fire Blast style", "Lemon")
      and flags.get("pd_larry_menu"), f"the secret order: right {said[-2:]}")
shot("p29_eatery")

lap("Larry's test")
print("39) Larry at the Treasure Eatery; Nemona and Geeta outside")
heal()
t = g.current_state
talk(t, "Larry")
cur = battle([(775, 35), (982, 35), (398, 36)])
check(flags.get("pd_larry") and "NORMAL" in [str(b).upper() for b in (story.badges.get("PALDEA") or [])],
      f"the Normal Badge ({story.badges.get('PALDEA')})")
check(story.inventory.get("TM025"), "TM025 Facade")
heal()
t, k = go_to(MD, "Nemona", at=(77, 48))
check(k is not None and talk(t, "Nemona"), f"Nemona outside the eatery ({k}) {said[:2]}")
cur = until(BATTLES, 900)
mine = int(getattr(story, "region_starter", 0) or 0)
tm = team_of(cur)
check(len(tm) == 4 and tm[:3] == [(745, 36), (704, 36), (922, 36)], f"Nemona's team {tm}")
check(tera_of(cur, tm[-1][0]) if tm else False, f"her own starter Terastallizes ({tm[-1:] if tm else None})")
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_nemona_5") and story.inventory.get("TM171", 0) >= 1, f"Geeta's Tera Blast TM ({story.inventory.get('TM171')})")
shot("p30_nemona_geeta")

lap("Larry, Nemona")
print("40) Montenevera: Jacq's Lucky Egg, the stage's three Double Battles, Ryme")
heal()
t = town(MV, (8, 10), room="gym"); settle(60)
check(talk(t, "Mr. Jacq") and story.inventory.get("LUCKY_EGG"), f"Jacq's Lucky Egg {said[:2]}")
check(talk(t, "Receptionist") and flags.get("pd_ryme_signup"), f"the lobby signs you up {said[:1]}")
t, k = go_to(MV, "MC Sledge", at=(46, 82))
for want, fl in (([(353, 40), (971, 40)], "pd_ryme_1"), ([(93, 40), (200, 40)], "pd_ryme_2"), ([(302, 40), (426, 40)], "pd_ryme_3")):
    if fl == "pd_ryme_1":   # (one talk: the other two step up by themselves, back to back, F10 12-13)
        check(k is not None and talk(t, "MC Sledge"), f"MC Sledge ({k}) {said[:1]}")
    cur = until(BATTLES, 900)
    check(all(p.current_hp == p.get_max_hp() for p in story.player_team if p), f"healed before {fl}")
    check(dbl(cur) and team_of(cur) == want, f"a Double Battle {want} ({type(cur).__name__} {team_of(cur)})")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve()
    check(flags.get(fl), f"{fl} won")
heal()
t, k = go_to(MV, "Ryme", at=(48, 80))
check(k is not None and talk(t, "Ryme"), f"Ryme on her stage ({k}) {said[:1]}")
cur = until(BATTLES, 900)
check(dbl(cur) and team_of(cur) == [(354, 41), (778, 41), (972, 41), (849, 42)],
      f"Ryme: a Double Battle ({type(cur).__name__} {team_of(cur)})")
_b = getattr(cur, "next_state", None) or cur   # (the crowd: three right answers cheer you on, two wrong cheer Ryme's side)
_b.resolve_turn = lambda c: None
_seen = []
_b.show_message = lambda text, callback=None: _seen.append(list(text))
for _ok in (True, True, True, False, False):
    _b._crowd_then_turn(_ok)
check(len(_seen) == 2 and "wild for you" in _seen[0][0] and any("rose" in l for l in _seen[0])
      and "your opponent" in _seen[1][0] and any("rose" in l for l in _seen[1]), f"Ryme's crowd cheers each side ({_seen})")
del _b.resolve_turn, _b.show_message
if type(cur).__name__ in BATTLES:
    win(cur)
no_evolve()
check(flags.get("pd_ryme") and "GHOST" in [str(b).upper() for b in (story.badges.get("PALDEA") or [])],
      f"the Ghost Badge ({story.badges.get('PALDEA')})")
check(story.inventory.get("TM114"), "TM114 Shadow Ball")
shot("p31_ryme")

# ---- Hyper Training (12-14, Jordan via the hub): Montenevera's man with an Abomasnow, by the Pokemon Center - a Bottle Cap
#      works only traded to him (Lv. 50 in Scarlet / Violet), never from the Bag
from src.pokemon.data import Pokemon as _Pk
from src.pokemon import items as _il
_LOW = {"HP": 3, "ATTACK": 5, "DEFENSE": 31, "SPATK": 7, "SPDEF": 9, "SPEED": 11}


def _ht_mon(pid, lv):
    m = _Pk(g.loader.fetch_specific(pid), g.assets)
    m.level = lv
    m.ivs = dict(_LOW)
    m.current_hp = m.get_max_hp()
    return m


def _ht_pick(v, n=300):
    for _ in range(n):
        if type(g.current_state).__name__ == "PickListState":
            g.current_state.pick(v)
            settle(60)
            return True
        settle(1)
    return False


_team9, _inv9 = list(story.player_team), dict(story.inventory)
_top, _low = _ht_mon(460, 50), _ht_mon(460, 49)
story.player_team = [_top, _low]
story.inventory["BOTTLE_CAP"] = 1
_ok, _ln = _il.use_more(g, _top, "BOTTLE_CAP")
check(not _ok and _top.ivs == _LOW and story.inventory.get("BOTTLE_CAP") == 1, f"a Bottle Cap from the Bag does nothing ({_ln})")
_hts = town(MV, (39, 25)); settle(10)
_htk = spot_of(_hts, "Hyper Trainer")
_hts = town(MV, beside(_hts, _htk)); settle(10)
said.clear()
check(_htk == (39, 23) and talk(_hts, "Hyper Trainer") and _ht_pick(1) and "lv. 50" in heard().lower() and _low.ivs == _LOW,
      f"Montenevera's Hyper Trainer, by the Pokemon Center: a Lv. 49 isn't trained {said[-1:]}")
said.clear()
talk(_hts, "Hyper Trainer")
check(_ht_pick(0) and _ht_pick("SPEED") and _top.ivs["SPEED"] == 31 and _top.ivs["HP"] == 3 and "BOTTLE_CAP" not in story.inventory,
      f"...a Lv. 50 trades the Bottle Cap for Speed at 31 {_top.ivs} {said[-2:]}")
story.player_team, story.inventory = _team9, _inv9

lap("Montenevera")
gs_write_save(9)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
