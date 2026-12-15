"""The Underground's counters (Sinnoh, 12-13 G1; the Underground itself is G7). The Hallowed Tower on Route 209 wakes
Spiritomb once the Odd Keystone is set in it and you've talked with 32 people in the Underground (Platinum's rule:
story_flags["underground_talks"], counted by G7's Underground).

Conditions ("world:underground:<arg>"): "talks:<n>" (at least n Underground talks)."""

TALKS = "underground_talks"


def talks(story):
    return int(story.story_flags.get(TALKS) or 0)


def talked(story, n=1):
    """One more Underground talk (G7 calls this)."""
    story.story_flags[TALKS] = talks(story) + n


def condition(story, arg):
    if arg.startswith("talks:"):
        return talks(story) >= int(arg.split(":", 1)[1])
    return False


# ---- G7 part 1 (12-14): digging. A walked map with "dig": true (the Grand Underground, Platinum's UG zone) has glinting
# spots in its walls, new each day in small clusters (Platinum: "usually in clusters", new every day); face one and press A
# to dig it (src/states/systems/mining_screen.py, src/world/mining.py). Once dug, a spot is done for the day
# (story_flags "ug_dug" {"day": ordinal, "spots": ["x,y", ...]}).
import datetime as _dt
import random as _rnd

CLUSTERS, PER_CLUSTER = 60, (1, 4)
_EDGES = {}


def _day():
    return _dt.date.today().toordinal()


def _edges(key, art):
    """The wall tiles beside open floor: where a glint can be."""
    got = _EDGES.get(key)
    if got is None:
        h, w = len(art), len(art[0])
        got = [(x, y) for y in range(1, h - 1) for x in range(1, w - 1) if art[y][x] == "c"
               and any(art[y + dy][x + dx] == "." for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
        _EDGES[key] = got
    return got


def spots(key, art, day=None):
    """Today's dig spots on this map: {(x, y)}."""
    day = _day() if day is None else day
    edges = _edges(key, art)
    if not edges:
        return set()
    rng = _rnd.Random(f"{key}@{day}")
    near = {}
    for x, y in edges:
        near.setdefault((x // 6, y // 6), []).append((x, y))
    out = set()
    for _ in range(CLUSTERS):
        x, y = rng.choice(edges)
        pool = near.get((x // 6, y // 6)) or [(x, y)]
        out.update(rng.sample(pool, min(len(pool), rng.randint(*PER_CLUSTER))))
    return out


def dug_today(story):
    v = story.story_flags.get("ug_dug") or {}
    return set(v.get("spots") or []) if v.get("day") == _day() else set()


def _map(ds):
    m = ds.run.recipe.get("art") or {}
    return m if m.get("dig") and m.get("art") else None


def open_spots(ds):
    m = _map(ds)
    if not m or ds.run.index != 0:
        return set()
    done = dug_today(ds.game.story_manager)
    return {t for t in spots(ds.area_key, m["art"]) | _near_buried(ds.game.story_manager, ds.area_key, m["art"])
            if f"{t[0]},{t[1]}" not in done}


def face(ds, t):
    """Facing tile t and pressing A: a glinting spot -> the dig screen. True if it started."""
    if tuple(t) not in open_spots(ds):
        return False
    story = ds.game.story_manager
    if not story.inventory.get("EXPLORER_KIT"):
        ds.say(["The wall glints. With an Explorer Kit you could dig here."])
        return True
    v = story.story_flags.get("ug_dug") or {}
    if v.get("day") != _day():
        v = {"day": _day(), "spots": []}
    v["spots"] = list(v.get("spots") or []) + [f"{t[0]},{t[1]}"]
    story.story_flags["ug_dug"] = v
    from src.world import mining
    from src.states.systems.mining_screen import MiningState
    from src.pokemon import forms

    from src.world import spheres
    wall = mining.new_wall(story)

    def done(got):
        ds.walk_goal = None
        if not got:
            ds.say(["Nothing came out of the wall this time."])
            return
        sph = list(wall.get("spheres") or [])
        out = [f"You dug up {'an' if forms.item_label(i)[:1] in 'AEIOU' else 'a'} {forms.item_label(i).upper()}!" for i in got
               if not mining.is_sphere(i)]
        for c, size, kept in sph:
            out.append(f"You dug up a {spheres.name(c, size).upper()}!" if kept else
                       f"You found a {spheres.name(c, size)}, but your sphere case is full. (You can carry 40.)")
        ds.say(out)

    ds.game.change_state(MiningState(ds.game, ds, wall, done))
    return True


def draw(ds, screen, at):
    """The glints on today's dig spots in view."""
    if not _map(ds):
        return
    import math
    import pygame
    ms = pygame.time.get_ticks()
    sw, sh = screen.get_size()
    for x, y in open_spots(ds):
        r = at(x, y)
        if r.right < 0 or r.bottom < 0 or r.x > sw or r.y > sh:
            continue
        ph = (ms / 600.0 + (x * 7 + y * 3) % 10 / 10.0) % 1.0
        a = int(230 * math.sin(ph * math.pi))
        rad = max(3, int(r.w * 0.18))
        s = pygame.Surface((rad * 4, rad * 4), pygame.SRCALPHA)
        pygame.draw.line(s, (255, 245, 180, a), (0, rad * 2), (rad * 4, rad * 2), 2)
        pygame.draw.line(s, (255, 245, 180, a), (rad * 2, 0), (rad * 2, rad * 4), 2)
        pygame.draw.circle(s, (255, 255, 255, a), (rad * 2, rad * 2), max(1, rad // 2))
        screen.blit(s, s.get_rect(center=r.center))
    from src.world import spheres   # (buried spheres: a gold twinkle now and then, G7 part 3)
    for k in spheres.buried(ds.game.story_manager):
        x, y = (int(v) for v in k.split(","))
        r = at(x, y)
        if r.right < 0 or r.bottom < 0 or r.x > sw or r.y > sh:
            continue
        ph = (ms / 900.0 + (x * 5 + y * 11) % 10 / 10.0) % 1.0
        if ph < 0.35:
            a = int(255 * math.sin(ph / 0.35 * math.pi))
            pygame.draw.circle(screen, (255, 215, 90), (r.centerx, r.centery + r.h // 4), max(2, r.w // 10))
            s = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
            pygame.draw.circle(s, (255, 240, 160, a), (r.w // 2, r.h // 2 + r.h // 4), max(3, r.w // 5), 2)
            screen.blit(s, r.topleft)
    pg = getattr(ds, "_ug_ping", None)   # (the radar's pulse: sparkles for a moment - part 5)
    if pg and ms - pg[0] < PING_MS:
        fade = 1.0 - (ms - pg[0]) / PING_MS
        col = {"trap": (255, 255, 255), "sphere": (255, 210, 80), "wall": (255, 245, 150)}
        for (x, y), what in pg[1]:
            r = at(x, y)
            if r.right < 0 or r.bottom < 0 or r.x > sw or r.y > sh:
                continue
            rad = max(4, int(r.w * 0.3))
            s = pygame.Surface((rad * 4, rad * 4), pygame.SRCALPHA)
            c = col[what] + (int(255 * fade),)
            pygame.draw.line(s, c, (0, rad * 2), (rad * 4, rad * 2), 3)
            pygame.draw.line(s, c, (rad * 2, 0), (rad * 2, rad * 4), 3)
            pygame.draw.circle(s, c, (rad * 2, rad * 2), max(2, rad // 2))
            screen.blit(s, s.get_rect(center=r.center))
    from src.world import traps   # (your own traps: a small red cross where each is set, part 4)
    for k, _kind in traps.placed(ds.game.story_manager):
        x, y = (int(v) for v in k.split(","))
        r = at(x, y)
        if r.right < 0 or r.bottom < 0 or r.x > sw or r.y > sh:
            continue
        d = max(3, r.w // 6)
        pygame.draw.line(screen, (200, 60, 60), (r.centerx - d, r.centery - d), (r.centerx + d, r.centery + d), 3)
        pygame.draw.line(screen, (200, 60, 60), (r.centerx - d, r.centery + d), (r.centerx + d, r.centery - d), 3)


# ---- G7 part 2 (12-14): the Explorer Kit. As in Platinum, use it anywhere outdoors in Sinnoh (from the Bag) and you go
# down into the Underground straight below you: it lies under Sinnoh at half scale (a map's spot (x, y) is Platinum's world
# tile ORIGINS[map] + (x, y); halve it for the Underground's tile), so Jubilife comes out in the south-west tunnels, the
# Fight Area in the north-east ones and Celestic in the small middle one - Platinum's six networks, which aren't joined.
# Use the Kit again down there and you come back up where you went down (story_flags "ug_return"). Eterna's Underground
# Man's gate still leads to the ladder under it. ORIGINS: sinnoh_map_tools caches (each map's zone origin + its picture's
# offset), matrix 0 maps only - caves, rooms and the islands off the main map have none (Platinum: outdoors only).
UG, RETURN = "GRAND_UNDERGROUND", "ug_return"
ORIGINS = {"ACUITY_LAKEFRONT": (298, 210), "CANALAVE_CITY": (32, 704), "CELESTIC_TOWN": (448, 512),
           "ETERNA_CITY": (256, 512), "ETERNA_FOREST_OUTSKIRTS": (212, 530), "FIGHT_AREA": (608, 416),
           "FLOAROMA_TOWN": (160, 638), "FLOWER_PARADISE": (896, 192), "HEARTHOME_CITY": (448, 672),
           "JUBILIFE_CITY": (128, 736), "OREBURGH_CITY": (256, 736), "PASTORIA_CITY": (576, 800),
           "RESORT_AREA": (800, 448), "SANDGEM_TOWN": (160, 832), "SENDOFF_SPRING": (736, 704),
           "SINNOH_POKEMON_LEAGUE": (832, 544), "SINNOH_ROUTE_201": (96, 840), "SINNOH_ROUTE_202": (160, 800),
           "SINNOH_ROUTE_203": (192, 742), "SINNOH_ROUTE_204": (160, 672), "SINNOH_ROUTE_205": (192, 576),
           "SINNOH_ROUTE_206": (288, 576), "SINNOH_ROUTE_207": (288, 704), "SINNOH_ROUTE_208": (388, 704),
           "SINNOH_ROUTE_209": (512, 672), "SINNOH_ROUTE_210": (480, 512), "SINNOH_ROUTE_211": (352, 512),
           "SINNOH_ROUTE_212": (448, 736), "SINNOH_ROUTE_213": (640, 800), "SINNOH_ROUTE_214": (709, 640),
           "SINNOH_ROUTE_215": (576, 576), "SINNOH_ROUTE_216": (288, 384), "SINNOH_ROUTE_217": (288, 256),
           "SINNOH_ROUTE_218": (64, 736), "SINNOH_ROUTE_219": (160, 864), "SINNOH_ROUTE_220": (160, 896),
           "SINNOH_ROUTE_221": (224, 896), "SINNOH_ROUTE_222": (736, 768), "SINNOH_ROUTE_223": (832, 608),
           "SINNOH_ROUTE_224": (864, 480), "SINNOH_ROUTE_225": (608, 320), "SINNOH_ROUTE_226": (672, 320),
           "SINNOH_ROUTE_227": (736, 256), "SINNOH_ROUTE_228": (768, 321), "SINNOH_ROUTE_229": (768, 416),
           "SINNOH_ROUTE_230": (672, 416), "SNOWPOINT_CITY": (352, 192), "SOLACEON_TOWN": (544, 640),
           "SUNYSHORE_CITY": (832, 736), "SURVIVAL_AREA": (640, 321), "TWINLEAF_TOWN": (96, 864),
           "VALOR_LAKEFRONT": (683, 736), "VEILSTONE_CITY": (672, 576), "VERITY_LAKEFRONT": (74, 841)}


def below(area, x, y):
    """The Underground's tile under (x, y) of an outdoor Sinnoh map, or None."""
    o = ORIGINS.get(area)
    return None if o is None else ((o[0] + x) // 2, (o[1] + y) // 2)


_NETS = {}


def _nets(art):
    """Each tunnel tile's network: {(x, y): network number}, the numbers ordered by size (worked out once)."""
    key = id(art)
    if key not in _NETS:
        lab, n = {}, 0
        for y, row in enumerate(art):
            for x, c in enumerate(row):
                if c in ".^" and (x, y) not in lab:
                    n += 1
                    lab[(x, y)], q = n, [(x, y)]
                    while q:
                        a, b = q.pop()
                        for p in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                            if p not in lab and 0 <= p[1] < len(art) and 0 <= p[0] < len(art[p[1]]) and art[p[1]][p[0]] in ".^":
                                lab[p] = n
                                q.append(p)
        size = {}
        for v in lab.values():
            size[v] = size.get(v, 0) + 1
        _NETS.clear()
        _NETS[key] = (lab, size)
    return _NETS[key]


def _floor_near(art, t, reach=60, net=None):
    """The tunnel tile nearest t, in network net if given (none within reach: None); never in a secret base's room (Platinum's 146-tile pockets: no way in till bases come)."""
    lab, size = _nets(art)
    tx, ty = t
    for r in range(reach + 1):
        best = None
        for y in range(max(0, ty - r), min(len(art), ty + r + 1)):
            row = art[y]
            for x in (range(max(0, tx - r), min(len(row), tx + r + 1)) if abs(y - ty) == r else
                      [v for v in (tx - r, tx + r) if 0 <= v < len(row)]):
                n = lab.get((x, y))
                if row[x] == "." and n and size[n] >= 1000 and (net is None or n == net) \
                        and (best is None or (x - tx) ** 2 + (y - ty) ** 2 < (best[0] - tx) ** 2 + (best[1] - ty) ** 2):
                    best = (x, y)
        if best:
            return best
    return None


def home(art, area, w, h):
    """The network under a map: the one below its middle (a map's edges can lie over another network's tunnels)."""
    t = below(area, w // 2, h // 2)
    at = _floor_near(art, t) if t else None
    return _nets(art)[0].get(at) if at else None


def _travel(game, area, lines):
    from src.states.overworld import AreaTransitionState
    game.change_state(AreaTransitionState(game, area, initial_message=lines or None))


def go_down(game, area, x, y, face=(0, 1), kind="map"):
    """Down from (x, y) on an outdoor map into the Underground beneath it. False if there's none below."""
    from src.states.overworld.walk_town import custom
    maps = custom(game)
    art, here = (maps.get(UG) or {}).get("art"), (maps.get(area) or {}).get("art") or [""]
    t = below(area, x, y)
    at = _floor_near(art, t, 90, home(art, area, len(here[0]), len(here))) if art and t else None
    if not at:
        return False
    game.story_manager.story_flags[RETURN] = {"area": area, "x": int(x), "y": int(y), "face": list(face), "kind": kind}
    game.walk_town_pos = game.walk_town_room = None
    game.arrive_floor = (UG, 0, [at[0], at[1]])
    _travel(game, UG, [f"{game.player_name} went into the Underground!"])
    return True


def go_up(game):
    """Back up to where you went down (none kept: Eterna's Underground Man's gate)."""
    back = game.story_manager.story_flags.pop(RETURN, None)
    game.arrive_floor = game.walk_town_room = game.walk_town_pos = None
    if isinstance(back, dict) and back.get("area"):
        area, at = back["area"], (int(back["x"]), int(back["y"]))
        if back.get("kind") == "town":
            game.walk_town_pos = (area, at, tuple(back.get("face") or (0, 1)))
        else:
            game.arrive_floor = (area, 0, [at[0], at[1]])
    else:
        area = "ETERNA_CITY"
    _travel(game, area, [f"{game.player_name} came back up!"])


def use_kit(game, prev):
    """The Explorer Kit from the Bag: [lines] when it can't be used here, else None (on your way down or up)."""
    story = game.story_manager
    area = story.current_area_key
    if area == UG:
        go_up(game)
        return None
    walk = getattr(game, "dungeon_state", None)
    if walk is not None and getattr(walk, "area_key", None) == area and hasattr(walk, "run"):
        if walk.run.index == 0 and go_down(game, area, *walk.run.player, face=tuple(getattr(walk, "facing", (0, 1)))):
            return None
    elif hasattr(prev, "player") and hasattr(prev, "town_map") and not getattr(prev, "room", None):
        if go_down(game, area, *prev.player, face=tuple(getattr(prev, "facing", (0, 1))), kind="town"):
            return None
    return ["You can't use that here. Use it outside, in Sinnoh."]


# ---- G7 part 3 (12-14): spheres, as Platinum's (src/world/spheres.py). Facing an open tunnel tile: BURY a sphere there, or
# DIG UP the one buried there; buried spheres sparkle now and then and make the walls near them glint more (Platinum: "they
# appear more frequently near buried spheres"). The treasure vendors (people on the map: {"world": "underground",
# "vendor": n}) take treasures from your Bag for spheres.
def act(ds):
    """The map's action button facing a tunnel tile: ("BURY" | "DIG UP", do), else None."""
    if not _map(ds) or getattr(ds.run, "index", 0) != 0:
        return None
    from src.world import spheres
    story = ds.game.story_manager
    px, py = ds.run.player
    t = (px + ds.facing[0], py + ds.facing[1])
    art = _map(ds)["art"]
    radar = ("RADAR", lambda: ping(ds))   # (nothing to do ahead: the touch radar's pulse - part 5)
    if not (0 <= t[1] < len(art) and 0 <= t[0] < len(art[t[1]])) or art[t[1]][t[0]] != "." or not ds.run.floor.walkable(*t):
        return radar
    from src.world import traps
    kind, sph = hidden_at(ds, t)
    if kind:   # (one of the day's buried traps, found: dig it up - before a sphere on the same spot, as Bulbapedia says)
        def dig_trap():
            if traps.dig_up(story, t):
                traps.bag(story).append(kind)
                ds.say([f"You dug up a {traps.name(kind)}!"])
            else:
                ds.say(["Your trap case is full. (You can carry 40.)"])
        return "DIG UP", dig_trap
    if sph:
        def dig_sphere():
            if spheres.add(story, *sph):
                spheres.floor_taken(story).append([t[0], t[1]])
                ds.say([f"You dug up a {spheres.name(*sph)}!"])
            else:
                ds.say(["Your sphere case is full. (You can carry 40.)"])
        return "DIG UP", dig_sphere
    if traps.mine_at(story, t):   # (your own trap there: take it back up - part 4)
        return "TAKE TRAP", lambda: ds.say(traps.take_back(story, t) or ["There's nothing there."])
    if f"{t[0]},{t[1]}" in spheres.buried(story):
        return "DIG UP", lambda: ds.say(spheres.dig_up(story, t) or ["There's nothing buried here."])
    if spheres.pouch(story) or traps.bag(story):
        return "BURY", lambda: _bury_pick(ds, t)
    return radar


def _hidden(ds):
    """The day's buried traps and floor spheres still in the ground: ({t: kind}, {t: [colour, size]})."""
    from src.world import spheres, traps
    art = _map(ds)["art"]
    lab, size = _nets(art)
    ok = lambda p: size.get(lab.get(p), 0) >= 1000
    story = ds.game.story_manager
    gone_t = {tuple(v) for v in traps.sprung(story)}
    gone_s = {tuple(v) for v in spheres.floor_taken(story)}
    return ({t: k for t, k in traps.spawned(UG, art, ok).items() if t not in gone_t},
            {t: v for t, v in spheres.floor(UG, art, ok).items() if t not in gone_s})


def hidden_at(ds, t):
    tr, sp = _hidden(ds)
    return tr.get(tuple(t)), sp.get(tuple(t))


PING_R, PING_MAX, PING_MS = 5, 10, 2500


def ping(ds):
    """The touch radar (Bulbapedia): a pulse shows what's within about 5 tiles - white on the floor for a trap, gold for a
    sphere, yellow in the walls for a dig spot - at most 10 sparkles, nearest first."""
    import pygame
    px, py = ds.run.player
    tr, sp = _hidden(ds)
    near = lambda t: (t[0] - px) ** 2 + (t[1] - py) ** 2 <= PING_R * PING_R
    hits = [(t, "trap") for t in tr if near(t)] + [(t, "sphere") for t in sp if near(t)] + [(t, "wall") for t in open_spots(ds) if near(t)]
    hits.sort(key=lambda h: (h[0][0] - px) ** 2 + (h[0][1] - py) ** 2)
    ds._ug_ping = (pygame.time.get_ticks(), hits[:PING_MAX])
    ds.flash(f"The radar pinged: {len(hits[:PING_MAX])} thing{'s' if len(hits[:PING_MAX]) != 1 else ''} nearby." if hits else "The radar pinged: nothing nearby.", 90)


def _bury_pick(ds, t):
    from src.world import spheres
    from src.states.systems.pick_list import PickListState
    story = ds.game.story_manager
    from src.world import traps
    rows = [(spheres.name(c, s), ("sphere", i)) for i, (c, s) in enumerate(spheres.pouch(story))]
    rows += [(f"Set: {traps.name(k)}", ("trap", i)) for i, k in enumerate(traps.bag(story))]   # (a trap of yours: set it there - part 4)

    def picked(v):
        if v is not None:
            ds.say(spheres.bury(story, t, v[1]) if v[0] == "sphere" else traps.set_trap(story, t, v[1]))
    ds.game.change_state(PickListState(ds.game, ds, "BURY WHAT?", rows, picked))


def on_step(ds):
    """Onto one of the day's buried traps (not your own): it springs, once a day (part 4, src/world/traps.py)."""
    m = _map(ds)
    if not m or getattr(ds.run, "index", 0) != 0:
        return False
    from src.world import traps
    art = m["art"]
    lab, size = _nets(art)
    t = tuple(ds.run.player)
    kind = traps.spawned(UG, art, lambda p: size.get(lab.get(p), 0) >= 1000).get(t)
    done = traps.sprung(ds.game.story_manager)
    if not kind or [t[0], t[1]] in done:
        return False
    done.append([t[0], t[1]])
    ds.walk_goal = None
    ds.say(traps.spring(ds, kind))
    return True


def event(state_, ev, lines, show):
    """A treasure vendor ({"vendor": n}): a treasure from your Bag for a sphere; a trap vendor ({"trap_vendor": n}): traps."""
    _count_talk(state_.game.story_manager, ("p%d" % int(ev["trap_vendor"])) if ev.get("trap_vendor") is not None else ("t%d" % int(ev.get("vendor") or 0)))
    if ev.get("trap_vendor") is not None:
        return _trap_vendor(state_, int(ev["trap_vendor"]), show)
    from src.world import spheres
    from src.pokemon import forms
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game, story = state_.game, state_.game.story_manager
    n = int(ev.get("vendor") or 0)
    rows = []
    for item in sorted(k for k in spheres.PRICES if story.inventory.get(k, 0) > 0):
        c, s = spheres.offer(item, n)
        rows.append((f"{forms.item_label(item)} x{story.inventory[item]}: {spheres.name(c, s)}", item))
    head = ["Vendor: I'll trade spheres for treasures! The sizes change every day."]
    if not rows:
        show(head + ["Vendor: You've no treasures I'm after. Fossils, stones, shards, Plates... dig some up!"])
        return

    def picked(item):
        if item:
            show(spheres.sell(story, item, n))
    _say_then(state_, head, lambda: game.change_state(PickListState(game, state_, "TRADE WHICH TREASURE?", rows, picked)))


TALKED = "ug_talked_today"


def _count_talk(story, who):
    """Platinum counts talks with other players toward Spiritomb's 32 (Bulbapedia); alone there are none, so here each
    vendor counts once a day - ours (part 5)."""
    import datetime as _d
    t = story.story_flags.get(TALKED)
    today = _d.date.today().toordinal()
    if not isinstance(t, dict) or t.get("day") != today:
        t = story.story_flags[TALKED] = {"day": today, "who": []}
    if who not in t["who"]:
        t["who"].append(who)
        talked(story)


def _trap_vendor(state_, n, show):
    """A trap vendor: BUY one of today's four traps with a sphere, or SELL one of yours for a sphere (part 4)."""
    from src.world import spheres, traps
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game, story = state_.game, state_.game.story_manager
    head = ["Vendor: Traps! Want to trip up your friends? Today's stock changes every day."]

    def pay(row):
        kind, colour, size = row
        can = traps.payers(story, colour, size)
        if not can:
            show([f"Vendor: The {traps.name(kind)} costs a {colour.title()} Sphere of {size} or bigger. You haven't one."])
            return
        game.change_state(PickListState(game, state_, "PAY WITH WHICH SPHERE?", [(spheres.name(*s), i) for i, s in can],
                                        lambda i: i is not None and show(traps.buy(story, kind, i))))

    def chose(what):
        if what == "BUY":
            rows = [(f"{traps.name(k)}: {c.title()} Sphere {s}+", [k, c, s]) for k, c, s in traps.stock(n)]
            game.change_state(PickListState(game, state_, "BUY WHICH TRAP?", rows, lambda r: r and pay(r)))
        elif what == "SELL":
            rows = [(f"{traps.name(k)}: {spheres.name(*traps.sell_price(k))}", i) for i, k in enumerate(traps.bag(story))]
            if not rows:
                show(["Vendor: You've no traps to sell me."])
                return
            game.change_state(PickListState(game, state_, "SELL WHICH TRAP?", rows, lambda i: i is not None and show(traps.sell(story, i))))
    _say_then(state_, head, lambda: game.change_state(PickListState(game, state_, "TRAP VENDOR", [("Buy", "BUY"), ("Sell", "SELL")], chose)))


def _near_buried(story, key, art):
    """Extra glinting wall tiles near buried spheres (within 5 tiles of each)."""
    from src.world import spheres
    b = spheres.buried(story)
    if not b:
        return set()
    edges = _edges(key, art)
    rng = _rnd.Random(f"{key}@{_day()}:near")
    out = set()
    for k in sorted(b):
        x, y = (int(v) for v in k.split(","))
        near = [e for e in edges if abs(e[0] - x) <= 5 and abs(e[1] - y) <= 5]
        out.update(rng.sample(near, min(len(near), 2)))
    return out
