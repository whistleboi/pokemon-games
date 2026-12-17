"""Grusha's Snow Slope Run (Glaseado Gym, Paldea): Scarlet's own three courses on our maps (F10, 12-13).

assets/data/paldea_slopes.json (dev/builders/paldea_slopes.py, from Scarlet's course files) has each course's start, goal,
flag gates and Glalie, at their own places. The Gym Test and the Powder Snow Course are the same run.
- The staff at the top starts it ({"world": "slope_run", "start": "gym"}, or "pick": the courses open so far, after Grusha):
  a look at the course, then 3, 2, 1 at its start.
- Ride through the gates in order; each one missed adds 5 seconds (Scarlet's). The Gym Test must be done in 90 seconds, a
  course in 5 minutes. On the two harder courses Glalie slide back and forth across the way: run into one and you stop a
  moment.
- The clock is the run's own (story flag pd_slope_run, saved with the game): it goes on only while you're on the course, so
  a saved run goes on where it was. Leaving the map ends the run.
- The goal: the result, the prize (first clear: Never-Melt Ice / Ice Stone / Comet Shard; after that Soda Pop / Carbos /
  Carbos), your best time (pd_slope_best), and back up to the staff."""
import json
import math
import os
import time

import pygame

RUN, BEST, STUN = "pd_slope_run", "pd_slope_best", 25
PENALTY = 5.0
MISS_WIDTH = 5.0   # (tiles beside a gate that still count as going past it)
COURSES = {
    "gym": {"course": "test", "name": "Snow Slope Run", "limit": 90, "flag": "pd_slope"},
    "powder": {"course": "test", "name": "Powder Snow Course", "limit": 300, "flag": "pd_slope_prize", "needs": "pd_grusha",
               "first": "NEVER_MELT_ICE", "again": "SODA_POP"},
    "blizzard": {"course": "hard", "name": "Blizzard Course", "limit": 300, "flag": "pd_slope_blizzard", "needs": "pd_slope_prize",
                 "first": "ICE_STONE", "again": "CARBOS"},
    "sheer": {"course": "very_hard", "name": "Sheer Cold Course", "limit": 300, "flag": "pd_slope_sheer", "needs": "pd_slope_blizzard",
              "first": "COMET_SHARD", "again": "CARBOS"},
}
_data = None


def course(key):
    global _data
    if _data is None:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "..", "..", "assets", "data", "paldea_slopes.json"), encoding="utf-8") as f:
            _data = json.load(f)
    return _data[COURSES[key]["course"]]


def run_of(story):
    r = (getattr(story, "story_flags", None) or {}).get(RUN)
    return r if isinstance(r, dict) and r.get("key") in COURSES else None


def on(state):
    """The run going on here, or None."""
    r = run_of(state.game.story_manager)
    return r if r and course(r["key"])["area"] == getattr(state, "area_key", None) else None


def total(r):
    """The time that counts: the clock and 5 seconds a missed gate."""
    return r["t"] + PENALTY * r["missed"]


def clock(secs):
    return "{}:{:04.1f}".format(int(secs // 60), secs % 60)


def open_courses(story):
    return [k for k, c in COURSES.items() if c.get("needs") and story.story_flags.get(c["needs"])]


# ---------------------------------------------------------------- starting
def event(state, ev, lines, show):
    from src.states.overworld.common import _say_then
    game = state.game
    if ev.get("start"):
        _say_then(state, list(lines or []), lambda: look_over(game, state, ev["start"]))
        return True
    if ev.get("pick"):
        from src.states.systems.pick_list import PickListState
        story = game.story_manager
        best = story.story_flags.get(BEST) or {}
        rows = [(COURSES[k]["name"].replace(" Course", "") + ("   " + clock(best[k]) if best.get(k) else ""), k) for k in open_courses(story)]
        _say_then(state, list(lines or []), lambda: game.change_state(
            PickListState(game, state, "WHICH COURSE?", rows, lambda k: look_over(game, state, k) if k else None)))
        return True
    show(lines or ["..."])
    return True


def look_over(game, back, key):
    """The course shown before the run (Scarlet's preview): then begin."""
    from src.states.slope_preview import SlopePreviewState
    game.change_state(SlopePreviewState(game, back, key, lambda go: begin(game, key) if go else None))


def begin(game, key):
    c, story = course(key), game.story_manager
    g = c["gates"][0]
    dx, dy = g[0] - c["start"][0], g[1] - c["start"][1]
    face = ((1 if dx > 0 else -1), 0) if abs(dx) > abs(dy) else (0, (1 if dy > 0 else -1))
    story.story_flags[RUN] = {"key": key, "t": 0.0, "next": 0, "missed": 0, "wait": 3.0, "done": []}
    _put(game, c["area"], c["start"], face)


def _put(game, area, at, face):
    """You on area's map at a tile, facing a way."""
    from src.states.overworld import PlayState
    game.story_manager.current_area_key = area
    game.walk_town_pos = game.walk_town_room = None
    game.arrive_floor = (area, 0, [int(at[0]), int(at[1])])
    game._slope_face = tuple(face)
    game.change_state(PlayState(game))


# ---------------------------------------------------------------- the run
def tick(state):
    """Each frame on a walked map: the clock, the gates, the Glalie, the goal."""
    story = state.game.story_manager
    r = run_of(story)
    if not r:
        state._stun = 0
        return
    c = course(r["key"])
    if getattr(state, "area_key", None) != c["area"]:
        story.story_flags.pop(RUN, None)
        state.flash("You left the course. The run is over.")
        return
    face = state.game.__dict__.pop("_slope_face", None)
    if face:
        state.facing, state._tp_yaw = face, None
        __import__("src.world.third_cam", fromlist=["look"]).look(state, face)   # (the camera down the slope; yours to turn from there)
        state.banner, state.sign, state._sign_due = 0, None, False   # (no place name over the start)
    if getattr(state, "mode", "MAP") != "MAP" or state.dialogue_box.visible:
        state._slope_at = None
        return
    now = time.monotonic()
    last, state._slope_at = getattr(state, "_slope_at", None), now
    dt = min(0.5, now - last) if last else 0.0   # (a pause, a menu: not counted)
    if r["wait"] > 0:
        r["wait"] = max(0.0, r["wait"] - dt)
        state._stun = 2   # (held at the line till the count's done)
        state._slope_p = None
        return
    r["t"] += dt
    if getattr(state, "_stun", 0) > 0:
        state._stun -= 1
    p = tuple(state.run.player)
    was, state._slope_p = getattr(state, "_slope_p", None) or p, p
    if was != p:
        for said in pass_gates(r, c, was, p):
            state.flash(said, 30)
    if not getattr(state, "_stun", 0) and getattr(state, "_slope_safe", 0) <= r["t"]:
        for q in glalie(r, c):
            if math.hypot(q[0] - p[0], q[1] - p[1]) < 1.1:
                state._stun, state._slope_safe = STUN, r["t"] + 2.5   # (then a moment to get past it)
                state.flash("You ran into Glalie!", 40)
                break
    if math.hypot(p[0] - c["goal"][0], p[1] - c["goal"][1]) <= 2.6:
        finish(state, r, c)


def pass_gates(r, c, a, b):
    """You moved a -> b: the gates gone through or missed (r changed), and what to say."""
    said, gates = [], c["gates"]
    for j in range(r["next"], min(len(gates), r["next"] + 4)):
        gx, gy, nx, ny, half = gates[j]
        s0, s1 = (a[0] - gx) * nx + (a[1] - gy) * ny, (b[0] - gx) * nx + (b[1] - gy) * ny
        if j == r["next"] and math.hypot(b[0] - gx, b[1] - gy) <= 1.0:   # (right between the flags, the line itself half a step on)
            r["done"].append(1)
            r["next"] = j + 1
            said.append("Gate {}/{}!".format(j + 1, len(gates)))
            break
        if s0 == s1 or s0 * s1 > 0:
            continue
        k = s0 / (s0 - s1)
        px, py = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        side = math.hypot(px - gx, py - gy)
        if side <= half + 0.6:
            lost = j - r["next"]
            r["missed"] += lost
            r["done"] += [0] * lost + [1]
            r["next"] = j + 1
            said.append("Gate {}/{}!".format(j + 1, len(gates)) + (" Missed {}: +{:.0f} seconds".format(lost, PENALTY * lost) if lost else ""))
            break
        if j == r["next"] and side <= MISS_WIDTH:
            r["missed"] += 1
            r["done"] += [0]
            r["next"] = j + 1
            said.append("Missed a gate! +{:.0f} seconds".format(PENALTY))
            break
    return said


def glalie(r, c):
    """Where each Glalie is now (tiles): back and forth along its own path, about 4 seconds each way and back."""
    out = []
    for i, ((ax, ay), (bx, by)) in enumerate(c["glalie"]):
        k = 0.5 - 0.5 * math.cos(r["t"] * math.tau / 4.0 + i * 1.7)
        out.append((ax + (bx - ax) * k, ay + (by - ay) * k))
    return out


def finish(state, r, c):
    from src.states.overworld.common import _say_then
    game, story = state.game, state.game.story_manager
    info, flags = COURSES[r["key"]], story.story_flags
    r["missed"] += len(c["gates"]) - r["next"]
    secs = total(r)
    flags.pop(RUN, None)
    state._stun = 0
    lines = ["Goal! Your time: {}.".format(clock(secs)) + (" ({} gate{} missed: +{:.0f} seconds)".format(
        r["missed"], "" if r["missed"] == 1 else "s", PENALTY * r["missed"]) if r["missed"] else " You went through every gate!")]
    if secs <= info["limit"]:
        best = dict(flags.get(BEST) or {})
        k = "powder" if r["key"] == "gym" else r["key"]
        if best.get(k) and secs < best[k]:
            lines.append("That's a new record!")
        if not best.get(k) or secs < best[k]:
            best[k] = round(secs, 1)
        flags[BEST] = best
        first = not flags.get(info["flag"])
        flags[info["flag"]] = True
        if r["key"] == "gym":
            lines += ["Gym Staff: You made it in time! You've passed Grusha's Gym Test!", "Gym Staff: Grusha's waiting on the court above the Gym."]
        else:
            from src.pokemon import forms
            prize = info["first" if first else "again"]
            story.add_item(prize)
            lines += ["Gym Staff: {} cleared{}! You got a {}!".format(info["name"], " for the first time" if first else "", forms.item_label(prize).upper())]
            nxt = next((i["name"] for i in COURSES.values() if first and i.get("needs") == info["flag"]), None)
            if nxt:
                lines.append("Gym Staff: The {} is open to you now!".format(nxt))
    else:
        lines.append("Gym Staff: The time to beat is {}. Too slow, sorry! Give it another go.".format(clock(info["limit"])))
    lines.append("Gym Staff: I'll take you back up to the top.")
    _say_then(state, lines, lambda: _put(game, "PALDEA_GLASEADO", back_up(), (1, 0)))


def back_up():
    """By the staff at the top: the first course's start."""
    return course("gym")["start"]


# ---------------------------------------------------------------- drawing
_pole = {}
LOOKS = {"next": ((255, 92, 40), (255, 214, 64)), "ahead": ((206, 44, 44), (236, 236, 244)),
         "done": ((70, 140, 230), (236, 236, 244)), "missed": ((110, 110, 124), (170, 170, 180))}


def _pole_img(look, side):
    """A gate's pole, drawn here: a slim post with its flag flying outward."""
    if (look, side) not in _pole:
        cloth, post = LOOKS[look]
        s = pygame.Surface((30, 48), pygame.SRCALPHA)
        x = 14
        pygame.draw.rect(s, (40, 40, 52), (x - 1, 1, 5, 47))
        pygame.draw.rect(s, post, (x, 2, 3, 45))
        tip = 1 if side < 0 else 28
        base = x if side < 0 else x + 2
        pygame.draw.polygon(s, (40, 40, 52), [(base, 1), (tip, 10), (base, 21)])
        pygame.draw.polygon(s, cloth, [(base, 4), (tip + 3 * (1 if side < 0 else -1), 10), (base, 18)])
        _pole[(look, side)] = s
    return _pole[(look, side)]


def sprites(state):
    """(image, x, y, height) of the poles near you, for the live view."""
    r = on(state)
    if not r:
        return []
    c, out = course(r["key"]), []
    for j in range(max(0, r["next"] - 2), min(len(c["gates"]), r["next"] + 4)):
        gx, gy, nx, ny, half = c["gates"][j]
        look = "next" if j == r["next"] else "ahead" if j > r["next"] else "done" if r["done"][j] else "missed"
        for side in (-1, 1):
            out.append((_pole_img(look, side), gx - ny * half * side, gy + nx * half * side, 1.9 if j == r["next"] else 1.6))
    if r["next"] >= len(c["gates"]) - 3:   # (the goal's two poles, taller)
        gx, gy = c["goal"]
        for side in (-1, 1):
            out.append((_pole_img("done", side), gx + 2.2 * side, gy, 2.6))
    return out


def movers(state):
    """The Glalie near you: (x, y, the way it moves)."""
    r = on(state)
    if not r:
        return []
    c, (px, py) = course(r["key"]), state.run.player
    later = glalie(dict(r, t=r["t"] + 0.1), c)
    return [(x, y, ((1 if lx > x else -1), 0) if abs(lx - x) >= abs(ly - y) else (0, (1 if ly > y else -1)))
            for (x, y), (lx, ly) in zip(glalie(r, c), later) if abs(x - px) + abs(y - py) < 40]


def draw(state, screen, fonts, view):
    """Over the map: the clock, the gates, an arrow to the next one; the count before the start."""
    r = on(state)
    if not r:
        return
    from src.ui import theme
    c = course(r["key"])
    n = len(c["gates"])
    f = fonts.get("caption") or fonts["label"]
    text = "{}   GATE {}/{}".format(clock(r["t"]), min(r["next"] + 1, n), n) if r["next"] < n else "{}   TO THE GOAL".format(clock(r["t"]))
    words = f.render(text, True, theme.TEXT)
    late = f.render("+{:.0f}s".format(PENALTY * r["missed"]), True, (240, 90, 80)) if r["missed"] else None
    w = words.get_width() + 66 + (late.get_width() + 10 if late else 0)
    box = pygame.Rect(view.centerx - w // 2, view.y + 12, w, words.get_height() + 16)
    theme.draw_panel(screen, box, radius=8, accent=theme.TEXTBOX_ACCENT, tab=False)
    screen.blit(words, words.get_rect(midleft=(box.x + 46, box.centery)))
    if late:
        screen.blit(late, late.get_rect(midright=(box.right - 14, box.centery)))
    to = c["gates"][r["next"]] if r["next"] < n else c["goal"]
    a = math.atan2(to[1] - state.run.player[1], to[0] - state.run.player[0]) + math.radians(getattr(state, "_dl_yaw", None) or 0)
    cx, cy = box.x + 25, box.centery
    pts = [(cx + 13 * math.cos(a), cy + 13 * math.sin(a))] + [(cx + 11 * math.cos(a + s), cy + 11 * math.sin(a + s)) for s in (2.5, math.pi * 2 - 2.5)]
    pygame.draw.polygon(screen, (255, 214, 64), pts)
    if r["wait"] > 0:
        big = fonts.get("big") or fonts["button"]
        theme.shadow_text(screen, str(int(math.ceil(r["wait"]))), big, view.centerx, view.y + view.h // 3,
                          color=(255, 214, 64), align="center")
