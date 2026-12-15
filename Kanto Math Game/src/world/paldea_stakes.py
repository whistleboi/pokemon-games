"""The Treasures of Ruin's stakes (12-14, Paldea gap G3): pulling one says how many of its colour are left, as Scarlet
does after each stake. A stake on the map: {"world": "paldea_stakes", "flag": its own, "stakes": [the colour's eight
flags], "colour": "purple"}. The last one's cry and the shrine's chains are the map's own scene (town_maps/paldea.py).
"""
EVENT_HANDLES = ("flag",)


def left(story, stakes):
    return sum(1 for f in stakes if not story.story_flags.get(f))


def event(state, ev, lines, show):
    story = state.game.story_manager
    if ev.get("flag"):
        story.story_flags[ev["flag"]] = True
    n = left(story, ev.get("stakes") or ())
    out = list(lines or [])
    col = ev.get("colour", "")
    if n:
        out.append("(%d %s stake%s left.)" % (n, col, "" if n == 1 else "s"))
    show(out)
