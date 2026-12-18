# Johto's live 3D camera (Jordan 11-21: "Plan Johto live 3D" -> "SoulSilver's fixed camera"): SoulSilver's own models
# drawn every frame from its own fixed camera, standing you on the game's own floor heights. Scenes: assets/3d/johto
# (kanto_handoff/johto_map_tools/jexport3d.py); plan: kanto_handoff/JOHTO_LIVE3D_PLAN.md. Needs moderngl and an OpenGL 3.3
# card: without them this suite says so and stops (the game keeps its baked pictures).
#   bash dev/checks/run.sh johto_live3d
import os
from collections import deque
from src.states.overworld import CityState, PlayState as _PS
from src.dungeon import live3d

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


g.dungeon_routes = True; g.walk_towns = True; g.live3d_headless = True
story.starting_region = "JOHTO"
story.day_night = False   # (12-14: the scenes as drawn, whatever the hour - the light of the day is day_light's own suite)
story.story_flags.update({"received_starter_johto": True})


def settle(n=60):
    for _ in range(n):
        st = g.current_state
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        elif getattr(st, "dialogue_box", None) is not None and getattr(st.dialogue_box, "visible", False):
            st.dialogue_box.advance()
        st.update(); st.draw()


def town(key, room=None):
    story.current_area_key = key; story.story_flags["visited_" + key] = True
    g.walk_town_pos = None; g.walk_town_room = (key, room) if room else None
    g.change_state(CityState(g)); settle()
    t = g.current_state
    if room and getattr(t, "room", None) != room:
        t._go(room, None); settle()
    return g.current_state


def reach(opens, start):
    seen = {start}; dq = deque([start])
    while dq:
        c = dq.popleft()
        for d in ((0, -1), (1, 0), (-1, 0), (0, 1)):
            q = (c[0] + d[0], c[1] + d[1])
            if q in opens and q not in seen:
                seen.add(q); dq.append(q)
    return seen


print("1) the scenes: SoulSilver's models, camera and floor heights, exported")
if not live3d.available(g):
    print("   (no moderngl / OpenGL 3.3 card here: the live camera is off, the baked pictures stay)")
    print(f"##### {len(fails)} failures")
    raise SystemExit
PILOT = {"NEW_BARK_TOWN": ("lab", "home", "home_2", "rival", "elmhouse"), "CHERRYGROVE_CITY": ("center", "mart", "gent", "fisher", "evohouse"),
         "SILVER_LEAGUE_PLATEAU": ("lobby", "lobby_2", "league_will", "league_koga", "league_bruno", "league_karen", "league_lance", "hall_of_fame")}   # (11-22: SoulSilver's own T10)
sc = live3d.scene_of(g, "ss_ground/T20.png", [0, 0])
check(sc is not None and sc.cam is not None and abs(float(sc.cam[0]) - 48.68) < 0.05 and abs(float(sc.cam[1]) - 41.68) < 0.05
      and abs(float(sc.cam[2]) - 16.18) < 0.05,
      f"New Bark: SoulSilver's outdoor camera (type 0: 48.68 degrees down, 41.68 tiles away, a 16.18 degree view) ({None if sc is None else [round(float(v), 2) for v in sc.cam]})")
check(sc is not None and sc.bdhc is not None, "New Bark: the game's own floor heights came with the scene")
sc = live3d.scene_of(g, "ss_ground/T21PC0101.png", None, True)
check(sc is not None and abs(float(sc.cam[0]) - 49.91) < 0.05 and sc.indoor, "Cherrygrove's Center: the room camera (type 4), a room drawn on black")
check(sc is not None and sc.zshift is not None and float(sc.zshift.max()) >= 2, "Cherrygrove's Center: its moved walk grid comes with the way back (zshift)")
check(live3d.scene_of(g, "b2_ground/28.png") is live3d.scene(g, 28), "Black 2's scenes are found the same way as before")

print("2) the towns, opened as the game opens them")
for key, rooms in PILOT.items():
    t = town(key)
    lv = t._live() if hasattr(t, "_live") else None
    check(type(t).__name__ == "WalkTownState" and bool(lv), f"{key}: live")
    if not lv:
        continue
    sc = lv[0]
    opens = [(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))]
    check(not sc.holes(opens), f"{key}: the scene's ground is under every tile you can walk ({len(opens)})")
    t._live_height(*t.player)
    H = list(t.__dict__["_live_ground"].values())[-1]
    own = 0
    for (x, y), h in H.items():
        zx, zy = int(x + sc.origin[0]), int(y + sc.origin[1])
        vs = [float(v) for v in sc.bdhc[zy, zx] if v == v] if 0 <= zy < sc.bdhc.shape[0] and 0 <= zx < sc.bdhc.shape[1] else []
        own += bool(vs) and min(abs(v - h) for v in vs) < 0.01
    check(own >= 0.98 * len(H), f"{key}: you stand on SoulSilver's own floor heights ({own} of {len(H)} tiles)")
    settle(2)
    pygame.image.save(pygame.display.get_surface(), f"{S}/johto_live3d_{key}.png")
    img = pygame.display.get_surface()
    v = t._view()
    sky = sum(1 for px in range(v.x + 4, v.right - 4, 16) for py in range(v.y + v.h * 45 // 100, v.bottom - 4, 16) if tuple(img.get_at((px, py)))[:3] in ((150, 190, 235), live3d.GAP))
    check(sky == 0, f"{key}: no sky showing where you arrive ({sky} sampled points)")
    for nm, (cx, cy) in (("north-west", (0, 0)), ("north-east", (t.w, 0)), ("south-west", (0, t.h)), ("south-east", (t.w, t.h))):
        at = min(opens, key=lambda q: (q[0] - cx) ** 2 + (q[1] - cy) ** 2)
        t.player = t.anim_from = t.partner = t.partner_from = at; t.facing = ((1 if cx < t.w / 2 else -1), 0) if abs(cx - t.w / 2) * t.h >= abs(cy - t.h / 2) * t.w else (0, (1 if cy < t.h / 2 else -1)); t._tp_yaw = None; settle(3)   # (12-06, the camera behind you: the ground round you - the lower part of the view - and you facing into the place; the sky past the horizon is meant)
        img = pygame.display.get_surface()
        sky = sum(1 for px in range(v.x + 4, v.right - 4, 16) for py in range(v.y + v.h * 45 // 100, v.bottom - 4, 16) if tuple(img.get_at((px, py)))[:3] in ((150, 190, 235), live3d.GAP))
        check(sky == 0, f"{key}: no sky past its {nm} edge, standing at {at} ({sky} sampled points)")
    for room in rooms:
        t = town(key, room)
        lv = t._live()
        check(bool(lv), f"{key} / {room}: live")
        if not lv:
            continue
        sc = lv[0]
        opens = {(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))}
        check(not sc.holes([(x, int(round(sc.wz(x, y)))) for x, y in opens]), f"{key} / {room}: the room's floor is under every tile you can walk")
        got = reach(opens, tuple(t.player))
        jump = [(a, b) for a in got for b in ((a[0] + 1, a[1]), (a[0], a[1] + 1)) if b in got
                and (abs(t._live_height(*a) - t._live_height(*b)) > 1.01 or abs(sc.wz(*a) - sc.wz(*b)) > 2.01)]
        check(not jump, f"{key} / {room}: no step between two neighbouring tiles jumps a level or across the room ({jump[:3]})")
        r_ = t._me_drawn[0]
        check(t._tile_at((r_.centerx, r_.bottom - 6)) == tuple(t.player), f"{key} / {room}: a tap on yourself finds your own tile")
        settle(2)
        pygame.image.save(pygame.display.get_surface(), f"{S}/johto_live3d_{key}_{room}.png")

print("2b) SoulSilver's own sky past the horizon (12-07, Jordan: \"tell all regions to add their sky and clouds\")")
# (kanto_handoff/johto_map_tools/jsky.py: Bellchime Trail's sky_up1 - the one blue sky with clouds SoulSilver draws -
#  baked to assets/3d/johto/_sky.png; the gap colour below the horizon, so the seams between the game's blocks stay dark)
_SKY_BLUE = lambda p: p[0] < 40 and 130 <= p[1] <= 175 and p[2] >= 225   # (sky_up1's blues: (0, 139, 238) .. (0, 164, 246))
_sc = live3d.Scene(os.path.join("assets", "3d", "johto", "T20.npz"))
_pic = pygame.image.load(os.path.join("assets", "3d", "johto", "_sky.png"))
_pw, _ph = _pic.get_size()
_hz = int(90.0 / (90.0 - live3d.SKY_LOW) * _ph)   # (the horizon's row)
check(_sc.sky_pic and _sc.gap and (_pw, _ph) == (2048, 512)
      and all(_SKY_BLUE(tuple(_pic.get_at((x, _hz - 3)))[:3]) or min(tuple(_pic.get_at((x, _hz - 3)))[:3]) > 150 for x in range(0, _pw, 64))
      and all(tuple(_pic.get_at((x, _ph - 1)))[:3] == live3d.GAP for x in range(0, _pw, 64)),
      "New Bark's scene has SoulSilver's sky picture: sky blue (or cloud) at the horizon, the gap colour at its foot")
_cam = live3d.follow(16.0, _sc.ground_under(16.0, 30.0) or 0.0, 30.0, 8.0, 8.5, 0.0, 55.0)   # (low, looking north over the town to its tree line)
_cam["sky"] = True
_img = _sc.render((160, 120), _cam)
_top = [tuple(_img.get_at((x, y)))[:3] for x in range(0, 160, 4) for y in range(0, 24, 2)]
check(sum(map(_SKY_BLUE, _top)) > len(_top) // 2 and live3d.GAP not in _top,
      f"low over New Bark: the top of the view is SoulSilver's sky, not the flat gap ({sum(map(_SKY_BLUE, _top))} / {len(_top)} sky blue)")
_flat = _sc.render((160, 120), _cam, backdrop=False)
check(live3d.GAP in [tuple(_flat.get_at((x, y)))[:3] for x in range(0, 160, 4) for y in range(0, 24, 2)],
      "...the edge tests still see the flat gap colour there (backdrop=False)")
_low = [tuple(_img.get_at((x, y)))[:3] for x in range(0, 160, 4) for y in range(60, 120, 4)]
check(not any(map(_SKY_BLUE, _low)), "...and none of it below the tree line, on the town")
_rm = live3d.Scene(os.path.join("assets", "3d", "johto", "T21PC0101.npz"))
_mid = (_rm.lo + _rm.hi) / 2
_ri = _rm.render((160, 120), dict(_cam, eye=tuple(float(v) for v in _mid + [0, 4, 6]), target=tuple(float(v) for v in _mid)))
check(_rm.indoor and not any(_SKY_BLUE(tuple(_ri.get_at((x, y)))[:3]) for x in range(0, 160, 4) for y in range(0, 120, 4)),
      "a room (Cherrygrove's Center) never shows the sky")
# (12-07, Jordan: the camera "more like Kalos and Alola" - picked 18 degrees down, 6.5 tiles back outdoors (live3d.THIRD_SS),
#  Kalos and Alola keep THIRD; rooms keep INDOOR)
import math as _m
_c = live3d.play_cam(16.0, _sc.ground_under(16.0, 30.0) or 0.0, 30.0, None, 0.0)
_cj = live3d.play_cam(16.0, _sc.ground_under(16.0, 30.0) or 0.0, 30.0, _sc, 0.0)
_pitch = lambda c: round(_m.degrees(_m.atan2(c["eye"][1] - c["target"][1], _m.hypot(c["eye"][0] - c["target"][0], c["eye"][2] - c["target"][2]))), 1)
_dist = lambda c: round(_m.dist(c["eye"], c["target"]), 1)
check(_sc.third == (18.0, 6.5) and (_pitch(_cj), _dist(_cj)) == (18.0, 6.5) and (_pitch(_c), _dist(_c)) == (live3d.THIRD["pitch"], live3d.THIRD["dist"]),
      f"Johto's outdoor camera: 18 degrees down, 6.5 tiles back ({_pitch(_cj)}, {_dist(_cj)}); other regions keep THIRD ({_pitch(_c)}, {_dist(_c)})")
_cr = live3d.play_cam(*(float(v) for v in _mid), _rm, 0.0)
check(_rm.third is None and (_pitch(_cr), _dist(_cr)) == (live3d.INDOOR["pitch"], live3d.INDOOR["dist"]), f"...a room keeps the indoor camera ({_pitch(_cr)}, {_dist(_cr)})")
for _key in ("NEW_BARK_TOWN", "CHERRYGROVE_CITY"):   # (in the game: at the town's south end, facing north over it)
    t = town(_key)
    _op = [(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))]
    t.player = t.anim_from = t.partner = t.partner_from = max(_op, key=lambda q: (q[1], -abs(q[0] - t.w // 2)))
    t.facing = (0, -1); t._tp_yaw = None
    t._cam_tilt = -38.0   # (12-17: SoulSilver's own camera looks down on the town - game_cameras; tipped up by a drag, the sky)
    settle(4)
    img = pygame.display.get_surface(); v = t._view()
    pygame.image.save(img, f"{S}/johto_live3d_sky_{_key}.png")
    _top = [tuple(img.get_at((px, py)))[:3] for px in range(v.x + 4, v.right - 4, 8) for py in range(v.y + 2, v.y + v.h // 12, 3)]
    check(sum(map(_SKY_BLUE, _top)) > len(_top) // 4 and live3d.GAP not in _top,
          f"{_key}: walking, the camera tipped up: the sky over the far side is SoulSilver's ({sum(map(_SKY_BLUE, _top))} / {len(_top)} sky blue, no gap colour)")

print("3) Cherrygrove's Center: its two levels")
t = town("CHERRYGROVE_CITY", "center")
if t._live():
    sc = t._live()[0]
    opens = {(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))}
    got = reach(opens, tuple(t.player))
    hs = sorted({round(t._live_height(*q), 1) for q in got})
    check(hs[0] < 0.1 and hs[-1] >= 2.9, f"the main hall and the back level, 3 tiles up, both reached on foot (heights {hs})")
    back = min(got, key=lambda q: q[1])
    check(sc.wz(*back) - back[1] >= 1.9, f"the back level's tiles stand where the real room has them ({back} -> row {sc.wz(*back)})")
    nurse = next((p for p, o in t._people().items() if "heal" in str(o).lower()), None)
    check(nurse is not None and any((nurse[0], nurse[1] + d) in got for d in (1, 2)), f"the nurse is reached across her counter ({nurse})")

print("4) Route 29, in the route walker")
story.current_area_key = "JOHTO_ROUTE_29"; story.story_flags["visited_JOHTO_ROUTE_29"] = True
g.walk_town_pos = g.walk_town_room = None
g.change_state(_PS(g)); settle(8)
t = g.current_state
check(type(t).__name__ == "DungeonState" and bool(t._dl_live()), "Route 29: live in the walker the game hands out")
if type(t).__name__ == "DungeonState" and t._dl_live():
    f = t.run.floor
    opens = [(x, y) for y in range(f.h) for x in range(f.w) if f.walkable(x, y)]
    check(not t._dl_live()[0].holes(opens), f"Route 29: ground under every tile you can walk ({len(opens)})")
    pygame.image.save(pygame.display.get_surface(), f"{S}/johto_live3d_ROUTE_29.png")
    for i in range(1, t.run.n_floors):   # (its buildings' rooms: floors after the route's own, dungeon.with_rooms)
        t._warp(i, 1, 1); settle(4)
        f = t.run.floor
        opens = [(x, y) for y in range(f.h) for x in range(f.w) if f.walkable(x, y)]
        if not opens or t.run.index != i:
            check(False, f"Route 29's room {i}: could not be entered by the check"); continue
        t.run.player = opens[len(opens) // 2]; t._dl_key = None; settle(4)
        lv = t._dl_live()
        check(bool(lv), f"Route 29's room {i} ({t._floor_name(i)}): live")
        if lv:
            sc = lv[0]
            check(not sc.holes([(x, int(round(sc.wz(x, y)))) for x, y in opens]), f"Route 29's room {i}: floor under every tile you can walk")
            so = set(opens)
            jump = [(a_, b_) for a_ in opens for b_ in ((a_[0] + 1, a_[1]), (a_[0], a_[1] + 1)) if b_ in so
                    and (abs(t._dl_height(*a_) - t._dl_height(*b_)) > 1.01 or abs(sc.wz(*a_) - sc.wz(*b_)) > 2.01)]
            check(not jump, f"Route 29's room {i}: no step jumps a level or across the room ({jump[:3]})")
            pygame.image.save(pygame.display.get_surface(), f"{S}/johto_live3d_ROUTE_29_room{i}.png")

print("4b) no stepping between far levels (the DS's rule), Goldenrod Gym")
t = town("GOLDENROD_CITY", "gym")
if t._live():
    sc = t._live()[0]
    opens = {(x, y) for y in range(t.h) for x in range(t.w) if t._open((x, y))}
    pairs = [(a_, b_) for a_ in opens for b_ in ((a_[0] + 1, a_[1]), (a_[0], a_[1] + 1)) if b_ in opens]
    far = [(a_, b_) for a_, b_ in pairs if abs(t._live_height(*a_) - t._live_height(*b_)) > 1.5 and not sc.stacked(*a_) and not sc.stacked(*b_)
           and t._art_char(a_) == "." and t._art_char(b_) == "."]
    check(len(far) >= 6 and all(t._level_edge(a_, b_) for a_, b_ in far), f"floor and walkway, three levels apart: no step between them ({len(far)} pairs, e.g. {far[:2]})")
    check(t._level_edge((4, 13), (5, 13)), "the pair the review named, (4,13)-(5,13), is blocked")
    def _reach(edge):
        seen = {tuple(t.player)}; todo = [tuple(t.player)]
        while todo:
            c = todo.pop()
            for d in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                q = (c[0] + d[0], c[1] + d[1])
                if q in opens and q not in seen and not (edge and t._level_edge(c, q)):
                    seen.add(q); todo.append(q)
        return seen
    lost = sorted(_reach(False) - _reach(True))
    check(not lost, f"...and nothing is cut off by it ({lost[:4]})")
    who = [p for p in t._people()]
    check(all(any((p[0] + dx, p[1] + dy) in _reach(True) for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0), (0, 2))) for p in who), f"Whitney is still reached, under the walkway's arch ({who})")
t = town("VIOLET_CITY", "gym")
if t._live():
    check(not t._level_edge((8, 17), (8, 16)) and abs(t._live_height(8, 17) - t._live_height(8, 16)) > 10, "Violet Gym: the lift's 29 levels are a ride, not a blocked drop")

print("4b) Cianwood Gym's winch: the red button lifts the pipe, as SoulSilver plays it (2 s, five scenes between; 11-23)")
import time as _time
story.story_flags.pop("cianwood_gym_waterfall_off", None)
t = town("CIANWOOD_CITY", "gym")
_k0 = t._live() and t._live_key[2]
t.player = t.anim_from = t.partner = t.partner_from = (9, 5); t.facing = (0, -1); t.anim = 0
t.step(0, -1)
_seen, _t0 = [], _time.time()
while _time.time() - _t0 < 2.6:
    g.current_state.update(); g.current_state.draw()
    _n = (getattr(t, "_live_key", None) or (0, 0, ""))[2].split("/")[-1]
    if not _seen or _seen[-1] != _n:
        _seen.append(_n)
        if _n == "T24GYM0101_w3.png":   # (half way: the switch half turned, the pipe on its way up)
            pygame.image.save(g.screen, "dev/checks/out/johto_cianwood_switch.png")
    _time.sleep(0.02)
check(story.story_flags.get("cianwood_gym_waterfall_off") and str(_k0).endswith("T24GYM0101.png")
      and _seen == ["T24GYM0101_w%d.png" % k for k in range(1, 6)] + ["T24GYM0101_off.png"],
      f"...the waterfall stops and the live scene plays the pipe rising, then rests stopped ({_k0} -> {_seen})")
check(all(live3d.scene_of(g, "ss_ground/T24GYM0101_w%d.png" % k, None, True) is not None for k in range(1, 6)), "...its five in-between scenes are there")
import numpy as _np   # (#150, 12-14: the switch spins one turn on its axle as the winch goes - SoulSilver's a/1/0/6 #150 - back at rest after)
_s0 = _np.load("assets/3d/johto/T24GYM0101.npz"); _s3 = _np.load("assets/3d/johto/T24GYM0101_w3.npz"); _sf = _np.load("assets/3d/johto/T24GYM0101_off.npz")
_spin = [k for k in _s0.files if k.startswith("v") and k in _s3.files and _s0[k].shape == _s3[k].shape and len(_s0[k]) < 200
         and _np.abs(_s0[k][:, :3].mean(0) - _s3[k][:, :3].mean(0)).max() < 0.05 and _np.abs(_s0[k][:, :3] - _s3[k][:, :3]).max() > 0.5]
check(len(_spin) == 1 and any(_sf[k].shape == _s0[_spin[0]].shape and _np.allclose(_sf[k], _s0[_spin[0]]) for k in _sf.files if k.startswith("v")),
      f"...and the switch turns as it goes: half round in the middle scene, about its own middle, at rest again once stopped ({_spin})")
g.walk_town_room = None
t = town("CIANWOOD_CITY", "gym")
check(t._live() and t._live_key[2].endswith("T24GYM0101_off.png") and not getattr(t, "_pic_play", None), "...come back later: stopped at once, nothing played again")
story.story_flags.pop("cianwood_gym_waterfall_off", None)

print("4c) props that move by themselves, as SoulSilver plays them (12-14; j_anims.py: falls, whirlpools, the fountain, the Game Corner)")
import numpy as _np
for _z, _what in (("R45", "Route 45's falls"), ("T25", "Goldenrod's fountain and flags"), ("W41", "the Whirl Islands' whirlpools"),
                  ("T25R1101", "the Game Corner's machines"), ("T27GYM0101", "Ecruteak Gym's lights")):
    _p = os.path.join("assets", "3d", "johto", _z + ".npz")
    _d = _np.load(_p)
    _ids = [k[2:] for k in _d.files if k.startswith(("ta", "tp"))]
    _sc = live3d.Scene(_p)
    _v = _np.concatenate([_d["v" + i][:, :3] for i in _ids]) if _ids else _np.zeros((1, 3))
    _c = (_v.min(0) + _v.max(0)) / 2 if len(_ids) else _np.zeros(3)
    _i = _ids[0] if _ids else None
    if _i:   # (the camera on one moving part, close: its first frame and a moment later)
        _vi = _d["v" + _i][:, :3]; _c = _vi[:3].mean(0)   # (its first triangle: one part can be several falls or whirlpools)
    _cam = live3d.follow(float(_c[0]), float(_c[1]), float(_c[2]), 35.0, 5.0, 0.0, 40.0)
    _a = pygame.surfarray.array3d(_sc.render((240, 180), dict(_cam, t=0.0))).astype(int)
    _changed = max(int((_np.abs(pygame.surfarray.array3d(_sc.render((240, 180), dict(_cam, t=_k / 30 + 1e-3))).astype(int) - _a).sum(2) > 12).sum())
                   for _k in (3, 7, 12, 20))
    check(len(_ids) and len(_sc.__dict__.get("_anim") or {}) == len(_ids) and _changed > 20,
          f"{_what} move ({len(_ids)} moving parts in {_z}; {_changed} pixels change in a moment)")
    if _z == "T25":
        pygame.image.save(_sc.render((480, 360), dict(_cam, t=0.4)), "dev/checks/out/johto_props_goldenrod.png")
_sc = live3d.Scene(os.path.join("assets", "3d", "johto", "T21PC0101.npz"))
check(not _sc.__dict__.get("_anim"), "...a place with none (Cherrygrove's Center) has no moving parts")

print("4d) props whose joints move, as SoulSilver plays them (12-14; j_anims.joint_frames: windmills, signs, the yacht, the engine)")
for _z, _what in (("T20", "New Bark's windmill turns"), ("T21", "Cherrygrove's shop sign swings"), ("T26", "Olivine's signs swing and its yacht rocks"),
                  ("P01R0307", "the S.S. Aqua's engine runs"), ("D15R0101", "Sprout Tower's pillar sways")):
    _p = os.path.join("assets", "3d", "johto", _z + ".npz")
    _d = _np.load(_p)
    _ids = [k[2:] for k in _d.files if k.startswith("tm")]
    _sc = live3d.Scene(_p)
    _c = _d["v" + _ids[0]][:3, :3].mean(0) if _ids else _np.zeros(3)
    _cam = live3d.follow(float(_c[0]), float(_c[1]), float(_c[2]), 35.0, 6.0, 0.0, 40.0)
    _a = pygame.surfarray.array3d(_sc.render((240, 180), dict(_cam, t=0.0))).astype(int)
    _changed = max(int((_np.abs(pygame.surfarray.array3d(_sc.render((240, 180), dict(_cam, t=_k / 30 + 1e-3))).astype(int) - _a).sum(2) > 12).sum())
                   for _k in (5, 15, 30, 60))
    _still = all(_np.isfinite(_d["tm" + i]).all() and abs(_np.linalg.det(_d["tm" + i][0, :9].reshape(3, 3).astype(float))) > 0.2 for i in _ids)
    check(len(_ids) and _still and _changed > 20, f"{_what} ({len(_ids)} jointed parts in {_z}; {_changed} pixels change in a moment)")
    if _z == "T20":
        for _k in (0, 4):
            pygame.image.save(_sc.render((480, 360), dict(_cam, t=_k / 30)), f"dev/checks/out/johto_props_windmill{_k}.png")

print("5) the checks-only switch off: New Bark still loads and draws (its flat picture is gone, Jordan 11-24: 3D only)")
g.live3d = False
t = town("NEW_BARK_TOWN"); t.draw()
check(not t._live(), "live camera switched off: New Bark draws its plain tiles, no crash")
g.live3d = True

print(f"##### {len(fails)} failures")
