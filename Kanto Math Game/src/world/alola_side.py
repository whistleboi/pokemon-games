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


# Route 3's pile of Berries by the Berry tree (12-01, ROADMAP_ALOLA 18b; USUM part 4, in our words): once a day you pick
# a Berry from it - and a Crabrawler that was guarding it jumps out (USUM's "Berry pile" encounter: 100%). The first pick
# ever is the big pile's Lum Berry. {"world": "alola_side", "berry_pile": {"key": flag, "crab": [id, lo, hi]}}
PILE_BERRIES = ["ORAN_BERRY", "SITRUS_BERRY", "PECHA_BERRY", "ASPEAR_BERRY", "PERSIM_BERRY"]


def event(state, ev, lines, show):
    import datetime
    import random
    game = state.game
    story = game.story_manager
    pile = ev.get("berry_pile")
    if not pile:
        return show(list(lines or ["..."]))
    today = datetime.date.today().isoformat()
    key = pile.get("key", "al_berry_pile")
    if story.story_flags.get(key) == today:
        return show(["(The pile has been picked over. More Berries will fall by tomorrow.)"])
    first = not story.story_flags.get(key + "_ever")
    story.story_flags[key] = today
    story.story_flags[key + "_ever"] = True
    berry = "LUM_BERRY" if first else random.choice(PILE_BERRIES)
    story.add_item(berry, 1) if hasattr(story, "add_item") else story.inventory.__setitem__(berry, story.inventory.get(berry, 0) + 1)
    said = list(lines or []) + ["{player_name} found a %s in the pile!" % berry.replace("_", " ").title(),
                                "(Something in the pile moves... A Crabrawler leaps out!)"]
    from src.states.overworld.common import _resolve_lines
    from src.world import kalos_story
    sid, lo, hi = pile.get("crab", [739, 10, 13])
    return kalos_story._wild(state, {"wild": [[sid, 100, lo, hi]]}, _resolve_lines(game, said), show)
