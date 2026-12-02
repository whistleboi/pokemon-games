"""A way out of a region after its title that isn't Mom's call (12-01, Jordan via the hub): Hisui's space-time portal at
Prelude Beach, once the credits have rolled, offers every region you haven't played - Sinnoh at the top. Kalos's Legends
Z-A ending (its own move-region choice after Z-A) can use the same event.

Event (a person, sign or scene on the map): {"world": "region_portal", "requires": [...], optional "first": [regions],
"title", "prompt", "stay", "message"}. Without "first" / texts it reads the region's REGION_START "after_title":
{"portal": area, "regions_first": [...], "prompt", "stay", "message"}. The picker is Mom's (RegionSelectionState,
mode "move": only regions not played yet), so the region you leave counts as played and its own save stays.
"""

DEFAULTS = {
    "title": "WHERE WILL THE PORTAL LEAD?",
    "prompt": "Where will the portal take you?",
    "stay": ["The portal shimmers quietly. It will wait until you're ready."],
    "message": "You step through the light... and land in the {region} region!",
}


def options(story, ev=None):
    """The portal's settings: the event's own, else the current region's REGION_START "after_title", else DEFAULTS."""
    ev = ev or {}
    cfg = story.get_region_start(story.get_current_region()).get("after_title") or {}
    out = {k: ev.get(k) or cfg.get(k) or v for k, v in DEFAULTS.items()}
    out["first"] = list(ev.get("first") or cfg.get("regions_first") or [])
    return out


def event(state, ev, lines, show):
    from src.states.menus import RegionSelectionState
    game = state.game
    story = game.story_manager
    if not RegionSelectionState.new_regions(story):
        show((lines or []) + ["The portal flickers... there's nowhere left that you haven't been."])
        return
    o = options(story, ev)

    def open_picker():
        game.change_state(RegionSelectionState(game, mode="move", return_state=state, first=o["first"],
                                               host={k: o[k] for k in DEFAULTS}))

    from src.states.overworld.common import _say_then
    _say_then(state, lines, open_picker)
