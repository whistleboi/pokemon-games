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
    return {t for t in spots(ds.area_key, m["art"]) if f"{t[0]},{t[1]}" not in done}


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

    def done(got):
        ds.walk_goal = None
        if not got:
            ds.say(["Nothing came out of the wall this time."])
            return
        ds.say([f"You dug up {'an' if forms.item_label(i)[:1] in 'AEIOU' else 'a'} {forms.item_label(i).upper()}!" for i in got]
               + (["(Spheres go in the Underground's own pouch.)"] if any(mining.is_sphere(i) for i in got) else []))

    ds.game.change_state(MiningState(ds.game, ds, mining.new_wall(story), done))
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
