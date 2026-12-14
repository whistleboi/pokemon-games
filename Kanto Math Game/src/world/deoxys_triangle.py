"""Birth Island's triangle, FireRed's (Jordan 12-13, Kanto G5): walk up to it and it vanishes and turns up somewhere
else on the island, ten times, each time a few steps away. Reach it within its steps and it goes on; take too many and
it's back at the start. Touch it at its last spot and Deoxys appears (the island's BOSS, Lv 30).

The spots and the steps allowed are FireRed's: each step count is the shortest walk from beside the last spot to beside
the next. Where it has got to is kept for the visit only (on the state), as the game starts it over when you come back.
Its option: {"action": "EVENT", "event": {"world": "deoxys_triangle", "boss": {...}}} on a map figure."""

SPOTS = [(15, 12), (11, 14), (15, 8), (19, 14), (12, 11), (18, 11), (15, 14), (11, 14), (19, 14), (15, 15), (15, 10)]
STEPS = [4, 8, 8, 8, 4, 4, 4, 6, 3, 3]   # (steps allowed to reach SPOTS[i + 1] from beside SPOTS[i])
EVENT_HANDLES = ("flag",)   # (the boss battle sets its own victory flag)


def _figure(state, ev):
    text = ev.get("text") or "SEEK DEOXYS"
    for m in state.run.floor.movers:
        if m.kind == "figure" and isinstance(m.payload, dict) and m.payload.get("text") == text:
            return m
    return None


def _move(state, m, spot):
    m.x, m.y = spot
    mo = getattr(m, "motion", None)
    if mo is not None:
        mo.home = mo.pos = mo.frm = tuple(spot)
        mo.t = 1.0


def level(state):
    return int(getattr(state, "_deoxys_level", 0) or 0)


def event(state, ev, lines, show):
    m = _figure(state, ev)
    if m is None or not hasattr(state, "run"):
        show(["A strange triangle sits in the middle of the island."])
        return
    lv = level(state)
    steps = int(getattr(state, "steps", 0) or 0)
    if lv and steps - int(getattr(state, "_deoxys_steps", 0)) > STEPS[lv - 1]:
        state._deoxys_level = 0
        _move(state, m, SPOTS[0])
        show(["The triangle flickers... and it's back where it first stood."])
        return
    if lv >= len(SPOTS) - 1:   # (its last spot: Deoxys)
        state._deoxys_level = 0
        if hasattr(state, "shake"):
            state.shake(700)
        state.action_challenge_boss(ev.get("boss"))
        return
    state._deoxys_level = lv + 1
    state._deoxys_steps = steps
    _move(state, m, SPOTS[lv + 1])
    if hasattr(state, "_sync_figures"):
        state._sync_figures()
    show(["The triangle glows... and vanishes!" if lv == 0 else "It vanished again!",
          "It's somewhere else on the island now."] if lv < 9 else
         ["The triangle is glowing brighter than ever..."])
