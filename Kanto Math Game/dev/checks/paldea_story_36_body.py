# Paldea's walked story, part 36 (12-10): D5 part A, Mochi Mayhem's start, from part 27's save - a side part like 28-35, it
# writes no save. The Mythical Pecha Berry (a parcel at the Academy once the Indigo Disk story is done and the Ace Tournament
# won); Peachy's stand in Mossui and Arven's call; the get-together at home (Kieran's letter); Mesagoza's south gate and the
# ride to Kitakami; Kieran's house; Carmine with purple eyes; the night in the Community Center (pd_mochi_night), the TV
# remote and Nemona gone; the Journal's Mochi Mayhem mission.
# Maps: dev/builders/town_maps/paldea.py ("D5 part A"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_36
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import time as _tm36
_t0 = [_tm36.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm36.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm36.time()


def room_tile(area, room):
    """The room's way in: the open tile just inside its door mat (or its first open tile)."""
    a = _tm[area]["rooms"][room]["art"]
    door = next(((x, y) for y, r in enumerate(a) for x, c in enumerate(r) if c in "v^<>"), None)
    if door and a[door[1] - 1][door[0]] == ".":
        return (door[0], door[1] - 1)
    return next((x, y) for y, r in enumerate(a) for x, c in enumerate(r) if c == ".")


MT, HALL_A, MZ = "MOSSUI_TOWN", "PALDEA_ACADEMY", "PALDEA_MESAGOZA"
for _f in [f for f in list(flags) if f.startswith("pd_mochi_")]:
    flags.pop(_f, None)
for _f in ("pd_kt_done", "beat_paldea_champion", "bb_league_champion", "pd_ud_done", "pd_kt_carmine2", "pd_kt_festival"):
    flags[_f] = True
flags.pop("pd_ace_won", None)
_JM = {m["id"]: m for m in g.loader.area_data["JOURNAL_MISSIONS"]}
STEP = {s["done"]: s for s in _JM["indigo_m3"]["steps"]}

print("125) the Mythical Pecha Berry: a parcel at the Academy, once the Indigo Disk story is done and the Ace Tournament won")


def parcel_shown():
    st = town(HALL_A, room_tile(HALL_A, "entrance"), room="entrance"); settle(20)
    return st, [k for k, o in st.people.items() for c in (o.get("any") or [o]) if isinstance(c, dict) and c.get("text") == "Delivery Worker"
                and st._shown(c) and "MYTHICAL_PECHA_BERRY" in str(c.get("event"))]


st, _sp = parcel_shown()
check(not _sp, "no parcel before the Ace Tournament's won")
flags["pd_ace_won"] = True
st, _sp = parcel_shown()
check(len(_sp) == 1, f"the Delivery Worker's parcel ({_sp})")
if _sp:
    st = town(HALL_A, beside(st, _sp[0]), room="entrance"); settle(20)
    check(talk(st, "Delivery Worker") and story.inventory.get("MYTHICAL_PECHA_BERRY") == 1 and flags.get("pd_mochi_berry"),
          f"a Mythical Pecha Berry {said[-2:]}")
lap("the parcel")

print("126) Peachy's stand: the ornament glints at the berry; Arven calls you home")
_p = tuple(STEP["pd_mochi_start"]["at"])
st = town(MT, beside(town(MT, _p), _p)); settle(30)
check(talk(st, "Peachy") and flags.get("pd_mochi_start") and "Cabo Poco" in heard(), f"Peachy's; Arven's call {said[-1:]}")
lap("Peachy's")

print("127) home: Arven, Penny and Nemona; Mum's letter from Kieran")
st = town("CABO_POCO", room_tile("CABO_POCO", "home"), room="home"); settle(500)
check(flags.get("pd_mochi_party") and "letter" in heard() and "south gate" in heard(), f"the get-together; Kieran's letter {said[-2:]}")
lap("home")

print("128) Mesagoza's south gate: everyone, then the ride to Kitakami")
_gt = tuple(STEP["pd_mochi_trip"]["at"])
st = town(MZ, beside(town(MZ, _gt), _gt)); settle(30)
check(talk(st, "Arven"), "Arven at the gate")
settle(400)
cur = g.current_state
check(flags.get("pd_mochi_trip") and getattr(cur, "area_key", None) == "KITAKAMI" and flags.get("pd_mochi_arrived"),
      f"off the bus on Kitakami Road ({getattr(cur, 'area_key', None)}) {said[-1:]}")
lap("the trip")

print("129) Kieran's house; how Nemona's battle went; Carmine, not herself")
_kh = tuple(STEP["pd_mochi_meet"]["at"])
st = town(MT, beside(town(MT, _kh), _kh)); settle(30)
check(talk(st, "Kieran's house") and flags.get("pd_mochi_meet") and "Battle me" in heard(), f"Nemona meets Kieran {said[-2:]}")
_k = tuple(STEP["pd_mochi_carmine"]["at"])
st = town(MT, beside(town(MT, _k), _k)); settle(30)
check(talk(st, "Kieran") and flags.get("pd_mochi_result"), f"Kieran: she won, just barely {said[-1:]}")
settle(500)
check(flags.get("pd_mochi_carmine") and "purple" in heard() and "chicken dance" in heard(), f"Carmine's purple eyes {said[-3:]}")
lap("Kieran's")

print("130) the night in the Community Center: the TV remote; Nemona gone")
from src.world import night_tint as _nt
st = town(MT, beside(town(MT, M_K := tuple(STEP["pd_mochi_carmine"]["at"])), M_K)); settle(10)
check(_nt.of_state(st) is None, "no night tint before the night")
st = town(MT, room_tile(MT, "center"), room="center"); settle(500)
check(flags.get("pd_mochi_night") and "remote" in heard(), f"night falls (pd_mochi_night); the hunt for the remote {said[-2:]}")
_nem = [k for k, o in st.people.items() for c in (o.get("any") or [o]) if isinstance(c, dict) and c.get("text") == "Nemona" and st._shown(c)]
check(len(_nem) == 1, "Nemona by the door, saying nothing")
_r = tuple(STEP["pd_mochi_remote"]["at"])
st = town(MT, beside(st, _r), room="center"); settle(30)
check(talk(st, "Potted plant") and flags.get("pd_mochi_remote") and "Where's Nemona" in heard(), f"the remote; Nemona gone {said[-2:]}")
st = town(MT, room_tile(MT, "center"), room="center"); settle(30)
_nem = [k for k, o in st.people.items() for c in (o.get("any") or [o]) if isinstance(c, dict) and c.get("text") == "Nemona" and st._shown(c)]
check(not _nem and flags.get("pd_mochi_night"), "Nemona's gone; still night")
check(_nt.of_state(st) is None, "no tint inside the Community Center")
st = town(MT, beside(town(MT, M_K), M_K)); settle(10)
check(_nt.of_state(st) is not None, f"Mossui at night: the night tint ({_nt.of_state(st)})")
lap("the night")

print("131) the Journal: Mochi Mayhem")
_m = _JM["indigo_m3"]
_a = _m["steps"][:6]   # (D5-A's six; D5-B and D5-C add the rest)
check(_m["condition"]["flag"] == "pd_mochi_berry" and [s["done"] for s in _a] == ["pd_mochi_start", "pd_mochi_party", "pd_mochi_trip",
      "pd_mochi_meet", "pd_mochi_carmine", "pd_mochi_remote"] and all(flags.get(s["done"]) for s in _a),
      f"D5-A's six steps, all done ({[s['done'] for s in _a if not flags.get(s['done'])]})")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
