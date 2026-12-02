"""How far behind you your Pokemon walks (12-01, Jordan, questions/HISUI.md 10a): one step everywhere, except where a
region's REGION_START sets "follower_gap" - Hisui's 2 m tiles put a follower one tile back right over your legs, so
there it walks 2 tiles behind (about PLA's own spacing).

The walkers (walk_town, the route walker) call next_partner(state, where_you_were) on every step instead of putting
the follower straight onto your last tile; with a gap of 1 that is exactly the old rule."""

KEEP = 4   # (tiles of your path remembered)


def gap(game):
    try:
        s = game.story_manager
        return max(1, int(s.get_region_start(s.get_current_region()).get("follower_gap", 1)))
    except Exception:
        return 1


def next_partner(state, old):
    """The tile your follower steps onto as you leave `old`: `gap` steps back along your path."""
    old = tuple(old)
    trail = getattr(state, "_follow_trail", [])
    if trail and abs(trail[0][0] - old[0]) + abs(trail[0][1] - old[1]) > 1:
        trail = []   # (a door, a warp, a new map: the path starts again)
    trail = [old] + trail[:KEEP - 1]
    state._follow_trail = trail
    return trail[min(gap(state.game), len(trail)) - 1]
