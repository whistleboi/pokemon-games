# Every Orre dungeon floor walked end to end (R6, 11-29; kanto_handoff/ROADMAP_ORRE.md "Walk every dungeon floor end to
# end"). For each Orre place built as floors (caves, the Lab, Mt. Battle, the Key Lair, Citadark...), with the whole story
# done - every flag the region sets, every badge, every trainer beaten - the game's own walker (DungeonState._step_route,
# reach) is run from each way in, and the rides it doesn't plan (Citadark's lava platforms and hooks, a floor's lifts and
# drop tiles) are taken as a player takes them. Then on every floor:
#   - the floor is reached at all
#   - every staircase, warp pad and way out can be walked to
#   - every person, trainer and item on the map can be walked up to
# Anything left over is a finding: a stair you can't get to, a figure boxed in by walls, a floor nobody reaches.
# bash dev/checks/run.sh orre_floors
import json as _json
from src.states.overworld import CityState as _CS, PlayState
from src.states.overworld.walk_town import WalkTownState as _WTS
from src.dungeon import core

fails = []
g.dungeon_routes = True
g.walk_towns = True
said = []


exec(open("dev/checks/orre_lib.py", encoding="utf-8").read())   # (meet, _fight, route, step_into_zone, town, _note, frames, check, mine: shared, Checks C5)


def play(n=300):
    quiet = 0
    for _ in range(n):
        st = g.current_state
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))]); quiet = 0
        elif getattr(st, "dialogue_box", None) is not None and getattr(st.dialogue_box, "visible", False):
            st.dialogue_box.advance(); quiet = 0
        elif getattr(getattr(st, "scenes", None), "playing", None):
            quiet = 0
        else:
            quiet += 1
            if quiet > 10:
                return
        st.update(); st.draw()


SP = g.loader.area_data["STORY_PROGRESSION"]
TM = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
ORRE = sorted(k for k, v in SP.items() if isinstance(v, dict) and str(v.get("region", "")).upper() == "ORRE")
PLACES = [a for a in ORRE if (TM.get(a) or {}).get("floors")]

FLAGS = set()


def _harvest(o):
    if isinstance(o, dict):
        for k in ("flag", "victory_flag", "set_flag", "completed_flag"):
            if isinstance(o.get(k), str):
                FLAGS.add(o[k])
        for k in ("also_flags", "set_flags"):
            if isinstance(o.get(k), list):
                FLAGS.update(x for x in o[k] if isinstance(x, str))
        if isinstance(o.get("flag_values"), dict):
            FLAGS.update(o["flag_values"])
        _u = o.get("until")   # (a barred door's own lock, opened by a story module's code - the Shadow Lab's DNA lock,
        if isinstance(_u, dict) and isinstance(_u.get("condition"), list):   #  orre_dna.py: random loot can lie behind it)
            FLAGS.update(c for c in _u["condition"] if isinstance(c, str) and not c.startswith(("not ", "!")) and ":" not in c)
        for v in o.values():
            _harvest(v)
    elif isinstance(o, list):
        for v in o:
            _harvest(v)


ITEMS, LANDS = set(), {}


def _keys(o):
    """Key items the gates ask for (has_item:X, item_condition, a barred tile's item) and the floors a ride sets you down on
    (an event's travel_choices / land_floor: Mt. Battle's reception)."""
    if isinstance(o, dict):
        if isinstance(o.get("item_condition"), str):
            ITEMS.add(o["item_condition"])
        if isinstance(o.get("item"), str) and o.get("tiles"):
            ITEMS.add(o["item"])
        if o.get("land_floor") and (o.get("to") or o.get("travel")):
            LANDS.setdefault(o.get("to") or o.get("travel"), []).append(tuple(int(v) for v in o["land_floor"]))
        for v in o.values():
            _keys(v)
    elif isinstance(o, list):
        for v in o:
            _keys(v)
    elif isinstance(o, str) and o.startswith("has_item:"):
        ITEMS.add(o[9:])


_harvest(SP)
_harvest({a: TM[a] for a in ORRE if a in TM})
_keys(SP)
_keys({a: TM[a] for a in ORRE if a in TM})
BADGES = [b for a in ORRE for b in [((SP[a].get("gym") or {}).get("leader") or {}).get("badge_reward")] if b]


def story_done():
    story.story_flags = {f: True for f in FLAGS if not f.endswith("_never")}
    story.story_flags.update({"orre_opening_seen": True, "received_starter_orre": True, "beat_orre_champion": True})
    story.badges = {"ORRE": sorted(set(BADGES))}
    story.inventory = {"SNAG_MACHINE": 1, "POKE_BALL": 99}
    story.inventory.update({k: 1 for k in ITEMS})   # (every key the gates ask for)
    for a in ORRE:   # (every trainer of every place beaten)
        story.defeated_trainers[a] = set(range(len(SP[a].get("trainer_pool") or [])))


DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def near(t, reach_xy, art=None):
    """Walked to, beside it, or across a counter from it (an 'm' tile: you talk to whoever stands behind it, core.Run.step)."""
    if t in reach_xy or any((t[0] + dx, t[1] + dy) in reach_xy for dx, dy in DIRS4):
        return True
    cell = lambda x, y: art[y][x] if art and 0 <= y < len(art) and 0 <= x < len(art[y]) else ""
    return any(cell(t[0] + dx, t[1] + dy) == "m" and (t[0] + 2 * dx, t[1] + 2 * dy) in reach_xy for dx, dy in DIRS4)


def walk(p):
    """(set of (floor, x, y) reached, floors) from every way in, with the rides taken."""
    run = p.run
    floors = [run.made(i) for i in range(run.n_floors)]
    art = run.recipe.get("art") or {}
    plans = art.get("floors") or [art]
    starts = []
    for i, f in enumerate(floors):
        for (x, y), to in f.exits.items():
            if isinstance(to, str) and to in SP:   # (a way in from another place)
                for dx, dy in DIRS4:
                    if f.walkable(x + dx, y + dy) and (x + dx, y + dy) not in f.exits:
                        starts.append((i, x + dx, y + dy))
                        break
    starts.append((run.index, *run.player))
    for fl, x, y in LANDS.get(p.area_key, []):   # (set down there by a ride: Mt. Battle's reception)
        if fl < len(floors):
            starts.append((fl, x, y))
    reach, todo, done = set(), list(starts), set()
    while todo:
        s = todo.pop()
        if s in done:
            continue
        done.add(s)
        got = p._step_route(s, frozenset(), None, reach=True, loose=True) or set()
        reach |= {(n[0], n[1], n[2]) for n in got}
        reach.add(s)
        for i, plan in enumerate(plans):   # (the rides the walker doesn't plan: a player steps onto them)
            if not isinstance(plan, dict) or i >= len(floors):
                continue
            here = {(x, y) for (j, x, y) in reach if j == i}
            f = floors[i]
            for pl in plan.get("platforms") or []:
                track = [tuple(t) for t in pl["track"]]
                for e, far in ((track[0], track[-1]), (track[-1], track[0])):
                    if near(e, here):
                        for dx, dy in DIRS4:
                            off = (far[0] + dx, far[1] + dy)
                            if off not in track and f.walkable(*off):
                                todo.append((i, *off))
            for h in plan.get("hooks") or []:
                a, b = tuple(h["a"]), tuple(h["b"])
                for x, y in ((a, b), (b, a)):
                    if near(x, here):
                        todo.append((i, *y))
            for t, d in list(f.decor.items()):   # (a crate the slide puzzle pushes aside: the S.S. Libra's '?')
                if str(d).startswith("crate:") and near(t, here) and (i, *t) not in reach:
                    todo.append((i, *t))
            for w in plan.get("warps") or []:
                if near(tuple(w["at"]), here):
                    todo.append((i, *w["to"]))
    return reach, floors


story_done()
total, found = 0, []
for a in PLACES:
    story_done()
    p = route(a, "OUTSKIRT_STAND")
    p = g.current_state
    if not hasattr(p, "run") or getattr(p, "area_key", None) != a:
        check(False, f"{a}: its floors open ({type(p).__name__})")
        continue
    reach, floors = walk(p)
    names = (TM[a].get("floor_names") or [])
    miss = []
    for i, f in enumerate(floors):
        xy = {(x, y) for (j, x, y) in reach if j == i}
        nm = names[i] if i < len(names) else f"floor {i}"
        if not xy:
            miss.append(f"{nm}: never reached")
            continue
        for t, to in f.exits.items():
            if not any(f.walkable(t[0] + dx, t[1] + dy) for dx, dy in DIRS4):
                continue   # (a pad walled in on all four sides: the fan map's leftover warp, nobody can step on it)
            total += 1
            if not near(t, xy):
                miss.append(f"{nm}: way {to if isinstance(to, str) else 'down/up'} at {t}")
        for t in f.items:
            total += 1
            if not near(t, xy):
                miss.append(f"{nm}: item at {t}")
        plan = (TM[a]["floors"][i] if i < len(TM[a]["floors"]) else {})
        for m in f.movers:
            if m.kind not in ("figure", "trainer"):
                continue
            total += 1
            if not near((m.x, m.y), xy, plan.get("art")):
                who = (m.payload.get("text") if isinstance(m.payload, dict) else None) or (m.payload[1].get("name") if isinstance(m.payload, tuple) and isinstance(m.payload[1], dict) else m.kind)
                miss.append(f"{nm}: {who} at {(m.x, m.y)}")
    found += [(a, x) for x in miss]
    check(not miss, f"{a}: all {len(floors)} floors walked, everything reached" + (f" - missed {len(miss)}: {miss[:6]}" if miss else ""))

print(f"   {len(PLACES)} places, {total} stairs, ways out, people and items looked for; {len(found)} not reached")
print(f"##### {len(fails)} failures")
for f in fails:
    print("  ", f)
