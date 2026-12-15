# Paldea's walked story, part 34 (12-10): D4 part C, The Indigo Disk's expedition, from part 27's save - a side part like
# 28-33, it writes no save. After Kieran: Briar's briefing in Classroom 1-4 (Geeta's Indigo Disk), the flight with Briar,
# Carmine and Kieran from the Entrance Hall to the Zero Lab's door, the console, the lab's lift going on down, the
# Professor's notes, and the five Stellar Pokemon by the crystal clusters (Glimmora, Noivern, Sandy Shocks / Iron Thorns,
# Garchomp, Garganacl - none caught), each clearing its cluster. (The chamber and Terapagos: D4-D.)
# Maps: dev/builders/town_maps/paldea.py ("D4 part C"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_34
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
import json
import time as _tm34
_t0 = [_tm34.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm34.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm34.time()


PLAZA, ZD, LAB, UU, UL, UC = ("TERARIUM_CENTRAL_PLAZA", "PALDEA_AREA_ZERO_DEPTHS", "PALDEA_ZERO_LAB", "UNDERDEPTHS_UPPER",
                              "UNDERDEPTHS_LOWER", "UNDERDEPTHS_CHAMBER")
for _f in [f for f in list(flags) if f.startswith("pd_ud_")]:
    flags.pop(_f, None)
for _f in ("pd_kt_done", "beat_paldea_champion", "pd_bb_flown", "pd_bb_registered", "bb_league_champion", "pd_zero_lab_open",
           "pd_zero_lab_talk"):
    flags[_f] = True
VIOLET = flags.get("paldea_version") == "VIOLET"
_MIS = next(m for m in g.loader.area_data["JOURNAL_MISSIONS"] if m["id"] == "indigo_m1")
STEP = {s["done"]: s for s in _MIS["steps"]}


def stellar_at(flag):
    s = STEP[flag]
    return s["area"], tuple(s["at"])


print("117) after Kieran: Briar's briefing in Classroom 1-4, and Geeta's Indigo Disk")
_c14 = _tm[PLAZA]["rooms"]["class_1"]
st = town(PLAZA, tuple(_c14["landings"][0]), room="class_1"); settle(500)
check(flags.get("pd_ud_brief") and "Indigo Disk" in heard() and "Terapagos" in heard(),
      f"Briar, Kieran, Carmine, Geeta and Rika: the treasure of Area Zero, the Indigo Disk {said[-2:]}")
check(_MIS["condition"]["flag"] == "bb_league_champion" and _MIS["completed_flag"] == "pd_ud_gem_d",
      "the Journal's 'The Hidden Treasure' opens after Kieran, done when the way to the chamber is clear")
lap("the briefing")

print("118) the Entrance Hall: the flight to the Great Crater, by the Zero Lab's door")
_ex = tuple(STEP["pd_ud_trip"]["at"])
st = town(PLAZA, beside(town(PLAZA, _ex, room="entrance"), _ex), room="entrance"); settle(30)
check(talk(st, "Briar"), f"Briar in the Entrance Hall {said[-1:]}")
settle(300)
cur = g.current_state
check(flags.get("pd_ud_trip") and getattr(cur, "area_key", None) == ZD, f"down in the Great Crater ({getattr(cur, 'area_key', None)}) {said[-1:]}")
_door = tiles_of(ZD, "l")[0]
st = town(ZD, beside(town(ZD, open_tile(ZD)), (_door[0], _door[1] + 3))); settle(30)
check(_door in st.barred, f"the lab's door shut while the expedition's on {_door}")
_con = tuple(STEP["pd_ud_lab"]["at"])
st = town(ZD, beside(st, _con)); settle(30)
check(talk(st, "Control console") and flags.get("pd_ud_lab") and "Indigo Disk" in heard(), f"the console takes the disk {said[-1:]}")
st = town(ZD, beside(st, _door)); settle(30)
check(_door not in st.barred, "the door opens")
lap("the trip")

print("119) the Zero Lab: the second lift goes on down; under Area Zero, the Professor's notes")
_lift = tuple(STEP["pd_ud_open"]["at"])
st = town(LAB, beside(town(LAB, open_tile(LAB)), _lift)); settle(400)
check(flags.get("pd_ud_open") and "lift" in heard().lower(), f"Briar, Carmine and Kieran by the lift {said[-2:]}")
st = town(LAB, beside(g.current_state if hasattr(g.current_state, "_open") else town(LAB, open_tile(LAB)), _lift)); settle(30)
check(_lift not in st.barred, "the lift opens")
_start = tuple(_tm[LAB]["edge_to"]["%d,%d" % _lift])
st = town(UU, _start); settle(300)
check(flags.get("pd_ud_notes") and "Stellar" in heard(), f"the Professor's notes: Terapagos and the Stellar type {said[:1]}")
lap("the lab")

print("120) the five Stellar Pokemon: each beaten clears its cluster; none can be caught")
WANT = [("pd_ud_gem_a", "Glimmora", 970, 78), ("pd_ud_gem_b", "Noivern", 715, 78),
        ("pd_ud_gem_c", "Iron Thorns" if VIOLET else "Sandy Shocks", 995 if VIOLET else 989, 79),
        ("pd_ud_gem_e", "Garchomp", 445, 80), ("pd_ud_gem_d", "Garganacl", 934, 80)]
_c = STEP["pd_ud_gem_c"]
_cn = {c.get("text"): c.get("condition") for p in _tm[_c["area"]]["people"] for c in _opts(p.get("opt") if isinstance(p, dict) and "opt" in p else p)
       if isinstance(c, dict) and c.get("text") in ("Sandy Shocks", "Iron Thorns")}
check(set(_cn) == {"Sandy Shocks", "Iron Thorns"} and all(any("world:paldea_story:" in str(x) for x in v) for v in _cn.values()),
      f"the crystal ramp: Sandy Shocks in Scarlet, Iron Thorns in Violet {sorted(_cn)}")
for flag, name, pid, lv in WANT:
    k, at = (STEP[flag]["area"], tuple(STEP[flag]["at"])) if flag in STEP else next(
        (kk, t) for kk in (UU, UL) for t, o in town(kk, open_tile(kk)).people.items() for c in _opts(o)
        if isinstance(c, dict) and c.get("text") == name)
    st = town(k, beside(town(k, at), at)); settle(30)
    _bars = {tuple(t) for b in _tm[k].get("barred") or [] if b["until"].get("condition") == [flag] for t in b["tiles"]}
    _shut = all(t in st.barred for t in _bars)
    _ev = next((c for o in [st.people.get(at)] if o for c in _opts(o) if isinstance(c, dict) and c.get("text") == name and st._shown(c)), None)
    _bt = (_ev or {}).get("event", {}).get("battle") or {}
    check(_ev and _bt.get("no_catch") and _bt.get("tera") == ["STELLAR"] and _bars and _shut,
          f"{name} by its cluster ({k} {at}), Stellar, can't be caught; {len(_bars)} crystal tiles barred")
    talk(st, name)
    cur = until(BATTLES, 900)
    b = cur
    for _ in range(3):
        if type(b).__name__ == "TrainerIntroState" and getattr(b, "next_state", None) is not None:
            b = b.next_state
    foe = (getattr(b, "opponent_team", None) or [None])[0]
    _ok = type(cur).__name__ in BATTLES and team_of(cur) == [(pid, lv)]
    _types = list(getattr(foe, "types", None) or [])
    if foe is not None and hasattr(b, "terastallize"):
        b.terastallize(foe)
    check(_ok and foe is not None and getattr(foe, "_stellar", False) and list(foe.types or []) == _types,
          f"Stellar {name}: {[(pid, lv)]} ({type(cur).__name__} {team_of(cur)}), Terastallized Stellar keeping {_types}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve()
    st = town(k, beside(town(k, at), at)); settle(30)
    check(flags.get(flag) and not any(t in st.barred for t in _bars), f"{name} beaten: its crystal cluster gone {said[-1:]}")
lap("the Stellar Pokemon")
_pd = tiles_of(UL, next(c for c, v in _tm[UL]["exits"].items() if v == UC))[0]
st = town(UL, beside(town(UL, open_tile(UL)), _pd)); settle(30)
check(_pd not in st.barred, f"the passage to the crystal chamber open {_pd}")
check(all(flags.get(s["done"]) for s in _MIS["steps"]), "every step of the Journal's expedition done")
lap("the passage")
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
