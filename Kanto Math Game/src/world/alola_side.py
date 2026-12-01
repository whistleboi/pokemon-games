"""Alola's side content conditions (Alola batch 16, 12-01; the region hook "world:alola_side:<arg>").
    surf_top        a Mantine Surf course scored 3,000 or more (the Surf Spot's scoreboard: its Comet Shard)
    stickers_<n>    n or more Totem Stickers in the Bag (Samson Oak's Totem-sized Pokemon)
    cells_<n>       n or more Zygarde Cells (Cores count as one) in the Bag (the Zygarde Cube's Zygarde)
"""
SURF_TOP = 3000


def _count(story, *items):
    inv = getattr(story, "inventory", {}) or {}
    return sum(int(inv.get(i, 0) or 0) for i in items)


def condition(story, arg):
    flags = story.story_flags
    if arg == "surf_top":
        return any(int(flags.get("mantine_surf_best_%d" % n, 0) or 0) >= SURF_TOP for n in (1, 2, 3, 4))
    if arg.startswith("stickers_"):
        return _count(story, "TOTEM_STICKER") >= int(arg[9:])
    if arg.startswith("cells_"):
        return _count(story, "ZYGARDE_CELL", "ZYGARDE_CORE") >= int(arg[6:])
    return False
