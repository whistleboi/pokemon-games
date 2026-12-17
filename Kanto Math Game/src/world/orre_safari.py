"""Orre's Safari Zone (canon gaps, Safari S1 12-14: the fan game Pokemon Orre 2.1.1's own - its stop (14) by bike from Orre's
towns, the gate house (203), Area 1 (204) and the Safari Shop (205); the other six areas come in later batches). The Safari
Game itself is the shared one (the area's "safari_game": 30 Safari Balls, 500 steps, Kanto's Safari screen). This hook:
    {"world": "orre_safari", "desk": true}            the gate's desk: all eight Orre badges first (the fan game's rule), then
                                                      $500 for a Safari Game, or $2,000 once for the Gold Pass (in free from
                                                      then on); paid, into the Safari Zone's Area 1 - out again, you're back
                                                      in front of the desk
    {"world": "orre_safari", "guide": true}           the big sign: which Pokemon live in each area that's open
    {"world": "orre_safari", "area": n}                an area's own sign: its Pokemon (n: 1-3, or "ruin1".."ruinb1")
    {"world": "orre_safari", "sell": "babies" | "smeargle" | "magikarp"}   the sellers, $3,000 each, the fan game's sets (the
                                                      Magikarp man sells his shiny one once)
    {"world": "orre_safari", "cord": true}            the Safari House's trade helper (S4): a Linking Cord when you have none
    {"world": "orre_safari", "lend_surf": true}       Area 3's fisherman (S2): his Wailmer carries you on the lake - Surf
                                                      here without a Pokemon of your own that knows it (src/world/hms.py)
Moves the game doesn't know are left out of a set (its own level-up moves stay)."""
FEE = 500
GOLD_PASS = 2000
GOLD = "orre_safari_gold_pass"
PRICE = 3000
BADGES = 8
ZONE = "ORRE_SAFARI_ZONE"
ARRIVE = (0, (25, 27))   # (Area 1, just inside its gate: the fan game's own landing tile)

# each area's Pokemon, as its sign lists them (the fan game's encounter tables; orre_story SAFARI_WILD holds the slots)
AREAS = {1: ("Area 1", [23, 163, 56, 52, 29, 32, 43, 16, 261, 19, 161, 21, 276, 263]),
         2: ("Area 2", [10, 314, 165, 290, 25, 204, 127, 123, 285, 167, 48, 313, 13, 265, 193]),
         3: ("Area 3", [339, 318, 170, 147, 349, 118, 116, 370, 226, 211, 369, 223, 283, 72, 320, 278]),
         "ruin1": ("Pokemon Ruin", [351, 132, 352, 108, 327]),
         "ruin2": ("Pokemon Ruin 2F", [359, 228, 198]),
         "ruin3": ("Pokemon Ruin 3F", [63, 358, 96, 203, 122, 177, 280, 325, 202]),
         "ruinb1": ("Pokemon Ruin B1F", [201]),
         # (S3: the caves off Area 3)
         "seafoam": ("Seafoam Cave", [366, 341, 98, 270, 183, 60, 54, 90, 79, 120, 194]),
         "ice": ("Ice Cave", [225, 124, 86, 215, 361, 363, 220]),
         "rock1": ("Rock Cave", [35, 104, 50, 206, 39, 246, 66, 46, 231, 111, 27, 213, 216, 41]),
         "rock2": ("Rock Cave 2F", [304, 343, 374, 337, 296, 303, 307, 338, 328, 293]),
         "rockb1": ("Rock Cave B1F", [222, 355, 92, 74, 200, 299, 95, 302, 353]),
         # (S4: Areas 4-7, the Lava Cave, the Factory; Area 6's Kangaskid left out, made up)
         4: ("Area 4", [69, 331, 102, 187, 315, 273, 191, 114, 357]),
         5: ("Area 5", [58, 77, 37]),
         6: ("Area 6", [190, 113, 241, 300, 287, 235, 209, 234, 128, 335]),
         7: ("Area 7", [371, 84, 83, 207, 227, 333]),
         "lava": ("Lava Cave", [88, 316, 109, 126, 322, 336, 218, 324]),
         "factory": ("Factory", [125, 309, 81, 179, 312, 311, 100])}
LENT_SURF = "surf_lent_" + ZONE   # (src/world/hms.py field(): Surf here, the fisherman's Wailmer)
MAGIKARP_SOLD = "orre_safari_magikarp_sold"

# (species, level, moves, nature) - the Safari Shop's two sellers, as sold (31 in every stat, the fan game's)
SETS = {
    "babies": [(pid, 5, [], None) for pid in (172, 173, 174, 175, 236, 238, 239, 240, 298, 360, 433, 458, 446, 439, 440, 406, 438)],   # (438, Bonsly: ours, 12-17 - nobody else in Orre has one)
    "smeargle": [(235, 100, ["SPORE", "FALSE-SWIPE", "THUNDER-WAVE", "MEAN-LOOK"], "ADAMANT")],
    "magikarp": [(129, 10, ["DRAGON-RAGE", "SACRED-FIRE"], "ADAMANT")],   # (shiny; one only)
    "house": [(461, 40, [], None), (424, 40, [], None), (472, 40, [], None)],   # (S4: the Safari House - Weavile, Ambipom, Gliscor)
}
WHO = {"babies": "Baby Seller", "smeargle": "Smeargle Seller", "magikarp": "Magikarp Seller", "house": "Pokemon Seller"}


def condition(story, arg):
    if arg == "gold_pass":
        return bool(story.story_flags.get(GOLD))
    return False


def _money(story):
    return int(getattr(story, "money", 0) or 0)


def _name(game, pid):
    raw = game.loader.fetch_specific(int(pid)) or {}
    return str(raw.get("name", pid)).replace("-", " ").title()


def badge_count(story):
    return len(set((getattr(story, "badges", None) or {}).get("ORRE", []) or []))


def _go_in(state, lines):
    """Into the Safari Zone's Area 1; the gate remembers where you stood, so you come back out in front of the desk."""
    from src.states.overworld.area_transition import AreaTransitionState
    game = state.game
    if hasattr(state, "_remember"):
        state._remember()
    game.arrive_floor = (ZONE, ARRIVE[0], list(ARRIVE[1]))
    game.change_state(AreaTransitionState(game, ZONE, initial_message=lines or None))


def _desk(state, lines, show):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    game, story = state.game, state.game.story_manager
    head = list(lines or []) + ["Attendant: Welcome to the Safari Zone!"]
    if badge_count(story) < BADGES:
        return show(head + ["Attendant: Oh, you haven't collected all eight of Orre's badges yet.",
                            "Attendant: Come back when you have them!"])
    if story.story_flags.get(GOLD):
        return _go_in(state, head + ["Attendant: Ah, you have a Gold Pass! Go right on in. Good luck!"])

    def chose(pick):
        game.change_state(state)
        if pick is None:
            return show(["Attendant: Okay. Please come again!"])
        cost = GOLD_PASS if pick == "gold" else FEE
        if _money(story) < cost:
            return show(["Attendant: Oops! Not enough money."])
        story.money -= cost
        if pick == "gold":
            story.story_flags[GOLD] = True
        paid = f"{getattr(game, 'player_name', 'You')} paid ${cost:,}."
        _go_in(state, [paid, "Attendant: Here are your Safari Balls. Good luck!"])

    rows = [(f"Safari Game - ${FEE:,}", "game"), (f"Gold Pass (in free from now on) - ${GOLD_PASS:,}", "gold")]
    _say_then(state, head + [f"Attendant: For just ${FEE:,} you can play the Safari Game: 30 Safari Balls and 500 steps "
                             "to catch whatever you like.",
                             f"Attendant: Or for ${GOLD_PASS:,}, a Gold Pass lets you in as often as you like."],
              lambda: game.change_state(PickListState(game, state, f"${_money(story):,}", rows, chose)))


def _guide(state, lines, show):
    game = state.game
    out = list(lines or []) + ["Welcome to the Safari Zone! The Pokemon you can find here:"]
    for n in sorted(AREAS):
        title, ids = AREAS[n]
        out.append(f"{title}: " + ", ".join(_name(game, i) for i in ids) + ".")
    show(out)


def _area(state, n, lines, show):
    title, ids = AREAS[int(n) if str(n).isdigit() else n]
    show(list(lines or []) + [f"Safari Zone {title}. Pokemon here: " + ", ".join(_name(state.game, i) for i in ids) + "."])


def _sell(state, kind, lines, show):
    from src.states.systems.pick_list import PickListState
    from src.states.overworld.common import _say_then
    from src.world import story_events
    from src.pokemon import moves as movelib
    game, story = state.game, state.game.story_manager
    who = WHO[kind]
    sets = {pid: (lv, moves, nature) for pid, lv, moves, nature in SETS[kind]}
    if kind == "magikarp" and story.story_flags.get(MAGIKARP_SOLD):
        return show([f"{who}: How is Magikarp doing?"])

    def chose(pid):
        game.change_state(state)
        if pid is None:
            return show([f"{who}: Come again please!"])
        if _money(story) < PRICE:
            return show([f"{who}: Sorry, you'll need more money than that."])
        lv, moves, nature = sets[pid]
        before = len(story.player_team)
        story.money -= PRICE
        said = story_events.gift_pokemon(game, pid, lv)
        mon = story.player_team[-1] if len(story.player_team) > before else next(
            (p for p in reversed(story.pc_pokemon) if p and p.id == pid), None)
        if mon is not None:
            known = movelib.table(game) or {}
            moves = [m for m in moves if not known or m in known]
            if moves:
                mon.moves = moves
            if nature:
                mon.nature = nature
            if kind == "magikarp":
                mon.is_shiny = True
                story.story_flags[MAGIKARP_SOLD] = True
            ivs = getattr(mon, "ivs", None)
            if isinstance(ivs, dict):
                for k in ivs:
                    ivs[k] = 31
        show([said, f"{who}: Here you go!"])
    rows = [(f"{_name(game, pid)} Lv {lv} - ${PRICE:,}", pid) for pid, lv, _m, _n in SETS[kind]]
    _say_then(state, list(lines or [f"{who}: Each one's ${PRICE:,}. Which one?"]),
              lambda: game.change_state(PickListState(game, state, f"${_money(story):,}", rows, chose)))


def event(state, ev, lines, show):
    if ev.get("desk"):
        return _desk(state, lines, show)
    if ev.get("guide"):
        return _guide(state, lines, show)
    if ev.get("area"):
        return _area(state, ev["area"], lines, show)
    if ev.get("sell"):
        return _sell(state, ev["sell"], lines, show)
    if ev.get("cord"):   # (S4: the Safari House's trade helper - the fan game's "trade it back"; here trades go through a Linking Cord)
        story = state.game.story_manager
        if story.inventory.get("LINKING_CORD", 0) > 0:
            return show(["Trade Helper: Pokemon that evolve by trading? Use your Linking Cord on one."])
        story.inventory["LINKING_CORD"] = 1
        return show(["Trade Helper: Some Pokemon only evolve by trading. Use this Linking Cord - it works the same way!",
                     "You got a Linking Cord."])
    if ev.get("lend_surf"):
        state.game.story_manager.story_flags[LENT_SURF] = True
        return show(list(lines or []) + ["Fisherman: Hop on! My Wailmer will carry you anywhere on the lake."])
    if lines:
        show(lines)
