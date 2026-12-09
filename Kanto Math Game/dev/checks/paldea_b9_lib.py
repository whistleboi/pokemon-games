# Shared by paldea_story_17-19 (12-08, batch 9's finales): the League's maps and the pick-list. exec'd after paldea_b8_lib.py.
LG, RF, MZ, AT2 = "PALDEA_LEAGUE", "PALDEA_LEAGUE_ROOF", "PALDEA_MESAGOZA", "PALDEA_AREA_TWO"


def picks(*vals, n=200):
    """Answer a pick-list's questions, one pick each."""
    for v in vals:
        for _ in range(n):
            st = g.current_state
            if type(st).__name__ == "PickListState":
                st.pick(v); settle(80)
                break
            settle(1)
        else:
            return False
    return True


def tiles_of(area, ch, room=None):
    art = (_tm[area]["rooms"][room] if room else _tm[area])["art"]
    return [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == ch]


def by_event(st, key):
    """Where the person whose option runs story event key stands."""
    return next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("_from_event") == key), None)


def talk_event(area, key, room=None, at=None):
    """Stand beside the person running event key and talk to them."""
    town(area, at or open_tile(area), room=room)
    k = by_event(g.current_state, key)
    if k is None:
        return None
    st = town(area, beside(g.current_state, k), room=room); settle(30)
    said.clear(); g.current_state._talk(k); settle(100)
    return k


def left_to(st, target, n=400):
    """Take a way out (st._leave) and say where you end up."""
    st._leave(target); settle(n)
    cur = g.current_state
    return getattr(cur, "area_key", None), getattr(cur, "room", None)
