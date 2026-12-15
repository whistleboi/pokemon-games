"""The Rotom Bike's turbo boost (Galar canon gap G11 batch 2, 12-15 - Bulbapedia's "Rotom Bike").

- Where Sword / Shield let you ride - the Wild Area, the Isle of Armor, the Crown Tundra, outdoors - holding Shift has you
  on the Rotom Bike (the Bicycle, Galar's) instead of running: as fast as running, drawn on the bike.
- B: the turbo boost - TURBO seconds faster still, then it recharges before it can go again.
- Upgrades: the Wild Area's Watt Traders improve it three times, for 1,000, 3,000 and 5,000 W: each shortens the recharge
  (RECHARGE by level; Bulbapedia gives no figures - ours).
- The Isle's Bike Lady on the Fields of Honor (once your bike has Water Mode): Sparkling White or Glistening Black - a new
  paint job, fully upgraded; you can switch back to the plain Water Mode any time.
"""
import time

LEVEL = "gl_bike_up"       # 0-3 upgrades bought
PAINT = "gl_bike_paint"    # None / "white" / "black"
WATER_MODE = "gl_bike_water"   # (story_events: the Doctor's Water Mode, Route 9)
UPGRADES = [1000, 3000, 5000]
RECHARGE = [8.0, 6.0, 4.5, 3.0]   # seconds, by level (painted: the last)
TURBO = 2.0
UPGRADE_ITEM = "ROTOM_BIKE_UPGRADE"   # (what a Watt Trader lists; bought, it's the next upgrade, not an item)
AREAS = ("WILD_AREA", "WILD_AREA_NORTH", "ISLE_OF_ARMOR", "ISLE_OF_ARMOR_NORTH", "CROWN_TUNDRA", "CROWN_TUNDRA_EAST",
         "CROWN_TUNDRA_SOUTH")
NOW = time.monotonic


def level(story):
    return 3 if story.story_flags.get(PAINT) else int(story.story_flags.get(LEVEL, 0) or 0)


def recharge(story):
    return RECHARGE[max(0, min(3, level(story)))]


def next_price(story):
    """The next upgrade's Watts, or None (all three bought / painted)."""
    n = int(story.story_flags.get(LEVEL, 0) or 0)
    return None if story.story_flags.get(PAINT) or n >= len(UPGRADES) else UPGRADES[n]


def upgrade(story):
    story.story_flags[LEVEL] = min(3, int(story.story_flags.get(LEVEL, 0) or 0) + 1)
    return level(story)


def has_bike(story):
    from src.world import bikes
    return bikes.has(story)


def here(state):
    """Can you ride here: a Galar riding area, outdoors, on land."""
    story = state.game.story_manager
    if str(story.current_area_key) not in AREAS or not has_bike(story) or getattr(state, "room", None):
        return False
    try:
        x, y = state.player
        return state.rows[y][x] != "o"
    except Exception:
        return False


def riding(state):
    """On the Rotom Bike now: Shift held in a riding area (or the turbo still going)."""
    from src.states.overworld import dungeon as dn
    return here(state) and (dn.running() or boosting(state))


def boosting(state):
    t = getattr(state, "_gbike_turbo", None)
    return bool(t) and NOW() < t


def ready(state):
    return NOW() >= float(getattr(state, "_gbike_ready", 0) or 0)


def boost(state):
    """B on the bike: the turbo, if it's charged. -> True if it fired."""
    if not here(state) or not ready(state):
        return False
    now = NOW()
    state._gbike_turbo = now + TURBO
    state._gbike_ready = now + TURBO + recharge(state.game.story_manager)
    return True


def pace(state, fast):
    """dungeon._run_pace's Galar part: 3 while the turbo runs, 2 on the bike; None = not ours."""
    if not here(state):
        return None
    if boosting(state):
        return 3
    return 2 if fast else None


_PAINTS = {"white": ((238, 240, 248), (190, 196, 214)), "black": ((40, 32, 40), (128, 24, 36))}


def _paint(img, paint):
    """The bike's red frame in the paint job's colours."""
    import pygame
    if not paint or paint not in _PAINTS:
        return img
    main, edge = _PAINTS[paint]
    out = img.copy()
    w, h = out.get_size()
    for y in range(h):
        for x in range(w):
            r, g, b, a = out.get_at((x, y))
            if a and r > 140 and g < 110 and b < 110:
                out.set_at((x, y), (*main, a))
            elif a and r > 90 and g < 70 and b < 70:
                out.set_at((x, y), (*edge, a))
    return out


def player_img(state, me):
    """You on the Rotom Bike (a picture with the bike drawn round you), or None when you're not riding."""
    import pygame
    from src.states.overworld import dungeon as dn
    if me is None or not riding(state):
        return None
    try:
        back = dn.DungeonState._bike_img(state)
        front = dn.DungeonState._bike_img(state, front=True) if (state.facing[0] or state.facing[1] > 0) else None
    except Exception:
        return None
    paint = state.game.story_manager.story_flags.get(PAINT)
    back, front = _paint(back, paint), (_paint(front, paint) if front is not None else None)
    w = max(me.get_width(), back.get_width())
    h = me.get_height() + 10
    out = pygame.Surface((w, h), pygame.SRCALPHA)
    cx = w // 2
    out.blit(back, back.get_rect(midbottom=(cx, h - 0 + (0 if state.facing[0] else 6) - 6)))
    out.blit(me, me.get_rect(midbottom=(cx, h - 8)))
    if front is not None:
        if state.facing[0]:
            out.blit(front, front.get_rect(midbottom=(cx, h)))
        else:
            out.blit(front, front.get_rect(midtop=(cx, h - 30)))
    if boosting(state):   # (the turbo: a streak of light behind you)
        streak = pygame.Surface((w, 6), pygame.SRCALPHA)
        streak.fill((120, 220, 255, 140))
        out.blit(streak, (0, h - 10))
    return out


# ------------------------------------------------------------------ the Bike Lady
def event(state_, ev, lines, show):
    """The Bike Lady (Fields of Honor): a paint job once your bike has Water Mode."""
    from src.world import galar_jobs
    story = state_.game.story_manager
    hello = list(lines or []) or ["Bike Lady: What a lovely Rotom Bike! Fancy a new look for it?"]
    if not has_bike(story) or not story.story_flags.get(WATER_MODE):
        return show(hello[:1] + ["Bike Lady: Oh - once your Rotom Bike can ride on the water, come and see me!"])

    def chose(v):
        if v is None:
            return
        story.story_flags[PAINT] = None if v == "plain" else v
        galar_jobs._say(state_, ["Bike Lady: There you go! " + {"plain": "Back to its Water Mode.",
                                                                 "white": "Sparkling White - fully tuned up, too!",
                                                                 "black": "Glistening Black - fully tuned up, too!"}[v]])
    galar_jobs._pick(state_, "ROTOM BIKE", [("SPARKLING WHITE", "white"), ("GLISTENING BLACK", "black"),
                                            ("WATER MODE", "plain")], chose, hello)
    return True
