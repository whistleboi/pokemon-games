"""Galar's Gym missions as Shield plays them (Galar loose ends, 12-09: "Gym puzzles next").

Hulbury (Nessa's, Shield's g0102): pipes pour water through grills and shut the ways under them; three colours of pipe
(red, yellow and blue - the file calls blue "green") and coloured floor switches. Pressing a switch turns every pipe of its
colour the other way: the running ones stop, the stopped ones run (Bulbapedia, Hulbury Stadium). The walls and switches
stand where the file has them (galar_geo.json HULBURY_GYM file_gates water_<colour>_<n>_wall / switch_<colour>_<n>); which
pipes run at the start the file leaves to its compiled script, so HU_START is a pattern picked to need all three colours,
lead past the Gym Trainers and never trap you (dev/builders/town_maps/galar.py has the search's numbers).
Map side: each wall is a "barred" on the room, gone while "world:galar_gyms:hu_off:<wall>"; each switch someone you
press (event {"world": "galar_gyms", "hu_press": <colour>}). Story flag gl_hu_pipes: the colours flipped so far ("ry"...).
Once the badge is won every pipe stops.

Motostoke (Kabu's, Shield's c0101_g0102): five points by beating (1) or catching (2) the wild Pokemon in the field's three
patches of tall grass - one visible in each, Vulpix (left), Litwick (top), Sizzlipede (right), back again after each
battle, running away earns nothing (Bulbapedia, Motostoke Stadium). Map side: each a "mon:" figure you walk up to (event
{"world": "galar_gyms", "mo_wild": [species, level]}), the scoreboard in the middle (event "mo_board": Shield's own line,
z_c0101_g0102.dat), the referee's scene once "world:galar_gyms:mo_done". Story flag gl_mo_points; gl_mo_cleared at five.
G14 (12-15): the patch's Gym Trainer competes in each wild battle, 2-on-1 (src/states/battle_rival_wild.py; event
"mo_rival": [name, [[species, level], ...]], Bulbapedia's teams) - no point if their Pokemon knocks the wild one out."""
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


MO_FLAG, MO_DONE, MO_CAUGHT, MO_NEED = "gl_mo_points", "gl_mo_cleared", "gl_mo_caught", 5


def mo_points(story):
    return int(story.story_flags.get(MO_FLAG) or 0)


def _mo_left_line(n):
    return "There %s %d more point%s needed to clear the Fire Gym mission! Keep that fire burning! (Gym Leader Kabu)" % (
        "is" if n == 1 else "are", n, "" if n == 1 else "s")


def condition(story, arg):
    what, _, rest = str(arg).partition(":")
    if what == "mo_done":
        return bool(story.story_flags.get(MO_DONE) or story.story_flags.get("has_fire_badge"))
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


def _mo_wild(state, ev, lines):
    from src.pokemon.data import Pokemon
    from src.states.battle import WildBattleState
    from src.states.overworld.common import _say_then
    from src.world.galar_story import _back
    game = state.game
    pid, level = ev["mo_wild"][:2]
    mon = Pokemon(game.loader.fetch_specific(int(pid)), game.assets, size_mult=3.125)
    mon.level = int(level)
    mon.current_hp = mon.get_max_hp()
    game.story_manager.story_flags.pop(MO_CAUGHT, None)

    def go():
        area = getattr(state, "area_key", None) or game.story_manager.current_area_key
        rival = ev.get("mo_rival")
        if rival:   # (G14 12-15: the patch's Gym Trainer competes in the battle, 2-on-1 - Bulbapedia, Motostoke Stadium)
            from src.states.battle_rival_wild import RivalWildBattleState
            team = []
            for rid, rlv in rival[1]:
                rp = Pokemon(game.loader.fetch_specific(int(rid)), game.assets, size_mult=3.125)
                rp.level = int(rlv)
                rp.current_hp = rp.get_max_hp()
                team.append(rp)
            battle = RivalWildBattleState(game, mon, area, rival[0], team)
        else:
            battle = WildBattleState(game, mon, area)
        battle.catch_flag = MO_CAUGHT   # (set by the battle only on a catch)
        battle.facility = {"world": "galar_gyms", "mo": True}   # (after_battle scores it; a loss: healed, no white-out)
        _back(state, battle)
        game.change_state(battle)
    _say_then(state, list(lines or []), go)


def after_battle(game, info, won):
    """A Motostoke mission battle is over: its points (caught 2, beaten 1, run from 0), said back on the field."""
    if not info.get("mo"):
        return None
    story = game.story_manager
    caught = bool(story.story_flags.pop(MO_CAUGHT, None)) or bool(info.get("caught"))
    gain = 2 if caught else (1 if won and not info.get("rival_ko") else 0)
    pts = min(MO_NEED, mo_points(story) + gain)
    story.story_flags[MO_FLAG] = pts
    said = ["You caught it! +2 points!" if caught else ("You beat it! +1 point!" if gain else
            "The Gym Trainer's Pokemon beat it first - no points!" if info.get("rival_ko") else "No points this time...")]
    if pts >= MO_NEED:
        story.story_flags[MO_DONE] = True
        said.append("That's %d points! The Fire Gym mission is cleared!" % pts)
    else:
        said.append(_mo_left_line(MO_NEED - pts))
    return said


def event(state, ev, lines, show):
    story = state.game.story_manager
    if ev.get("mo_wild"):
        if condition(story, "mo_done"):
            show(["(It's resting in the grass. The mission's already won.)"])
            return
        _mo_wild(state, ev, lines)
        return
    if ev.get("mo_board"):
        head = ["%d / %d Points" % (mo_points(story), MO_NEED)]
        show(head + (["The Fire Gym mission is cleared!"] if condition(story, "mo_done")
                     else [_mo_left_line(MO_NEED - mo_points(story))]))
        return
    colour = ev.get("hu_press")
    if colour in COLOURS:
        story = state.game.story_manager
        if story.story_flags.get("has_water_badge"):
            show(["(The pipes are quiet now.)"])
            return
        story.story_flags[FLAG] = "".join(sorted(_flipped(story) ^ {colour[0]}))
        _reopen(state)
        show(["You pressed the %s switch!" % SAY[colour], "The %s pipes changed their flow!" % SAY[colour]])
