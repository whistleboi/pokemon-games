# Helpers the Decolore Islands' D6 and D7 story checks share (12-21; exec'd by decolore_frond_story to decolore_paladin_story): the body
# sets AREA (whose Journal it reads) and BEFORE (the number of its first Journal chapter); every chapter before it counts as done.
import json as _json

_done = [m for m in _json.load(open("assets/data/decolore_area_data.json", encoding="utf-8"))["JOURNAL_MISSIONS"] if m["id"].startswith("decolore_m") and m["id"] != "decolore_m4" and int(m["id"][10:]) < BEFORE]   # (m4, the old tournament's number, is the last chapter)
FLAGS = tuple(s["done"] for m in _done for s in m.get("steps", ())) + tuple(m["completed_flag"] for m in _done if m.get("completed_flag")) + tuple(globals().get("ALSO", ()))
exec(open("dev/checks/decolore_story_lib.py", encoding="utf-8").read())
_RAW = dict(TM)


def look(area):
    """TM[area] is the island as it stands now (a truck gone, a star full of water)."""
    TM[area] = next((s["map"] for s in _RAW[area].get("story_maps") or [] if all((not flags.get(c[4:])) if c.startswith("not:") else flags.get(c) for c in s["when"])), _RAW[area])
    return TM[area]


def pick(value):
    """Choose from the list that opens."""
    st = until(("PickListState",), 300)
    check(type(st).__name__ == "PickListState", "a list to choose from")
    if type(st).__name__ == "PickListState":
        st.pick(value)
        settle(150)


def nearest(area, text, flag, answer=None):
    """Walk up to the one by that name whose event sets that flag, and talk (and answer, when asked)."""
    m = look(area)
    ps = [(x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c == "N"]
    ev = lambda v: v.get("event") or {}
    x, y = next(q for q, o in zip(ps, m["people"]) for v in (o if isinstance(o, list) else [o])
                if v["text"] == text and flag in (ev(v).get("flag"), ev(v).get("win_flag"), ev(v).get("quiz_flag"), ev(v).get("travel")))
    a = next((x + i, y + j) for i, j in ((0, 1), (1, 0), (-1, 0), (0, -1)) if m["art"][y + j][x + i] in '."s')
    if D["STORY_PROGRESSION"][area]["area_type"] == "town":
        st = town(area, a, face=(x - a[0], y - a[1]))
        said.clear()
        st._talk((x, y))
    else:
        st = walked(area, a)
        st.step(x - a[0], y - a[1])
    settle(80)
    if answer is not None:
        pick(answer)


def ask(area, text, flag, wrong, right, what):
    """A question with one right answer: the wrong one changes nothing."""
    nearest(area, text, flag, wrong)
    check(not flags.get(flag), "%s: not that way" % what)
    nearest(area, text, flag, right)
    settle(120)
    check(flags.get(flag), what)


def scene(area, at, way, flag, what):
    """Walk into the place where a scene plays, and watch it to its end."""
    look(area)
    st = town(area, at) if D["STORY_PROGRESSION"][area]["area_type"] == "town" else walked(area, at)
    go(*way, 1, 20)   # (not a bare step: a wild Pokemon met on the way is let go and the step taken again - decolore_cave_story, once, 12-21)
    for _ in range(25):
        if flags.get(flag):
            break
        settle(100)
    settle(200)
    check(flags.get(flag), what)


def inside(area, room, at):
    """Stand in one of a route's rooms."""
    look(area)
    n = list(TM[area]["rooms"]).index(room) + 1
    walked(area, at, n)
    return n


def quiet(areas=("FROND_ISLAND", "DESERTED_ISLAND", "CAVE_ISLAND", "DECOLORE_GREAT_CAVE")):
    """Nobody ever says who the crew really are."""
    words = json.dumps([_RAW[a] for a in areas]) + json.dumps(D["JOURNAL_MISSIONS"])
    from src.world import story_events as _se
    words += json.dumps({k: v for k, v in _se.EVENTS.items() if k.startswith(("dc_", "decolore_"))})
    check("flare" not in words.lower().replace("flareon", "").replace("flare-blitz", ""), "who the crew really are is never said")
