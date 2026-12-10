"""Galar's Gym missions as Shield plays them (Galar loose ends, 12-09: "Gym puzzles next").

Hulbury (Nessa's, Shield's g0102): pipes pour water through grills and shut the ways under them; three colours of pipe
(red, yellow and blue - the file calls blue "green") and coloured floor switches. Pressing a switch turns every pipe of its
colour the other way: the running ones stop, the stopped ones run (Bulbapedia, Hulbury Stadium). The walls and switches
stand where the file has them (galar_geo.json HULBURY_GYM file_gates water_<colour>_<n>_wall / switch_<colour>_<n>); which
pipes run at the start the file leaves to its compiled script, so HU_START is a pattern picked to need all three colours,
lead past the Gym Trainers and never trap you (dev/builders/town_maps/galar.py has the search's numbers).
Map side: each wall is a "barred" on the room, gone while "world:galar_gyms:hu_off:<wall>"; each switch someone you
press (event {"world": "galar_gyms", "hu_press": <colour>}). Story flag gl_hu_pipes: the colours flipped so far ("ry"...).
Once the badge is won every pipe stops."""
FLAG = "gl_hu_pipes"
COLOURS = ("red", "yellow", "green")
SAY = {"red": "red", "yellow": "yellow", "green": "blue"}
HU_START = {"water_red_0", "water_yellow_0", "water_red_2", "water_yellow_2", "water_yellow_3", "water_yellow_5",
            "water_green_0", "water_green_1", "water_green_3", "water_green_4", "water_green_5"}


def _flipped(story):
    return set(str(story.story_flags.get(FLAG) or ""))


def hu_running(story, wall):
    """Is this pipe pouring now? (wall: "water_red_0"...)"""
    if story.story_flags.get("has_water_badge"):
        return False
    colour = wall.split("_")[1]
    return (wall in HU_START) != (colour[0] in _flipped(story))


def condition(story, arg):
    what, _, rest = str(arg).partition(":")
    if what == "hu_off":
        return not hu_running(story, rest)
    if what == "hu_on":
        return hu_running(story, rest)
    return False


def _reopen(state):
    if hasattr(state, "_bar_list") and hasattr(state, "_bar_met"):
        state.barred = {tuple(t): bar for bar in state._bar_list if not state._bar_met(bar) and state._bar_here(bar)
                        for t in bar.get("tiles", [])}
        if hasattr(state, "_rot_bars"):
            state.barred.update(state._rot_bars())
    if hasattr(state, "_refresh_picture"):
        state._refresh_picture()


def event(state, ev, lines, show):
    colour = ev.get("hu_press")
    if colour in COLOURS:
        story = state.game.story_manager
        if story.story_flags.get("has_water_badge"):
            show(["(The pipes are quiet now.)"])
            return
        story.story_flags[FLAG] = "".join(sorted(_flipped(story) ^ {colour[0]}))
        _reopen(state)
        show(["You pressed the %s switch!" % SAY[colour], "The %s pipes changed their flow!" % SAY[colour]])
