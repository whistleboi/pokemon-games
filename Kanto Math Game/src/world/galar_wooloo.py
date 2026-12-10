"""Turffield Gym's Wooloo herding (Galar's Gym puzzles, 12-10; Shield's g0102, Bulbapedia's Turffield Stadium page).

The mission field is four stretches, each ending in a blue Wooloo mat in front of a wall of straw bales. The Wooloo roll
away from you as you come at them: herd the whole flock onto the mat and the wall drops, and on you go with them. From the
second stretch on, the Gym Trainers' Yamper run about pushing the Wooloo around (two in the last); beat a Yamper's trainer
and it sits by them for the rest of the mission. Leave by the entrance, or lose, and the mission starts over; once it is
cleared (gl_tf_field) the walls stay down and the flock is gone.

Map side (dev/builders/town_maps/galar.py, Turffield's Gym room): the room's "wooloo" {"fences": [{"tiles", "mat",
"model", "at"}], "flock": [[x, y]...] (the Wooloo's own spots: each a person, "mon:831"), "yamper": [{"home", "box",
"trainer", "rest"}], "fresh_y"}; each wall a "barred" until "world:galar_wooloo:open:<k>"; the Wooloo and Yamper events
{"world": "galar_wooloo", "wooloo": true} / {"yamper": true}. walk_town calls start() as the room's people are set up (each arrival, and after a battle).
The walls are Shield's own bale models (dev/builders/galar_fx/turffield_bales.py: props prop_gl_tf_fence01/02; walk_town
asks props() here). Story flags: gl_tf_fences (walls down so far), gl_tf_wooloo (where the flock stands)."""
import random

AREA, ROOM = "TURFFIELD", "gym"
OPEN_FLAG, POS_FLAG = "gl_tf_fences", "gl_tf_wooloo"
DONE = ("gl_tf_field", "has_grass_badge")
YAMPER_EVERY = 26   # (frames between a Yamper's steps)
SINK = 40           # (frames a wall takes to sink away)


def done(story):
    return any(story.story_flags.get(f) for f in DONE)


def opened(story):
    try:
        return int(story.story_flags.get(OPEN_FLAG) or 0)
    except (TypeError, ValueError):
        return 0


def condition(story, arg):
    """"open:<k>": wall k is down (the flock has been on its mat, or the mission is cleared)."""
    what, _, rest = str(arg).partition(":")
    if what == "open":
        try:
            return done(story) or opened(story) > int(rest)
        except ValueError:
            return False
    return False


def _cfg(state):
    tm = getattr(state, "town_map", None)
    if not isinstance(tm, dict) or getattr(state, "room", None) != ROOM or getattr(state, "area_key", None) != AREA:
        return None
    return ((tm.get("rooms") or {}).get(ROOM) or {}).get("wooloo")


def here(state):
    return _cfg(state) is not None


def _flock(state, cfg):
    """The Wooloo's motions, in the flock's order."""
    mos = getattr(state, "motions", {}) or {}
    return [mos.get(tuple(h)) for h in cfg["flock"]]


def _yampers(state, cfg):
    mos = getattr(state, "motions", {}) or {}
    return [(y, mos.get(tuple(y["home"]))) for y in cfg["yamper"]]


def _save(state, cfg):
    state.game.story_manager.story_flags[POS_FLAG] = [list(m.pos) if m else list(h) for m, h in zip(_flock(state, cfg), cfg["flock"])]


def _reopen(state):
    if hasattr(state, "_bar_list") and hasattr(state, "_bar_met"):
        state.barred = {tuple(t): bar for bar in state._bar_list if not state._bar_met(bar) and state._bar_here(bar)
                        for t in bar.get("tiles", [])}
        if hasattr(state, "_rot_bars"):
            state.barred.update(state._rot_bars())


def _free(state, mo, t):
    return state._npc_free(t, mo) and not any(t in (o.pos, o.frm) for o in (getattr(state, "motions", {}) or {}).values()
                                               if o is not mo and not o.gone)


def _roll(state, cfg, mo, d, depth=0, side=True):
    """A Wooloo rolls a tile d (pushing a Wooloo in its way first); if it can't, sideways off the line. True if it moved."""
    if mo is None or mo.moving():
        return False
    flock = [m for m in _flock(state, cfg) if m is not None]
    t = (mo.pos[0] + d[0], mo.pos[1] + d[1])
    ahead = next((m for m in flock if m is not mo and m.pos == t), None)
    if ahead is not None and depth < 6:
        _roll(state, cfg, ahead, d, depth + 1, side=False)
    if _free(state, mo, t):
        mo.step_to(t)
        return True
    if not side:
        return False
    perp = [(d[1], d[0]), (-d[1], -d[0])]
    random.shuffle(perp)
    for p in perp:
        t = (mo.pos[0] + p[0], mo.pos[1] + p[1])
        if _free(state, mo, t):
            mo.step_to(t)
            return True
    return False


def _herd(state, cfg, p, d):
    """You stepped onto p going d: the Wooloo just ahead of you (and either side of ahead) roll away."""
    perp = (d[1], d[0])
    near = {(p[0] + d[0], p[1] + d[1]), (p[0] + d[0] + perp[0], p[1] + d[1] + perp[1]),
            (p[0] + d[0] - perp[0], p[1] + d[1] - perp[1])}
    moved = False
    for mo in sorted([m for m in _flock(state, cfg) if m is not None and m.pos in near],
                     key=lambda m: -(m.pos[0] * d[0] + m.pos[1] * d[1])):   # (the furthest ahead first)
        moved = _roll(state, cfg, mo, d) or moved
    return moved


def _on_mat(state, cfg, k):
    mat = {tuple(t) for t in cfg["fences"][k]["mat"]}
    flock = [m for m in _flock(state, cfg) if m is not None]
    return flock and all(m.pos in mat and not m.moving() for m in flock)


def _yamper_step(state, cfg, rng):
    story = state.game.story_manager
    flock = [m for m in _flock(state, cfg) if m is not None]
    for y, mo in _yampers(state, cfg):
        if mo is None or mo.moving() or story.story_flags.get(y["trainer"]):
            continue
        x0, y0, x1, y1 = y["box"]
        near = [m for m in flock if x0 <= m.pos[0] <= x1 and y0 <= m.pos[1] <= y1]
        if near and rng.random() < 0.6:   # (after the nearest Wooloo, to bowl it over)
            w = min(near, key=lambda m: abs(m.pos[0] - mo.pos[0]) + abs(m.pos[1] - mo.pos[1]))
            dx, dy = w.pos[0] - mo.pos[0], w.pos[1] - mo.pos[1]
            d = ((1 if dx > 0 else -1), 0) if abs(dx) >= abs(dy) and dx else (0, (1 if dy > 0 else -1) if dy else rng.choice((1, -1)))
        else:
            d = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
        t = (mo.pos[0] + d[0], mo.pos[1] + d[1])
        if not (x0 <= t[0] <= x1 and y0 <= t[1] <= y1):
            mo.facing = d
            continue
        w = next((m for m in flock if m.pos == t), None)
        if w is not None:   # (it barges into a Wooloo: the Wooloo rolls on)
            mo.facing = d
            if _roll(state, cfg, w, d):
                _save(state, cfg)
            continue
        if _free(state, mo, t):
            mo.step_to(t)


def _rest_yampers(state, cfg):
    """A beaten trainer's Yamper sits by them."""
    story = state.game.story_manager
    for y, mo in _yampers(state, cfg):
        if mo is not None and story.story_flags.get(y["trainer"]) and mo.pos != tuple(y["rest"]) and not mo.moving():
            mo.pos = mo.frm = tuple(y["rest"])
            mo.path = []
            mo.facing = (0, 1)


def _tick(state):
    cfg = _cfg(state)
    if cfg is None:
        state.__dict__.get("_tickers", {}).pop("galar_wooloo", None)
        return
    if state.__dict__.pop("_tf_enter", False):   # (the first frame, you placed: the arrival's own step)
        event(state, {"enter": True}, [], None)
        return
    story = state.game.story_manager
    sink = state.__dict__.setdefault("_tf_sink", {})
    for k in list(sink):
        sink[k] += 1
        if sink[k] >= SINK:
            del sink[k]
    if done(story):
        return
    p = tuple(state.player)
    last = state.__dict__.get("_tf_last")
    state._tf_last = p
    if last is not None and p != last and abs(p[0] - last[0]) + abs(p[1] - last[1]) == 1:
        if _herd(state, cfg, p, (p[0] - last[0], p[1] - last[1])):
            _save(state, cfg)
    _rest_yampers(state, cfg)
    busy = state._busy() if hasattr(state, "_busy") else False
    state._tf_n = getattr(state, "_tf_n", 0) + 1
    if state._tf_n % YAMPER_EVERY == 0 and not busy:
        _yamper_step(state, cfg, state.__dict__.setdefault("_tf_rng", random.Random(7)))
    k = opened(story)
    if k < len(cfg["fences"]) and not busy and _on_mat(state, cfg, k):
        story.story_flags[OPEN_FLAG] = k + 1
        sink[k] = 0
        _reopen(state)
        _save(state, cfg)
        n = len(cfg["flock"])
        last_wall = k + 1 == len(cfg["fences"])
        state.show_message(["All %d Wooloo are on the mat!" % n,
                            "The straw bales sank away. %s" % ("The way to the goal is open!" if last_wall else
                                                              "Herd the flock on to the next mat!")])


def _restore(state, cfg):
    story = state.game.story_manager
    saved = story.story_flags.get(POS_FLAG)
    spots = [tuple(t) for t in saved] if isinstance(saved, list) and len(saved) == len(cfg["flock"]) else \
        [tuple(t) for t in cfg["flock"]]
    for mo, t in zip(_flock(state, cfg), spots):
        if mo is not None:
            mo.pos = mo.frm = t
            mo.t = 1.0
            mo.path = []


def start(state):
    """The room's people are set up (walk_town._npc_init): the arrival is played out on the first frame."""
    if _cfg(state) is not None:
        state._tf_enter = True
        state.__dict__.setdefault("_tickers", {})["galar_wooloo"] = _tick


def reset(story):
    story.story_flags[OPEN_FLAG] = 0
    story.story_flags.pop(POS_FLAG, None)


def event(state, ev, lines, show):
    cfg = _cfg(state)
    if cfg is None:
        return
    story = state.game.story_manager
    if ev.get("enter"):   # (as you come in: from the entrance, the mission starts over; back from a battle, as it stood)
        if not done(story) and tuple(state.player)[1] >= int(cfg.get("fresh_y") or 0):
            reset(story)
        _restore(state, cfg)
        _rest_yampers(state, cfg)
        _reopen(state)
        state._tf_last = tuple(state.player)
        state.__dict__.setdefault("_tickers", {})["galar_wooloo"] = _tick
        return
    if ev.get("restart"):   # (the referee: the flock back to the start of the stretch you're on)
        k = opened(story)
        _restore(state, cfg)
        start = [tuple(t) for t in (cfg["fences"][k - 1]["mat"] if k else cfg["flock"])]
        for mo, t in zip(_flock(state, cfg), start):
            if mo is not None:
                mo.pos = mo.frm = t
                mo.t = 1.0
        _save(state, cfg)
        show(lines or ["..."])
        return
    if ev.get("yamper"):
        show(["Yamper: Yap! Yap yap!"] if not story.story_flags.get(ev.get("trainer") or "") else
             ["Yamper is having a rest by its Trainer."])
        return
    if ev.get("wooloo"):   # (walked into one: it rolls away from you)
        if done(story):
            return
        px, py = tuple(state.player)
        mos = [m for m in _flock(state, cfg) if m is not None and abs(m.pos[0] - px) + abs(m.pos[1] - py) == 1]
        f = tuple(getattr(state, "facing", (0, 1)) or (0, 1))
        mo = next((m for m in mos if m.pos == (px + f[0], py + f[1])), mos[0] if mos else None)
        if mo is None:
            return
        d = (mo.pos[0] - px, mo.pos[1] - py)
        if _roll(state, cfg, mo, d):
            _save(state, cfg)
        else:
            state.flash("Baa! The Wooloo can't roll that way.")


def props(state, sc, h):
    """[(prop, (x, y, z), flip)]: Shield's bale walls still standing (one sinking as it opens)."""
    cfg = _cfg(state)
    if cfg is None:
        return []
    from src.dungeon import live3d
    story = state.game.story_manager
    k_open = len(cfg["fences"]) if done(story) else opened(story)
    sink = state.__dict__.get("_tf_sink", {})
    out = []
    for k, f in enumerate(cfg["fences"]):
        if k < k_open and k not in sink:
            continue
        p = live3d.prop(state.game, "gl_tf_" + f["model"])
        if p is None:
            continue
        x, y = f["at"]
        drop = (sink[k] / float(SINK)) * float(f.get("tall") or 3.0) if k in sink else 0.0
        out.append((p, (x + 0.5, h(int(x), int(y)) - drop, sc.wz(x, y) + 0.5), False))
    return out
