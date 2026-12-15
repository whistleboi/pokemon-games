# Shared by paldea_story_14-16 (12-08, batch 8's story): helpers for walking to people and spots, fights and heals.
# exec'd by each part's body after paldea_story_lib.py.
GL, CS = "PALDEA_GLASEADO", "PALDEA_CASSEROYA"


def spot_of(st, label):
    """Where someone stands on the map (shown now or not)."""
    return next((k for k, o in st.people.items() for c in _opts(o) if isinstance(c, dict) and c.get("text") == label), None)


def beside(st, at):
    return next(((at[0] + dx, at[1] + dy) for dx, dy in ((0, 1), (1, 0), (-1, 0), (0, -1), (0, 2), (2, 0))
                 if st._open((at[0] + dx, at[1] + dy))), at)


def no_evolve(n=300):
    for _ in range(n):
        st = g.current_state
        if type(st).__name__ == "EvolutionState":
            st.evolve_no()
        settle(1)


def heal():
    for p in story.player_team:
        if p:
            p.current_hp = p.get_max_hp()


def tera_of(cur, pid):
    _b = getattr(cur, "next_state", None) or cur
    return [p.tera_type for p in (getattr(_b, "opponent_team", None) or []) if int(p.id) == pid and getattr(p, "_story_tera", False)]


def fight(want, label, n=900):
    cur = until(BATTLES, n)
    check(type(cur).__name__ in BATTLES and team_of(cur) == want, f"{label}: {want} ({type(cur).__name__} {team_of(cur)}) {said[-2:]}")
    if type(cur).__name__ in BATTLES:
        win(cur)
    no_evolve()
    return cur


def open_tile(area):
    return next((x, y) for y, r in enumerate(_tm[area]["art"]) for x, c in enumerate(r) if c == ".")


def go_to(area, label):
    t = town(area, open_tile(area))
    k = spot_of(t, label)
    t = town(area, beside(t, k)) if k else t
    settle(40)
    return t, k


def zone_tile(area, cond):
    """A walkable tile in the middle of the scene's zone whose conditions hold cond."""
    st = g.current_state
    if not hasattr(st, "_open") or getattr(st, "area_key", None) != area:   # (12-08: after a battle the map isn't up yet)
        edge = next((x, y) for y, r in enumerate(_tm[area]["art"]) for x, c in enumerate(r) if c in _tm[area]["exits"])
        st = town(area, edge); settle(40)
    z = next(sc["trigger"]["zone"] for sc in _tm[area]["scenes"] if cond in str(sc.get("condition")))
    zc = ((z[0] + z[2]) // 2, (z[1] + z[3]) // 2)
    ppl = st._people()   # (once, not per tile: Checks 12-09)
    return min(((x, y) for y in range(z[1], z[3] + 1) for x in range(z[0], z[2] + 1) if st._open((x, y), ppl)),
               key=lambda p: abs(p[0] - zc[0]) + abs(p[1] - zc[1]))


def walk_from(st, start):
    ppl = st._people()   # (once, not per tile: Checks 12-09)
    seen, q = {start}, deque([start])
    while q:
        t = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (t[0] + dx, t[1] + dy)
            if n not in seen and st._open(n, ppl):
                seen.add(n)
                q.append(n)
    return seen


