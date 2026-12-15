"""Ogre Oustin' at the Festival of Masks: its event and its prizes (the game itself: src/states/ogre_oustin.py).

Map events (town_maps' people at Kitakami Hall):
  {"world": "ogre_oustin", "story": true, "lines": [...], "after": [...], "flag": ...}   the festival's first round, with
      Kieran (Easy; the story's): after it, the Exp. Charm whatever the score (Bulbapedia, "Ogre Oustin'": Rewards)
  {"world": "ogre_oustin", "lines": [...]}   the stall, any time after: Easy, Normal (once Easy is cleared) or Hard (once
      Normal is)

Prizes (Bulbapedia): Mochi for a session with a stage cleared and 300 points or more; the four pinch Berries the balloons
held; the first time each difficulty is cleared, its gift - Easy an Air Balloon and 3 Nuggets, Normal a Fairy Feather and
a Big Nugget, Hard a Shiny Munchlax. The story's round counts as an Easy score but gives no first-clear gift."""
import random

EVENT_HANDLES = ("flag",)
FLAG_CHARM = "pd_kt_oustin_charm"
FIRST = {"EASY": [("AIR_BALLOON", 1), ("NUGGET", 3)], "NORMAL": [("FAIRY_FEATHER", 1), ("BIG_NUGGET", 1)], "HARD": "munchlax"}
MOCHI = ("HEALTH_MOCHI", "MUSCLE_MOCHI", "RESIST_MOCHI", "GENIUS_MOCHI", "CLEVER_MOCHI", "SWIFT_MOCHI")
MOCHI_COUNT = {"EASY": 3, "NORMAL": 5, "HARD": 8}
HERB_CHANCE = 0.25   # (Hard's sessions: Herba Mystica, G9 12-15)
PINCH = ("LIECHI_BERRY", "SALAC_BERRY", "APICOT_BERRY", "GANLON_BERRY")
MIN_SCORE = 300
SCORE_PER_BERRY = 10


def score(berries, cleared=0):
    """Points: 10 a Berry brought to the tables (Easy cleared: 60 Berries or more, 600 points)."""
    return int(berries) * SCORE_PER_BERRY


def first_flag(mode):
    return "pd_kt_oustin_clear_" + str(mode).lower()


def unlocked(story):
    """The difficulties open to you: Normal once Easy is cleared (outside the story's round), Hard once Normal is."""
    f = story.story_flags
    return [m for m, ok in (("EASY", True), ("NORMAL", f.get(first_flag("EASY"))), ("HARD", f.get(first_flag("NORMAL")))) if ok]


def _label(item):
    from src.pokemon import forms
    return forms.item_label(item).upper()


def reward(game, result, rng=None):
    """Give the session's prizes; returns the lines to show."""
    rng = rng or random.Random()
    story = game.story_manager
    mode = result.get("mode") or "EASY"
    lines = []
    best = story.story_flags.setdefault("pd_kt_oustin_best", {})
    if isinstance(best, dict) and result.get("score", 0) > best.get(mode, 0):
        best[mode] = result["score"]
        lines.append(f"A new best for {mode.title()}: {result['score']} points!")
    if result.get("story_round") and not story.story_flags.get(FLAG_CHARM):
        story.story_flags[FLAG_CHARM] = True
        story.add_item("EXP_CHARM", 1)
        lines.append("You received the EXP. CHARM!")
    if result.get("cleared", 0) >= 1 and result.get("score", 0) >= MIN_SCORE:
        got = {}
        for _ in range(MOCHI_COUNT.get(mode, 3)):
            k = rng.choice(MOCHI)
            got[k] = got.get(k, 0) + 1
        got[rng.choice(PINCH)] = 1 + (mode != "EASY")
        if mode == "HARD" and rng.random() < HERB_CHANCE:   # (Hard: a Herba Mystica now and then - Bulbapedia; the rate is ours, G9)
            k = rng.choice(__import__("src.world.paldea_sandwich", fromlist=["HERBS"]).HERBS)
            got[k] = got.get(k, 0) + 1
        for k, n in got.items():
            story.add_item(k, n)
            lines.append(f"You received {_label(k)}" + (f" x{n}!" if n > 1 else "!"))
    elif result.get("cleared", 0) >= 1:
        lines.append(f"(Score {MIN_SCORE} or more for the stall's Mochi!)")
    if result.get("all_clear") and not result.get("story_round") and not story.story_flags.get(first_flag(mode)):
        story.story_flags[first_flag(mode)] = True
        gift = FIRST.get(mode)
        if gift == "munchlax":
            lines.append(_shiny_munchlax(game))
        else:
            for k, n in gift or []:
                story.add_item(k, n)
                lines.append(f"First clear on {mode.title()}! You received {_label(k)}" + (f" x{n}!" if n > 1 else "!"))
        nxt = {"EASY": "NORMAL", "NORMAL": "HARD"}.get(mode)
        if nxt:
            lines.append(f"{nxt.title()} is open now!")
    return lines


def _shiny_munchlax(game):
    """Hard's first clear: a Shiny Munchlax (its Crafty Mark is the game's; the mark isn't kept here)."""
    from src.world import story_events
    story = game.story_manager
    said = story_events.gift_pokemon(game, 446, 25)
    team = [p for p in story.player_team if p is not None]
    mon = team[-1] if "joined" in said and team else next((p for p in reversed(story.pc_pokemon) if p is not None and int(p.id) == 446), None)
    if mon is not None:
        mon.is_shiny = True
        try:
            game.data.add_pokemon(mon)   # (the Pokedex sees it shiny)
        except Exception:
            pass
    return "First clear on Hard! A Shiny MUNCHLAX " + said.split(" ", 1)[1]


def event(state, ev, lines, show):
    from src.states.ogre_oustin import OgreOustinState
    from src.states.overworld.common import _say_then
    game = state.game
    story = game.story_manager
    story_round = bool(ev.get("story"))
    allowed = ["EASY"] if story_round else unlocked(story)

    def back(result):
        if hasattr(state, "is_resuming"):
            state.is_resuming = True
        game.change_state(state)
        said = list((result or {}).get("lines") or [])
        if story_round:
            if ev.get("flag"):
                story.story_flags[ev["flag"]] = True
            for f in ev.get("also_flags") or []:
                story.story_flags[f] = True
            said = said + list(ev.get("after") or [])
        elif ev.get("flag") and result and result.get("cleared"):
            story.story_flags[ev["flag"]] = True
        show(said or ["Come back and play Ogre Oustin' any time!"])

    def go():
        game.change_state(OgreOustinState(game, back, mode="EASY" if story_round else None, story_round=story_round,
                                          play=state, allowed=allowed))
    _say_then(state, list(lines or []), go)
    return True
