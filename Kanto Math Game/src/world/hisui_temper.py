"""Hisui's wild Pokemon by their temperaments, and blacking out (Legends: Arceus; canon gaps G10b, 12-15).

The game's own temperaments (poke_ai.bin -> assets/data/hisui_temper.json, dev/builders/hisui_temper.py):
- skittish (PLA's "coward": Starly, Wurmple...): keeps away from you, and once it has seen you for FLEE_S seconds it's
  gone - unless you sneak up or throw first;
- aggressive ("warlike": Shinx, Ponyta...; every alpha): comes for you, and when it reaches you it hits you first -
  HIT of your HP (an alpha twice that) - then it's the usual throw-or-battle;
- calm ("mild": Bidoof, Pikachu...): wanders, paying you no mind.
Your own HP (PLA's; ours 100) refills after REST_S seconds with nothing hitting you. At 0 you black out (PLA's): you
drop some of what you carry - up to DROP_STACKS of your crafting things, half of each - in a satchel where you fell, and
wake up at the last camp or the village. The satchel lies there (PLA's Lost Satchel icon) till you walk over it: all of
it back. Ours (PLA's own goes to other players online, and you can't get yours back): one dropped satchel at a time.
Hooks: hisui_spawns._put (temper), hisui_field.tick (tick), hisui_distortion_fx.draw (draw).
"""
import json
import math
import os
import random
import time

MAX_HP = 100
HIT = 25
REST_S = 8.0          # (seconds with nothing hitting you before your HP refills)
REFILL = 20.0         # (HP a second, once it does)
FLEE_S = 4.0          # (seconds a skittish one stays once it has seen you)
DROP_STACKS = 5
DROPPED = "hi_dropped_satchel"   # ({"map", "at": [x, y], "items": {item: n}}: the satchel you dropped)
ICON = "LOST_SATCHEL"            # (PLA's own Lost Satchel, as G1's: lies on the floor, picked up by walking over it)
TEMPERS = {"aggressive": "chase", "skittish": "shy", "calm": "wander"}
_DATA = None


def data():
    global _DATA
    if _DATA is None:
        try:
            with open(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "data", "hisui_temper.json"),
                      encoding="utf-8") as f:
                _DATA = json.load(f)
        except (OSError, ValueError):
            _DATA = {}
    return _DATA


def of(mon):
    """skittish / aggressive / calm (an alpha always aggressive; a species the file doesn't have: calm)."""
    if getattr(mon, "alpha", False):
        return "aggressive"
    return data().get(str(getattr(mon, "id", "")), "calm")


def dress(mover):
    """A new wild one on a Hisui map: its temperament, the map's way of moving for it."""
    t = mover._hi_temper = of(mover.payload)
    mover.temper = TEMPERS[t]
    return t


# ---------------------------------------------------------------------------------------------------------- your HP
def hp(ds):
    return float(getattr(ds, "_hi_hp", MAX_HP))


def hurt(ds, n, now=None):
    ds._hi_hp = max(0.0, hp(ds) - n)
    ds._hi_hit_at = time.time() if now is None else now
    return ds._hi_hp


def _refill(ds, now, dt):
    if hp(ds) < MAX_HP and now - float(getattr(ds, "_hi_hit_at", 0) or 0) >= REST_S:
        ds._hi_hp = min(float(MAX_HP), hp(ds) + REFILL * dt)


# ------------------------------------------------------------------------------------------------- the satchel dropped
def _droppable(story):
    from src.world import hisui_craft as HC
    keys = set(HC.ANVIN_STOCK) | {i for _f, its in HC.TULI_STOCK for i in its} | {r[0] for r in HC.RECIPES}
    return [k for k in sorted(keys) if HC.have(story, k) > 0]


def drop(story, area_key, at, rng=None):
    """Black out: up to DROP_STACKS of your crafting things, half of each (rounded up), go into a satchel left here.
    The satchel before it (not picked up) is lost. Returns {item: n}."""
    from src.world import hisui_craft as HC
    rng = rng or random.Random()
    stacks = _droppable(story)
    rng.shuffle(stacks)
    items = {}
    for k in stacks[:DROP_STACKS]:
        n = int(math.ceil(HC.have(story, k) / 2.0))
        HC._take(story, k, n)
        items[k] = n
    story.story_flags[DROPPED] = {"map": str(area_key), "at": [int(at[0]), int(at[1])], "items": items}
    return items


def pick_up(story):
    """Your satchel, walked over: everything in it back. Returns {item: n} (empty: none)."""
    from src.world import hisui_craft as HC
    d = story.story_flags.pop(DROPPED, None) or {}
    for k, n in (d.get("items") or {}).items():
        HC._give(story, k, int(n))
    return dict(d.get("items") or {})


def _satchel(ds):
    """Your dropped satchel on its map's floor (PLA's Lost Satchel); walked over (the map's pick-up): it's yours again."""
    story = ds.game.story_manager
    if int(story.inventory.get(ICON, 0) or 0) > 0 and story.story_flags.get(DROPPED):
        d = story.story_flags[DROPPED]
        here = d.get("map") == ds.area_key and abs(ds.run.player[0] - d["at"][0]) + abs(ds.run.player[1] - d["at"][1]) <= 1
        if here:
            story.inventory[ICON] -= 1
            if story.inventory[ICON] <= 0:
                story.inventory.pop(ICON, None)
            got = pick_up(story)
            from src.world import hisui_craft as HC
            _flash(ds, "It's your own satchel! You got back: " + ", ".join("%s x%d" % (HC.label(k), n) for k, n in got.items()))
    d = story.story_flags.get(DROPPED)
    if d and d.get("map") == ds.area_key:
        at = tuple(d["at"])
        if at not in ds.run.floor.items:
            ds.run.floor.items[at] = ICON


def _flash(ds, line):
    if hasattr(ds, "flash"):
        try:
            ds.flash(line, 240)
            return
        except Exception:
            pass
    if hasattr(ds, "say"):
        ds.say([line])


def black_out(ds, rng=None):
    """Your HP at 0: the encounter's off, a satchel dropped here, and you wake at the last camp (or the village)."""
    game, story = ds.game, ds.game.story_manager
    mover = getattr(ds, "encounter", None)
    ds.encounter = None
    ds.mode = "MAP"
    if mover is not None:
        mover.alert = False
    items = drop(story, ds.area_key, ds.run.player, rng)
    ds._hi_hp = float(MAX_HP)
    from src.world import hisui_craft as HC
    lines = ["You blacked out!"] + (["You dropped your satchel: " + ", ".join("%s x%d" % (HC.label(k), n) for k, n in items.items())
                                     + ". It's still where you fell."] if items else []) + [
        "...You came to back at camp, shaken but unhurt."]
    dest, _ = story.whiteout_destination()
    try:
        from src.states.overworld import AreaTransitionState
        game.change_state(AreaTransitionState(game, dest, initial_message=lines[0]))
        if len(lines) > 1 and hasattr(game, "show_dialogue"):
            game.show_dialogue(lines[1:])
    except Exception:
        story.current_area_key = dest
    return items


# ----------------------------------------------------------------------------------------------------------- each look
def tick(ds, now=None, rng=None):
    """Each frame on a Hisui map: skittish ones that have seen you leave; an aggressive one that reached you hits you;
    your HP back with rest; your dropped satchel on its floor."""
    now = time.time() if now is None else now
    last = float(getattr(ds, "_hi_tm_last", now) or now)
    dt = max(0.0, min(1.0, now - last))
    ds._hi_tm_last = now
    _refill(ds, now, dt)
    run = getattr(ds, "run", None)
    if run is None:
        return
    f = run.floor
    px, py = run.player
    sight = int(getattr(run, "SIGHT", 5) or 5)
    from src.world import hisui_spawns
    for m in list(f.movers):
        if m.kind != "wild" or getattr(m, "_hi_temper", None) != "skittish" or m is getattr(ds, "encounter", None) \
                or getattr(m, "_hi_pin", None):   # (eating, stunned, lured or asleep: it stays - G11b)
            continue
        if abs(m.x - px) + abs(m.y - py) <= sight:
            m._hi_seen = float(getattr(m, "_hi_seen", 0.0) or 0.0) + dt
            if m._hi_seen >= FLEE_S:   # (it got away)
                f.movers.remove(m)
                hisui_spawns.gone(ds, m)
    enc = getattr(ds, "encounter", None)
    if enc is not getattr(ds, "_hi_tm_enc", None):
        ds._hi_tm_enc = enc
        if enc is not None and getattr(enc, "_hi_temper", None) == "aggressive" and getattr(enc, "alert", False):
            n = HIT * (2 if getattr(enc.payload, "alpha", False) else 1)
            if hurt(ds, n, now) <= 0:
                return black_out(ds, rng)
            ds._choice_note = "%s charged and hit you! (HP %d/%d)" % (enc.payload.display_name.upper(), hp(ds), MAX_HP)
    _satchel(ds)


def draw(ds, screen, at=None):
    """Your HP, while it's down (PLA's bar under the minimap; ours along the map's top)."""
    import pygame
    h = hp(ds)
    if h >= MAX_HP:
        return
    screen = pygame.display.get_surface() or screen   # (the hook's own surface can be the map's buffer: the bar is the screen's)
    view = getattr(ds, "_map_rect", None) or getattr(ds, "map_rect", None)
    w = 240
    if isinstance(view, pygame.Rect):
        x, y = view.centerx - w // 2, view.y + 12
    else:
        x, y = screen.get_width() // 2 + 70 - w // 2, 100
    f = getattr(getattr(ds.game, "assets", None), "fonts", {}).get("label") if hasattr(ds, "game") else None
    pygame.draw.rect(screen, (24, 26, 34), (x - 3, y - 3, w + 6, 16), border_radius=6)
    c = (90, 200, 110) if h > 50 else (230, 190, 60) if h > 25 else (220, 70, 60)
    pygame.draw.rect(screen, c, (x, y, int(w * h / MAX_HP), 10), border_radius=4)
    if f is not None:
        t = f.render("HP %d" % h, True, (240, 240, 240))
        screen.blit(t, (x + w + 8, y - 6))
