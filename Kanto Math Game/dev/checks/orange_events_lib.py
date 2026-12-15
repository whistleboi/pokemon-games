# The Orange part of orange_events and orange_postgame (word for word in both; Checks 12-06). Run after events_lib.py:
#     exec(open("dev/checks/orange_events_lib.py", encoding="utf-8").read())
# ---------------------------------------------------------------- Orange (11-23, batch O4; AUDIT_GUIDE step 8)
from src.pokemon import tms as _tmsmod
story.enter_region("ORANGE") if hasattr(story, "enter_region") else None
_P = g.loader.area_data["STORY_PROGRESSION"]
_DEX = g.loader.area_data["REGION_START"]["ORANGE"]["dex_list"]
_flags0, _inv0, _team0, _money0 = dict(story.story_flags), dict(story.inventory), list(story.player_team), story.money
story.balls_left = 20


_TM = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
story.story_flags["received_starter_orange"] = True


def _scenes_seen(area):
    """A player who comes back to a place has seen its story scenes: mark the map's scenes (and its rooms' and floors')
    as played, so none holds you on arrival (the test starts from a fresh Orange save)."""
    m = _TM.get(area) or {}
    parts = [m] + list(m.get("floors") or []) + list((m.get("rooms") or {}).values())
    for part in parts:
        for sc in part.get("scenes") or []:
            if sc.get("flag"):
                story.story_flags[sc["flag"]] = True


_place = place


def place(area, came):
    _scenes_seen(area)
    return _place(area, came)


def _came(area):
    """A neighbour to arrive from: the first area the map's own exits name (else Valencia)."""
    m = json.load(open("assets/data/town_maps.json", encoding="utf-8")).get(area) or {}
    for f in (m.get("floors") or [m]):
        for v in (f.get("exits") or {}).values():
            v = str(v)
            if v and not v.startswith(("OUT", "ROOM")) and v in _P:
                return v
    return "VALENCIA_ISLAND"


_meet = meet


def meet(st, text, picks=(), n=3000):
    """As kanto_events' meet, tried again when nothing was said (a Feat pop-up on arrival can swallow the first step)."""
    for _ in range(3):
        w = _meet(g.current_state if g.current_state is not st and type(g.current_state) is type(st) else st, text, picks, n)
        if w:
            return w
    return w


def _learner(move):
    """A young Pokemon from Orange's dex that can learn this move and doesn't know it yet."""
    tm = _tmsmod.key_for_move(g, move)
    for pid in _DEX:
        p = mk(pid); p.level = 5
        if tm and _tmsmod.can_learn(g, p, tm) and move not in _mv.move_pool(g, p):
            return pid
    return None
