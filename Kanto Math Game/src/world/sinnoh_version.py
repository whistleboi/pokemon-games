"""Sinnoh plays Platinum's story; when the region starts, a screen shows the three games with Platinum lit and says so
(story flag `sinnoh_version` = "PLATINUM"; Jordan 12-13, canon gaps G2: "a pseudo version selection at the start of the
region to show the player they are playing the platinum story" - three covers, one line, OK; no other choice).
A save that already has Sinnoh progress is marked Platinum without the screen."""

COVERS = [   # (title, Pokemon on the cover, lit)
    ("POKEMON DIAMOND", 483, False),
    ("POKEMON PEARL", 484, False),
    ("POKEMON PLATINUM", 4001, True),   # (Giratina's Origin Forme)
]
VERSION = "PLATINUM"
LINE = "You're playing through the Platinum story."


def _started(story):
    flags = story.story_flags or {}
    return bool(flags.get("received_starter_sinnoh") or story.badges.get("SINNOH"))


def came_from_elsewhere(game):
    """In a town: you've just arrived from another region (a new game shows the screen in its opening instead)."""
    story = game.story_manager
    last = getattr(story, "last_area_key", None)
    return bool(last) and str(story.area_region(last) or "").upper() != "SINNOH"


def needs_choice(story):
    if story.get_current_region() != "SINNOH":
        return False
    flags = story.story_flags if story.story_flags is not None else {}
    if flags.get("sinnoh_version"):
        return False
    if _started(story):   # (an old save in Sinnoh: it was always Platinum's story)
        flags["sinnoh_version"] = VERSION
        return False
    return True
