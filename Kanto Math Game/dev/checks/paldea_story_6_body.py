# Paldea's walked story, part 6 (12-07): batch 5 - Cascarrafa, Porto Marinada, the Navi base, the Asado Desert, West
# Province Area Two and Tagtree Thicket - the maps walked, Kofu's test and Kofu. From part 5's save; part 7 goes on.
# Maps: dev/builders/town_maps/paldea.py (Batch 5, paldea-2's cut); events src/world/story_events.py.
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_6
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
from collections import deque
import time as _tm6
_t0 = [_tm6.time()]


def lap(name):
    if not GS_MAKING:
        print(f"   ({name}: {_tm6.time() - _t0[0]:.0f} s)", flush=True)
    _t0[0] = _tm6.time()


_gs_from = gs_load_save(5)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
B5 = ["PALDEA_CASCARRAFA", "PALDEA_PORTO_MARINADA", "PALDEA_NAVI_BASE", "PALDEA_ASADO_DESERT", "PALDEA_WEST_TWO", "PALDEA_TAGTREE"]


def exit_tiles(area):
    """Each way out of a map: its edge mark in the art -> the tiles that carry it."""
    got = {}
    for y, row in enumerate(_tm[area]["art"]):
        for x, ch in enumerate(row):
            if ch in _tm[area]["exits"]:
                got.setdefault(ch, []).append((x, y))
    return got


def walk_from(st, start):
    """Every tile you can walk to from start (rides not taken)."""
    ppl = st._people()   # (once, not per tile: Checks 12-09)
    seen, q = {start}, deque([start])
    while q:
        t = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (t[0] + dx, t[1] + dy)
            if n not in seen and st._open(n, ppl):
                seen.add(n)
                q.append(n)
    return seen


print("32) batch 5's maps: each loads, and every way out is walked to from the first")
for area in B5:
    check(area in _tm, f"{area} built")
    if area not in _tm:
        continue
    ex = exit_tiles(area)
    first = next(iter(ex))
    ins = [(x, y) for (x, y) in ex[first]]
    st = town(area, ins[0])
    check(type(st).__name__ in ("CityState", "WalkTownState") and st.area_key == area, f"{area} loads ({type(st).__name__})")
    near = set()
    for (x, y) in ins:
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            if st._open((x + dx, y + dy)):
                near.add((x + dx, y + dy))
    seen = set()
    for t in near:
        if t not in seen:
            seen |= walk_from(st, t)
    for ch, tiles in ex.items():
        if ch in (_tm[area].get("surf_exits") or ()):   # (12-09, Batch 11: a way out to the sea is swum - paldea_story_19)
            continue
        hit = any((x + dx, y + dy) in seen for (x, y) in tiles for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        check(hit, f"{area}: from '{first}' ({_tm[area]['exits'][first]}) you walk to '{ch}' ({_tm[area]['exits'][ch]})")
    shot("p25_" + area.lower())

CA, PM, NB, AD = "PALDEA_CASCARRAFA", "PALDEA_PORTO_MARINADA", "PALDEA_NAVI_BASE", "PALDEA_ASADO_DESERT"
_GEO = json.load(open("dev/builders/town_maps/paldea_geo.json", encoding="utf-8"))


def w5(key, x, n):   # (Scarlet's world metres -> the map's tile, as the builder's _w5)
    ox, on = _GEO[key]["origin"]
    return int((x - ox) / 2), int((on - n) / 2)


def spot_of(st, label):
    """Where someone stands on the map (shown now or not)."""
    return next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == label), None)


def beside(st, at):
    return next(((at[0] + dx, at[1] + dy) for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1), (0, 2), (2, 0))
                 if st._open((at[0] + dx, at[1] + dy))), at)


def bid(v, n=200):
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ == "PickListState":
            said.clear(); st.pick(v); settle(80)
            return True
        settle(1)
    return False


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


lap("maps")
print("33) Kofu's Gym Test: his wallet to Porto Marinada, Hugo, the auction")
heal()
t = town(CA, (8, 10), room="gym"); settle(60)
check(talk(t, "Receptionist") and flags.get("pd_kofu_wallet") and "wallet" in heard().lower(), f"the lobby: Kofu's wallet {said[:2]}")
t = town(PM, w5("PORTO_MARINADA", 473, 3062)); settle(60)
k = spot_of(t, "Kofu")
t = town(PM, beside(t, k)); settle(60)
check(k is not None and talk(t, "Kofu"), f"Kofu at the market ({k}) {said[:1]}")
battle([(419, 28), (692, 28)])
t = g.current_state
check(flags.get("pd_kofu_hugo"), f"beat Gym Trainer Hugo {said[-1:]}")
a = next((k_ for k_, o in t.people.items() for c in _opts(o) if isinstance(c, dict)
          and (c.get("event") or {}).get("auction")), None)   # (G5 12-14: the story's stall - two more auctioneers beside it)
t = town(PM, beside(t, a)); settle(60)
money0 = story.money
said.clear(); t._talk(a); settle(80)
check(a is not None, f"the auctioneer ({a}) {said[:1]}")
_bids, _rival = [], []   # (Scarlet's auction table, F10: from $10,000 by $5,000 or $10,000; two bidders, budgets $25,000 and $40,000)
for _ in range(12):
    if flags.get("pd_kofu_auction"):
        break
    _pl = until(("PickListState",), 300)
    _row = [v for _l, v in getattr(_pl, "choices", [])]
    if not _row or not bid(_row[0]):
        break
    _bids.append(_row)
    _rival += [int(s.rsplit("$", 1)[1].strip("!").replace(",", "")) for s in said if s.startswith(("Woman: $", "Gentleman: $"))]
check(flags.get("pd_kofu_auction") and _bids[:1] == [[10000]] and len(_bids) >= 3, f"the wakame sold to you, bid by bid {_bids} {said[-3:]}")
_rival = list(dict.fromkeys(_rival))   # (a line stays up for several frames)
check(_rival and max(_rival) <= 40000 and all(b - a[0] in (5000, 10000) for a, b in zip(_bids, _rival)), f"the bidders raise by the steps, to their budgets {_rival}")
check(all(v <= 50000 for r in _bids for v in r) and story.money - money0 == 50000 - _bids[-1][0] > 0, f"you keep the change ({story.money - money0})")
from src.world import paldea_story as _ps6
_au = next(c["event"]["auction"] for o in _tm[PM]["people"] for c in _opts(o) if isinstance(c, dict) and (c.get("event") or {}).get("auction"))
check(_ps6.rival_bid(_au, 40000) is None and all(_ps6.rival_bid(_au, 25000)[0] == "Gentleman" for _ in range(20)), "nobody tops $40,000; past $20,000 only the richer one bids")
t = g.current_state
t = town(PM, beside(t, k)); settle(60)
check(talk(t, "Kofu") and flags.get("pd_kofu_test"), f"Kofu: back to Cascarrafa {said[:1]}")
shot("p26_auction")

lap("Kofu's test")
print("34) Kofu on Cascarrafa's court")
heal()
t = town(CA, w5("CASCARRAFA", 1465, 2913)); settle(60)
k = spot_of(t, "Kofu")
t = town(CA, beside(t, k)); settle(60)
talk(t, "Kofu")
cur = battle([(976, 29), (961, 29), (740, 30)])
check(flags.get("pd_kofu") and "WATER" in [str(b).upper() for b in (story.badges.get("PALDEA") or [])],
      f"the Water Badge ({story.badges.get('PALDEA')})")
check(story.inventory.get("TM022"), "TM022 Chilling Water")
shot("p27_kofu")

lap("Kofu")
gs_write_save(6)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
