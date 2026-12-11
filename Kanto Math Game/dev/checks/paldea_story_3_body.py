# Paldea's walked story, part 3 (12-07): batch 2 - Cortondo in Area Two: Katy's Gym Test, the olive roll (a crate you
# push a tile at a time, its picture the olive; Jordan 12-07 "walkable push puzzle"): signed up at the Gym lobby, onto the
# course by the staff's pad, the olive pushed into the goal basket, the course's two Gym Trainers, the staff's reset, then
# Katy on her court (Tera Bug Teddiursa) for the Bug Badge and TM021. From part 2's save (Violet, Quaxly).
# Maps: dev/builders/town_maps/paldea.py (Katy's Gym Test); events src/world/story_events.py (paldea_katy).
# Glue after harness_head.py:  bash dev/checks/run.sh paldea_story_3
exec(open("dev/checks/paldea_story_lib.py", encoding="utf-8").read())
import os as _os
from src.dungeon import core as _core
_gs_from = gs_load_save(2)
if not GS_MAKING:
    print("== " + _gs_from, flush=True)
AT = "PALDEA_AREA_TWO"


def battle(want, n=900):
    cur = until(BATTLES, n)
    check(type(cur).__name__ in BATTLES and team_of(cur) == want, f"battle {want} ({type(cur).__name__} {team_of(cur)}) {said[-2:]}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    settle(300)
    return cur


def meet_walked(st, text):
    """Walk into whoever is called text on this walked map's floor (from an open tile beside them)."""
    f = st.run.floor
    f.movers = [m for m in f.movers if m.kind != "wild"]
    m = next((m for m in f.movers if m.kind in ("figure", "trainer") and isinstance(m.payload, dict) and m.payload.get("text") == text), None)
    if m is None:
        return False
    for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        b = (m.x + dx, m.y + dy)
        if f.walkable(*b) and f.mover_at(*b) is None and b not in f.exits:
            said.clear()
            st.run.player = b; st.anim = 0; st.walk_goal = None
            st.step(-dx, -dy)
            settle(120)
            return True
    return False


def wait_still(st, n=120):
    for _ in range(n):
        if not getattr(st, "anim", 0) and not getattr(st, "_ride", None):
            return
        settle(1)


def solve_olive(st):
    """The pushes [(olive, (dx, dy))] that take the olive into the goal basket, by the engine's own tiles."""
    from collections import deque
    f = st.run.floor
    goal = {tuple(sw["on"]) for sw in st._here_art()["box_switches"]}

    def solid(t):
        if not (0 <= t[0] < f.w and 0 <= t[1] < f.h):
            return True
        return f.tile(*t) != _core.FLOOR or f.mover_at(*t) is not None or (t in f.decor and not str(f.decor[t]).startswith("box:"))

    def reach(p, b):
        seen, todo = {p}, [p]
        while todo:
            c = todo.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0] + dx, c[1] + dy)
                if n not in seen and n != b and not solid(n):
                    seen.add(n); todo.append(n)
        return seen
    b0 = st._box_spots()[0]
    q, seen = deque([(tuple(st.run.player), b0, [])]), set()
    while q:
        p, b, path = q.popleft()
        r = reach(p, b)
        k = (min(r), b)
        if k in seen:
            continue
        seen.add(k)
        if b in goal:
            return path
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            to = (b[0] + d[0], b[1] + d[1])
            if (b[0] - d[0], b[1] - d[1]) in r and not solid(to) and to not in f.exits:
                q.append((b, to, path + [(b, d)]))
    return None


def push(st, b, d):
    for _try in range(5):
        st = g.current_state
        wait_still(st)
        st.run.player = (b[0] - d[0], b[1] - d[1]); st.anim = 0; st.walk_goal = None
        st.step(*d)
        settle(20)
        wait_still(g.current_state)
        if tuple(g.current_state.run.player) == tuple(b):
            return True
    return False


print("16) Cortondo: the olive course on the map")
m = _tm.get(AT) or {}
check(m.get("boxes") == [[110, 270]] and m.get("box_look") == "img:tiles/paldea/olive.png"
      and _os.path.exists("assets/graphics/tiles/paldea/olive.png"), "the giant olive at the start, drawn as Scarlet's olive")
check(len(m.get("box_switches") or []) == 24 and all(s["flag"] == "pd_olive_goal" and s.get("gone") for s in m["box_switches"]),
      "the goal basket: 24 tiles, the olive drops in")
check(len([w for w in m.get("warps") or [] if w.get("kind") == "lift"]) == 2, "the staff's pads: onto the course and off it")
check(any(b.get("until", {}).get("flag_condition") == "pd_katy_signup" for b in m.get("barred") or []), "the pad's shut till you sign up")

print("17) Katy before the test; signing up at the Gym lobby")
t = walked(AT, (110, 277)); settle(200)
check(type(t).__name__ in ("DungeonState", "PlayState") and hasattr(t, "_box_spots"), f"Area Two walks ({type(t).__name__})")
check(tuple(t._box_spots()[0]) == (110, 270) and str(t.run.floor.decor.get((110, 270), "")).startswith("box:"), "the olive stands at the start")
check(meet_walked(t, "Katy") and not flags.get("pd_katy") and "Gym Test" in heard(), f"Katy: try my Gym Test first {said[:1]}")
check(meet_walked(t, "Gym Staff") and "Sign up" in heard() and not flags.get("pd_katy_signup"), f"the staff: sign up first {said[:1]}")
_gym = next(i for i in range(t.run.n_floors) if any(isinstance(mv.payload, dict) and mv.payload.get("text") == "Receptionist"
                                                    for mv in t.run.made(i).movers))
t.run.enter_floor(_gym); settle(10)
check(meet_walked(t, "Receptionist") and flags.get("pd_katy_signup"), f"signed up at the lobby {said[:1]}")
shot("p13_cortondo_gym")

print("18) onto the course: the olive into the goal basket")
t = walked(AT, (110, 277)); settle(200)
pad = tuple(next(w for w in m["warps"] if w.get("lines"))["at"])
land = tuple(next(w for w in m["warps"] if w.get("lines"))["to"])
t.run.player = (pad[0] - 1, pad[1]); t.anim = 0
t.step(1, 0); settle(60); wait_still(t); settle(30)
check(tuple(t.run.player) == land, f"the pad lifts you onto the course ({tuple(t.run.player)} -> {land})")
path = solve_olive(t)
check(path is not None and len(path) >= 10, f"a way to push the olive into the basket ({len(path or [])} pushes)")
ok = True
for b, d in (path or [])[:-1]:
    ok = push(t, b, d) and ok
check(ok, "each push rolls the olive one tile on")
t = g.current_state
if path:
    b, d = path[-1]
    t.run.player = (b[0] - d[0], b[1] - d[1]); t.anim = 0
    t.step(*d); settle(200)
check(flags.get("pd_olive_goal") and tuple(g.current_state._box_spots()[0]) == (-1, -1), f"the olive's in the goal: test cleared {said[:2]}")
shot("p14_olive_goal")

print("19) the course's Gym Trainers")
t = g.current_state
meet_walked(t, "Gym Trainer Esmeralda")
battle([(402, 13)])
check(flags.get("pd_katy_esmeralda"), "beat Esmeralda (Kricketune)")
t = g.current_state
meet_walked(t, "Gym Trainer Antonio")
battle([(48, 13)])
check(flags.get("pd_katy_antonio"), "beat Antonio (Venonat)")

print("20) the staff's reset")
_k = "boxes_PALDEA_AREA_TWO_0"
flags[_k] = [[112, 270]]
flags.pop("pd_olive_goal")
t = walked(AT, (110, 277)); settle(100)
check(meet_walked(t, "Gym Staff") and _k not in flags, f"the staff puts the olive back {said[-1:]}")
settle(10)
check(tuple(g.current_state._box_spots()[0]) == (110, 270), "the olive's back at the start")
flags["pd_olive_goal"] = True

print("21) Katy: the Bug Badge")
t = walked(AT, (110, 277)); settle(100)
meet_walked(t, "Katy")
cur = until(BATTLES, 900)
check(team_of(cur) == [(919, 14), (917, 14), (216, 15)], f"Katy: Nymble, Tarountula, Teddiursa ({team_of(cur)}) {said[:1]}")
_b = getattr(cur, "next_state", None) or cur
_ted = [p for p in (getattr(_b, "opponent_team", None) or []) if int(p.id) == 216]
check(_ted and getattr(_ted[0], "_story_tera", False) and _ted[0].tera_type == "BUG", "her Teddiursa Terastallizes: Bug")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("pd_katy") and "BUG" in [str(b).upper() for b in (story.badges.get("PALDEA") or [])],
      f"the Bug Badge ({story.badges.get('PALDEA')})")
check(story.inventory.get("TM021"), "TM021 Pounce")
shot("p15_katy")
settle(400)
check(flags.get("pd_nemona_katy") and "badge" in heard().lower(), f"Nemona on the court: your first badge {said[:2]}")

print("22) the Stony Cliff Titan: Klawf, with Arven")
t = walked("PALDEA_AREA_THREE", (467, 59)); settle(400)
cur = until(BATTLES, 900)
check(team_of(cur) == [(950, 16)] and "Klawf" in heard(), f"Arven at the cliff; Klawf Lv16 ({team_of(cur)}) {said[:2]}")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(300)
check(flags.get("pd_klawf_1") and not flags.get("pd_klawf"), f"Klawf runs for its hideout {said[-2:]}")
t = walked("PALDEA_AREA_THREE", (455, 50)); settle(400)   # (F5: the hideout's rock shut by the cliff-shell re-cut; same trigger zone)
cur = until(BATTLES, 900)
_b = getattr(cur, "next_state", None) or cur
check(team_of(cur) == [(950, 16)] and getattr(_b, "totem", None), f"the Herba Mystica: Klawf again, with a Titan's aura ({team_of(cur)})")
if type(cur).__name__ in BATTLES:
    win(cur)
settle(400)
check(flags.get("pd_klawf") and "sandwich" in " ".join(__import__("src.world.story_events", fromlist=["x"]).EVENTS["paldea_klawf_2"]["battle"]["dialogue"]["player_won"]),
      f"Klawf beaten; Arven's sandwich for Mabosstiff after ({type(g.current_state).__name__})")
shot("p16_klawf")
gs_write_save(3)
if not GS_MAKING:
    print(f"##### {len(fails)} failures")
