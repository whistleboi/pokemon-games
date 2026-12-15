"""Paldea's picnics and Eggs (gap G8, 12-15): set up a picnic anywhere out in the fields (a map marked "picnic" by
dev/builders/town_maps/paldea.py - not in towns or Team Star's bases, as in Scarlet). Scarlet's own picnic table, chairs
and basket (kanto_handoff/paldea_rom_tools/picnic_props.py -> assets/3d/unova/prop_sv_picnic_*.npz) stand in front of
you on the 3D map, and your team comes out around them (their walking sprites). Your team is healed as it comes out.

  PLAY       a ball game with everyone: friendship and affection up, once a picnic
  WASH       wash one Pokemon: friendship and affection up, once each a picnic
  BASKET     the Eggs found in the basket: while you picnic, two of your team that could breed (breeding.py's rules,
             Ditto too) leave an Egg there now and then - a roll every EGG_EVERY_MS, at EGG_CHANCE (more with the Oval
             Charm), 10 at most, as Scarlet's basket. Taken: onto your team, or to the PC when it's full.
  SANDWICH   make a sandwich from your ingredients: its three Meal Powers (src/world/paldea_sandwich.py, G9), and the
             sandwich itself on the table (Scarlet's own model)
  PACK UP    the set is packed away.
Eggs hatch as you walk in Paldea too (Scarlet's Eggs hatch by steps): WALK_PER_TRIP steps count as one of the trips
breeding.on_travel counts (Flame Body and the like double it).

state._picnic = {"at": table tile, "spots": [(x, y) per team member], "t": ms of the last basket roll, "basket": [Eggs],
                 "played": bool, "washed": [team indexes]}."""
import random

import pygame

EGG_EVERY_MS = 30000
EGG_CHANCE = 0.5
OVAL_CHANCE = 0.75
BASKET_MAX = 10
WALK_PER_TRIP = 40
WALK_FLAG = "pd_egg_walk"
SCALE = 1.0   # (props a metre a tile: the maps' tiles are 2 m, but people stand 1.5 tiles (3 m) tall, so true size looked tiny)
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
    from src.states.overworld.area_transition import heal_team
    heal_team(state.game)
    _say_then(state, ["You set up a picnic! Your Pokemon come out to play.", "Your team is fully healed."],
              lambda: menu(state))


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


def play(state):
    from src.pokemon import items, affection
    pic = state._picnic
    if pic["played"]:
        return ["Your Pokemon are resting after the ball game."]
    pic["played"] = True
    for p in _story(state).player_team:
        if p and not getattr(p, "is_egg", False):
            items.friend_gain(p, 1)
            affection.add(p, 2, daily=False)
    return ["You tossed a ball around with your Pokemon!", "Everyone had a great time."]


def wash(state, i):
    from src.pokemon import items, affection
    pic = state._picnic
    p = _story(state).player_team[i]
    if i in pic["washed"]:
        return ["%s is already sparkling clean!" % p.display_name]
    pic["washed"].append(i)
    items.friend_gain(p, 1)
    affection.add(p, 3, daily=False)
    return ["You washed %s with a sponge and rinsed it off." % p.display_name, "%s is sparkling clean and looks happy!" % p.display_name]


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
            return _say_then(state, play(state), lambda: menu(state))
        if v == "basket":
            return _say_then(state, take_basket(state), lambda: menu(state))
        if v == "wash":
            team = [(p.display_name, i) for i, p in enumerate(_story(state).player_team) if p and not getattr(p, "is_egg", False)]

            def washed(i):
                game.change_state(state)
                if i is None:
                    return menu(state)
                _say_then(state, wash(state, i), lambda: menu(state))
            return game.change_state(PickListState(game, state, "WASH WHO?", team, washed))
        _say_then(state, end(state), lambda: None)   # (PACK UP, or backed out)
    game.change_state(PickListState(game, state, "PICNIC", rows, chose))


# ------------------------------------------------------------------------------------------- on the 3D map
def props(state, sc, h):
    """The table, two chairs and the basket, in Scarlet's own models: [(prop, (x, y, z), flip, (yaw, tilt, scale))]."""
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
    if pic.get("sandwich"):   # (the one you made, on the table: Scarlet's own sandwich model)
        p = live3d.prop(state.game, SANDWICH)
        if p is not None:
            out.append((p, (tx + 0.5, h(tx, ty) + 0.76 * k, sc.wz(tx, ty) + 0.5), False, (0.0, 0.0, k * 3.0)))   # (3x: our people stand twice life size)
    return out


def sprites(state, put):
    """Your team round the table, each facing it."""
    pic = getattr(state, "_picnic", None)
    if not pic:
        return
    from src.states.overworld import dungeon as dn
    from src.states.overworld.walk_town import LIVE_SPRITE
    team = [p for p in _story(state).player_team if p and not getattr(p, "is_egg", False)]
    tx, ty = pic["at"]
    for p, (x, y) in zip(team, pic["spots"]):
        way = ((tx > x) - (tx < x), 0) if abs(tx - x) >= abs(ty - y) else (0, (ty > y) - (ty < y))
        img = state._icon(p, dn.TILE, flip=way[0] > 0, facing=way)
        put(img, x, y, tall=dn.follower_height(p, img, LIVE_SPRITE) if img is not None else None)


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
