"""A tram on a rail with stops (Platinum's Great Marsh Quick Trams, 11-29; pret/pokeplatinum great_marsh_tram.c and
res/field/scripts/safari_game.s).

A map's "tram": {"boards": {"x,y": "Area 1", ...}, "rows": [stop row, ...], "seats": [west seat x, east seat x],
"sides": [west platform x, east platform x]}. Each board stands north of its platform tile on one stop's row; the odd areas
board from the west platform, the even ones from the east. Walk into a board: "Where would you like to go?" and the other
stops' areas. The tram is called along the rail if it waits at another stop; you walk aboard (to the west seat for an odd
area, the east seat for an even one), ride the rail to that stop and step off on that area's side - Platinum's
SafariGame_QuickTramStationArea1-6 and their WalkNormal 3 / 4 moves. Where the tram waits is kept (story flag
tram_<AREA>), as Platinum keeps it in its save.
"""
import pygame

TITLE = "Where would you like to go?"
CAR = (96, 168, 88), (236, 236, 214), (52, 70, 52)   # (the Quick Tram: green, cream, dark trim)


def spec(state):
    return state._here_art().get("tram") or {}


def _flag(state):
    return f"tram_{state.area_key}"


def stop_of(t, row):
    return t["rows"].index(row) if row in t["rows"] else None


def where(state):
    """The stop the tram waits at (0 = the first stop: Platinum's Areas 1 and 2)."""
    return int(state.game.story_manager.story_flags.get(_flag(state), 0) or 0)


def board(state, to):
    """Walked into a board: the choice of where to go, then the ride. -> True if it was a board."""
    t = spec(state)
    name = (t.get("boards") or {}).get("%d,%d" % tuple(to))
    if not name:
        return False
    me = tuple(state.run.player)
    if (me[0], me[1] - 1) != tuple(to):   # (read from the platform in front of it, facing it)
        return False
    here = stop_of(t, me[1])
    if here is None:
        return False
    picks = [(n, (xy, n)) for xy, n in t["boards"].items() if stop_of(t, int(xy.split(",")[1]) + 1) != here]
    picks.sort(key=lambda p: p[0])
    from src.states.systems.pick_list import PickListState
    state.walk_goal = None

    def go(v):
        if v:
            ride(state, me, v[0])

    state.game.change_state(PickListState(state.game, state, TITLE, picks + [("Exit", None)], go))
    return True


def ride(state, me, dest_xy):
    t = spec(state)
    bx, by = (int(v) for v in dest_xy.split(","))
    here, there = stop_of(t, me[1]), stop_of(t, by + 1)
    west_seat, east_seat = t["seats"]
    west, east = t["sides"]
    seat = west_seat if bx == west else east_seat   # (Platinum: to an odd area the west seat, an even one the east)
    off_x = west if bx == west else east
    row0, row1 = t["rows"][here], t["rows"][there]
    path = []
    car_at = t["rows"][where(state)]
    if car_at != row0:   # (called: it comes along the rail to you first)
        step = 1 if row0 > car_at else -1
        path += [("car", r) for r in range(car_at + step, row0 + step, step)]
    dx = 1 if seat > me[0] else -1
    path += [("walk", (x, row0)) for x in range(me[0] + dx, seat + dx, dx)] + [("aboard", None)]
    step = 1 if row1 > row0 else -1
    path += [("ride", (seat, r)) for r in range(row0 + step, row1 + step, step)]
    dx = 1 if off_x > seat else -1
    path += [("off", (x, row1)) for x in range(seat + dx, off_x + dx, dx)]
    state._ride = {"kind": "tram", "path": path, "car": float(car_at), "aboard": False, "to": there}


def step(state, r):
    """One move of the ride (dungeon.py _ride_step)."""
    from src.states.overworld.dungeon import STEP_FRAMES
    if not r["path"]:
        state.game.story_manager.story_flags[_flag(state)] = r["to"]
        state._ride = None
        state._reset_trail()
        state.partner = state.partner_from = state.run.player
        return
    what, at = r["path"].pop(0)
    if what == "car":
        r["car"] = float(at)
        state.anim_from, state.anim = tuple(state.run.player), STEP_FRAMES // 2   # (you wait while it comes)
        return
    if what == "aboard":
        r["aboard"] = True
        return
    state.anim_from = tuple(state.run.player)
    state.run.player = tuple(at)
    state.run.reveal()   # (you see round you as you go, as walking does)
    state.facing = (at[0] - state.anim_from[0], at[1] - state.anim_from[1])
    state.anim = STEP_FRAMES // 2 if what == "ride" else STEP_FRAMES
    if what == "ride":
        r["car"] = float(at[1])
    elif what == "off" and r.get("aboard"):
        r["aboard"] = False


def draw(state, screen, at):
    """The tram on its rail: where it waits, coming to you, or carrying you."""
    t = spec(state)
    if not t:
        return
    from src.states.overworld.dungeon import STEP_FRAMES
    r = getattr(state, "_ride", None)
    if r and r.get("kind") == "tram":
        row = r["car"]
        moving = (r.get("aboard") and state.anim > 0 and state.anim_from[0] == state.run.player[0]) or \
                 (not r.get("aboard") and r["path"] and r["path"][0][0] == "car" and state.anim > 0)
        if moving and r.get("aboard"):
            k = 1 - state.anim / (STEP_FRAMES // 2)
            row = state.anim_from[1] + (state.run.player[1] - state.anim_from[1]) * k
    else:
        row = float(t["rows"][where(state)])
    a, b = at(t["seats"][0], 0), at(t["seats"][1], 0)
    tile = a.w
    top = a.y + round(row * tile) - tile // 2
    car = pygame.Rect(a.x - 4, top, b.right - a.x + 8, tile * 2)
    green, cream, trim = CAR
    pygame.draw.rect(screen, trim, car.move(0, 4), border_radius=10)
    pygame.draw.rect(screen, green, car, border_radius=10)
    pygame.draw.rect(screen, cream, car.inflate(-10, -tile), border_radius=6)
    for wx in (car.x + 8, car.right - 8 - tile // 3):
        pygame.draw.rect(screen, (170, 214, 232), (wx, car.y + 6, tile // 3, tile // 4), border_radius=3)
        pygame.draw.rect(screen, (170, 214, 232), (wx, car.bottom - 6 - tile // 4, tile // 3, tile // 4), border_radius=3)
    pygame.draw.rect(screen, trim, car, 3, border_radius=10)
