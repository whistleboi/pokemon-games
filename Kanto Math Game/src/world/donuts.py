"""Donuts (Jordan, 11-06): the way into Hyperspace Lumiose. Kept simple for kids: a donut is 3 berries.

- Plain berries (free from the Donut Shop's basket): Cheri spicy, Pecha sweet, Aspear sour, Chesto dry,
  Rawst bitter.
- Star berries (found only in Hyperspace, in the Bag): Pinap spicy, Watmel sweet, Belue sour, Nanab dry,
  Durin bitter. Each one adds a star.
- The donut's taste (the one most of its berries have) picks the rift; its stars must reach the rift's need
  (Verdant and Ember none, Tidal 1, Frost 2, Voltage 3). A rift is one Hyperspace city with a rift core,
  on a 600-second clock.
- Recipes: three of one taste is a PERFECT donut (one more star); three different tastes a RAINBOW donut
  (30 s x BONUS_X = 90 s more on the clock, in a rift of the donut's taste).

The donut you bake is kept (story flag "hyperspace_donut") until you go in with it."""

PLAIN = {"CHERI_BERRY": "SPICY", "PECHA_BERRY": "SWEET", "ASPEAR_BERRY": "SOUR", "CHESTO_BERRY": "DRY",
         "RAWST_BERRY": "BITTER"}
STAR = {"PINAP_BERRY": "SPICY", "WATMEL_BERRY": "SWEET", "BELUE_BERRY": "SOUR", "NANAB_BERRY": "DRY",
        "DURIN_BERRY": "BITTER"}
TASTES = ("SWEET", "SPICY", "SOUR", "DRY", "BITTER")
TASTE_COLOR = {"SWEET": (246, 140, 190), "SPICY": (236, 84, 60), "SOUR": (246, 214, 70), "DRY": (110, 150, 236),
               "BITTER": (110, 190, 90)}
FLAG = "hyperspace_donut"
RAINBOW_SECONDS = 30


def taste(berry):
    return PLAIN.get(berry) or STAR.get(berry)


def bake(berries, burnt=False):
    """The donut 3 berries make: {"taste", "stars", "recipe", "name", "bonus_seconds"}. burnt (a wrong
    answer while baking): it still works, without a recipe's bonus."""
    tastes = [taste(b) for b in berries]
    counts = {t: tastes.count(t) for t in tastes}
    main = max(counts, key=lambda t: (counts[t], -tastes.index(t)))  # most, then the first added
    stars = sum(1 for b in berries if b in STAR)
    recipe = "plain"
    if not burnt and len(counts) == 1:
        recipe, stars = "perfect", stars + 1
    elif not burnt and len(counts) == len(berries) == 3:
        recipe = "rainbow"
    stars = min(3, stars)
    word = main.title()
    name = {"perfect": f"Perfect {word} Donut", "rainbow": "Rainbow Donut"}.get(recipe, f"{word} Donut")
    if burnt:
        name = f"Toasty {word} Donut"
    return {"taste": main, "stars": stars, "recipe": recipe, "name": name,
            "bonus_seconds": RAINBOW_SECONDS if recipe == "rainbow" else 0, "berries": list(berries)}


def themes(game):
    """{rift key: its theme} (kalos_area_data's HYPERSPACE_THEMES, 12-01: the rifts are themes laid over one Hyperspace
    Lumiose - each the shape the rift areas had: route_name, level, wild_pool_percentages, trainer_pool, "hyperspace")."""
    return game.loader.area_data.get("HYPERSPACE_THEMES") or {}


def zone_for(game, donut):
    """The rift a donut opens: its taste's, if it has the stars that rift needs; else None."""
    for key, area in themes(game).items():
        hs = area.get("hyperspace") or {}
        if hs.get("taste") == donut.get("taste"):
            return key if donut.get("stars", 0) >= hs.get("stars", 0) else None
    return None


def zones(game):
    """[(rift key, theme)] easiest first."""
    out = list(themes(game).items())
    return sorted(out, key=lambda kv: (kv[1]["hyperspace"].get("stars", 0), kv[1].get("level", 0)))


OPENED = "hyperspace_opened"   # (story flag: the rifts you've been in - 12-15, for Lumiose's Wonder Trade)


def opened(game, key):
    """You've been in that rift (a save from before it was kept: you hold one of the Mega Stones its core gives)."""
    story = game.story_manager
    stones = ((themes(game).get(key) or {}).get("hyperspace") or {}).get("stones", [])
    return key in (story.story_flags.get(OPENED) or []) or any(story.inventory.get(s, 0) > 0 for s in stones)


RUN = "hyperspace_run"   # (story flag: the visit under way - its theme, the clock left, where the core waits)
BONUS_X = 3              # (a Rainbow donut's bonus, scaled to the core's longer clock)


def start_run(game, key, donut):
    """A visit begins (12-01, Jordan's goal "Reach the rift core"): the donut eaten, the clock set (a Rainbow donut of the
    rift's taste adds more), the core hidden at a random street tile of a district as far from where you arrive as the
    city allows. Returns the district you arrive in."""
    import random
    from collections import deque
    from src.states.overworld.walk_town import custom
    story = game.story_manager
    theme = themes(game)[key]
    hs = theme["hyperspace"]
    story.story_flags.pop(FLAG, None)
    if key not in (story.story_flags.get(OPENED) or []):
        story.story_flags[OPENED] = list(story.story_flags.get(OPENED) or []) + [key]
    bonus = int(donut.get("bonus_seconds", 0)) * BONUS_X if donut.get("taste") == hs.get("taste") else 0
    maps = custom(game)
    start = hs.get("start")
    city = [k for k, a in (game.loader.area_data.get("STORY_PROGRESSION") or {}).items()
            if isinstance(a, dict) and (a.get("hyperspace") or {}).get("city") and k in maps]
    dist, todo = {start: 0}, deque([start])
    while todo:   # (districts by how many streets away)
        k = todo.popleft()
        for t in set((maps.get(k) or {}).get("exits", {}).values()):
            if t in city and t not in dist:
                dist[t] = dist[k] + 1
                todo.append(t)
    far = max(dist.values()) if dist else 0
    where = random.choice([k for k, d in dist.items() if d == far] or city or [start])
    art = maps[where]["art"]
    tiles = [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == "." and all(
        0 <= y + b < len(art) and 0 <= x + a < len(r) and art[y + b][x + a] == "." for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
    core = random.choice(tiles) if tiles else (len(art[0]) // 2, len(art) // 2)
    story.story_flags[RUN] = {"theme": key, "left": (int(hs.get("seconds", 600)) + bonus), "core": [where, core[0], core[1]],
                              "seed": random.randrange(1 << 30)}
    return start
