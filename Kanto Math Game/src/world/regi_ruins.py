"""The three Regi ruins (Pokemon Platinum, Sinnoh G4 12-14; rooms built by kanto_handoff/sinnoh_map_tools/s_g4_regi_ruins.py
from Platinum's D35R0102 / 0104 / 0106): Rock Peak Ruins on Route 228, Iceberg Ruins off Mt. Coronet's room by Route 216,
Iron Ruins below Iron Island. pret/pokeplatinum res/field/maps/rock_peak_ruins/scripts.s (and its two twins):
- Seven dots on the floor (each ruin its own pattern) and a statue on the back wall.
- Once you've entered the Hall of Fame, stepping on all seven dots, in any order, wakes the statue ("something changed in the
  air"). Leaving the room before that starts the dots over (the room's OnTransition).
- With Regigigas in your party, the woken statue brings out its Regi: Regirock, Regice or Registeel, Lv 30.
  Platinum wants a Regigigas from an event (a "fateful encounter"); we have no events, so Snowpoint Temple's will do.
- Caught: the statue stops giving off its power. Beaten or run from: it can be woken again (Bulbapedia: it comes back).
Events: a dot is a floor "step_events" tile {"world": "regi_ruins", "ruin": "ROCK", "dot": n}; the statue a person
{"world": "regi_ruins", "ruin": "ROCK"}. Our lines are our own."""

REGIGIGAS = 486
RUINS = {
    "ROCK": {"species": 377, "name": "REGIROCK", "zone": "D35R0106"},
    "ICE": {"species": 378, "name": "REGICE", "zone": "D35R0104"},
    "STEEL": {"species": 379, "name": "REGISTEEL", "zone": "D35R0102"},
}
LEVEL = 30
DOTS = 7


def _visit(state_):
    """This visit's dots and woken statues ({ruin: set of dots, ruin + "!": woken}): kept on the walk, so leaving starts them over."""
    v = state_.__dict__.get("_regi_visit")
    if v is None:
        v = state_.__dict__["_regi_visit"] = {}
    return v


def _caught(story, pid):
    from src.world import beast_hunt
    return beast_hunt.owns(story, pid)


def _champion(story):
    try:
        return bool(story.is_region_champion("SINNOH"))
    except Exception:
        return bool(story.story_flags.get("beat_sinnoh_champion"))


def on_step(state_, ev):
    """Onto a dot. Returns lines to show (the statue waking), or None."""
    ruin = RUINS.get(str(ev.get("ruin")))
    if not ruin:
        return None
    story = state_.game.story_manager
    v = _visit(state_)
    key = str(ev.get("ruin"))
    if v.get(key + "!") or _caught(story, ruin["species"]):
        return None
    got = v.setdefault(key, set())
    got.add(int(ev.get("dot", 0)))
    if len(got) >= DOTS and _champion(story):   # (Platinum: the statue wakes only once you've been in the Hall of Fame)
        v[key + "!"] = True
        return ["Something changed in the air..."]
    return None


def event(state_, ev, lines, show):
    """The statue on the back wall."""
    key = str(ev.get("ruin"))
    ruin = RUINS.get(key)
    if not ruin:
        show(["It's an old statue."])
        return
    story = state_.game.story_manager
    v = _visit(state_)
    if _caught(story, ruin["species"]):
        show(["The statue has stopped giving off its power."])
        return
    if not _champion(story):
        show(["The statue seems to give off a strange power."])
        return
    if not story.special_condition(f"party_has:{REGIGIGAS}") or not v.get(key + "!"):
        show(["From somewhere, something seemed to speak out...", "...", "It fell quiet again."])
        return
    v[key + "!"] = False   # (woken once: the dots again for another try)
    v[key] = set()
    item = {"text": ruin["name"].title(), "action": "BOSS",
            "boss": {"id": ruin["species"], "level": LEVEL, "name": ruin["name"].title(), "victory_flag": f"regi_ruins_{key.lower()}_battled",
                     "lines": [f"The statue's eyes lit up! {ruin['name']} awoke!"]}}
    state_._get_route_callback(item)()


def draw_dots(state_, screen, at):
    """The flat 2D view's seven dots (the 3D scene has Platinum's own floor): a dark ring on the floor, filled gold once stepped
    on this visit; all lit while the statue is awake. at(x, y): the tile's screen rect, or None when it isn't shown."""
    import pygame
    v = _visit(state_)
    for k, ev in ((state_._here_art().get("step_events") or {}).items()):
        if not (isinstance(ev, dict) and ev.get("world") == "regi_ruins"):
            continue
        x, y = (int(n) for n in str(k).split(","))
        r = at(x, y)
        if r is None:
            continue
        key = str(ev.get("ruin"))
        lit = bool(v.get(key + "!")) or int(ev.get("dot", 0)) in v.get(key, ())
        rad = max(4, r.w * 3 // 10)
        pygame.draw.circle(screen, (60, 52, 44), r.center, rad + 2)
        pygame.draw.circle(screen, (250, 214, 96) if lit else (112, 98, 82), r.center, rad)
