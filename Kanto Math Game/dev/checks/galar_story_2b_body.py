# Galar's walked story, part 2b (Checks 12-09: split from part 2 for time): the Gym missions' puzzles, walked - Hulbury's
# pipes and switches and Motostoke's scoring (src/world/galar_gyms.py), Stow-on-Side's cup ride (src/world/galar_teacup.py).
# A side part: from part 2's save (galar_story_2: after Ballonlea), writing no save; each Gym's badge and mission flags
# are taken off first, so each puzzle starts as on a first visit.
# Glue after harness_head.py:  bash dev/checks/run.sh galar_story_2b
exec(open("dev/checks/galar_story_lib.py", encoding="utf-8").read())   # (check, settle, shot, the saves: shared by the parts)
_gs_from = gs_load_save(2)
print("== " + _gs_from, flush=True)
_gb = story.badges.setdefault("GALAR", [])
for _b in ("WATER", "FIRE"):
    if _b in _gb:
        _gb.remove(_b)
for _f in ("gl_hu_pipes", "gl_mo_points", "gl_mo_cleared", "gl_mo_caught"):
    flags.pop(_f, None)

print("1) Hulbury Gym: the pipes and switches")
# (12-09: the pipes and switches, src/world/galar_gyms.py - Shield's walls and switches, a switch flipping its colour)
t = town("HULBURY", (24, 64), room="gym", face=(0, -1))
_bar = set(getattr(t, "barred", {}) or {})
check((24, 60) in _bar and (42, 63) not in _bar and all((x, 23) in _bar for x in range(19, 30)),
      f"the Gym's pipes: the middle channel's runs, red 1's doesn't, the goal room shut ({len(_bar)} tiles)")
_sw = {(c["event"]["hu_press"], tuple(k)): k for k, o in t.people.items() for c in (o if isinstance(o, list) else [o])
       if isinstance(c, dict) and c.get("text") == "Switch"}
check(len(_sw) == 7, f"the file's seven switches ({sorted(_sw)})")
for _c, _p in (("red", (38, 62)), ("yellow", (36, 55)), ("red", (38, 62)), ("red", (43, 44)), ("yellow", (30, 33)),
               ("red", (43, 44)), ("green", (18, 38))):
    if (_c, _p) in _sw:
        said.clear(); t._talk(_sw[(_c, _p)]); settle(60)
_bar = set(getattr(t, "barred", {}) or {})
check(flags.get("gl_hu_pipes") == "g" and not any((x, 23) in _bar for x in range(19, 30)) and (24, 60) not in _bar,
      f"seven presses later the blue pipes by the goal stop ({flags.get('gl_hu_pipes')})")
t = town("HULBURY", (24, 20), room="gym"); settle(400)

print("2) Motostoke Gym: the mission's five points")
t = town("MOTOSTOKE", (21, 44), room="gym")
# (12-09: Shield's scoring - five points, a wild Pokemon caught 2, beaten 1, run from 0; src/world/galar_gyms.py)
t = g.current_state
check(getattr(t, "player", None) and t.player[1] >= 40, f"in from the field's south tunnel ({getattr(t, 'player', None)})")
_wild = {int(str(c.get("_look"))[4:]): k for k, o in t.people.items() for c in _opts(o)
         if isinstance(c, dict) and str(c.get("_look", "")).startswith("mon:")}
check(sorted(_wild) == [37, 607, 850], f"a wild Vulpix, Litwick and Sizzlipede in the grass ({_wild})")
_mart = _tm["MOTOSTOKE"]["rooms"]["gym"]["art"]
check(sum(r.count('"') for r in _mart) >= 8 and all(_mart[y][x] in '."N' for x, y in _wild.values()),
      f"Shield's tall-grass patches walkable, each wild one in them ({sum(r.count(chr(34)) for r in _mart)} grass tiles)")
check(talk(t, "Scoreboard") and any("5 more points" in l for l in said), f"the scoreboard: 5 to go ({said[-1:]})")
for _pid, _how, _want in ((37, "run", 0), (607, "beat", 1), (850, "catch", 3), (37, "catch", 5)):
    t = g.current_state
    said.clear(); t._talk(_wild[_pid]); settle(80)
    cur = until(("WildBattleState", "RivalWildBattleState"), 900)   # (G14 12-15: the patch's Gym Trainer competes, 2-on-1)
    check(type(cur).__name__ == "RivalWildBattleState" and [p for p, _l in team_of(cur)][:1] == [_pid], f"{_pid}: a 2-on-1 wild battle ({team_of(cur)})")
    if type(cur).__name__ in ("WildBattleState", "RivalWildBattleState"):
        if _how == "catch":
            flags["gl_mo_caught"] = True   # (as the battle sets its catch_flag on a catch)
        if _how == "run":
            cur.player_won = False
            cur.exit_battle(); settle(400)
        else:
            win(cur)
    check(flags.get("gl_mo_points", 0) == _want, f"{_how}: {_want} points ({flags.get('gl_mo_points')}, {said[-2:]})")
settle(400)

print("3) Stow-on-Side Gym: the cup ride")
# (12-09: the cup ride, src/world/galar_teacup.py - Shield's three courses, its cups, its 15 hands on springs)
t = town("STOW_ON_SIDE", (16, 212), room="gym", face=(0, -1))
_tc = getattr(t, "teacup", None) or {}
check(len(_tc.get("courses") or []) == 3 and len(_tc.get("hands") or []) == 15 and _tc.get("prop") == "gl_teacup_allister"
      and __import__("src.dungeon.live3d", fromlist=["prop"]).prop(g, "gl_teacup_allister") is not None,
      f"the cup ride: 3 courses, 15 hands, Allister's teacup ({len(_tc.get('courses') or [])}, {len(_tc.get('hands') or [])})")
_y0 = t.player[1]; settle(150)
check(t.player[1] <= _y0 - 6, f"the teacup slides on downhill by itself ({_y0} -> {t.player[1]})")
_hx, _hy, _dx, _dy = next(h for h in _tc["hands"] if (h[2], h[3]) == (0, 1))
_at = next((x, y) for x, y in ((_hx, _hy - 1), (_hx - 1, _hy - 1), (_hx + 1, _hy - 1), (_hx, _hy + 1))
           if t.rows[y][x] == ".")
t = town("STOW_ON_SIDE", _at, room="gym", face=(0, -1)); _p0, _far = tuple(t.player), t.player[1]
for _ in range(120):
    settle(1); _far = max(_far, t.player[1])
check(_far >= _hy + 4, f"a ghostly hand flings the cup back uphill ({_p0}, the hand at {(_hx, _hy)}, flung to y {_far})")
import math as _m
from src.world import third_cam as _t3c
_ds = []
for _p in ((16, 206), (20, 124), (13, 116), (16, 80), (11, 63)):   # (Jordan 12-09: a forced view down the hall, the whole ride)
    t = town("STOW_ON_SIDE", _p, room="gym", face=(0, -1)); _t3c.swing(t); settle(30)
    _c = t._live_cam(); _fx, _fy = t._live_feet(); _sc3 = t._live()[0]
    _ds.append(round(_m.dist(_c["eye"], (_fx + 0.5, t._live_height(_fx, _fy), _sc3.wz(_fx, _fy) + 0.5)), 1))
check(min(_ds) > 18 and max(_ds) - min(_ds) < 1 and getattr(t, "_cam_swing", 0) == 0
      and _t3c.fixed_way(t, g, (0, -1)) == (0, 1),
      f"the cup ride's forced view: high, looking down the hall the whole way, never turned or pulled in ({_ds})")

print("4) World Cap Pikachu: the Mystery Gift from the deliveryman in a Center (Sword / Shield's Ash's Pikachu, 2020)")
t = town("WEDGEHURST", (9, 8), room="center")
ok = talk(t, "Deliveryman"); settle(200)
_wc = [m for m in list(story.player_team) + list(story.pc_pokemon) if getattr(m, "id", None) == 8008]
check(ok and _wc and _wc[-1].level == 25 and list(_wc[-1].moves)[:4] == ["THUNDERBOLT", "QUICK-ATTACK", "IRON-TAIL", "ELECTROWEB"]
      and flags.get("gl_gift_world_cap"), f"World Cap Pikachu, Lv. 25, Ash's moves ({said[-2:]})")
_wa = g.loader.assets if hasattr(g.loader, "assets") else g.assets
check(_wa.get_pokemon_image(25, "world_cap", False, placeholder=False) is not None and t._follower_img(_wc[-1], (0, 1)) is not None,
      "its own battle picture and walking sheet")
ok = talk(t, "Deliveryman"); settle(100)
check(ok and "No more gifts" in (said[-1:] or [""])[0] and len([m for m in list(story.player_team) + list(story.pc_pokemon) if getattr(m, "id", None) == 8008]) == 1,
      f"only once ({said[-1:]})")
print(f"##### {len(fails)} failures")
