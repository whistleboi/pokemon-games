"""Paldea's picnics and Eggs (gap G8, 12-15): set up a picnic anywhere out in the fields (a map marked "picnic" by
dev/builders/town_maps/paldea.py - not in towns or Team Star's bases, as in Scarlet). Scarlet's own picnic table, chairs
and basket (kanto_handoff/paldea_rom_tools/picnic_props.py -> assets/3d/unova/prop_sv_picnic_*.npz) stand in front of
you on the 3D map, and your team comes out around them (their walking sprites). Your team is healed as it comes out.

  (live, 12-15: you walk round it, and your team wanders, chases one another, naps and knocks a ball about - roam(); face
  one, or tap it, to pet or wash it; the PICNIC button, or the table, opens this menu)
  PLAY       the ball game with everyone (src/world/paldea_picnic_games.py): friendship and affection up, once a picnic
  WASH       wash one Pokemon (the same file): friendship and affection up, once each a picnic
  BASKET     the Eggs found in the basket: while you picnic, two of your team that could breed (breeding.py's rules,
             Ditto too) leave an Egg there now and then - a roll every EGG_EVERY_MS, at EGG_CHANCE (more with the Oval
             Charm), 10 at most, as Scarlet's basket. Taken: onto your team, or to the PC when it's full.
  SANDWICH   make a sandwich from your ingredients: its three Meal Powers (src/world/paldea_sandwich.py, G9), and the
             sandwich itself on the table (Scarlet's own model)
  PACK UP    the set is packed away.
Eggs hatch as you walk in Paldea too (Scarlet's Eggs hatch by steps): WALK_PER_TRIP steps count as one of the trips
breeding.on_travel counts (Flame Body and the like double it).

state._picnic = {"at": table tile, "spots": [(x, y) per team member], "t": ms of the last basket roll, "basket": [Eggs],
                 "played": bool, "washed": [team indexes], "mons": [each member's {"p", "to", "act", "wait", "way"}],
                 "ball": the team's own {"p", "v"}}."""
import math
import random

import pygame

from src.minigames.base import name_of

EGG_EVERY_MS = 30000
EGG_CHANCE = 0.5
OVAL_CHANCE = 0.75
BASKET_MAX = 10
WALK_PER_TRIP = 40
WALK_FLAG = "pd_egg_walk"
REACH = 8                 # (tiles from the table: how far you can walk while the picnic is out)
STROLL, DASH = 1.3, 3.2   # (tiles a second)
SCALE = 1.0   # (props a metre a tile: the maps' tiles are 2 m, but people stand 1.5 tiles (3 m) tall, so true size looked tiny)
BALL = "sv_picnic_ball"
TABLE, CHAIR, BASKET, SANDWICH = "sv_picnic_table", "sv_picnic_chair", "sv_picnic_basket", "sv_sandwich"


def _story(state):
    return state.game.story_manager


def in_paldea(story):
    return str(story.get_current_region() or "").upper() == "PALDEA"


def can(state):
    """Here: a picnic can be set up (a field, outdoors, on the 3D map, not riding)."""
    tm = getattr(state, "town_map", None)
    if not isinstance(tm, dict) or not tm.get("picnic") or getattr(state, "room", None):
        return False
    if getattr(state, "_picnic", None) or getattr(state, "_ride", None) or getattr(state, "_glide", None):
        return False
    live = getattr(state, "_live", None)
    return bool(live and live())


def _open(state, t):
    ok = getattr(state, "_open", None)   # (WalkTownState._open: walkable, nobody standing there)
    try:
        return bool(ok(t)) if ok else True
    except Exception:  # noqa: BLE001
        return False


def place(state):
    """Where the table goes (two tiles ahead of you) and where each of your team stands round it, or None."""
    px, py = state.player
    fx, fy = getattr(state, "facing", (0, 1)) or (0, 1)
    at = (px + 2 * fx, py + 2 * fy)
    if not _open(state, at):
        return None
    ring = [(at[0] + dx, at[1] + dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2), (2, 2), (-2, 2), (2, -2), (-2, -2),
                                                    (3, 1), (-3, 1), (1, 3), (-1, 3))]
    ring = [t for t in ring if t != (px, py) and _open(state, t)]
    team = [p for p in _story(state).player_team if p and not getattr(p, "is_egg", False)]
    return at, ring[:len(team)]


def start(state, now=None):
    from src.states.overworld.common import _say_then
    got = place(state)
    if got is None:
        return _say_then(state, ["There's no room for a picnic here."], lambda: None)
    at, spots = got
    state._picnic = {"at": at, "spots": spots, "t": pygame.time.get_ticks() if now is None else now, "basket": [],
                     "played": False, "washed": []}
    _settle(state._picnic)
    from src.states.overworld.area_transition import heal_team
    heal_team(state.game)
    _say_then(state, ["You set up a picnic! Your Pokemon come out to play.", "Your team is fully healed."],
              lambda: menu(state))


def on(state):
    """A picnic is out where you are."""
    return bool(getattr(state, "_picnic", None)) and not getattr(state, "room", None)


def blocks(state, t):
    """The table, the chairs and the basket are in the way, and you stay by the picnic while it's out."""
    if not on(state):
        return False
    dx, dy = t[0] - state._picnic["at"][0], t[1] - state._picnic["at"][1]
    return (abs(dx) <= 1 and dy == 0) or (dx, dy) == (1, 1) or max(abs(dx), abs(dy)) > REACH


# --------------------------------------------------------------------------------------- your team, on its own (12-15)
def _settle(pic):
    """Each member where it came out; the ball lying by the table."""
    pic["mons"] = [{"p": [float(x), float(y)], "to": None, "act": "look", "wait": 1.0 + 0.6 * i, "way": (0, 1)} for i, (x, y) in enumerate(pic["spots"])]
    pic["ball"] = {"p": [pic["at"][0] - 1.6, pic["at"][1] + 1.4], "v": [0.0, 0.0]}
    pic["tick"] = None


def _free(state, p):
    return _open(state, (int(round(p[0])), int(round(p[1]))))


def _clear(state, a, b):
    """Open ground all the way from a to b."""
    n = max(1, int(math.dist(a, b) * 3))
    return all(_free(state, (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)) for i in range(1, n + 1))


def _somewhere(state, pic, a, rng, near=4.5):
    """A place by the table it can walk to from a, or None."""
    for _ in range(8):
        r, d = rng.uniform(2.0, near), rng.uniform(0, 2 * math.pi)
        q = [pic["at"][0] + math.cos(d) * r, pic["at"][1] + math.sin(d) * r]
        if math.dist(a, q) > 1.0 and _clear(state, a, q):
            return q
    return None


def _roll(state, pic, dt):
    """The ball rolls on, slower and slower, and back off whatever it meets."""
    ball = pic["ball"]
    v = ball["v"]
    if abs(v[0]) + abs(v[1]) <= 0.05:
        ball["v"] = [0.0, 0.0]
        return
    q = [ball["p"][0] + v[0] * dt, ball["p"][1] + v[1] * dt]
    if _free(state, q) and math.dist(q, pic["at"]) < REACH - 1:
        k = max(0.0, 1 - 1.1 * dt)
        ball["p"], ball["v"] = q, [v[0] * k, v[1] * k]
    else:
        ball["v"] = [-v[0] * 0.5, -v[1] * 0.5]


def _next(state, pic, m, rng):
    """What it does next, after standing about or a nap."""
    mons, p = pic["mons"], m["p"]
    roll = rng.random()
    others = [i for i, o in enumerate(mons) if o is not m and o["act"] not in ("nap", "chase")]
    if roll < 0.30 and _clear(state, p, pic["ball"]["p"]):
        m["act"], m["wait"] = "ball", 5.0
    elif 0.30 <= roll < 0.50 and others:
        m["act"], m["wait"], m["who"] = "chase", rng.uniform(2.5, 5.0), rng.choice(others)
    elif 0.50 <= roll < 0.62:
        m["act"], m["wait"] = "nap", rng.uniform(6.0, 12.0)
    else:
        m["to"] = _somewhere(state, pic, p, rng)
        m["act"], m["wait"] = ("stroll", 0.0) if m["to"] else ("look", 1.0)


def roam(state, dt, rng=random):
    """dt seconds of your team's own picnic: each strolls, stands looking about, naps, chases another, or runs up to the
    ball and knocks it on."""
    pic = state._picnic
    if "mons" not in pic:
        _settle(pic)
    _roll(state, pic, dt)
    mons, ball = pic["mons"], pic["ball"]
    for m in mons:
        p = m["p"]
        if m["act"] in ("look", "nap"):
            m["wait"] -= dt
            if m["wait"] <= 0:
                _next(state, pic, m, rng)
            continue
        m["fled"] = max(0.0, m.get("fled", 0.0) - dt)
        m["wait"] -= dt
        goal, speed, near = m["to"], DASH if m["fled"] > 0 else STROLL, 0.05
        if m["act"] == "ball":
            goal, speed, near = ball["p"], DASH, 0.55
        elif m["act"] == "chase":
            o = mons[m["who"]]
            goal, speed, near = o["p"], DASH * 0.8, 0.9
            if o["act"] in ("look", "stroll") and not o.get("fled") and math.dist(p, goal) < 2.0:   # (it runs for it)
                away = _somewhere(state, pic, o["p"], rng)
                if away:
                    o.update(act="stroll", to=away, fled=1.5)
        d = math.dist(p, goal)
        if d <= near or (m["act"] in ("ball", "chase") and m["wait"] <= 0):
            if m["act"] == "ball" and d <= near:   # (knocked on the way it was running, or back to the middle)
                ang = math.atan2(ball["p"][1] - p[1], ball["p"][0] - p[0]) + rng.uniform(-0.7, 0.7)
                if math.dist(ball["p"], pic["at"]) > 4.5:
                    ang = math.atan2(pic["at"][1] - p[1], pic["at"][0] - p[0]) + rng.uniform(0.4, 0.9)
                ball["v"] = [math.cos(ang) * 4.0, math.sin(ang) * 4.0]
            m["act"], m["wait"], m["to"] = "look", rng.uniform(0.8, 4.0), None
            continue
        step = min(d, speed * dt)
        q = [p[0] + (goal[0] - p[0]) / d * step, p[1] + (goal[1] - p[1]) / d * step]
        m["way"] = (1 if goal[0] > p[0] else -1, 0) if abs(goal[0] - p[0]) >= abs(goal[1] - p[1]) else (0, 1 if goal[1] > p[1] else -1)
        if _free(state, q) or not _free(state, p):
            m["p"] = q
        else:
            m["act"], m["wait"], m["to"] = "look", rng.uniform(0.5, 1.5), None


def team(state):
    """[(index on your team, Pokemon)] out at the picnic."""
    return [(i, p) for i, p in enumerate(_story(state).player_team) if p and not getattr(p, "is_egg", False)]


def out(state):
    """[(index on your team, Pokemon, where it is)] of those that found room to come out."""
    return [(i, p, m) for (i, p), m in zip(team(state), state._picnic.get("mons") or [])]


def who(state, t):
    """The team member standing at tile t (its team index), or None."""
    if not on(state):
        return None
    near = sorted((math.dist(m["p"], t), i) for i, _p, m in out(state))
    return near[0][1] if near and near[0][0] <= 0.8 else None


def touch(state, t):
    """You face (or tap, beside you) tile t: the table opens the menu, one of your Pokemon is there to pet or wash. True if so."""
    i = who(state, t)
    if i is None:
        if on(state) and abs(t[0] - state._picnic["at"][0]) <= 1 and t[1] == state._picnic["at"][1]:
            menu(state)
            return True
        return False
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    p = _story(state).player_team[i]

    def chose(v):
        state.game.change_state(state)
        if v == "pet":
            _say_then(state, pet(state, i), lambda: None)
        elif v == "wash":
            wash_game(state, i, lambda: None)
    state.game.change_state(PickListState(state.game, state, name_of(p), [("PET", "pet"), ("WASH", "wash")], chose))
    return True


def pet(state, i):
    from src.pokemon import affection
    p = _story(state).player_team[i]
    done = state._picnic.setdefault("petted", [])
    for j, _p, m in out(state):
        if j == i:
            m["act"], m["wait"] = "look", 2.5
    if i not in done:
        done.append(i)
        affection.add(p, 1, daily=False)
    return ["You gave %s a pat." % name_of(p),
            ("%s leans into your hand. It couldn't be happier!" if affection.get(p) >= 150 else "%s looks pleased!") % name_of(p)]


def pairs(game, team):
    """The first two of your team that could leave an Egg, or None."""
    from src.pokemon import breeding
    mons = [p for p in team if p and not getattr(p, "is_egg", False)]
    for i, a in enumerate(mons):
        for b in mons[i + 1:]:
            if breeding.compatible(game, a, b)[0]:
                return a, b
    return None


def eggs_due(state, now=None, rng=random):
    """Rolls for the basket since the last look: an Egg at each roll that comes up. -> how many were added."""
    pic = state._picnic
    now = pygame.time.get_ticks() if now is None else now
    from src.world import meals
    every = int(EGG_EVERY_MS / (1 + meals.level_of(state.game, "egg")))   # (Egg Power: rolls 2x / 3x / 4x as often)
    n = int(max(0, now - pic["t"]) // every)
    pic["t"] += n * every
    pair = pairs(state.game, _story(state).player_team)
    if not pair:
        return 0
    from src.pokemon import breeding
    chance = OVAL_CHANCE if _story(state).inventory.get("OVAL_CHARM", 0) > 0 else EGG_CHANCE
    added = 0
    for _ in range(n):
        if len(pic["basket"]) >= BASKET_MAX:
            break
        if rng.random() < chance:
            pic["basket"].append(breeding.make_egg(state.game, *pair, rng=rng))
            added += 1
    return added


def take_basket(state):
    """The basket's Eggs onto your team (the PC once it's full). -> lines."""
    story = _story(state)
    eggs, state._picnic["basket"] = state._picnic["basket"], []
    to_pc = 0
    for e in eggs:
        if len(story.player_team) < 6:
            story.player_team.append(e)
        else:
            slot = next((i for i, p in enumerate(story.pc_pokemon) if p is None), None)
            if slot is None:
                story.pc_pokemon.append(e)
            else:
                story.pc_pokemon[slot] = e
            to_pc += 1
    if not eggs:
        return ["The basket is empty."]
    out = ["You found %d Egg%s in the basket!" % (len(eggs), "s" if len(eggs) > 1 else "")]
    if to_pc:
        out.append("%d went to the PC." % to_pc)
    return out


def play(state, hits=None):
    """After a ball game (hits: how many times you hit it; None: just tossed about, with no 3D map). -> lines."""
    from src.pokemon import items, affection
    pic = state._picnic
    if hits == 0:
        return ["The ball got away from you. Your Pokemon are ready when you are!"]
    score = ["You tossed a ball around with your Pokemon!"] if hits is None else \
        ["You kept the ball going for %d hit%s!" % (hits, "" if hits == 1 else "s")]
    if pic["played"]:
        return score + ["Your Pokemon could play like this all day."]
    pic["played"] = True
    for p in _story(state).player_team:
        if p and not getattr(p, "is_egg", False):
            items.friend_gain(p, 1)
            affection.add(p, 2 + (hits or 0) // 5, daily=False)
    return score + ["Everyone had a great time."]


def _is_live(state):
    live = getattr(state, "_live", None)
    return bool(live and live())


def ball_game(state, then):
    """The ball game on the 3D map, then its lines and then()."""
    from src.states.overworld.common import _say_then
    mons = [p for _i, p in team(state)]
    if not mons or not _is_live(state):
        return _say_then(state, play(state), then)
    from src.world.paldea_picnic_games import BallGame
    at = state._picnic["at"]
    spots = [(at[0] + dx, at[1] + dy) for dx, dy in ((0, 5), (5, 0), (-5, 0), (0, -5), (0, 4), (4, 0), (-4, 0), (0, -4))]
    spot = next((c for c in spots if all(_open(state, (c[0] + a, c[1] + b)) for a in (-2, 0, 2) for b in (-2, 0, 2))), tuple(state.player))
    state.game.change_state(BallGame(state.game, state, mons, spot, lambda hits: _say_then(state, play(state, hits or 0), then)))


def wash_game(state, i, then):
    """Wash team member i on the 3D map, then its lines and then()."""
    from src.states.overworld.common import _say_then
    if i in state._picnic["washed"] or not _is_live(state):
        return _say_then(state, wash(state, i), then)
    from src.world.paldea_picnic_games import WashGame
    at = next((tuple(m["p"]) for j, _p, m in out(state) if j == i), tuple(state.player))
    state.game.change_state(WashGame(state.game, state, _story(state).player_team[i], at,
                                     lambda ok: _say_then(state, wash(state, i), then) if ok else then()))


def wash(state, i):
    from src.pokemon import items, affection
    pic = state._picnic
    p = _story(state).player_team[i]
    if i in pic["washed"]:
        return ["%s is already sparkling clean!" % name_of(p)]
    pic["washed"].append(i)
    items.friend_gain(p, 1)
    affection.add(p, 3, daily=False)
    return ["You washed %s with a sponge and rinsed it off." % name_of(p), "%s is sparkling clean and looks happy!" % name_of(p)]


def end(state):
    left = len(state._picnic["basket"]) if getattr(state, "_picnic", None) else 0
    state._picnic = None
    return ["You packed up the picnic."] + (["(The Eggs left in the basket went with it.)"] if left else [])


def menu(state):
    from src.states.overworld.common import _say_then
    from src.states.systems.pick_list import PickListState
    game = state.game
    if not getattr(state, "_picnic", None):
        return
    eggs_due(state)
    n = len(state._picnic["basket"])
    rows = [("SANDWICH", "sandwich"), ("PLAY", "play"), ("WASH", "wash"), ("BASKET (%d)" % n if n else "BASKET", "basket"),
            ("PACK UP", "end")]

    def chose(v):
        game.change_state(state)
        if v == "sandwich":
            from src.world import paldea_sandwich
            return paldea_sandwich.make(state, lambda: menu(state))
        if v == "play":
            return ball_game(state, lambda: None)
        if v == "basket":
            return _say_then(state, take_basket(state), lambda: menu(state))
        if v == "wash":
            names = [(name_of(p) + (" (clean)" if i in state._picnic["washed"] else ""), i) for i, p in team(state)]

            def washed(i):
                game.change_state(state)
                if i is None:
                    return menu(state)
                wash_game(state, i, lambda: None)
            return game.change_state(PickListState(game, state, "WASH WHO?", names, washed))
        if v == "end":   # (backed out: the picnic goes on, you walk round it)
            _say_then(state, end(state), lambda: None)
    game.change_state(PickListState(game, state, "PICNIC", rows, chose))


# ------------------------------------------------------------------------------------------- on the 3D map
def props(state, sc, h, ball=True):
    """The table, two chairs, the basket and (ball) the ball your team plays with, in Scarlet's own models: [(prop, (x, y, z), flip, (yaw, tilt, scale))]."""
    pic = getattr(state, "_picnic", None)
    if not pic:
        return []
    from src.dungeon import live3d
    k = SCALE
    tx, ty = pic["at"]
    out = []
    for name, dx, dz, yaw in ((TABLE, 0.0, 0.0, 0.0), (CHAIR, -1.3, 0.0, 90.0), (CHAIR, 1.3, 0.0, -90.0), (BASKET, 1.1, 1.2, 0.0)):
        p = live3d.prop(state.game, name)
        if p is not None:
            out.append((p, (tx + 0.5 + dx, h(tx, ty), sc.wz(tx, ty) + 0.5 + dz), False, (yaw, 0.0, k)))
    toy = live3d.prop(state.game, BALL) if ball and pic.get("ball") else None
    if toy is not None:
        bx, by = pic["ball"]["p"]
        out.append((toy, (bx + 0.5, h(bx, by) + 0.2, sc.wz(int(bx), int(by)) + (by - int(by)) + 0.5), False, ((bx + by) * 150 % 360, 0.0, 2.0)))
    if pic.get("sandwich"):   # (the one you made, on the table: Scarlet's own sandwich model)
        p = live3d.prop(state.game, SANDWICH)
        if p is not None:
            out.append((p, (tx + 0.5, h(tx, ty) + 0.76 * k, sc.wz(tx, ty) + 0.5), False, (0.0, 0.0, k * 3.0)))   # (3x: our people stand twice life size)
    return out


def sprites(state, put):
    """Your team at the picnic, each at its own thing (time moves on for them as they're drawn)."""
    pic = getattr(state, "_picnic", None)
    if not pic:
        return
    from src.states.overworld import dungeon as dn
    from src.states.overworld.walk_town import LIVE_SPRITE
    now = pygame.time.get_ticks()
    was, pic["tick"] = pic.get("tick"), now
    roam(state, min(0.1, (now - was) / 1000.0) if was is not None else 0.0)
    for _i, p, m in out(state):
        way = m["way"]
        if m["act"] == "look" and m["wait"] > 1.0:   # (turned to you while it stands about)
            dx, dy = state.player[0] - m["p"][0], state.player[1] - m["p"][1]
            way = (1 if dx > 0 else -1, 0) if abs(dx) >= abs(dy) else (0, 1 if dy > 0 else -1)
        way = state._live_face(way) if hasattr(state, "_live_face") else way
        img = state._icon(p, dn.TILE, flip=way[0] > 0, facing=way)
        if img is None:
            continue
        tall = dn.follower_height(p, img, LIVE_SPRITE)
        if m["act"] == "nap":   # (lying down: low, and breathing)
            k = 0.62 + 0.03 * math.sin(now / 450.0)
            img = dn.same_kind(pygame.transform.scale(img, (img.get_width(), max(1, int(img.get_height() * k)))), img)
            tall *= k
        put(img, m["p"][0], m["p"][1], tall=tall)


# ------------------------------------------------------------------------------------------- Eggs hatch as you walk
def walked(game, rng=random):
    """A step in Paldea with an Egg on your team: every WALK_PER_TRIP steps, one trip towards hatching.
    -> the party index of an Egg ready to hatch, or None."""
    story = game.story_manager
    if not in_paldea(story):
        return None
    team = story.player_team
    if not any(p is not None and getattr(p, "is_egg", False) for p in team):
        return None
    n = int(story.story_flags.get(WALK_FLAG, 0) or 0) + 1
    from src.world import meals
    if n < WALK_PER_TRIP / meals.EGG_LV.get(meals.level_of(game, "egg"), 1.0):   # (Egg Power: hatched faster, G9)
        story.story_flags[WALK_FLAG] = n
        return None
    story.story_flags[WALK_FLAG] = 0
    from src.pokemon import breeding, abilities as ablib
    helpers = any(p and not getattr(p, "is_egg", False) and ablib.ability(game, p) in breeding.HATCH_HELPERS for p in team)
    ready = None
    for i, p in enumerate(team):
        if p is not None and getattr(p, "is_egg", False):
            p.egg_steps = getattr(p, "egg_steps", 0) + (2 if helpers else 1)
            if p.egg_steps >= breeding.HATCH_TRAVELS and ready is None:
                ready = i
    if ready is not None:
        story.story_flags["eggs_hatched"] = int(story.story_flags.get("eggs_hatched", 0) or 0) + 1
    return ready


def walked_line(game):
    """Anything to say as you walk in Paldea: a Titan's Herba Mystica from Arven (src/world/paldea_sandwich.py)."""
    story = game.story_manager
    if not in_paldea(story):
        return None
    from src.world import paldea_sandwich
    return paldea_sandwich.titan_herbs(story)


def hatch(state, i):
    """The Egg at party index i hatches, as on a trip (area_transition's)."""
    from src.pokemon import breeding
    from src.states.systems import EvolutionState
    game = state.game
    egg = game.story_manager.player_team[i]
    game.change_state(EvolutionState(game, egg, breeding.species_id(game, egg), i, next_form=egg.form or "normal",
                                     context="party", return_state=state))
