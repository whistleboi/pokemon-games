# Paldea's rift (12-17, kanto_handoff/questions/PALDEA_RIFT.md idea 1, "The Other Professor"), from part 27's save - a side
# part, it writes no save. Batch 1: the mist on the Crystal Pool after The Indigo Disk, your Professor's book trade (and a save
# that traded in the Underdepths goes straight on), the other Professor and Arven, the way through both ways, the other Area
# Zero: its light, its Pokemon (the other version's seven, both sides), its three levels joined, its stations and lab shut.
# Maps: dev/builders/town_maps/paldea.py ("The rift"). Glue after harness_head.py:  bash dev/checks/run.sh paldea_rift
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
_gs_from = gs_load_save(27)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
exec(open("dev/checks/paldea_b8_lib.py", encoding="utf-8").read())
exec(open("dev/checks/paldea_b9_lib.py", encoding="utf-8").read())
from src.world import night_tint as _nt, version_pools as _vp, wild_tables as _wt, guide as _gd

IP = "INFERNAL_PASS"
OU, OL, OD = ("PALDEA_OTHER_AREA_ZERO_" + k for k in ("UPPER", "LOWER", "DEPTHS"))
SEVEN = {"SCARLET": {990, 991, 992, 993, 994, 995, 1006}, "VIOLET": {984, 985, 986, 987, 988, 989, 1005}}
PRO = {"SCARLET": ("Sada", "Turo", "SCARLET_BOOK"), "VIOLET": ("Turo", "Sada", "VIOLET_BOOK")}
for _f in [f for f in list(flags) if f.startswith(("pd_rift_", "pd_ud_book"))]:
    flags.pop(_f, None)
for _f in ("pd_kt_done", "beat_paldea_champion", "bb_league_champion", "pd_ud_terapagos", "pd_ud_rested"):
    flags[_f] = True
flags.pop("pd_ud_done", None); flags.pop("pd_mochi_night", None)
_ver0 = flags.get("paldea_version")
NEAR = (193, 139)
_JM = {m["id"]: m for m in g.loader.area_data["JOURNAL_MISSIONS"]}


def air(area, at, room=None):
    """The live camera's light there (asked of night_tint as the maps do)."""
    st = town(area, at, room=room); settle(5)
    cam = _nt.dress(st, {"target": (at[0] + 0.5, 0.0, at[1] + 0.5), "clip": (0.25, 200.0)})
    return cam


def mist(area, at):
    """Where a rift stands drawn there, on the route's own state (town() walks a route as a town, which draws none)."""
    from src.states.overworld import PlayState
    from src.world import hisui_distortion_fx as _fx
    g.arrive_floor = (area, 0, list(at)); story.current_area_key = area
    g.change_state(PlayState(g)); settle(5)
    return [(x, y) for x, y, r in _fx._spots(g.current_state)]


print("1) before The Indigo Disk is over: no mist, nobody")
check(not mist(IP, NEAR) and "haze" not in air(IP, NEAR), f"no mist yet {mist(IP, NEAR)}")
flags["pd_ud_done"] = flags["pd_mochi_night"] = True
check(not mist(IP, NEAR) and not flags.get("pd_rift_met"), "nor in Mochi Mayhem's night")
flags.pop("pd_mochi_night", None)

for _v in ("SCARLET", "VIOLET"):
    _own, _oth, _bk = PRO[_v]
    flags["paldea_version"] = _v
    for _f in ("pd_ud_book_swap", "pd_rift_met", "pd_rift_in"):
        flags.pop(_f, None)
    story.inventory["BRIARS_BOOK"] = 1
    story.inventory[_bk] = 0
    print(f"2) {_v}: the book trade, then the other Professor and Arven")
    act = [m["id"] for m in story.get_active_missions()]
    check("rift_m1" in act, f"the Journal has it {[a for a in act if 'rift' in a]}")
    said.clear(); st = town(IP, NEAR); settle(1600)
    h = heard()
    check(flags.get("pd_ud_book_swap") and story.inventory.get(_bk) == 1 and not story.inventory.get("BRIARS_BOOK")
          and f"I'm {_own}" in h, f"Professor {_own} trades the {_bk} {said[:3]}")
    check(flags.get("pd_rift_met") and f"I'm {_oth}" in h and "Arven:" in h, f"Professor {_oth} and Arven {said[-2:]}")
    print(f"3) {_v}: through the mist and back")
    _m = mist(IP, NEAR); st = town(IP, NEAR); settle(30)
    k = spot_of(st, "The mist")
    check(k is not None and _m == [k], f"the rift stands at the mist {k} {_m}")
    said.clear(); st._talk(k); settle(1500)
    cur = g.current_state
    check(getattr(cur, "area_key", None) == OU and flags.get("pd_rift_in"), f"out in the other Area Zero {getattr(cur, 'area_key', None)} {said[-2:]}")
    check("rift_m1" not in [m["id"] for m in story.get_active_missions()], "the mission is done")
    _at = cur.run.player if getattr(cur, "run", None) else None
    cam = air(OU, _at or (187, 82))
    check("haze" in cam and cam.get("night") and (cam["night"][2] > 1) == (_v == "SCARLET"), f"its own light {cam.get('night')}")
    cam = air(OD, open_tile(OD))
    check("fog" in cam and cam.get("night"), f"and in the Depths {cam.get('fog')}")
    check("haze" not in air("PALDEA_AREA_ZERO_UPPER", (187, 82)), "our own Area Zero as it was")
    st = town(OU, _at or (187, 82)); settle(30)
    k = spot_of(st, "The mist")
    st._talk(k); settle(500)
    check(getattr(g.current_state, "area_key", None) == IP, f"and home again {getattr(g.current_state, 'area_key', None)}")
    print(f"4) {_v}: who lives there")
    got = {}
    for a in (OU, OL, OD):
        ad = g.loader.area_data["STORY_PROGRESSION"][a]
        pool = g.loader.area_data[_vp.pool_name(story, ad, ad["wild_pool_percentages"])]
        t = sum(pool.values())
        for p, w in pool.items():
            if int(p) in SEVEN["SCARLET"] | SEVEN["VIOLET"]:
                got[int(p)] = max(got.get(int(p), 0), w / t)
    check(set(got) == SEVEN[_v], f"the seven of the other version, none of your own {sorted(got)}")
    check(min(got.values()) > 0.04, f"none of them rare { {k: round(v, 3) for k, v in got.items()} }")

print("5) a save that traded in the Underdepths; one that never had the book")
for _sw, _hb in ((True, 0), (False, 0)):
    flags.pop("pd_rift_met", None); flags.pop("pd_ud_book_swap", None)
    if _sw:
        flags["pd_ud_book_swap"] = True
    story.inventory["BRIARS_BOOK"] = _hb
    said.clear(); st = town(IP, NEAR); settle(1200)
    check(flags.get("pd_rift_met") and "Briar? I know" not in heard(), f"straight on to the other Professor {said[:2]}")

print("6) the three levels join up; stations and lab shut")
for a in (OU, OL, OD):
    m, o = _tm[a], _tm[a.replace("OTHER_", "")]
    check(set(m["exits"].values()) <= {OU, OL, OD, "PALDEA_OTHER_ZERO_LAB"} and (not m.get("scenes") or m["scenes"] != o.get("scenes")), f"{a}: its ways stay in its own crater {m['exits']}")
    for t, to in m["edge_to"].items():
        x, y = map(int, t.split(","))
        b = _tm[m["exits"][m["art"][y][x]]]
        if b["art"][to[1]][to[0]] not in b["exits"]:
            check(False, f"{a} {t}: lands on {b['art'][to[1]][to[0]]!r}")
    txt = [c.get("text") for o2 in m["people"] for c in _opts(o2) if isinstance(c, dict)]
    check(not any("Tera" in str(t) for t in txt), f"{a}: nobody of ours left on it {sorted(set(map(str, txt)))}")
shut = [tuple(t) for a in (OU, OL, OD) for b in _tm[a].get("barred") or [] for t in b["tiles"]]
check(len(shut) == 5, f"four stations and the lab shut {shut}")

print("7) the four stations: the code, the notes, the locks in turn, what stands at three of the doors")
STN = {1: (OU, (14, 7)), 2: (OL, (23, 7)), 3: (OL, (23, 7)), 4: (OD, (15, 7))}
GUARD = {"SCARLET": {2: (1010, 82), 3: (1022, 83), 4: (1023, 84)}, "VIOLET": {2: (1009, 82), 3: (1020, 83), 4: (1021, 84)}}
B2 = ["pd_rift_codes"] + ["pd_rift_lock%d" % n for n in (1, 2, 3, 4)] + ["pd_rift_guard%d" % n for n in (2, 3, 4)]


def shown(st, label):
    return [k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == label and st._shown(c)]


def door_shut(st, n):
    """The station's door bars the way."""
    t = next(b for b in _tm[STN[n][0]]["barred"] if "No. %d." % n in str(b["lines"]))
    return not story._boss_variant_met(t["until"]["condition"])


for _v in ("SCARLET", "VIOLET"):
    flags["paldea_version"] = _v
    _oth = PRO[_v][1]
    for _f in B2:
        flags.pop(_f, None); flags.pop("legend_rematch_" + _f, None)
    flags["pd_rift_met"] = flags["pd_rift_in"] = True
    check([door_shut(None, n) for n in (1, 2, 3, 4)] == [True] * 4, f"{_v}: all four shut without a code")
    st = town(OU, (188, 88)); settle(20)   # (a save that came through before batch 2: the Professor hands the code over)
    k = spot_of(st, "Professor " + _oth); said.clear(); st._talk(k); settle(150)
    check(flags.get("pd_rift_codes") and not door_shut(None, 1) and door_shut(None, 2), f"{_v}: No. 1's code {said[-1:]}")
    for n in (1, 2, 3, 4):
        area, at = STN[n]
        if n > 1:
            pid, lv = GUARD[_v][n]
            check(door_shut(None, n), f"{_v}: No. {n}'s door shut while something stands there")
            st = town(area, open_tile(area)); settle(20)
            k = next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and st._shown(c)
                      and ((c.get("event") or {}).get("legend") or {}).get("id") == pid), None)
            st = town(area, beside(st, k)); said.clear(); st._talk(k)
            cur = until(("WildBattleState",), 600); _o = getattr(cur, "opponent_pokemon", None)
            check(type(cur).__name__ == "WildBattleState" and _o and (int(_o.id), int(_o.level)) == (pid, lv), f"{_v}: No. {n}: {_o and (_o.name, _o.level)} {(pid, lv)}")
            if type(cur).__name__ == "WildBattleState":
                cur._record_boss_win(); cur.player_won = True; cur.exit_battle(); settle(300)   # (beaten, not caught)
            check(flags.get("pd_rift_guard%d" % n) and not door_shut(None, n), f"{_v}: beaten, the door opens")
            st = town(area, open_tile(area))
            _back = lambda: bool([1 for o in town(area, open_tile(area)).people.values() for c in _opts(o) if isinstance(c, dict)
                                  and ((c.get("event") or {}).get("legend") or {}).get("id") == pid and g.current_state._shown(c)])
            _now = _back(); _rk = "legend_rematch_pd_rift_guard%d" % n
            flags[_rk] = int(flags.get(_rk) or 0) - 1
            check(not _now and _back(), f"{_v}: not caught: gone today, back after a rest")
            flags.pop(_rk, None)
        st = town(area, at, room="station%d" % n); settle(20)
        notes = shown(st, "Note")
        for k in notes:
            said.clear(); st._talk(k); settle(120)
        check(len(notes) == 2, f"{_v}: No. {n}: two notes on the desk {said[-1:]}")
        st = town(area, at, room="station%d" % n); settle(20)
        said.clear(); st._talk(spot_of(st, "Terminal")); settle(1500)
        check(flags.get("pd_rift_lock%d" % n) and "Arven:" in heard() and f"Professor {_oth}:" in heard(), f"{_v}: lock {n} open, the two of them there {said[-1:]}")
        st = town(area, at, room="station%d" % n); settle(20)
        check(shown(st, "Professor " + _oth) and shown(st, "Arven"), f"{_v}: they wait there for the next one")
    check("rift_m2" not in [m["id"] for m in story.get_active_missions()], "the Journal's Four Locks done")
_w = [o for o in _tm[OD]["rooms"]["station4"]["people"] for c in _opts(o) if c.get("text") == "Warp panel" for o in [c]][0]["event"]["travel_choices"]
check([c["text"] for c in _w] == ["The mist", "Research Station No. 1", "Research Station No. 2", "Research Station No. 3"], "the warp panel: the mist and the other stations")

print("8) the other Zero Lab: the hall, the guard, the machine, their dragon, the goodbye")
OLB = "PALDEA_OTHER_ZERO_LAB"
B3 = ["pd_rift_" + k for k in ("lab", "face", "guard", "quiet", "done")]
check(_tm[OD]["exits"].get("l") == OLB and set(_tm[OLB]["exits"].values()) == {OD, "ROOM:deep"}, f"the lab's door and back {_tm[OLB]['exits']}")
_door = next(b for b in _tm[OD]["barred"] if "Zero Lab" in str(b["lines"]))


def _has(pid):
    return any(p and int(p.id) == pid for p in story.player_team) or f'"{pid}"' in json.dumps(sorted({str(getattr(p, "id", p.get("id") if isinstance(p, dict) else "")) for p in _boxed()}))


def _boxed():
    out = []
    def go(o, d=0):
        if d > 5:
            return
        if isinstance(o, dict) and "id" in o and "level" in o:
            out.append(o)
        elif isinstance(o, dict):
            [go(v, d + 1) for v in o.values()]
        elif isinstance(o, (list, tuple)):
            [go(v, d + 1) for v in o]
        elif hasattr(o, "id") and hasattr(o, "level"):
            out.append(o)
    go(getattr(story, "pc_storage", None)); go(getattr(story, "storage", None)); go(g.data.data)
    return out


for _v in ("SCARLET", "VIOLET"):
    flags["paldea_version"] = _v
    _oth, _tid = PRO[_v][1], {"SCARLET": 1008, "VIOLET": 1007}[_v]
    for _f in B3 + ["pd_rift_lock4"]:
        flags.pop(_f, None)
    check(not story._boss_variant_met(_door["until"]["condition"]), f"{_v}: the lab shut until the last lock")
    flags["pd_rift_lock4"] = True
    check("rift_m3" in [m["id"] for m in story.get_active_missions()], f"{_v}: the Journal's The Quiet Machine")
    said.clear(); st = town(OLB, (15, 34)); settle(1000)
    check(flags.get("pd_rift_lab") and f"Professor {_oth}:" in heard() and "Arven:" in heard(), f"{_v}: the two of them in the hall {said[-1:]}")
    said.clear(); st = town(OLB, (50, 24), room="deep"); settle(1200)
    check(flags.get("pd_rift_face") and "YOU BUILT ME TO KEEP YOU OUT" in heard(), f"{_v}: the guard {said[-1:]}")
    st = town(OLB, (50, 32), room="deep"); settle(20)
    k = spot_of(st, "The guard"); said.clear(); st._talk(k)
    _team = {"SCARLET": [990, 992, 993, 995, 994, 1006], "VIOLET": [984, 986, 988, 989, 987, 1005]}[_v]
    heal(); fight(list(zip(_team, (86, 86, 86, 87, 87, 88))), f"{_v}: the Protection System, that time's own")
    settle(2600)
    check(flags.get("pd_rift_quiet") and "NAME: ARVEN" in heard() and "Big button pressed" in heard(), f"{_v}: Arven's hand stops it {said[-1:]}")
    check(_has(_tid), f"{_v}: {_tid} came away with you")
    for _ in range(40):
        if flags.get("pd_rift_done"):
            break
        settle(60)
    check(getattr(g.current_state, "area_key", None) == IP and flags.get("pd_rift_done") and "all in the pickles" in heard(), f"{_v}: goodbye at the pool {said[-1:]}")
    check("rift_m3" not in [m["id"] for m in story.get_active_missions()], f"{_v}: the Journal's page done")
    check(mist(IP, NEAR) and shown(town(OU, (188, 88)), "Professor " + _oth) and shown(town(OLB, (16, 14)), "Professor " + _oth),
          f"{_v}: the mist stays, and the Professor is about")
flags["paldea_version"] = _ver0
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
