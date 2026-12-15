# Alola gaps G4 + G5 (12-14, Tip B): Pokemon Refresh from Alola's party screen (src/states/refresh.py: pet, clean the
# dirt battles leave, treat its status, Poke Beans; affection) and Kiawe's and Sophocles' trials as USUM plays them
# (src/world/alola_trials.py: spot what changed in the dance; what was on the screen before the lights went out).
# Glue after harness_head.py:
#   bash dev/checks/run.sh alola_g4
import json
import random
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)
from src.states.overworld import common as _cm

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
from src.pokemon import affection
from src.states import refresh as rf
from src.world import alola_trials as tr


def mon(pid, lv=30):
    p = Pokemon(g.loader.fetch_specific(pid), g.assets, size_mult=2.5)
    p.level = lv
    p.current_hp = p.get_max_hp()
    return p


def press(st, label):
    b = next((b for b in st.buttons if b.text.startswith(label)), None)
    if b is None:
        return False
    b.callback(); settle(40)
    return True


def labels(st):
    return [b.text for b in getattr(st, "buttons", [])]


print("1) REFRESH on Alola's party screen")
from src.states.systems.party_menu import PokemonPartyMenuState as PartyMenuState
pk = mon(25)
story.player_team[:] = [pk, mon(7)]
town("HAUOLI_CITY", (19, 28))
pm = PartyMenuState(g, g.current_state)
g.change_state(pm); settle(5)
pm._open_popup(0)
check(pm.btn_refresh.visible, "in Alola a Pokemon's menu has REFRESH")
pm.draw()
pygame.image.save(g.screen, "dev/checks/out/alola_g4_party.png")
pm._refresh(); settle(30)
st = g.current_state
check(type(st).__name__ == "RefreshState" and st.mon is pk, f"it opens Pokemon Refresh for that Pokemon ({type(st).__name__})")
until(["RefreshState"]); settle(60)
check(labels(st)[:1] == ["PET"] and not any(l == "CLEAN" or l == "TREAT" for l in labels(st)), f"clean and well: pet and beans only ({labels(st)})")
press(st, "LEAVE")
town("PALLET_TOWN", (8, 8))
pm = PartyMenuState(g, g.current_state)
g.change_state(pm); settle(5); pm._open_popup(0)
check(not pm.btn_refresh.visible, f"outside Alola there's no REFRESH ({story.get_current_region()})")

print("2) Dirt, status, beans")
pk.counters["attacks"], pk.counters["clean_at"] = 13, 0
pk.status = "poison"
pk.affection = 0
for k in ("amie_day", "amie_gain", "beans", "beans_day"):
    pk.counters.pop(k, None)
flags.pop(rf.JAR_FLAG, None)
check(rf.spots(pk) == 3, f"13 moves since the last clean: three spots ({rf.spots(pk)})")
town("HAUOLI_CITY", (19, 28))
rf.open_for(g, pk, g.current_state); settle(80)
st = g.current_state
check("CLEAN" in labels(st) and "TREAT" in labels(st) and "BEANS (10)" in labels(st), f"dirty and poisoned: CLEAN, TREAT, ten beans ({labels(st)})")
pygame.image.save(g.screen, "dev/checks/out/alola_g4_refresh.png")
press(st, "CLEAN"); settle(60)
check(rf.spots(pk) == 2 and affection.get(pk) == rf.CLEAN_GAIN, "a spot wiped off: affection up")
press(st, "CLEAN"); settle(60); press(st, "CLEAN"); settle(60)
check(rf.spots(pk) == 0 and "CLEAN" not in labels(st) and "spotless" in heard(), "all three gone: spotless, no more CLEAN")
press(st, "TREAT"); settle(60)
check(pk.status is None and "medicine" in heard() and "TREAT" not in labels(st), "poison treated with medicine")
for _ in range(rf.FULL):
    press(st, "BEANS"); settle(60)
check(rf.beans_left(story) == rf.BEAN_JAR - rf.FULL and rf.eaten_today(pk) == rf.FULL, "five beans eaten from the jar")
said.clear(); press(st, "BEANS"); settle(60)
check("full" in heard() and rf.beans_left(story) == rf.BEAN_JAR - rf.FULL, "a sixth: it's full, the bean kept")
want = 3 * rf.CLEAN_GAIN + rf.TREAT_GAIN + rf.FULL * rf.BEAN_GAIN
check(affection.get(pk) == want, f"every bit of care raised its affection ({affection.get(pk)} of {want})")
pk.counters["attacks"] = 100
check(rf.spots(pk) == rf.MAX_SPOTS, "never more than five spots")
flags[rf.JAR_FLAG] = {"day": "2000-01-01", "left": 0}
check(rf.beans_left(story) == rf.BEAN_JAR, "the jar fills again the next day")
press(st, "LEAVE")

print("3) Kiawe's dances: spot what changed")
for n in (1, 2, 3):
    a, b, odd, stranger = tr.dance_puzzle(n, random.Random(n))
    diff = [k for k in range(len(a)) if a[k] != b[k]]
    check(len(a) == tr.DANCERS[n] and (diff == [odd] if stranger is None else (stranger == odd and a == b)),
          f"dance {n}: {len(a)} dancers, exactly one change ({'a stranger' if stranger is not None else 'a step'})")
W = _tm["WELA_VOLCANO_PARK"]["rooms"]["summit"]
_k = next(c for o in W["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict) and c.get("text") == "Captain Kiawe")
stg = _k["event"]["stages"]
check(not any("quiz" in s for s in stg) and [s.get("dance") for s in stg if s.get("dance")] == [1, 2, 3], "no maths left in his trial")
for f in ("al_wela_d1", "al_wela_m1", "al_wela_d2", "al_wela_david", "al_wela_d3", "al_kiawe_trial", "al_firium"):
    flags.pop(f, None)
flags["al_battle_royal"] = True


def run_dance(answer_right):
    a, b, odd, stranger = tr.dance_puzzle(1, random.Random(7))
    tr.RNG = random.Random(7)
    st = town("WELA_VOLCANO_PARK", (8, 8), room="summit")
    talk(st, "Captain Kiawe")
    show = until(["TrialShowState"], 200)
    ok = type(show).__name__ == "TrialShowState"
    if ok:
        for _ in range(240):
            show.update()
        show.draw(); pygame.image.save(g.screen, "dev/checks/out/alola_g5_dance.png")
        for _ in range(3000):
            if g.current_state is not show:
                break
            show.update()
    q = until(["PickListState"], 200)
    if type(q).__name__ != "PickListState":
        return ok, False, None
    q.pick(odd if answer_right else (odd + 1) % len(a)); settle(80)
    return ok, True, odd


ok, asked, odd = run_dance(False)
check(ok and asked, "talk to Kiawe: the dance plays, then the question")
check(not flags.get("al_wela_d1") and "Not quite" in heard(), "a wrong pick: watch again, nothing set")
ok, asked, odd = run_dance(True)
check(flags.get("al_wela_d1") and "Marowak, what are you doing" in heard(), "the right pick: on to Kiawe's Marowak")

print("4) Sophocles: the lights go out")
for n in (1, 2, 3):
    shown, q, opts, right = tr.lights_puzzle(n, random.Random(n))
    good = {1: opts[right] in shown and sum(o in shown for o in opts) == 1,
            2: opts[right] not in shown and sum(o in shown for o in opts) == 3,
            3: opts[right] == shown[-1]}[n]
    check(len(shown) == tr.LIGHTS_SHOWN[n] and len(set(opts)) == len(opts) and good, f"round {n}: {q.split(': ')[1]} ({len(shown)} shown)")
H = _tm["MOUNT_HOKULANI"]["rooms"]["trial_room"]
_s = next(c for o in H["people"] for c in (o if isinstance(o, list) else [o]) if isinstance(c, dict) and (c.get("event") or {}).get("stages"))
stg = _s["event"]["stages"]
check(not any("quiz" in s for s in stg) and [s.get("lights") for s in stg if s.get("lights")] == [1, 2, 3], "no maths in his trial either")
flags["al_steelium"] = True
for f in ("al_hoku_l1", "al_hoku_p1"):
    flags.pop(f, None)
shown, q, opts, right = tr.lights_puzzle(1, random.Random(11))
tr.RNG = random.Random(11)
_room_at = tuple(_tm["MOUNT_HOKULANI"]["rooms"]["trial_room"].get("start") or (6, 6))
st = town("MOUNT_HOKULANI", _room_at, room="trial_room")
talk(st, _s["text"])
show = until(["TrialShowState"], 200)
if type(show).__name__ == "TrialShowState":
    for _ in range(int(tr.FPS * 2.2)):
        show.update()
    show.draw(); pygame.image.save(g.screen, "dev/checks/out/alola_g5_lights.png")
    for _ in range(3000):
        if g.current_state is not show:
            break
        show.update()
qs = until(["PickListState"], 200)
check(type(qs).__name__ == "PickListState" and "Which Pokemon did you see" in str(qs.title), f"the screen, the dark, the question ({type(qs).__name__})")
if type(qs).__name__ == "PickListState":
    qs.pick(right); settle(80)
check(flags.get("al_hoku_l1") and "Pinger" in heard(), "the right Pokemon: the Pinger picks something up")

print("\n##### %d failures" % len(fails))
for f in fails:
    print("  - " + f)
