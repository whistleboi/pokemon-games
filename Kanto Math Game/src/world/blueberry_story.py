"""The Indigo Disk's story pieces at Blueberry Academy (D3, paldea-2 12-10; IGN's walkthrough pages, saved in
sources/paldea; the words are ours). A region hook:
    {"world": "blueberry_story", "fly": "BLUEBERRY" | "PALDEA", "land": [room, x, y]}   the flight between the two
        academies (src/states/blueberry_flight.py), then set down at `land` - Blueberry's Entrance Hall or Paldea's
        Academy. "flag" is set as you board.
    {"world": "blueberry_story", "bp": n}   n Blueberry Points given (said after the event's lines).
Conditions ("world:blueberry_story:<arg>"):
    alolan - an Alolan form in your party (Lacey's first class in the Coastal Biome: catch one and show it)."""
import json
import os

EVENT_HANDLES = ("flag",)   # (set as you board, not when the talk returns: the flight leaves the map first)
DEST = {"BLUEBERRY": "TERARIUM_CENTRAL_PLAZA", "PALDEA": "PALDEA_ACADEMY"}
_ALOLAN = None


def alolan_ids():
    """The Alolan forms' ids (FORM_MAP "form": "alolan", in Kanto's area data)."""
    global _ALOLAN
    if _ALOLAN is None:
        here = os.path.dirname(os.path.abspath(__file__))
        fm = json.load(open(os.path.join(here, "..", "..", "assets", "data", "pokemon_area_data.json"), encoding="utf-8")).get("FORM_MAP", {})
        _ALOLAN = {int(k) for k, v in fm.items() if isinstance(v, dict) and v.get("form") == "alolan"}
    return _ALOLAN


def condition(story, arg):
    if arg == "alolan":
        ids = alolan_ids()
        return any(p and not getattr(p, "is_egg", False) and p.id in ids for p in story.player_team)
    return False


def event(state, ev, lines, show):
    if ev.get("fly"):
        return fly(state, ev, lines, show)
    lines = list(lines or [])
    if ev.get("bp"):   # (BP given: Drayton's coupon in the League Club Room)
        from src.world import battle_points as bpl
        bpl.add_bp(state.game.story_manager, int(ev["bp"]))
        lines.append("You got %d BP! (You have %d BP.)" % (int(ev["bp"]), bpl.bp(state.game.story_manager)))
    show(lines or ["..."])
    return True


def fly(state, ev, lines, show):
    from src.states.blueberry_flight import FlightState
    from src.states.overworld import AreaTransitionState
    game = state.game
    story = game.story_manager
    to = DEST[ev["fly"]]

    def board():
        if ev.get("flag"):
            story.story_flags[ev["flag"]] = True
        if ev.get("land"):
            room, lx, ly = ev["land"]
            game.walk_town_pos = (to, (int(lx), int(ly)), (0, 1 if ev["fly"] == "BLUEBERRY" else -1))
            game.walk_town_room = (to, room) if room else None
        game.change_state(FlightState(game, ev["fly"] == "BLUEBERRY",
                                      lambda: game.change_state(AreaTransitionState(game, to, initial_message=ev.get("after") or None))))
    from src.states.overworld.common import _say_then
    _say_then(state, list(lines or []), board)
    return True
