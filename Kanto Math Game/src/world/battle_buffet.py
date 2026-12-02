"""Hau'oli City's Battle Buffet (Alola, 12-01; questions/ALOLA.md 16, Jordan: "we will build the 10 turn game"), as Ultra
Sun / Ultra Moon's: pay $1,200 once a day, then you have 10 turns of battle to win as many dishes as you can - each dish is
a battle against one of the waitress's Pokemon. At the end she rates how full you are and gives a prize to match.

Ours: the dishes come one after another (each a one-Pokemon battle; the turns add up across them). A dish counts when you
knock it out inside the 10 turns: the turn count is checked as each dish battle ends (battle.py's facility hook gives its
turns), so a dish that takes you past the tenth turn is "too late" and the meal ends there. Lose a dish battle and the
meal ends too (no whiting out: the facility hook heals you, as the Frontier's). The dishes' Pokemon and the prize table are
our own (the game's are not in our sources): food-named Pokemon Alola has, at a level near your party's.

Map side (dev/builders/town_maps/alola.py, HAUOLI_ROOM_64's waitress): {"world": "battle_buffet", "daily": True, "flag":
"al_battle_buffet", "pay": 1200}. Story flags: battle_buffet_best (the most dishes in one meal)."""
import random

TURNS = 10
BEST = "battle_buffet_best"
# (species, dish): Pokemon Alola has, named for what's on the plate
DISHES = [(761, "Bounsweet Fruit Tart"), (762, "Steenee Sorbet"), (684, "Swirlix Cotton Candy"),
          (685, "Slurpuff Whipped Cream"), (102, "Exeggcute Omelette"), (129, "Magikarp Poke Bowl"),
          (746, "Wishiwashi Fish Fry"), (771, "Pyukumuku Jelly"), (739, "Crabrawler Crab Cakes"),
          (734, "Yungoos Sliders"), (764, "Comfey Flower Salad"), (755, "Morelull Mushroom Soup")]
# (dishes at least, waitress's line, prize)
PRIZES = [(8, "You cleared the whole buffet?! You're a legend of the table!", {"BIG_NUGGET": 1}),
          (6, "My, what an appetite! You must be stuffed.", {"RARE_CANDY": 2}),
          (4, "A good, hearty meal! You look satisfied.", {"RARE_CANDY": 1}),
          (2, "A light lunch. Come back hungrier next time!", {"SITRUS_BERRY": 3}),
          (0, "Barely a nibble... Please, eat more next time!", {"ORAN_BERRY": 1})]


def _level(story):
    party = list(getattr(story, "player_team", None) or [])
    top = max([int(getattr(p, "level", 0) or 0) for p in party] or [15])
    return max(10, top - 5)


def _menu(story):
    """Today's dishes, in order (the same all day)."""
    import datetime
    rng = random.Random("buffet@" + datetime.date.today().isoformat())
    return rng.sample(DISHES, len(DISHES))


# (12-02: what of a world event this module sees to itself - common._run_story_event does the rest: its daily flag, set as you pay)
EVENT_HANDLES = ("flag",)


def event(state, ev, lines, show):
    """The waitress: today's flag comes dated from common.py ("daily"); the fee is taken here (common.py runs a "world"
    event before its own "pay"), then the meal starts."""
    game = state.game
    story = game.story_manager
    cost = int(ev.get("pay") or 0)
    if getattr(story, "money", 0) < cost:
        return show(["Waitress: I'm sorry, a meal is $%s. Come back when you can pay!" % format(cost, ",")])
    story.money -= cost
    if ev.get("flag"):
        story.story_flags[ev["flag"]] = True
    from src.states.overworld.common import _say_then, _resolve_lines
    _say_then(state, _resolve_lines(game, list(lines) + ["{player_name} paid $%s." % format(cost, ","), "Waitress: You have %d turns of battle. Win each dish - eat as much as you can!" % TURNS]),
              lambda: _battle(game, 0, 0, 0))


def _battle(game, n, turns, dishes):
    from src.states.overworld.common import _start_event_battle
    story = game.story_manager
    sp, dish = _menu(story)[n % len(DISHES)]
    lv = _level(story)
    info = {"name": "Waitress", "class": "WAITRESS", "sprite": "b2_waitress.png", "team": [sp], "levels": [lv],
            "rewards": {"balls": 0}, "_intro_lines": ["Waitress: Dish %d - %s! (Turns left: %d)" % (dishes + 1, dish, TURNS - turns)],
            "dialogue": {"player_won": ["(You cleaned the plate: %s!)" % dish]}}
    intro = _start_event_battle(game, story.current_area_key, info, None)
    b = getattr(intro, "next_state", None) or intro
    b.facility = {"world": "battle_buffet", "n": n, "turns": turns, "dishes": dishes}
    game.change_state(intro)


def result(dishes):
    """The waitress's line and prize for a meal of so many dishes."""
    for need, line, prize in PRIZES:
        if dishes >= need:
            return line, prize
    return PRIZES[-1][1], PRIZES[-1][2]


def _finish(game, dishes, why):
    story = game.story_manager
    story.story_flags[BEST] = max(int(story.story_flags.get(BEST) or 0), dishes)
    line, prize = result(dishes)
    said = [why, "Waitress: That's %d dish%s! %s" % (dishes, "" if dishes == 1 else "es", line)]
    for item, k in prize.items():
        if hasattr(story, "add_item"):
            story.add_item(item, k)
        else:
            story.inventory[item] = story.inventory.get(item, 0) + k
        said.append("{player_name} received %s%s!" % ("" if k == 1 else "%d " % k, item.replace("_", " ").title()))
    try:
        from src.states.overworld.common import _resolve_lines
        said = _resolve_lines(game, said)
    except Exception:
        pass
    return said


def after_battle(game, info, won):
    """battle.py's facility hook: the next dish, or the meal's end and the prize."""
    turns = int(info.get("turns", 0) or 0) + int(info.get("battle_turns", 0) or 0)
    dishes = int(info.get("dishes", 0) or 0)
    if not won:
        return _finish(game, dishes, "Waitress: Oh no, that dish was too much for you!")
    if turns > TURNS:
        return _finish(game, dishes, "Waitress: Time's up - that last dish came after your %d turns!" % TURNS)
    dishes += 1
    if turns >= TURNS:
        return _finish(game, dishes, "Waitress: And that's your %d turns!" % TURNS)
    return lambda: _battle(game, int(info.get("n", 0)) + 1, turns, dishes)
