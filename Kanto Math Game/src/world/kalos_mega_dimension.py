"""Legends: Z-A's Mega Dimension (12-14 canon gap G12, the hub's go with Jordan away: the rules first, the hub's best call
logged for Jordan). The add-on's story on our Lumiose (the Lumiose City region, after Main Mission 42): Ansha and Hoopa at
Hotel Z, the Rust Syndicate's Hyperspace survey, the Rogue Mega arenas, Darkrai, Rayquaza, Groudon and Kyogre. The story
itself is placed by the builder (dev/builders/town_maps/kalos.py, "G12"); this module keeps its moving parts:

- Survey Points (story flag SURVEY): earned in Hyperspace once the survey has begun (Hyperspace Mission 1) - each rift core
  reached is worth CORE_POINTS x (its stars + 1), so Z-A's own totals (7,000 for Mission 1 up to 100,000 for Mission 12)
  each take a visit or two (as Jordan's G11 pick: "Z-A's costs, wins scaled"). Condition "world:kalos_mega_dimension:survey:N".
- Hyperspace's levels in a Lumiose City game (Z-A's 1-5 star zones are Lv. 105-200; ours stop at 100): za_level() puts
  them on a steady climb from 85 to 100, 85 + (level - 100) x 0.15 - Mission 1's 1-star zone 86, the Lv. 200 legends 100.
- Special donuts: Ansha's recipes for the legends' distortions, three star berries - one of each of the recipe's top three
  flavours in Z-A (its Fresh is our Dry) - once the story has given her the ingredient. SPECIALS.
- Distortions: {"world": "kalos_mega_dimension", "distortion": {"to": a Hyperspace district, "at": [x, y], "donut": a
  special's key or None, "lines": [...]}} - feed Hoopa a donut and step through into that district of Hyperspace Lumiose
  at the same spot of the city (hyperspace.py, no core: an arena), on the rift clock.
- Out of an arena: {"world": "kalos_mega_dimension", "arena_out": {"to": the real district, "at": [x, y]}, "gift_pokemon"?,
  "gift_level"?} - the calmed Pokemon caught (Z-A: a Poke Ball thrown once it calms), and back to the city."""

SURVEY = "zmd_survey"     # (story flag: the Survey Points)
ON = "zmd_hm1"            # (the survey has begun: Hyperspace Mission 1, Corbeau's request)
CORE_POINTS = 4000
ZA_GAME = "za_mm42"       # (the Z-A story done: the Mega Dimension's own start, as Z-A's)

SPECIALS = {   # key: (the three star berries, sorted; name; the flag that gives Ansha the recipe; the flag once used)
    "cruller": (("BELUE_BERRY", "PINAP_BERRY", "WATMEL_BERRY"), "Bad Dreams Cruller", "zmd_epice", "zmd_darkrai"),
    "omega": (("NANAB_BERRY", "PINAP_BERRY", "WATMEL_BERRY"), "Omega Old-Fashioned Donut", "zmd_salt", "zmd_groudon"),
    "alpha": (("BELUE_BERRY", "DURIN_BERRY", "NANAB_BERRY"), "Alpha Old-Fashioned Donut", "zmd_salt", "zmd_kyogre"),
    "delta": (("BELUE_BERRY", "NANAB_BERRY", "WATMEL_BERRY"), "Delta Old-Fashioned Donut", "zmd_oil", "zmd_rayquaza"),
    "plasma": (("BELUE_BERRY", "DURIN_BERRY", "PINAP_BERRY"), "Plasma-Glazed Donut", "zmd_candy", "za_ex3_rogue"),
}
FOR = {"cruller": "Darkrai's distortion over Prism Tower", "omega": "the Ruby Distortion", "alpha": "the Sapphire Distortion",
       "delta": "the Emerald Distortion above Hotel Z", "plasma": "the distortion outside the station"}


RECIPE_LINES = {   # (Ansha's word on a recipe as you come to bake, while it's needed - the hub's ask, 12-15; a box page each)
    "omega": ["Ansha: The Omega Old-Fashioned!", "Hot, sweet and dry, like baked earth.", "Pinap, Watmel and Nanab star berries."],
    "alpha": ["Ansha: The Alpha Old-Fashioned!", "Sour, bitter and dry, like sea salt.", "Belue, Durin and Nanab star berries."],
    "delta": ["Ansha: The Delta Old-Fashioned!", "Sweet, sour and dry, light as the sky.", "Watmel, Belue and Nanab star berries."],
}


def recipe_lines(story):
    """What Ansha says as you come to bake: each of those recipes she has and still needs, unless that donut's ready."""
    flags = story.story_flags or {}
    ready = (flags.get("hyperspace_donut") or {}).get("special")
    return [line for k, lines in RECIPE_LINES.items() for line in lines
            if flags.get(SPECIALS[k][2]) and not flags.get(SPECIALS[k][3]) and ready != k]


def za_level(lv):
    """Z-A's Mega Dimension level on our scale (ours stop at 100): 105 -> 86, 120 -> 88, 150 -> 92, 200 -> 100."""
    lv = int(lv)
    return lv if lv <= 100 else min(100, int(round(85 + (lv - 100) * 0.15)))


RIFT_LEVEL = {0: za_level(105), 1: za_level(120), 2: za_level(140), 3: za_level(170)}   # (a rift's stars, Z-A's 1-4 star zones)


def za_game(story):
    return bool((story.story_flags or {}).get(ZA_GAME))


def points(story):
    return int((story.story_flags or {}).get(SURVEY, 0) or 0)


def add_core(story, stars):
    """A rift core reached: its Survey Points, once the survey has begun. -> the points added (0 before)."""
    if not (story.story_flags or {}).get(ON):
        return 0
    n = CORE_POINTS * (int(stars) + 1)
    story.story_flags[SURVEY] = points(story) + n
    return n


def special(story, berries):
    """The special donut three berries make, if Ansha knows its recipe and it's still needed; else None."""
    flags = story.story_flags or {}
    key = tuple(sorted(berries))
    for k, (want, name, need, done) in SPECIALS.items():
        if key == want and flags.get(need) and not flags.get(done):
            return {"special": k, "name": name, "taste": None, "stars": 3, "recipe": "special", "bonus_seconds": 0,
                    "berries": list(berries)}
    return None


def condition(story, arg):
    if arg.startswith("survey:"):
        return points(story) >= int(arg[7:])
    if arg.startswith("donut:"):   # (that special donut baked and waiting)
        d = (story.story_flags or {}).get("hyperspace_donut") or {}
        return d.get("special") == arg[6:]
    return False


def event(state, ev, lines, show):
    if ev.get("distortion"):
        return _distortion(state, ev["distortion"], show)
    if ev.get("arena_out"):
        return _arena_out(state, ev, lines, show)
    if ev.get("eat"):   # (a special donut used where no distortion takes it: EX3's portal by the station)
        from src.world import donuts
        flags = state.game.story_manager.story_flags
        if (flags.get(donuts.FLAG) or {}).get("special") == ev["eat"]:
            flags.pop(donuts.FLAG, None)
        show(lines or ["..."])
        return True
    if ev.get("survey"):
        n = points(state.game.story_manager)
        return show(list(lines or []) + ["(Survey Points so far: {:,}.)".format(n)]) or True
    show(lines or ["..."])
    return True


def _distortion(state, d, show):
    from src.world import donuts
    game = state.game
    story = game.story_manager
    donut = story.story_flags.get(donuts.FLAG) or None
    want = d.get("donut")
    if want and (not donut or donut.get("special") != want):
        show(["(A distortion shimmers here. Hoopa won't open it without a special donut: the %s.)" % SPECIALS[want][1],
              "(Ansha can bake it at Hotel Z.)"])
        return True
    if not donut:
        show(["(A distortion shimmers here. Hoopa needs a donut to open it - Ansha bakes them at Hotel Z.)"])
        return True
    story.story_flags.pop(donuts.FLAG, None)
    themes = donuts.themes(game)
    key = next((k for k, a in themes.items() if (a.get("hyperspace") or {}).get("taste") == donut.get("taste")), None) \
        or next(iter(themes), None)
    import random
    story.story_flags[donuts.RUN] = {"theme": key, "left": int(((themes.get(key) or {}).get("hyperspace") or {}).get("seconds", 600)),
                                     "core": None, "seed": random.randrange(1 << 30), "arena": True}
    game.arrive_floor = (d["to"], 0, [int(d["at"][0]), int(d["at"][1])])
    state.go_to_area(d["to"], " ".join(list(d.get("lines") or []) +
                                       ["Hoopa gobbles the %s... and the distortion swallows you up!" % donut.get("name", "donut")]))
    return True


def _arena_out(state, ev, lines, show):
    """The calmed Pokemon caught, then back through the distortion to the city."""
    from src.world import donuts, story_events
    game = state.game
    story = game.story_manager
    out = list(lines or [])
    if ev.get("gift_pokemon"):
        out.append(story_events.gift_pokemon(game, int(ev["gift_pokemon"]), ev.get("gift_level"), None, None, False))
    story.story_flags.pop(donuts.RUN, None)
    o = ev["arena_out"]
    out.append("(The distortion closes behind you. You're back in Lumiose.)")

    def back():
        from src.states.overworld.area_transition import AreaTransitionState
        game.walk_town_pos = (o["to"], (int(o["at"][0]), int(o["at"][1])), (0, 1))
        game.walk_town_room = None
        game.change_state(AreaTransitionState(game, o["to"]))
    from src.states.overworld.common import _say_then
    _say_then(state, out, back)
    return True
