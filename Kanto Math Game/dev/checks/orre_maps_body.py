# Orre's walkable maps (dev/builders/town_maps/orre.py, from the fan game Pokemon Orre 2.1.1), walked the way a player would.
#   cat dev/checks/harness_head.py dev/checks/orre_maps_body.py > dev/checks/out/check_orre_maps.py
#   python dev/checks/out/check_orre_maps.py <scratch dir>
import json as _json
from src.core.sprite_paths import char_sheet, char_at   # (a sheet wherever it is under characters/: ROADMAP_SPRITES 3a)
from collections import deque as _dq
from src.states.overworld import CityState as _CS
from src.states.overworld.walk_town import WalkTownState as _WTS

fails = 0
g.walk_towns = True


def check(c, m):
    global fails
    print(("   ok  " if c else "   FAIL ") + m)
    fails += 0 if c else 1


def frames(p, n=1):
    for _ in range(n):
        g.current_state.update()
        g.current_state.draw()


def _tap_through(st, n=400):
    for _ in range(n):
        if not getattr(st, "npc_active", False):
            return
        st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        frames(st)


def town(area, came):
    g.walk_town_pos = None
    story.current_area_key, story.last_area_key = area, came
    st = _CS(g); g.change_state(st); _tap_through(st)
    return st


def path(t, a, b):
    """Steps a player can walk from a to b (b itself may be a door or a person: walked up to)."""
    prev, q = {a: None}, _dq([a])
    while q:
        cur = q.popleft()
        if cur == b:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cur[0] + dx, cur[1] + dy)
            if nxt in prev:
                continue
            if nxt == b or (t._open(nxt) and nxt not in t.exits and nxt not in t._people()):
                prev[nxt] = cur; q.append(nxt)
    if b not in prev:
        return None
    out, cur = [], b
    while cur is not None:
        out.append(cur); cur = prev[cur]
    return out[::-1]


def walk_to(t, b):
    """Walk there step by step through the game's own step(): every move must be taken."""
    p = path(t, tuple(t.player), b)
    if not p:
        return False
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        t.anim = 0
        t.step(x1 - x0, y1 - y0)
        t.anim = 0
        if (x1, y1) != b and tuple(t.player) != (x1, y1):
            return False
    return True


_tm = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_sp = _json.load(open("assets/data/dungeon_sprites.json", encoding="utf-8-sig"))
_m = _tm["PHENAC_CITY"]

# ---- in from the desert
story.story_flags.pop("phenac_cipher_beaten", None); story.story_flags.pop("got_snag_machine", None)
t = town("PHENAC_CITY", "ORRE_DESERT")
check(isinstance(t, _WTS) and (t.w, t.h) == (52, 70), f"Phenac City: walked, 52 x 70 as the fan game's map ({type(t).__name__})")
check(tuple(t.player) == (43, 31) and t.exits.get((44, 31)) == "ORRE_DESERT", f"in from the Desert Trail at the east gate {t.player}")
check(sorted(set(t.doors.values())) == ["center", "cycle", "gym", "house", "mart", "mayor"] and "PRESTIGE_PRECEPT_CENTER" in t.exits.values(),
      f"its doors: Center, Mart, Stadium, Mayor's house, two houses, the bike; the Pre Gym's door into the Prestige Precept Center {sorted(set(t.doors.values()))}")
_ov = getattr(t, "overheads", [])
check(len(_ov) == 1,
      f"the fan game's top layer (palm tops, roof edges) is laid over the player: {len(_ov)} picture")

# ---- every door, walked to from the gate, in and out
_area = g.loader.area_data["PHENAC_CITY"] if "PHENAC_CITY" in g.loader.area_data else None
for _name, _want in (("center", ["HEAL"]), ("mart", ["SHOP"]), ("gym", ["HEAL"]), ("mayor", [])):   # (R2: "gym" is the stadium's lobby now)
    t = town("PHENAC_CITY", "ORRE_DESERT")
    _door = next(tuple(int(v) for v in d.split(",")) for d, n in _m["inside"].items() if n == _name)
    _ok = walk_to(t, _door)
    check(_ok and t.room == _name, f"walk from the east gate to the {_name} door at {_door} and in ({t.room})")
    if t.room != _name:
        continue
    _acts = sorted({str((o if "any" not in o else next((x for x in o["any"] if t._shown(x)), {})).get("action")).upper()
                    for o in t._people().values()} - {"EVENT"})
    check(all(a in _acts for a in _want), f"  {_name}: who stands inside does {_want} ({len(t.people)} people: {_acts})")
    _mat = next(k for k, v in t.exits.items() if v.startswith("OUT:"))
    _ok = walk_to(t, _mat)
    frames(t, 2)
    check(t.room is None and tuple(t.player) == (_door[0], _door[1] + 1), f"  and out by its mat, below the door again {t.player}")

# ---- the Mayor's house upstairs and down
t = town("PHENAC_CITY", "ORRE_DESERT")
_door = next(tuple(int(v) for v in d.split(",")) for d, n in _m["inside"].items() if n == "mayor")
walk_to(t, _door)
_up = next((k for k, v in t.exits.items() if v == "ROOM:mayor_2f"), None)
_ok = _up is not None and walk_to(t, _up)
check(t.room == "mayor_2f", f"the Mayor's house: up the stairs to the second floor ({t.room})")
_down = next((k for k, v in t.exits.items() if v == "ROOM:mayor"), None)
_x = _down is not None and t.player != _down
_ok = _down is not None and (walk_to(t, _down) if t.player != _down else True)
check(t.room == "mayor" and t._open(tuple(t.player)), f"  and back down ({t.room} at {t.player})")

# ---- the bike at the town's foot: the rides out, each as the story opens it
t = town("PHENAC_CITY", "ORRE_DESERT")
_bike = next(k for k, v in t.doors.items() if v == "cycle")
check(walk_to(t, (_bike[0], _bike[1] - 1)), f"walk down the main street to the bike at {_bike}")
_now = [o["target_area"] for o in t._door_options("cycle")]
story.story_flags["got_snag_machine"] = True
_later = [o["target_area"] for o in t._door_options("cycle")]
check("PYRITE_TOWN" not in _now and "PYRITE_TOWN" in _later and "OUTSKIRT_STAND" in _now,
      f"  the bike rides back to the Stand any time, to Pyrite once Phenac's guards are beaten ({_now} -> {_later})")
story.story_flags.pop("got_snag_machine", None)

# ---- people: at the fan game's own spots, with the fan game's own sheets
t = town("PHENAC_CITY", "ORRE_DESERT")
_texts = [(o.get("text") if "any" not in o else "/".join(x.get("text") for x in o["any"])) for o in t.people.values()]
_missing = [k for k in _texts if not any((_sp["figures"].get(f"PHENAC_CITY:{k}") or {}).get(w) for w in ("sheet", "pic", "item", "pokemon"))]   # (the sack: a picture; an item ball;
                                                                                         #  G5b's Cry Analyzer Pokemon: follower sprites)
_files = [v["sheet"] for k, v in _sp["figures"].items() if k.startswith("PHENAC_CITY:") and "sheet" in v]   # (the sack is a picture: "pic")
check(not _missing and all(os.path.exists(char_sheet("assets", f)) for f in _files),
      f"every person in Phenac and its rooms has the fan game's own sheet ({len(_files)} sheets; without one: {_missing})")
check("Shady Guy Folly" in [o.get("text") for o in t._people().values()] and "A big sack" not in [o.get("text") for o in t._people().values()],
      "Folly stands by the bike with the sack still shut (Colosseum's opening; orre_pilot plays it)")
story.story_flags["orre_phenac_folly"] = True
t = town("PHENAC_CITY", "ORRE_DESERT")
check("A big sack" in [o.get("text") for o in t._people().values()], "after Folly is beaten, the sack (Rui) waits at the town's foot")
_rui = next(s for s, o in t.people.items() if o.get("text") == "A big sack")
check(path(t, tuple(t.player), _rui) is not None, f"  and you can walk up to it at {_rui}")
story.story_flags.pop("orre_phenac_folly", None)

# ---- out the east gate to the Desert Trail
t = town("PHENAC_CITY", "PYRITE_TOWN")
check(t._open(tuple(t.player)), f"in from Pyrite (by the bike): you stand on open ground {t.player}")
walk_to(t, (43, 31))
t.anim = 0; t.step(1, 0)
for _ in range(240):
    if story.current_area_key == "ORRE_DESERT":
        break
    frames(g.current_state)
check(story.current_area_key == "ORRE_DESERT",
      f"east through the gate: out to the Desert Trail ({story.current_area_key}, {type(g.current_state).__name__})")

# ---- every Orre town: in by its bike, every door walked to, in and out; its people there; the bike's rides
_area = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_orre = [k for k in _tm if _area.get(k, {}).get("region") == "ORRE" and "__" not in k and _area[k].get("area_type") == "town"
         and any(v == "cycle" for v in _tm[k].get("buildings", {}).values())]
check(len(_orre) >= 8, f"Orre's walked towns with a motorbike: {_orre}")
story.story_flags["xd_gateon_bridges"] = True   # (Gateon's island doors: over the bridges Makan fixes - shut before, checked below)
for _key in _orre:
    _m = _tm[_key]
    _tv = [o for o in _area[_key].get("travel_options", []) if o.get("door") == "cycle"]
    _came = _tv[0]["target_area"] if _tv else _area[_key]["travel_options"][0]["target_area"]
    t = town(_key, _came)
    _bike = next((d for d, k in t.doors.items() if k == "cycle"), None)
    check(isinstance(t, _WTS) and _bike is not None and t._open(tuple(t.player)) and abs(t.player[0] - _bike[0]) + abs(t.player[1] - _bike[1]) <= 3,
          f"{_key}: walked; in from {_came} by the motorbike, beside it {t.player} (bike {_bike})")
    _bad, _n = [], 0
    for _d, _name in _m["inside"].items():
        _door = tuple(int(v) for v in _d.split(","))
        t = town(_key, _came)
        if not walk_to(t, _door) or t.room != _name:
            _bad.append((_name, _door, "in", t.room)); continue
        _want = len(_m["rooms"][_name].get("people", []))
        if len(t.people) != _want or not t._open(tuple(t.player)):
            _bad.append((_name, "people", len(t.people), _want)); continue
        _mat = next((k for k, v in t.exits.items() if v == "OUT:" + _d), None) or next((k for k, v in t.exits.items() if v.startswith("OUT:")), None)
        if _mat is None or not walk_to(t, _mat):
            _bad.append((_name, "no way back out")); continue
        frames(t, 2)
        if t.room is not None:
            _bad.append((_name, "still inside", t.room)); continue
        _n += 1
    check(not _bad, f"  {_key}: {_n} doors walked to from the bike, in, the right number of people, out again {_bad[:3]}")
    for _rn, _r in _m["rooms"].items():   # (rooms reached only from another room: every floor's way on leads somewhere real)
        for _v in _r["exits"].values():
            if _v.startswith("ROOM:") and _v[5:] not in _m["rooms"]:
                check(False, f"  {_key}/{_rn}: a stair to a room that isn't built ({_v})")
    t = town(_key, _came)
    _rides = [o.get("target_area") or o.get("text") for o in t._door_options("cycle")]
    check(set(o["target_area"] for o in _tv if t._shown(o)) <= set(_rides), f"  {_key}: the bike offers the rides open now {_rides}")

# ---- Agate's cave mouth: purify at the Relic Stone, or go into the cave; Gateon's sailor: the boat
story.story_flags["met_agate_elder"] = story.story_flags["orre_beat_skrub"] = True   # (both open after Eagun and Skrub: batch 2)
t = town("AGATE_VILLAGE", "PYRITE_CAVE")
_rel = [o.get("text") for o in t._door_options("relic")]
check("Purify at the Relic Stone" in _rel and any(o.get("target_area") == "RELIC_CAVE" for o in t._door_options("relic")),
      f"Agate: the Relic Cave's mouth offers the Relic Stone and the cave {_rel}")
t = town("GATEON_PORT", "PHENAC_CITY")
_sail = [o for o in t.people.values() if "any" in o]
check(any(any(x.get("target_area") == "XD_CITADARK_ISLE" for x in o["any"]) for o in _sail), "Gateon: the sailor at the dock runs the boat to Citadark Isle")
check(any(o.get("text") == "Professor Krane's Lab" for o in t._door_options("cycle")), "Gateon: the bike rides out to Professor Krane's lab")

# ---- the ride: off from Phenac by bike, the desert crossing plays, and you arrive
story.story_flags["got_snag_machine"] = True
t = town("PHENAC_CITY", "PYRITE_TOWN")
_opt = next(o for o in t._door_options("cycle") if o.get("target_area") == "PYRITE_TOWN")
t._get_callback_for_option(_opt)()
_st = g.current_state
_ride = getattr(_st, "ride", None)
for _ in range(60):
    _st.update(); _st.draw()
os.makedirs(S, exist_ok=True); pygame.image.save(g.screen, os.path.join(S, "ride.png"))
for _ in range(400):
    if story.current_area_key == "PYRITE_TOWN":
        break
    st = g.current_state
    box = getattr(st, "dialogue_box", None)
    if box is not None and getattr(box, "visible", True) and not box.is_finished:
        box.is_finished = True
    st.update(); st.draw()
check(_ride is not None and story.current_area_key == "PYRITE_TOWN", f"the ride: Phenac to Pyrite by motorbike, the desert crossing shown, arrived ({story.current_area_key})")
story.story_flags.pop("got_snag_machine", None)

# ---- Orre's walked dungeons: each loads as the game's dungeon, starts you by the way you came, and every passage between
# its floors lands you on open floor of the floor it names
from src.states.overworld import PlayState as _PS
from src.states.overworld.dungeon import DungeonState as _DS
g.dungeon_routes = True


def route(area, came):
    story.current_area_key, story.last_area_key = area, came
    p = _PS(g); g.states["play"] = p; g.change_state(p)
    for _ in range(3):
        g.current_state.update(); g.current_state.draw()
    return g.current_state


_dung = [k for k in _tm if _area.get(k, {}).get("region") == "ORRE" and _tm[k].get("floors")]
check(len(_dung) >= 18, f"Orre's walked dungeons: {len(_dung)} {_dung}")
for _key in _dung:
    _m = _tm[_key]
    _came = next((t for f in _m["floors"] for t in f.get("exits", {}).values()), None)
    r = route(_key, _came)
    if not isinstance(r, _DS):
        check(False, f"{_key}: loads as a dungeon ({type(r).__name__})"); continue
    run = r.run
    _ok = run.n_floors == len(_m["floors"]) and run.floor.walkable(*run.player)
    _bad = []
    for i, f in enumerate(_m["floors"]):
        for k, (j, x, y) in (f.get("links") or {}).items():
            run.warp(i, *[int(v) for v in k.split(",")])
            run.warp(j, x, y)
            if run.index != j or not run.floor.walkable(*run.player):
                _bad.append((i, k, j))
    check(_ok and not _bad, f"{_key}: {run.n_floors} floors, in from {_came} on open floor, every passage lands on open floor {_bad[:3]}")
t = town("UNDER_COLOSSEUM", "THE_UNDER")
_d = next(tuple(int(v) for v in d.split(",")) for d in _tm["UNDER_COLOSSEUM"]["inside"])
_host = lambda st_: any(isinstance(q, dict) and (q.get("event") or {}).get("referee")   # (S5: the host's spot holds Part 1's and
                        for o in st_.people.values() for q in ((o.get("any") or [o]) if isinstance(o, dict) else []))   #  Part 2's)   # (R2: the arena's host is the tournament's referee)
_in = walk_to(t, _d) and t.room == "gym" and _host(t)
_mat = next((k for k, v in t.exits.items() if v.startswith("OUT:")), None)
_out = _mat is not None and walk_to(t, _mat) and t.room is None
check(isinstance(t, _WTS) and t.exits.get(tuple(t.player)) is None and _in and _out,
      f"the Under Colosseum: in from The Under, through the lobby into the arena (its host runs the Colosseum) and back out")
_lib = route("SS_LIBRA", "GATEON_PORT")
_lib.run.warp(1, 4, 3)
_crates = [t for t, w in _lib.run.floor.decor.items() if str(w).startswith("crate:")]
check(len(_crates) >= 3, f"the S.S. Libra's deck has its crates in the way ({len(_crates)}), pushed aside by the slide puzzle")
_kam = _tm["KAMINKO_HOUSE"]["floors"][2]
_same = [k for k, v in _kam["links"].items() if v[0] == 2]
check(len(_same) >= 10, f"Kaminko's crane floor: {len(_same)} hook pads, each carrying you to its colour's twin")

# ---- Realgam: the dome door opens the tower's lobby; its doors lead to the Tower Dome, Cipher's Colosseum and the Deep Colosseum
story.story_flags["col_gonzap_realgam"] = True   # (the door up opens after Gonzap: batch 7b)
t = town("REALGAM_TOWER", "PHENAC_CITY")
_d = next(tuple(int(v) for v in d.split(",")) for d, n in _tm["REALGAM_TOWER"]["inside"].items() if n == "realgam")
_in = walk_to(t, _d) and t.room == "realgam"
_ways = set(t.exits.values())
_up = next((k for k, v in t.exits.items() if v == "ROOM:colosseum"), None)
_col = _up is not None and walk_to(t, _up) and t.room == "colosseum" and _host(t)
check(_in and {"CIPHER_COMMAND", "DEEP_COLOSSEUM", "ROOM:colosseum"} <= _ways and _col,
      f"Realgam: the dome door opens the lobby; out to the Tower Dome and the Deep Colosseum, up to Cipher's Colosseum and its host ({sorted(_ways)})")


# ---- the walkthroughs' gates: shut until their key, disk or samples are found, then open
def _bars(area, came, floor):
    r = route(area, came)
    r.run.warp(floor, *r.run.floors[0].start) if floor else None
    r._clear_boulders()
    return {t for t, w in r.run.floor.decor.items() if str(w).startswith("barrier:")}


for _area, _came, _fl, _flags in (("SHADOW_PKMN_LAB", "THE_UNDER", 0, ["orre_maingate_key"]),
                                   ("SHADOW_PKMN_LAB", "THE_UNDER", 1, ["orre_lab_shutter", "orre_card_key"]),   # (batch 4: the Shutter Switch too)
                                   ("SHADOW_PKMN_LAB", "THE_UNDER", 2, ["orre_down_st_key"]),
                                   ("SHADOW_PKMN_LAB", "THE_UNDER", 3, ["orre_dna_1", "orre_dna_2", "orre_dna_3", "orre_dna_lock"]),   # (G5: the lock)
                                   ("XD_CIPHER_LAB", "GATEON_PORT", 2, ["xd_id_card"]),
                                   ("THE_UNDER", "PYRITE_TOWN", 0, ["orre_f_disk", "orre_r_disk"]),   # (batch 4: F forward, R right)
                                   ("THE_UNDER", "PYRITE_TOWN", 12, ["orre_subway_bomb"])):   # (batch 4: the far station's blown door)
    for _f in _flags:
        story.story_flags.pop(_f, None)
    _shut = _bars(_area, _came, _fl)
    for _f in _flags[:-1]:
        story.story_flags[_f] = True
    _still = _bars(_area, _came, _fl)
    story.story_flags[_flags[-1]] = True
    _open = _bars(_area, _came, _fl)
    for _f in _flags:
        story.story_flags.pop(_f, None)
    check(_shut and _still and not _open, f"{_area} floor {_fl}: shut ({len(_shut)}) until {' + '.join(_flags)}, then open")

_have = {k: [p if isinstance(p, str) else p.get("text") for f in _tm[k]["floors"] for p in f.get("people", [])] for k in ("SS_LIBRA", "XD_ONBS", "MT_BATTLE", "SHADOW_PKMN_LAB")}
check("REST IN THE BED" in _have["SS_LIBRA"] and "BONSLY" in _have["SS_LIBRA"] and "BONSLY'S GIRL" in _have["XD_ONBS"]
      and "F-DISK" in _have["MT_BATTLE"] and sum(1 for p in _have["SHADOW_PKMN_LAB"] if str(p).startswith("DNA SAMPLE")) == 3,
      "the S.S. Libra's bed and Bonsly, Bonsly's girl at ONBS, the F-Disk on Mt. Battle, the lab's three DNA samples stand on the maps")


# ---- Gateon's islands (11-24): six movable bridges, raised till Makan; Cyle on the north island; up the lighthouse to the
# roof (Kilen); after the title its three guardians hold the stairs, and Jasmine waits on the roof
def _gate_room(t, room):
    _st = next((k for k, v in t.exits.items() if v == "ROOM:" + room), None)
    return _st is not None and walk_to(t, _st) and t.room == room


_isl = {n: tuple(int(v) for v in d.split(",")) for d, n in _tm["GATEON_PORT"]["inside"].items()}
for _f in ("xd_gateon_bridges", "orre_part2"):
    story.story_flags.pop(_f, None)
t = town("GATEON_PORT", "PHENAC_CITY")
check(len(t.barred) == 48 and path(t, tuple(t.player), _isl["lighthouse"]) is None,
      f"Gateon: the six bridges raised before Makan ({len(t.barred)} tiles), no way to the lighthouse")
story.story_flags["xd_gateon_bridges"] = True
t = town("GATEON_PORT", "PHENAC_CITY")
_ok = {n: path(t, tuple(t.player), d) is not None for n, d in _isl.items() if n in ("house_north", "house_island", "lighthouse")}
_cyle = any(isinstance(p, dict) and p.get("text") == "Casual Guy Cyle" for p in t.people.values())
check(not t.barred and all(_ok.values()) and _cyle, f"Gateon: the bridges down after Makan - the islands reached {_ok}; Cyle on the north island {_cyle}")
_up = walk_to(t, _isl["lighthouse"]) and t.room == "lighthouse" and _gate_room(t, "lighthouse_2f") and _gate_room(t, "lighthouse_3f")     and _gate_room(t, "lighthouse_roof")
_who = sorted(p.get("text") for p in t.people.values() if isinstance(p, dict) and t._shown(p)) if _up else []
check(_up and "Bodybuilder Kilen" in _who and "Gym Leader Jasmine" not in _who,
      f"Gateon lighthouse: up all three stairs to the roof (bridges down, no Gym yet), Kilen there, no Jasmine yet ({_who})")
story.story_flags["orre_part2"] = True   # (the lighthouse Gym: Part 2, story rework S1; badge 5 in S3)
t = town("GATEON_PORT", "PHENAC_CITY")
if g.current_state is not t:
    t = town("GATEON_PORT", "PHENAC_CITY")
_in = walk_to(t, _isl["lighthouse"]) and t.room == "lighthouse"
_held = _in and not _gate_room(t, "lighthouse_2f")
story.story_flags.update(gateon_lh_electabuzz=True, gateon_lh_electrode=True, gateon_lh_ampharos=True)
t = town("GATEON_PORT", "PHENAC_CITY")
_top = walk_to(t, _isl["lighthouse"]) and _gate_room(t, "lighthouse_2f") and _gate_room(t, "lighthouse_3f") and _gate_room(t, "lighthouse_roof")
_jas = _top and any(isinstance(p, dict) and p.get("text") == "Gym Leader Jasmine" and t._shown(p) for p in t.people.values())
check(_held and _jas, f"Gateon lighthouse in Part 2: the guardian holds the stairs ({_held}); past all three, Jasmine on the roof ({_jas})")
for _f in ("xd_gateon_bridges", "orre_part2", "gateon_lh_electabuzz", "gateon_lh_electrode", "gateon_lh_ampharos"):
    story.story_flags.pop(_f, None)

# ---- the story rework S1 (11-24): one journey - Colosseum, Evice, "five years later", XD. Gates by part, the time skip
_P1 = ("orre_part2", "orre_data_rom_given", "orre_ein_lab", "orre_evice_beaten")
for _f in _P1:
    story.story_flags.pop(_f, None)
t = town("PHENAC_CITY", "ORRE_DESERT")
_rides = [o.get("target_area") for o in t._door_options("cycle")]
_pre = [o.get("target_area") for o in t._door_options("pregym")]
check("GATEON_PORT" not in _rides and "REALGAM_TOWER" not in _rides and "PRESTIGE_PRECEPT_CENTER" in _pre,
      f"Part 1: no Gateon (XD) by bike, no Realgam before the Data ROM, the Pre Gym open ({_rides}, {_pre})")
story.story_flags["orre_ein_lab"] = True
t = town("PHENAC_CITY", "ORRE_DESERT")
check("GATEON_PORT" not in [o.get("target_area") for o in t._door_options("cycle")], "Part 1: Ein's Lab beaten - still no Gateon (XD waits for the time skip)")
story.story_flags["orre_data_rom_given"] = True
t = town("PHENAC_CITY", "ORRE_DESERT")
check("REALGAM_TOWER" in [o.get("target_area") for o in t._door_options("cycle")], "Part 1: the Data ROM to Nett opens Realgam Tower (Colosseum's order)")
_rg = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]["REALGAM_TOWER"]["gym"]
from src.states.overworld.area_transition import is_league as _isl_league
check(_rg["leader"]["victory_flag"] == "orre_evice_beaten" and not _isl_league(_rg) and _rg["leader"].get("music") == "orre/evice_battle",
      "Realgam: Evice is Cipher's boss (no League, no title), his own battle theme")
from src.world import orre_skip as _skip
story.story_flags["orre_evice_beaten"] = True
t = town("REALGAM_TOWER", "PHENAC_CITY")
_said = []
_skip.event(t, {"world": "orre_skip"}, ["The roof of Realgam Tower falls silent."], lambda l: _said.extend(l))
_tap_through(t, 400)
for _ in range(60):
    if g.current_state is not t:
        break
    t.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))]); frames(t)
_card = type(g.current_state).__name__
for _ in range(400):   # (G5: the animated FIVE YEARS LATER card - tap through it)
    _st = g.current_state
    if type(_st).__name__ != "TimeCardState":
        break
    _st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))]); _st.update(); _st.draw()
for _ in range(60):
    if g.current_state is not t:
        break
    t.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))]); frames(t)
_st = g.current_state
_tap_through(_st, 800)
check(_card == "TimeCardState" and story.story_flags.get("orre_part2") and story.current_area_key == "POKEMON_HQ_LAB" and isinstance(_st, _WTS),
      f"the time skip: Evice beaten -> five years later, you arrive at the HQ Lab ({story.current_area_key}, {type(_st).__name__})")
t = town("PHENAC_CITY", "POKEMON_HQ_LAB")
check("GATEON_PORT" in [o.get("target_area") for o in t._door_options("cycle")], "Part 2: Gateon Port by bike after the skip")
from src.states.systems import pda as _pda
check(any(sub == "Please come" and "five years" in body for _frm, sub, body in _pda.mail(g)), "Part 2: Krane's e-mail after the skip")
_txt = open("assets/data/orre_area_data.json", encoding="utf-8").read() + open("assets/data/town_maps.json", encoding="utf-8").read()
import re as _re
_tit = "beat_orre_champion" in _json.dumps({k: v for k, v in _json.load(open("assets/data/town_maps.json", encoding="utf-8")).items()
                                              if k != "CONSTRUCTION_LOT"})   # (S5 put the title on the League again: only the
check(not _re.search(r"Wes", _txt) and not _tit,                         #  post-game waits on it - S6a's tower door)
      "the player by their own name (no 'Wes' left in Orre's lines); no map but the post-game's waits on the title")
for _f in _P1:
    story.story_flags.pop(_f, None)

# ---- the story rework S2 (11-24): the four Part 1 Gyms - Misty (Phenac Stadium's final), Duking (Pyrite Colosseum's final),
# Blaine + Erika (the Agate Gym), Pryce (the Snagem Hideout's ruins); the Under and Orre Colosseums story tournaments
_SP = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_chain = [(k, _SP[k]["gym"]["leader"].get("badge_reward"), _SP[k]["gym"]["requirements"]["badges"], _SP[k]["gym"]["leader"]["name"])
          for k in ("PHENAC_CITY", "PYRITE_TOWN", "AGATE_VILLAGE", "SNAGEM_HIDEOUT")]
check([b for _k, b, _n, _l in _chain] == ["PHENAC", "PYRITE", "AGATE", "SNAGEM"] and [n for _k, _b, n, _l in _chain] == [0, 1, 2, 3]
      and not _SP["UNDER_COLOSSEUM"]["gym"]["leader"].get("badge_reward") and not _SP["ORRE_COLOSSEUM"]["gym"]["leader"].get("badge_reward")
      and _SP["REALGAM_TOWER"]["gym"]["requirements"]["badges"] == 4,
      f"S2: the badges in order {[(b, l) for _k, b, _n, l in _chain]}; Under / Orre Colosseum crowns only; Realgam needs 4")
_mv = _json.load(open("assets/data/moves.json", encoding="utf-8"))
_bad = [(l, m) for _k, _b, _n, l in _chain for mm in _SP[_k]["gym"]["leader"]["team_moves"] for m in mm if m not in _mv]
_gen = [(l, i) for _k, _b, _n, l in _chain for i in _SP[_k]["gym"]["leader"]["team"] if i > 386]
check(not _bad and not _gen, f"S2: the Leaders' moves are real and their Pokemon Gen 3 or earlier {_bad[:3]} {_gen[:3]}")
# S2b (Jordan 11-24): Kanto's level caps at each badge (FireRed's 14, 21, 24, 29); the Under Colosseum between badges 3 and 4;
# no Pokemon under its species' min level, rounds below their Leader
_minlv = _json.load(open("assets/data/pokemon_levels.json", encoding="utf-8"))["min_level"]
_aces = [max(_SP[_k]["gym"]["leader"]["levels"]) for _k, _b, _n, _l in _chain]
_tops = {k: (max(max(t["levels"]) for t in _SP[k]["gym"]["trainers"]) if _SP[k]["gym"]["trainers"] else 0,
             max(_SP[k]["gym"]["leader"]["levels"])) for k in ("PHENAC_CITY", "PYRITE_TOWN", "UNDER_COLOSSEUM")}
_young = [(t["name"], p, lv) for k in ("PHENAC_CITY", "PYRITE_TOWN", "AGATE_VILLAGE", "UNDER_COLOSSEUM", "SNAGEM_HIDEOUT")
          for t in _SP[k]["gym"]["trainers"] + [_SP[k]["gym"]["leader"]] for p, lv in zip(t["team"], t["levels"])
          if _minlv.get(str(p), 1) > lv]
check(_aces == [14, 21, 24, 29] and all(a < b for a, b in _tops.values()) and 24 < _tops["UNDER_COLOSSEUM"][1] <= 29 and not _young,
      f"S2b: Part 1 at Kanto's caps - Leaders' best {_aces}, rounds under their final {_tops}, too young {_young[:3]}")
# L1 (Jordan 11-24): all of Orre at Kanto's caps, stage by stage (dev/builders/town_maps/orre_levels.py): each group's best
# under its cap, the story's bosses rising in order, nobody under its form's min level, the partners at Lv 10 / 11
import sys as _sys
_sys.path.insert(0, "dev/builders/town_maps")
import orre_levels as _OL
_TMJ = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_all = []
for _a, _v in _SP.items():
    if isinstance(_v, dict):
        _all += [(_a, b, _OL.group(_a, gg, w)) for b, gg, w in _OL.battles(_v, _a)]
        if _a in _TMJ:
            _all += [(_a, b, _OL.group(_a, gg, w)) for b, gg, w in _OL.battles(_TMJ[_a], _a)]
_CAP = {"p1": 37, "mtb": 50, "p2": 48, "eagun": 50, "ag": 55, "post": 70}   # (post: Kanto's after-game, Cerulean Cave to 70)
_over = [(a, b.get("name"), max(b.get("levels") or [b.get("level")])) for a, b, gr in _all
         if b.get("name") not in _OL.SKIP_NAMES and max(b.get("levels") or [b.get("level")]) > _CAP[gr]]
_young2 = [(a, b.get("name"), p, lv) for a, b, gr in _all if isinstance(b.get("team"), list)
           for p, lv in zip(b["team"], b.get("levels") or []) if isinstance(p, int) and p < 2000 and _minlv.get(str(p), 1) > lv
           and b.get("name") not in _OL.SKIP_NAMES]


def _ace(area, name):
    return max((max(b["levels"]) for a, b, gr in _all if a == area and b.get("name") == name and b.get("levels")), default=None)


_order = [("Willie", _ace("OUTSKIRT_STAND", "Rider Willie") and min(max(b["levels"]) for a, b, gr in _all if b.get("name") == "Rider Willie")),
          ("Misty", 14), ("Duking", 21), ("Miror B.", _ace("PYRITE_CAVE", "Cipher Admin Miror B.")), ("Skrub", _ace("RELIC_CAVE", "Cipher Peon Skrub")),
          ("Blaine + Erika", 24), ("Dakim", _ace("MT_BATTLE", "Cipher Admin Dakim")), ("Venus", _ace("THE_UNDER", "Cipher Admin Venus")),
          ("Carben", max(_SP["UNDER_COLOSSEUM"]["gym"]["leader"]["levels"])), ("Ein", _ace("SHADOW_PKMN_LAB", "Cipher Admin Ein")),
          ("Pryce", 29), ("Nascour", max(_SP["REALGAM_TOWER"]["gym"]["trainers"][-1]["levels"])),
          ("Evice", max(_SP["REALGAM_TOWER"]["gym"]["leader"]["levels"])), ("Exol", _ace("XD_ONBS", "Cipher Cmdr Exol")),
          ("Gonzap", _ace("SNAGEM_HIDEOUT", "Snagem Head Gonzap") and max(max(b["levels"]) for a, b, gr in _all if b.get("name") == "Snagem Head Gonzap" and gr == "p2")),
          ("Greevil", max(max(b["levels"]) for a, b, gr in _all if b.get("name") == "Grand Master Greevil" and gr == "p2"))]
_lv = [x for _n, x in _order]
_rs = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["REGION_START"]["ORRE"]["starter_levels"]
check(not _over and not _young2 and None not in _lv and all(a <= b for a, b in zip(_lv, _lv[1:])) and _lv[12] == 37
      and _rs == {"196": 10, "197": 11},
      f"L1: Orre at Kanto's caps - over a cap {_over[:3]}, too young {_young2[:3]}, bosses in order {_order}, partners {_rs}")
# the Agate Gym's number garden (Jordan 11-24): vines on the way in till three gardens bloom; walked as a player would
t = town("AGATE_VILLAGE", "PYRITE_TOWN")
_gd = next(tuple(int(v) for v in d.split(",")) for d, n in _tm["AGATE_VILLAGE"]["inside"].items() if n == "gym")
for _f in [k for k in story.story_flags if k.startswith("agate_garden_done")]:
    story.story_flags.pop(_f)
_in0 = walk_to(t, _gd) and t.room == "gym"
_G = _tm["AGATE_VILLAGE"]["rooms"]["gym"]["gardens"]
_beds = {tuple(int(v) for v in k.split(",")) for gd in _G["gardens"] for k in gd["beds"]}
_shut = (21, 7) in t.barred


def _bed_walk(st, b):
    """Walk to bed b without stepping on any other bed (a player picking their way round the gardens)."""
    prev, q = {tuple(st.player): None}, _dq([tuple(st.player)])
    while q:
        cur = q.popleft()
        if cur == b:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nxt = (cur[0] + dx, cur[1] + dy)
            if nxt in prev or (nxt != b and (nxt in _beds or not st._open(nxt) or nxt in st.exits or nxt in st._people() or nxt in st.barred)):
                continue
            prev[nxt] = cur; q.append(nxt)
    if b not in prev:
        return False
    way, cur = [], b
    while cur is not None:
        way.append(cur); cur = prev[cur]
    for (x0, y0), (x1, y1) in zip(way[::-1], way[::-1][1:]):
        st.anim = 0; st.step(x1 - x0, y1 - y0); st.anim = 0
    return tuple(st.player) == b


_g1 = {v: tuple(int(c) for c in k.split(",")) for k, v in _G["gardens"][0]["beds"].items()}
_over = _bed_walk(t, _g1[7]) and _bed_walk(t, _g1[6]) and not story.story_flags.get("agate_garden_done_0")   # (7 + 6 > 10: the vines grow back)
_sols = [(7, 3), (9, 6, 3), (12, 9, 6)]
_solved = True
for _i, _sol in enumerate(_sols):
    _bd = {v: tuple(int(c) for c in k.split(",")) for k, v in _G["gardens"][_i]["beds"].items()}
    for _n in _sol:
        _solved = _bed_walk(t, _bd[_n]) and _solved
    _solved = _solved and bool(story.story_flags.get(f"agate_garden_done_{_i}"))
    _tap_through(t)
check(_in0 and _shut and _over and _solved and story.story_flags.get("agate_garden_done") and (21, 7) not in t.barred,
      f"the Agate Gym's number garden: vines shut the way in ({_shut}); 7 + 6 overshoots 10 and resets ({_over}); 10, 18 and 27 "
      f"made by walking the beds ({_solved}); then Blaine burns the vines away")
t = town("AGATE_VILLAGE", "PYRITE_TOWN")
_in = walk_to(t, _gd) and t.room == "gym"
_deep = _in and (lambda st: (lambda e: e is not None and walk_to(st, e) and st.room == "gym_2")(next((k for k, v in st.exits.items() if v == "ROOM:gym_2"), None)))(t)
_lead = _deep and any(isinstance(o, dict) and o.get("action") == "GYM" for o in t.people.values())
check(_in and _deep and _lead, f"S2: the Agate Gym walked - through the hall of light to Blaine and Erika, the Gym's Leader there ({_in}, {_deep}, {_lead})")
for _f in ("orre_part2", "xd_hordel", "orre_data_rom_given"):
    story.story_flags.pop(_f, None)
story.story_flags["orre_data_rom_given"] = True
r = route("SNAGEM_HIDEOUT", "ORRE_DESERT")
_p1 = [o.get("text") for o in r._figure_items()]
_tr1 = [i for i, tr in enumerate(_SP["SNAGEM_HIDEOUT"]["trainer_pool"]) if story.trainer_on_map("SNAGEM_HIDEOUT", i, tr)]
story.story_flags.update(orre_part2=True, xd_hordel=True)
r = route("SNAGEM_HIDEOUT", "ORRE_DESERT")
_p2 = [o.get("text") for o in r._figure_items()]
_tr2 = [i for i, tr in enumerate(_SP["SNAGEM_HIDEOUT"]["trainer_pool"]) if story.trainer_on_map("SNAGEM_HIDEOUT", i, tr)]
check("GYM LEADER PRYCE" in _p1 and "SNAGEM HIDEOUT: GONZAP" not in _p1 and not _tr1
      and "GYM LEADER PRYCE" not in _p2 and "SNAGEM HIDEOUT: GONZAP" in _p2 and len(_tr2) == len(_SP["SNAGEM_HIDEOUT"]["trainer_pool"]),
      f"S2: the Snagem ruins - Pryce and no Snagem in Part 1; Gonzap and his gang in Part 2 after Hordel ({len(_tr2)} trainers)")
from src.world import orre_gym as _og
from src import minigames as _mg
for _f in ("orre_part2", "xd_hordel"):
    story.story_flags.pop(_f, None)
_saved_badges = list(story.badges.get("ORRE", []))
story.badges["ORRE"] = ["PHENAC", "PYRITE", "AGATE"]
r = route("SNAGEM_HIDEOUT", "ORRE_DESERT")
story.story_flags[_mg.done_flag("SNAGEM_HIDEOUT")] = True
_og.event(r, {"world": "orre_gym"}, [], lambda l: None)
_bs = getattr(g.current_state, "battle_state", None) or getattr(g.current_state, "next_state", None)
check(type(g.current_state).__name__ == "TrainerIntroState" and getattr(_bs, "badge_reward", None) == "SNAGEM",
      f"S2: Pryce's battle starts from his room (after his game) and gives the Snagem Badge ({type(g.current_state).__name__})")
story.story_flags.pop(_mg.done_flag("SNAGEM_HIDEOUT"), None)
story.story_flags.pop("orre_data_rom_given", None)

# ---- the story rework S3 (11-24): the four Part 2 Gyms - Jasmine (the Gateon lighthouse's roof), Norman (the Key Lair's hall,
# after Gorigan), Drake (Citadark's Dome 2F, before Greevil), Birch (Realgam's Colosseum in the sky, after Greevil)
_SP = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_TMJ = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_g2 = [(_SP[a][k]["leader"], _SP[a][k]["requirements"]) for a, k in
       (("GATEON_PORT", "gym"), ("XD_CIPHER_KEY_LAIR", "gym"), ("XD_CITADARK_ISLE", "gym"), ("REALGAM_TOWER", "gym_birch"))]
_ok_team = all(_OL.stage(p, lv) == p and p <= 386 for ld, _r in _g2 for p, lv in zip(ld["team"], ld["levels"]))
_ok_mv = all(m in _mv for ld, _r in _g2 for mm in ld["team_moves"] for m in mm)
check([ld["badge_reward"] for ld, _r in _g2] == ["GATEON", "KEY_LAIR", "CITADARK", "REALGAM"]
      and [r["badges"] for _l, r in _g2] == [4, 5, 6, 7] and [max(ld["levels"]) for ld, _r in _g2] == [41, 45, 48, 50]
      and all(len(ld["team"]) == 6 for ld, _r in _g2) and _ok_team and _ok_mv
      and _SP["ORRE_COLOSSEUM"]["gym"]["requirements"]["badges"] == 5,
      f"S3: Part 2's badges in order, six each at Kanto's caps (41/45/48/50), fit species and real moves")
_tr = {o["text"]: o.get("condition") for o in _SP["GATEON_PORT"]["travel_options"]}
check("has_gateon_badge" in (_tr.get("Cipher Lab") or []) and "has_key_lair_badge" in (_tr.get("Citadark Isle") or []),
      f"S3: the Cipher Lab waits for the Gateon Badge, Citadark for the Key Lair Badge ({_tr.get('Cipher Lab')}, {_tr.get('Citadark Isle')})")
_roof = _TMJ["GATEON_PORT"]["rooms"]["lighthouse_roof"]["people"]
_jas = next((p for p in _roof if isinstance(p, dict) and p.get("text") == "Gym Leader Jasmine"), {})
_gl = [p["event"]["battle"]["levels"][0] for rn in ("lighthouse", "lighthouse_2f", "lighthouse_3f")   # (R6 11-24: event battles -
       for p in _TMJ["GATEON_PORT"]["rooms"][rn]["people"]                                          #  a BOSS person in a town room
       if isinstance(p, dict) and str(p.get("text", "")).startswith("Lighthouse ") and (p.get("event") or {}).get("battle")]   # did nothing)
check((_jas.get("event") or {}).get("stages", [{}])[0].get("world") == "orre_gym" and len(_gl) == 3 and all(33 <= l_ <= 40 for l_ in _gl),
      f"S3: Jasmine's roof battle is the Gym's (math game, then badge 5); the guardians Lv {_gl}")
story.story_flags.update(orre_part2=True)
story.badges["ORRE"] = ["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON"]
r = route("XD_CIPHER_KEY_LAIR", "GATEON_PORT")
_k1 = [o.get("text") for o in r._figure_items()]
story.story_flags["xd_gorigan_beaten"] = True
r = route("XD_CIPHER_KEY_LAIR", "GATEON_PORT")
_k2 = [o.get("text") for o in r._figure_items()]
story.story_flags[_mg.done_flag("XD_CIPHER_KEY_LAIR")] = True
_og.event(r, {"world": "orre_gym"}, [], lambda l: None)
_bs = getattr(g.current_state, "battle_state", None) or getattr(g.current_state, "next_state", None)
check("GYM LEADER NORMAN" not in _k1 and "GYM LEADER NORMAN" in _k2   # (Gorigan stands there once the floors' trainers are beaten)
      and "BATTLE CIPHER ADMIN GORIGAN" not in _k2 and type(g.current_state).__name__ == "TrainerIntroState"
      and getattr(_bs, "badge_reward", None) == "KEY_LAIR",
      f"S3: the Key Lair's hall - Gorigan first, then Norman on his spot; Norman's battle gives the Key Lair Badge ({_k1}, {_k2}, {type(g.current_state).__name__}, {getattr(_bs, 'badge_reward', None)})")
story.badges["ORRE"] += ["KEY_LAIR"]
r = route("XD_CITADARK_ISLE", "GATEON_PORT")
_c1 = [o.get("text") for o in r._figure_items()]
story.badges["ORRE"] += ["CITADARK"]
r = route("XD_CITADARK_ISLE", "GATEON_PORT")
_c2 = [o.get("text") for o in r._figure_items()]
check("GYM LEADER DRAKE" in _c1 and "GRAND MASTER GREEVIL" not in _c1 and "GRAND MASTER GREEVIL" in _c2 and "GYM LEADER DRAKE" not in _c2,
      f"S3: Citadark's arena - Drake on the spot first, Greevil once his badge is won")
story.story_flags["xd_greevil_beaten"] = True
t = town("REALGAM_TOWER", "PYRITE_TOWN")
_birch = [p for p in _TMJ["REALGAM_TOWER"]["rooms"]["colosseum"]["people"] if p == "GYM LEADER BIRCH"]
story.story_flags.pop(_mg.done_flag("REALGAM_TOWER"), None)
_said_b = []
_og.event(t, {"world": "orre_gym", "gym": "gym_birch"}, [], lambda l: _said_b.extend(l))
for _ in range(40):
    if type(g.current_state).__name__ not in ("WalkTownState", "CityState"):
        break
    t.dialogue_box.advance() if getattr(t, "dialogue_box", None) is not None and t.dialogue_box.visible else None
    if getattr(t, "npc_active", False):
        t.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
    t.update()
_bmg = type(g.current_state).__name__
check(_bmg not in ("WalkTownState", "TrainerIntroState", "CityState"),
      f"11-24: Birch's Gym has its math game first, from his own Realgam Badge (the encyclopedia: none before) ({_bmg})")
g.change_state(t)
t = town("REALGAM_TOWER", "PYRITE_TOWN")
story.story_flags[_mg.done_flag("REALGAM_TOWER")] = True
_og.event(t, {"world": "orre_gym", "gym": "gym_birch"}, [], lambda l: None)
_bs = getattr(g.current_state, "battle_state", None) or getattr(g.current_state, "next_state", None)
check(len(_birch) == 1 and type(g.current_state).__name__ == "TrainerIntroState" and getattr(_bs, "badge_reward", None) == "REALGAM",
      f"S3: Birch in Realgam's Colosseum in the sky after Greevil; his battle gives the Realgam Badge ({len(_birch)})")
for _f in ("orre_part2", "xd_gorigan_beaten", "xd_greevil_beaten", _mg.done_flag("XD_CIPHER_KEY_LAIR"), _mg.done_flag("REALGAM_TOWER")):
    story.story_flags.pop(_f, None)
story.badges["ORRE"] = _saved_badges

# ---- the story rework S4 (11-24): XD's main line - ONBS after Nett's data (the Poke Spots optional), Cipher's Phenac after
# Exol (the S.S. Libra optional), XD's end in the Journal's main story; S3's badge gates evaluated, not just written
_SP = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_JM = {m["id"]: m for m in _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["JOURNAL_MISSIONS"]}
story.story_flags.update(orre_part2=True, xd_nett_rom=True)
for _f in ("xd_miror_cave", "xd_bonsly_found", "xd_exol_beaten"):
    story.story_flags.pop(_f, None)
r = route("XD_ONBS", "PYRITE_TOWN")
_ob = [o.get("text") for o in r._figure_items()]
_obtr = [i for i, tr in enumerate(_SP["XD_ONBS"]["trainer_pool"]) if story.trainer_on_map("XD_ONBS", i, tr)]
check("BATTLE CIPHER CMDR EXOL" in _ob and len(_obtr) == len(_SP["XD_ONBS"]["trainer_pool"]),
      f"S4: ONBS - Exol and his peons are there on Nett's data alone, without the Cave Poke Spot's Miror B. ({len(_obtr)} peons)")
story.story_flags["xd_exol_beaten"] = True
t = town("PHENAC_CITY", "ORRE_DESERT")
_ph = [p.get("text") for p in t.people.values() if isinstance(p, dict)]
_pre = [i for i, tr in enumerate(_SP["PRESTIGE_PRECEPT_CENTER"]["trainer_pool"]) if story.trainer_on_map("PRESTIGE_PRECEPT_CENTER", i, tr)]
_stad = t._check_menu_condition(next(o for o in _SP["PHENAC_CITY"]["explore_options"] if o.get("text") == "Phenac Stadium").get("condition"))
check("Gate lady" in _ph and len(_pre) == len(_SP["PRESTIGE_PRECEPT_CENTER"]["trainer_pool"]) and not _stad,
      f"S4: Cipher's Phenac once Exol is beaten, without the S.S. Libra - the gate lady, the Pre Gym's peons, the Stadium shut")
_types = {k: _JM[k]["type"] for k in ("orre_m11c", "orre_m12b", "orre_s5", "orre_s5b", "orre_m12", "orre_m13")}
check(_types == {"orre_m11c": "SIDE", "orre_m12b": "SIDE", "orre_s5": "MAIN", "orre_s5b": "MAIN", "orre_m12": "MAIN", "orre_m13": "MAIN"}
      and _JM["orre_m12"]["condition"]["flag"] == "xd_nett_rom" and _JM["orre_m13"]["condition"]["flag"] == "xd_exol_beaten",
      f"S4: the Journal - the Poke Spots and the Libra side trips, XD's end main story {_types}")
t = town("GATEON_PORT", "POKEMON_HQ_LAB")
_cl = {o["text"]: o.get("condition") for o in _SP["GATEON_PORT"]["travel_options"]}
story.story_flags.update(xd_machine_part_given=True, xd_master_ball=True)
story.badges["ORRE"] = ["PHENAC", "PYRITE", "AGATE", "SNAGEM"]
_g0 = (t._check_menu_condition(_cl["Cipher Lab"]), t._check_menu_condition(_cl["Citadark Isle"]))
story.badges["ORRE"] += ["GATEON", "KEY_LAIR"]
_g1 = (t._check_menu_condition(_cl["Cipher Lab"]), t._check_menu_condition(_cl["Citadark Isle"]))
check(_g0 == (False, False) and _g1 == (True, True),
      f"S3/S4: Gateon's boats - the Cipher Lab and Citadark shut without the Gateon / Key Lair Badges, open with them ({_g0}, {_g1})")
for _f in ("orre_part2", "xd_nett_rom", "xd_exol_beaten", "xd_machine_part_given", "xd_master_ball"):
    story.story_flags.pop(_f, None)
story.badges["ORRE"] = _saved_badges

# ---- the story rework S5 (11-24): the Orre League in Realgam's Colosseum in the sky - Part 1 Evice's run, Part 2 the League
# (src/world/gym_swaps.py); the Elite Four Justy, Eagun, Miror B., Vander and Champion Eldes at Kanto's levels
from src.world import gym_swaps as _gs
from src.states.overworld.gym_lobby import GymLobbyState as _GLS
_SP = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_TMJ = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_lg = _SP["REALGAM_TOWER"]["gym_league"]
_lgr = _lg["trainers"] + [_lg["leader"]]
check([t["name"] for t in _lgr] == ["Elite Four Justy", "Elite Four Eagun", "Elite Four Miror B.", "Elite Four Vander", "Champion Eldes"]
      and [max(t["levels"]) for t in _lgr] == [54, 56, 58, 60, 63] and [t["class"] for t in _lgr] == ["ELITE_FOUR"] * 4 + ["CHAMPION"]
      and all(_OL.stage(p, lv) == p and p <= 386 for t in _lgr for p, lv in zip(t["team"], t["levels"]))
      and all(m in _mv for t in _lgr for mm in t["team_moves"] for m in mm) and _lg["requirements"]["badges"] == 8,
      "S5: the League - Justy, Eagun, Miror B., Vander, then Champion Eldes; Kanto's levels (54/56/58/60, 63), fit species, real moves")
story.story_flags.pop("orre_part2", None)
_gs.apply(g)
_p1 = (g.loader.area_data["STORY_PROGRESSION"]["REALGAM_TOWER"]["gym"]["leader"]["name"])
story.story_flags["orre_part2"] = True
_gs.apply(g)
_p2 = (g.loader.area_data["STORY_PROGRESSION"]["REALGAM_TOWER"]["gym"]["leader"]["name"])
story.story_flags["col_gonzap_realgam"] = True
story.badges["ORRE"] = ["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON", "KEY_LAIR", "CITADARK"]
t = town("REALGAM_TOWER", "PHENAC_CITY")
_shut = t.gym_closed()
story.badges["ORRE"] += ["REALGAM"]
_open = t.gym_closed()
_lob = _GLS(g, t)
check("Evice" in _p1 and _p2 == "Champion Eldes" and _shut and not _open and _lob.is_league
      and [x.get("name") for x in _lob.gauntlet][-1] == "Champion Eldes" and _lob.next_opponent.get("name") == "Elite Four Justy",
      f"S5: Realgam's Gym is Evice's run in Part 1 and the League in Part 2 ({_p1} / {_p2}); shut till 8 badges; the League's run starts with Justy")
_ar = _TMJ["REALGAM_TOWER"]["rooms"]["colosseum"]
_lsc = [sc for sc in _ar.get("scenes") or [] if "world:orre_skip:part2" in (sc.get("condition") or [])]
_host = [p for p in _ar["people"] if isinstance(p, list) and any(isinstance(q, dict) and q.get("text") == "Realgam Tower: Orre League" for q in p)]
_jm = {m["id"]: m for m in _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["JOURNAL_MISSIONS"]}
check(len(_lsc) == 6 and _host and _jm.get("orre_m21", {}).get("completed_flag") == "beat_orre_champion",
      f"S5: the sky arena - the League's host, five walk-ins and the Champion's crowd ({len(_lsc)} scenes); the Journal's League step")
for _f in ("orre_part2", "col_gonzap_realgam"):
    story.story_flags.pop(_f, None)
_gs.apply(g)
story.badges["ORRE"] = _saved_badges

# ---- the story rework S6a (11-24): the fan post-game's villains - Rocket's tower behind the Construction Lot, Terra Cave
# under Citadark, the Marine Cave by Eagun's Alakazam; each open after the one before, the bosses in turn on their spots
_SP = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_TMJ = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
for _f in ("beat_orre_champion", "orre_rocket_jj", "orre_rocket_alliance", "orre_rocket_done", "orre_maxie_terra", "orre_archie_marine"):
    story.story_flags.pop(_f, None)


def _figs(area, came):
    r = route(area, came)
    return r, [o.get("text") for o in r._figure_items()]


r, _f0 = _figs("CONSTRUCTION_LOT", "PYRITE_TOWN")
story.story_flags["beat_orre_champion"] = True
r, _f1 = _figs("CONSTRUCTION_LOT", "PYRITE_TOWN")
story.story_flags["orre_rocket_jj"] = True
r, _f2 = _figs("CONSTRUCTION_LOT", "PYRITE_TOWN")
story.story_flags["orre_rocket_alliance"] = True
r, _f3 = _figs("CONSTRUCTION_LOT", "PYRITE_TOWN")
story.story_flags["orre_rocket_done"] = True
r, _f4 = _figs("CONSTRUCTION_LOT", "PYRITE_TOWN")
check(len(_TMJ["CONSTRUCTION_LOT"]["floors"]) == 4 and "TEAM ROCKET JESSIE & JAMES" not in _f0 and "TEAM ROCKET JESSIE & JAMES" in _f1
      and "TEAM LEADERS ARCHIE & MAXIE" in _f2 and "BOSS GIOVANNI" in _f3 and "ARMOURED MEWTWO" in _f4,
      "S6a: Rocket's tower - three floors behind the Lot after the League: Jessie & James, Archie & Maxie, Giovanni, then Mewtwo breaks free")
story.story_flags.pop("orre_rocket_done", None)
story.story_flags["orre_rocket_done"] = True
r, _c1 = _figs("XD_CITADARK_ISLE", "GATEON_PORT")
story.story_flags["orre_maxie_terra"] = True
r, _c2 = _figs("XD_CITADARK_ISLE", "GATEON_PORT")
check(len(_TMJ["XD_CITADARK_ISLE"]["floors"]) == 9 and "TEAM MAGMA LEADER MAXIE" in _c1 and "GROUDON" not in _c1
      and "GROUDON" in _c2 and "TEAM MAGMA LEADER MAXIE" not in _c2,
      f"S6a: Terra Cave under Citadark after the tower - Maxie, then Groudon on his spot")
t = town("AGATE_VILLAGE", "PYRITE_TOWN")
_ala = [o for o in _SP["AGATE_VILLAGE"]["travel_options"] if o.get("door") == "alakazam"]
_ok_ala = bool(_ala) and t._check_menu_condition(_ala[0].get("condition"))
r, _m1 = _figs("MARINE_CAVE", "AGATE_VILLAGE")
story.story_flags["orre_archie_marine"] = True
r, _m2 = _figs("MARINE_CAVE", "AGATE_VILLAGE")
_mtr = [i for i, tr in enumerate(_SP["MARINE_CAVE"]["trainer_pool"]) if story.trainer_on_map("MARINE_CAVE", i, tr)]
check(_ok_ala and isinstance(r, _DS) and "TEAM AQUA LEADER ARCHIE" in _m1 and "KYOGRE" in _m2 and len(_mtr) == 2
      and "elder" in _TMJ["AGATE_VILLAGE"]["rooms"] and any(p == "door:alakazam" for p in _TMJ["AGATE_VILLAGE"]["rooms"]["elder"]["people"]),
      f"S6a: the Marine Cave by Eagun's Alakazam after the tower - two Aqua grunts, Archie, then Kyogre")
for _f in ("beat_orre_champion", "orre_rocket_jj", "orre_rocket_alliance", "orre_rocket_done", "orre_maxie_terra", "orre_archie_marine"):
    story.story_flags.pop(_f, None)

# ---- S6d (11-24): Gym rematches - after the League each Leader's second team (Lv 60-70), once a day
_SP = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_TMJ = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_rms = [(a, k, _SP[a][k]["leader"].get("orre_rematch")) for a, k in (("PHENAC_CITY", "gym"), ("PYRITE_TOWN", "gym"), ("AGATE_VILLAGE", "gym"),
        ("SNAGEM_HIDEOUT", "gym"), ("GATEON_PORT", "gym"), ("XD_CIPHER_KEY_LAIR", "gym"), ("XD_CITADARK_ISLE", "gym"), ("REALGAM_TOWER", "gym_birch"))]
_rok = all(rm and 60 <= min(rm["levels"]) and max(rm["levels"]) <= 70 and all(_OL.stage(p, lv) == p and p <= 386 for p, lv in zip(rm["team"], rm["levels"]))
           and all(m in _mv for mm in rm["team_moves"] for m in mm) for _a, _k, rm in _rms)
_spots = all(any(p == t for p in _TMJ[a]["rooms"][r]["people"]) for a, r, t in
             (("PHENAC_CITY", "gym", "GYM LEADER MISTY"), ("PYRITE_TOWN", "gym", "GYM LEADER DUKING"), ("AGATE_VILLAGE", "gym_2", "GYM LEADERS BLAINE & ERIKA")))
_saved_b2 = list(story.badges.get("ORRE", []))
story.badges["ORRE"] = ["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON", "KEY_LAIR", "CITADARK", "REALGAM"]
story.story_flags.update(orre_part2=True, xd_gorigan_beaten=True, beat_orre_champion=True)
for _f in [k for k in story.story_flags if k.startswith("orre_rematch_")]:
    story.story_flags.pop(_f)
r = route("XD_CIPHER_KEY_LAIR", "GATEON_PORT")
_og.event(r, {"world": "orre_gym"}, [], lambda l: None)
_bs = getattr(g.current_state, "battle_state", None) or getattr(g.current_state, "next_state", None)
_first = type(g.current_state).__name__ == "TrainerIntroState" and getattr(_bs, "badge_reward", "x") is None
r = route("XD_CIPHER_KEY_LAIR", "GATEON_PORT")
_said = []
_og.event(r, {"world": "orre_gym"}, [], lambda l: _said.extend(l))
check(_rok and _spots and _first and any("tomorrow" in x for x in _said),
      f"S6d: Gym rematches - every Leader's second team at Lv 60-70; Misty, Duking, Blaine & Erika have a spot; Norman's rematch runs once a day")
for _f in ["orre_part2", "xd_gorigan_beaten", "beat_orre_champion"] + [k for k in story.story_flags if k.startswith("orre_rematch_")]:
    story.story_flags.pop(_f, None)
story.badges["ORRE"] = _saved_b2

# ---- S6b (11-24): Mr. Fuji's house in Realgam; his Alakazam warps to the legends Orre can't get otherwise (Jordan's pick 9a)
_SP = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_TMJ = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_fuji = _TMJ["REALGAM_TOWER"]["rooms"].get("fuji") or {}
_warps = {o["text"]: o.get("condition") for o in _SP["REALGAM_TOWER"]["travel_options"] if o.get("door") == "fuji"}
t = town("REALGAM_TOWER", "PHENAC_CITY")
story.story_flags.pop("beat_orre_champion", None)
_w0 = [k for k, c in _warps.items() if t._check_menu_condition(c)]
story.story_flags["beat_orre_champion"] = True
_w1 = [k for k, c in _warps.items() if t._check_menu_condition(c)]
story.story_flags["orre_mewtwo_fled"] = True
_w2 = [k for k, c in _warps.items() if t._check_menu_condition(c)]
_legs = {}
for _a, _who in (("ORRE_SKY_PILLAR", "RAYQUAZA"), ("ORRE_BIRTH_ISLAND", "DEOXYS"), ("ORRE_NEW_ISLAND", "MEWTWO"), ("ORRE_LAKE_OF_RAGE", "RED GYARADOS")):
    r, _fs = _figs(_a, "REALGAM_TOWER")
    _legs[_a] = isinstance(r, _DS) and _who in _fs
_cl = [o.get("text") for o in _SP["ORRE_NEW_ISLAND"]["route_menu"] if "CLONE" in o.get("text", "")]
check("door:fuji" in (_fuji.get("people") or []) and not _w0 and len(_w1) == 3 and len(_w2) == 4 and all(_legs.values()) and len(_cl) == 3,
      f"S6b: Mr. Fuji's Alakazam after the League - Sky Pillar, Birth Island, the Lake of Rage, New Island once Mewtwo fled; "
      f"Rayquaza, Deoxys, Mewtwo, the red Gyarados there; three clones {_legs}")
for _f in ("beat_orre_champion", "orre_mewtwo_fled"):
    story.story_flags.pop(_f, None)

# ---- S6c (11-24): the Battle Frontier's Battle Tower after the League - three endless streaks (Jordan's pick 10b)
from src.world import frontier as _fr, battle_points as _bpm
story.story_flags["beat_orre_champion"] = True
t = town("REALGAM_TOWER", "PHENAC_CITY")
_ride = any(o.get("target_area") == "ORRE_BATTLE_FRONTIER" for o in t._door_options("cycle"))
r, _bf = _figs("ORRE_BATTLE_FRONTIER", "REALGAM_TOWER")
_att = {"ENDLESS CHALLENGE", "2-ON-2 CHALLENGE", "LITTLE CUP CHALLENGE", "LITTLE CUP SELLER", "MOVE TUTOR (TOWER)", "BP EXCHANGE"} <= set(_bf)
_t1, _t2, _t3 = (_fr.next_trainer(g, f) for f in ("otower", "otower2", "olc"))
_shape = (len(_t1["team"]), _t1["levels"][0], len(_t2["team"]), bool(_t2.get("double")), len(_t3["team"]), _t3["levels"][0])
_lc = _fr.lc_pool(g)
_rules = (_fr.rule_problem(g, "otower"), bool(_fr.rule_problem(g, "otower2")) == (len([p for p in story.player_team if p]) != 2),
          bool(_fr.rule_problem(g, "olc")))
story.story_flags.pop("frontier_otower_wins", None); story.story_flags.pop("frontier_otower_best", None)
_bp0 = _bpm.bp(story)
_fr.after_battle(g, "otower", True); _fr.after_battle(g, "otower", True)
_won2 = (_fr.wins(g, "otower"), _fr.best(g, "otower"), _bpm.bp(story) - _bp0)
_fr.after_battle(g, "otower", False)
_lost = (_fr.wins(g, "otower"), _fr.best(g, "otower"))
check(_ride and _att and _shape == (3, 50, 2, True, 3, 5) and len(_lc) > 50 and 1 in _lc and 2 not in _lc and 144 not in _lc
      and _rules[0] is None and _rules[1] and _rules[2] and _won2 == (2, 2, 2) and _lost == (0, 2),
      f"S6c: the Battle Frontier by bike after the League - its tower's endless singles (Lv 50), 2-on-2 (doubles), Little Cup (Lv 5, "
      f"{len(_lc)} first forms), the seller, tutor and BP counter; a streak pays BP and keeps its best {_shape} {_won2} {_lost} {_ride} {_att} {_rules}")
# (11-24, the Journal session's find: the Journal guides by the LAST active MAIN step - Norman and Drake must not be skipped)
_svb, _svf = list(story.badges.get("ORRE", [])), dict(story.story_flags)
story.current_area_key = "GATEON_PORT"
story.badges["ORRE"] = ["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON"]
for _k in list(story.story_flags):
    if not _k.startswith("visited_"):
        story.story_flags.pop(_k)
story.story_flags.update(orre_part2=True, orre_colosseum_won=True, xd_lair_guards=True, xd_lair_voltage=True, xd_gorigan_beaten=True)
_j = lambda: ([m["id"] for m in story.get_active_missions() if m["type"] == "MAIN"] or [None])[-1]
_s1 = _j()
story.badges["ORRE"].append("KEY_LAIR")
_s2 = _j()
story.story_flags.update(xd_master_ball=True, xd_eldes_beaten=True)
_s3 = _j()
story.badges["ORRE"].append("CITADARK")
_s4 = _j()
check((_s1, _s2, _s3, _s4) == ("orre_m17d", "orre_s5", "orre_m19", "orre_s5b"),
      f"the Journal guides Norman, then Gale of Darkness, Drake once Eldes falls, then Greevil ({_s1}, {_s2}, {_s3}, {_s4})")
story.story_flags.clear(); story.story_flags.update(_svf); story.badges["ORRE"] = _svb
for _f in ("beat_orre_champion", "frontier_otower_wins", "frontier_otower_best"):
    story.story_flags.pop(_f, None)
_bpm.add_bp(story, -(_bpm.bp(story) - _bp0))

# ---- R4 leftovers (11-24): XD's Agate Move Tutor (his 12 moves, sold as TMs too) in Part 2; Orre's music.json for the post-game
_TMJ = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_SP = _json.load(open("assets/data/orre_area_data.json", encoding="utf-8"))["STORY_PROGRESSION"]
_tut = next((o for o in _SP["AGATE_VILLAGE"]["explore_options"] if o.get("text") == "Move Tutor"), {})
_mj = _json.load(open("assets/audio/music/orre/music.json", encoding="utf-8"))
_mok = all(os.path.isfile(os.path.join("assets", "audio", "music", "orre", f"{n}.ogg")) for n in _mj["areas"].values())
check("Move Tutor" in _TMJ["AGATE_VILLAGE"]["rooms"]["house_centre"]["people"] and len((_tut.get("event") or {}).get("tutor", {}).get("choices", [])) == 12
      and _tut.get("condition") == "orre_part2" and _mok and set(_mj["areas"]) >= {"MARINE_CAVE", "ORRE_BATTLE_FRONTIER", "CONSTRUCTION_LOT"},
      "R4: Agate's Move Tutor in Part 2 (12 moves, their TMs on sale); the post-game places have Orre's tracks (music.json)")



# ---- R6 (11-24): the desert's sand across the track to the Snagem hideout opens as the desert's own way in does -
# Ein's Data ROM (Pryce's ruins, Part 1) or Hordel (his hideout, Part 2); it opened on the old Phenac Badge + Hordel
_sand = {}
for _k, _fl in (("none", []), ("rom", ["orre_data_rom_given"]), ("hordel", ["xd_hordel"])):
    for _f in ("orre_data_rom_given", "xd_hordel"):
        story.story_flags.pop(_f, None)
    story.story_flags.update({_f: True for _f in _fl})
    _sand[_k] = len(_bars("ORRE_DESERT", "PHENAC_CITY", 0) & {(32, 25), (33, 25), (34, 25)})
for _f in ("orre_data_rom_given", "xd_hordel"):
    story.story_flags.pop(_f, None)
check(_sand["none"] == 3 and _sand["rom"] == 0 and _sand["hordel"] == 0,
      f"R6: the desert's track to the Snagem hideout - shut, then open after Ein's Data ROM (Part 1) or Hordel (Part 2) {_sand}")

# ---- 11-24 (the encyclopedia): a Shadow Pokemon left at the Day Care opens its heart as you walk (XD; shadow.OPEN_DAYCARE)
from src.pokemon import breeding as _br
from src.pokemon.data import Pokemon as _PK
from src.world import shadow as _shw
_dcm = _PK(g.loader.fetch_specific(9406), g.assets, size_mult=2.5)
_dcm.shadow = {"gauge": 100, "max": 100, "hidden": [], "seen": True}
_dc = _br.daycare(story)
_dc_was = list(_dc["mons"])
_dc["mons"] = [_dcm]
_shw.walked(g, 250)
_dc["mons"] = _dc_was
check(_dcm.shadow["gauge"] < 100, f"11-24: a Shadow Pokemon at the Day Care opens its heart as you walk (gauge {_dcm.shadow['gauge']})")

# ---- Shadow farming at the Poke Spots (Jordan 11-24, questions/ORRE.md 13a): a Cipher straggler from Part 2, with a Shadow of
# that spot's pool you've snagged before - Rock = Colosseum's, Oasis = XD's early ones, Cave = XD's late ones
from src.world import orre_farm as _farm
_pools = {k: [e["name"] for e in _farm.pool(g, k)] for k in ("rock", "oasis", "cave")}
_pflags = {k: [e["flag"] for e in _farm.pool(g, k)] for k in ("rock", "oasis", "cave")}
_pf = {k: story.story_flags.get(k) for k in ("orre_part2", "snagged_shadow_makuhita", "snagged_shadow_zangoose")}
for _k in _pf:
    story.story_flags.pop(_k, None)
story.current_area_key = "ORRE_POKE_SPOTS"
_off = _farm.condition(story, "here")
story.story_flags["orre_part2"] = True
_none = _farm.condition(story, "here")
story.story_flags["snagged_shadow_makuhita"] = True
_on = _farm.condition(story, "here")
r = route("ORRE_POKE_SPOTS", "ORRE_DESERT")
_figs = [o.get("text") for o in r._figure_items()]
_farm.event(r, {"world": "orre_farm"}, [], lambda l: None)
_fb = getattr(g.current_state, "next_state", None) or getattr(g.current_state, "battle_state", None)
_team = [getattr(p_, "id", None) for p_ in (getattr(_fb, "opponent_team", None) or [])]
story.current_area_key = "CAVE_POKE_SPOT"
_cave_off = _farm.condition(story, "here")
for _k, _v in _pf.items():
    story.story_flags.pop(_k, None)
    if _v:
        story.story_flags[_k] = _v
check(not _off and not _none and _on and "CIPHER STRAGGLER" in _figs and type(g.current_state).__name__ == "TrainerIntroState"
      and not _cave_off and _team == [9406] and "Shadow Makuhita" in _pools["rock"] and "Shadow Zangoose" in _pools["cave"] and _pools["oasis"]
      and not set(_pflags["rock"]) & set(_pflags["oasis"]) and not set(_pflags["oasis"]) & set(_pflags["cave"]),   # (by snag flag: G5 gave XD its own Makuhita)
      f"13a: Poke Spot farming - the straggler from Part 2 once a spot Shadow is snagged ({_off}, {_none}, {_on}, {_figs}); "
      f"pools {[(k, len(v)) for k, v in _pools.items()]}, his team {_team}")

# ---- G7a (12-13): the fan game's shut doors open - Agate's Poppy Field (a Bellossom stands in for its own flower Pokemon) and
#      the Gym's Charizard cave; Realgam's Fighting Dojo (punch tutor, the three Hitmon) and the move people's house
_TMJ = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))


def _room_by_door(area, came, room):
    t = town(area, came)
    _door = next(tuple(int(v) for v in d.split(",")) for d, n in _TMJ[area]["inside"].items() if n == room)
    _ok = walk_to(t, _door)
    frames(t, 2)
    if _ok and t.room == room:
        pygame.image.save(g.screen, f"{S}/g7a_{area.lower()}_{room}.png")
    return t, _ok and t.room == room


def _talk_to(t, text):
    spot = next((s for s, o in t._people().items() if o.get("text") == text), None)
    if spot is None:
        return False
    t._talk(spot)
    frames(t, 2)
    return True


_g7 = {}
t, _g7["poppy in"] = _room_by_door("AGATE_VILLAGE", "PHENAC_CITY", "poppy")
for _f in ("orre_poppy_bloom", "orre_poppy_seed"):
    story.story_flags.pop(_f, None)
_g7["bellossom"] = _talk_to(t, "BELLOSSOM")
for _ in range(300):   # (its line first, then the battle)
    _b = g.current_state
    if getattr(_b, "opponent_pokemon", None) is not None:
        break
    _box = getattr(_b, "dialogue_box", None)
    if getattr(_b, "npc_active", False):
        _b.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
    elif _box is not None and getattr(_box, "visible", False):
        _box.advance()
    frames(_b)
_g7["boss is Bellossom"] = getattr(getattr(_b, "opponent_pokemon", None), "id", None) == 182
t, _ok = _room_by_door("AGATE_VILLAGE", "PHENAC_CITY", "poppy")
story.story_flags["orre_poppy_bloom"] = True
_s0 = story.inventory.get("MIRACLE_SEED", 0)
_g7["seed after"] = "MIRACLE SEED" in [o.get("text") for o in t._people().values()] and _talk_to(t, "MIRACLE SEED")
_tap_through(t)
_g7["seed got"] = story.inventory.get("MIRACLE_SEED", 0) == _s0 + 1
_g7["way back"] = any(str(v).startswith("OUT:66,7") for v in t.exits.values())
t = town("AGATE_VILLAGE", "PHENAC_CITY")
t._go("gym_2", "")
frames(t, 2)
_mouth = next((k for k, v in t.exits.items() if v == "ROOM:zard_cave"), None)
_g7["cave from the Gym"] = _mouth is not None and walk_to(t, _mouth) and t.room == "zard_cave"
frames(t, 2)
pygame.image.save(g.screen, f"{S}/g7a_agate_village_zard_cave.png")
_g7["charizard"] = "SHINY CHARIZARD" in [o.get("text") for o in t._people().values()]
t, _g7["dojo in"] = _room_by_door("REALGAM_TOWER", "PHENAC_CITY", "dojo")
for _n in ("hitmonlee", "hitmonchan", "hitmontop"):
    story.story_flags.pop(f"orre_dojo_{_n}", None)
for _n in ("HITMONLEE", "HITMONCHAN", "HITMONTOP"):
    _talk_to(t, f"{_n} BALL"); _tap_through(t)
_now = {p_.id for p_ in list(story.player_team) + list(story.pc_pokemon or []) if p_}
_g7["three Hitmon"] = {106, 107, 237} <= _now and not [o for o in t._people().values() if o.get("text", "").endswith(" BALL")]
_dm = next((o for o in t._people().values() if o.get("text") == "DOJO MASTER"), {})
_g7["punch tutor"] = (_dm.get("event") or {}).get("tutor", {}).get("choices", [])[:1] == ["ICE-PUNCH"]
t, _g7["move house in"] = _room_by_door("REALGAM_TOWER", "PHENAC_CITY", "relearner")
_rp = {o.get("text"): o.get("event") or {} for o in t._people().values()}
_g7["move people"] = (_rp.get("Move Deleter", {}).get("quips") == "move_deleter" and _rp.get("Move Maniac's brother", {}).get("quips")
                      == "move_reminder" and _rp.get("Name Rater", {}).get("name_rater") and "Egg Move Tutor" in _rp and "TV" in _rp)
check(all(_g7.values()), f"G7a: the shut doors open - Poppy Field (Bellossom, then its Miracle Seed), the Gym's Charizard cave, "
      f"Realgam's Dojo (punch tutor, the three Hitmon) and the move people's house {_g7}")

# ---- G7b (12-14): the fan game's Kaizo House behind the Battle Frontier's door - six rooms, each trainer at your best
#      level + 1 (doubles, no Bag), a loss starts the run over, the field moves to get across (by the move: Orre has no HMs),
#      Room 6's Dive puzzle, Chaz stepping aside, hidden Lv 100 traps and the Lv 100 Shedinja (src/world/orre_kaizo.py)
from src.world import orre_kaizo as _K
from src.dungeon import core as _core
g.dungeon_routes = True
_g7b = {}
story.story_flags["beat_orre_champion"] = True
_bf = _TMJ["ORRE_BATTLE_FRONTIER"]["floors"]
_g7b["door"] = len(_bf) >= 12 and _bf[0]["links"].get("26,5", [None])[0] == 4 and _bf[10].get("dive") == 11
_mud = next(p_ for p_ in story.player_team if p_)
_ti = _K.team_info(story, 1)
_g7b["scaled"] = set(_ti["levels"]) <= {min(100, _K.top_level(story) + 1), 5} and _ti["double"] and _ti["no_bag"]
for _i in range(1, 7):
    story.story_flags[_K.FLAG % _i] = True
story.story_flags.pop(_K.FLAG % 3, None); story.story_flags[_K.PENDING] = 3
_g7b["loss resets"] = _K.condition(story, "room1") and not any(story.story_flags.get(_K.FLAG % _i) for _i in range(1, 7))
r = route("ORRE_BATTLE_FRONTIER", "REALGAM_TOWER")


def _kz(fi, spot):
    r.run.jump_floor(fi, spot); r._scene_key = None
    r._clear_boulders()
    return r.run.floor


_mv0 = list(_mud.moves)
_mud.moves = ["TACKLE"]
_shut = _kz(5, (10, 4)).tiles[3][10] == _core.WALL and _kz(8, (3, 12)).tiles[8][9] == _core.WALL
_mud.moves = ["CUT", "SURF", "WATERFALL", "DIVE"]
_g7b["field moves"] = _shut and _kz(5, (10, 4)).tiles[3][10] == _core.FLOOR and _kz(8, (3, 12)).tiles[8][9] == _core.SURF
for _i in range(1, 7):
    story.story_flags[_K.FLAG % _i] = True
_kz(10, (8, 10)); frames(r, 30); r.dive_here()
_under = r.run.index
r.run.player = (4, 4); r.surface_here()
_g7b["dive"] = (_under, r.run.index, tuple(r.run.player)) == (11, 10, (4, 4))
r._sync_figures()   # (as after his battle: the figures are placed when the map loads, with Room 6 not yet won)
_g7b["chaz aside"] = not r.run.floor.mover_at(18, 2) and bool(r.run.floor.mover_at(19, 2))
for _n in _K.TRAPS:
    story.story_flags.pop(_K.trap_flag(_n), None)
_kz(5, (16, 11)); frames(r, 20)
r.run.player = (16, 12)
for _ in range(400):
    _b = g.current_state
    if type(_b).__name__ == "WildBattleState":
        break
    _box = getattr(_b, "dialogue_box", None)
    if _box is not None and getattr(_box, "visible", False):
        _box.advance()
    frames(_b)
_g7b["trap"] = getattr(getattr(g.current_state, "opponent_pokemon", None), "id", None) == 377 and g.current_state.opponent_pokemon.level == 100
story.story_flags.pop(_K.PRIZE, None)
_n0 = len([p_ for p_ in list(story.player_team) + list(story.pc_pokemon or []) if p_ and p_.id == 292])
_K._prize(r, {}, [], lambda lines: None)
_g7b["shedinja"] = len([p_ for p_ in list(story.player_team) + list(story.pc_pokemon or []) if p_ and p_.id == 292 and p_.level == 100]) == _n0 + 1
_mud.moves = _mv0
check(all(_g7b.values()), f"G7b: the Kaizo House - its door from the Frontier, trainers at your level + 1 (doubles, no Bag), a loss "
      f"starts it over, field moves by the move, Room 6's Dive, Chaz steps aside, a hidden Regirock, the Shedinja {_g7b}")

# ---- G7c (12-14): the fan game's Shopping Mall - by bike from Orre's towns; its lawn path, then the shop floor: ten shelves
#      as sold there, the Pokemon sellers, the shiny-maker, the Mega Stone man, the tutor (src/world/orre_mall.py)
from src.states.systems.pick_list import PickListState as _PLS
from src.states.systems import PokeMartState as _PMS
_TMJ = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_sp7 = g.loader.area_data["STORY_PROGRESSION"]
_g7c = {}
_g7c["bike in"] = all(any(o.get("target_area") == "ORRE_SHOPPING_MALL" and o.get("door") == "cycle" for o in _sp7[a]["travel_options"])
                      for a in ("OUTSKIRT_STAND", "PHENAC_CITY", "PYRITE_TOWN", "AGATE_VILLAGE", "GATEON_PORT", "REALGAM_TOWER"))
_g7c["bike out"] = {o["target_area"] for o in _sp7["ORRE_SHOPPING_MALL"]["travel_options"]} >= {"OUTSKIRT_STAND", "PHENAC_CITY"}
t = town("ORRE_SHOPPING_MALL", "PHENAC_CITY")
frames(t, 2)
pygame.image.save(g.screen, f"{S}/g7c_mall_lawn.png")
_door = next(tuple(int(v) for v in d.split(",")) for d, n in _TMJ["ORRE_SHOPPING_MALL"]["inside"].items() if n == "mall")
_g7c["in"] = walk_to(t, _door) and t.room == "mall"
frames(t, 2)
pygame.image.save(g.screen, f"{S}/g7c_mall_floor.png")
_who = {o.get("text") for o in t._people().values()}
_g7c["sellers"] = {"Poke Mart", "TM Shop (attacks)", "TM Shop (support)", "Battle Items", "Training Goods", "Gem Shop", "Stone Shop",
                   "Mega Stone Dealer", "Shiny Stylist", "Breeder", "Fossil Collector", "Move Tutor (Mall)"} <= _who


def _til(cond, n=300):
    for _ in range(n):
        st = g.current_state
        if cond(st):
            return st
        box = getattr(st, "dialogue_box", None)
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        elif box is not None and getattr(box, "visible", False):
            box.advance()
        st.update(); st.draw()
    return None


_tms = next(s for s, o in t._people().items() if o.get("text") == "TM Shop (attacks)")
_g7c["across the counter"] = t.grid[_tms[1] + 1][_tms[0]] == "m" and walk_to(t, (_tms[0], _tms[1] + 2))
t.anim = 0
t.step(0, -1)   # (into the counter: talks to the clerk behind it, as in a Mart)
_m = _til(lambda s: isinstance(s, _PMS))
_g7c["tm shelf"] = _m is not None and "TM126" in (_m.stock or []) and len(_m.stock) == 19 and "TM094" not in _m.stock
if _m is not None:
    pygame.image.save(g.screen, f"{S}/g7c_mall_tms.png")
    _m.exit_shop()
_tap_through(t)
story.money = 100000
_n0 = len(story.player_team)
_talk_to(t, "Breeder")
_pl = _til(lambda s: isinstance(s, _PLS))
if _pl is not None:
    pygame.image.save(g.screen, f"{S}/g7c_mall_breeder.png")
    _pl.pick(1)
_new = story.player_team[-1] if len(story.player_team) > _n0 else None
_g7c["bought Bulbasaur"] = (_new is not None and _new.id == 1 and int(_new.level) == 10 and _new.nature == "MODEST"
                            and "LEECH-SEED" in _new.moves and story.money == 97000)
_tap_through(t)
_talk_to(t, "Shiny Stylist")
_pl = _til(lambda s: isinstance(s, _PLS))
if _pl is not None:
    _pl.pick(len(story.player_team) - 1)
_g7c["shiny"] = _new is not None and _new.is_shiny and story.money == 94000
_tap_through(t)
for _k in ("MEGA_RING", "MEGA_BRACELET"):
    story.inventory.pop(_k, None)
_talk_to(t, "Mega Stone Dealer")   # (12-15: no Key Stone yet, so he gives a Mega Ring, free, and once)
_tap_through(t)
_g7c["mega ring"] = story.inventory.get("MEGA_RING", 0) == 1 and story.money == 94000 and not isinstance(g.current_state, _PLS)
_talk_to(t, "Mega Stone Dealer")
_pl = _til(lambda s: isinstance(s, _PLS))
if _pl is not None:
    _pl.pick(len(story.player_team) - 1)   # (the Bulbasaur: no Mega of its own)
_g7c["no mega"] = story.money == 94000 and not any(k.endswith("ITE") for k, q in story.inventory.items() if q and k == "VENUSAURITE")
_tap_through(t)
_new.id = 3
_talk_to(t, "Mega Stone Dealer")
_pl = _til(lambda s: isinstance(s, _PLS))
if _pl is not None:
    _pl.pick(len(story.player_team) - 1)
_pl = _til(lambda s: isinstance(s, _PLS) and any(v == "VENUSAURITE" for _l, v in s.choices))
if _pl is not None:
    _pl.pick("VENUSAURITE")
_g7c["venusaurite"] = story.inventory.get("VENUSAURITE", 0) == 1 and story.money == 44000
_tap_through(t)
_mt = next((o for o in t._people().values() if o.get("text") == "Move Tutor (Mall)"), {})
_g7c["tutor"] = (_mt.get("event") or {}).get("tutor", {}).get("choices", [])[:3] == ["GRASS-PLEDGE", "FIRE-PLEDGE", "WATER-PLEDGE"]
check(all(_g7c.values()), f"G7c: the Shopping Mall - by bike from six towns; its path, the shop floor, the shelves, a starter "
      f"for $3,000, the shiny-maker, the Mega Stone man (none for a Bulbasaur), the tutor {_g7c}")

# ---- G7d (12-14): the Battle Tower's three arenas, the fan game's own rooms - a desk takes you in (its entry rule first), the
#      challenger across the floor battles you (the streak, src/world/frontier.py), the referee by the door takes you back out
from src.world import frontier as _fr
g.dungeon_routes = True
story.story_flags["beat_orre_champion"] = True
_g7d = {}
r = route("ORRE_BATTLE_FRONTIER", "REALGAM_TOWER")


def _fig(text):
    return next((m for m in r.run.floor.movers if m.kind == "figure" and m.payload.get("text") == text), None)


def _use(text, n=200, stop=None):
    m = _fig(text)
    if m is None:
        return False
    r._use_figure(m)
    for _ in range(n):
        st = g.current_state
        if stop and stop(st):
            return True
        box = getattr(st, "dialogue_box", None)
        if box is not None and getattr(box, "visible", False):
            box.advance()
        st.update(); st.draw()
    return True


for _fac, _name, _fl, _back in (("otower", "ENDLESS", 12, (18, 4)), ("olc", "LITTLE CUP", 13, (25, 4)), ("otower2", "2-ON-2", 14, (11, 4))):
    r.run.jump_floor(3, _back); r._scene_key = None
    _team0 = list(story.player_team)
    if _fac == "otower2":   # (the 2-on-2 takes exactly two: with one, the desk says so and you stay)
        story.player_team = [p_ for p_ in _team0 if p_][:1]
        _use(f"{_name} CHALLENGE", 60)
        _g7d["2-on-2 rule"] = r.run.index == 3
        story.player_team = [mk(258), mk(260)]
    if _fac == "olc":
        story.player_team = [mk(_pid) for _pid in sorted(_fr.lc_pool(g))[:3]]   # (exactly three, Lv 5, unevolved)
        for _p in story.player_team:
            _p.level = 5
    _use(f"{_name} CHALLENGE", 60)
    _g7d[f"{_name} in"] = (r.run.index, tuple(r.run.player)) == (_fl, (3, 6))
    frames(r, 2)
    pygame.image.save(g.screen, f"{S}/g7d_arena_{_fl}.png")
    _use(f"{_name} CHALLENGER", 400, stop=lambda st: "Battle" in type(st).__name__)
    _g7d[f"{_name} battle"] = "Battle" in type(g.current_state).__name__ and getattr(g.current_state, "frontier", None) == _fac
    g.change_state(r)
    _use(f"ARENA REFEREE ({_name})", 60)
    _g7d[f"{_name} out"] = (r.run.index, tuple(r.run.player)) == (3, _back)
    story.player_team = _team0
check(all(_g7d.values()), f"G7d: the Battle Tower's arenas - each desk takes you in (the 2-on-2's rule first), the challenger "
      f"battles you there, the referee takes you back to the desk {_g7d}")

# ---- Safari S1 (12-14): the fan game's Safari Zone - by bike from six towns; the gate's desk (all eight badges first, $500 a
#      game or $2,000 once for the Gold Pass) takes you into Area 1, its own wild Pokemon on the shared Safari screen; the
#      Safari Shop's sellers; out of Area 1 you're back in front of the desk (src/world/orre_safari.py)
from src.states.systems.pick_list import PickListState as _PLS1
from src.world import orre_safari as _osf
_sps = g.loader.area_data["STORY_PROGRESSION"]
_s1 = {}
_s1["bike in"] = all(any(o.get("target_area") == "ORRE_SAFARI_GATE" and o.get("door") == "cycle" for o in _sps[a]["travel_options"])
                     for a in ("OUTSKIRT_STAND", "PHENAC_CITY", "PYRITE_TOWN", "AGATE_VILLAGE", "GATEON_PORT", "REALGAM_TOWER"))
g.dungeon_routes = True
_badges0 = dict(story.badges)
story.badges = dict(story.badges, ORRE=[])
story.story_flags.pop(_osf.GOLD, None)
story.money = 10000
t = town("ORRE_SAFARI_GATE", "PHENAC_CITY")
frames(t, 2)
pygame.image.save(g.screen, f"{S}/s1_safari_stop.png")
_TMJ1 = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_gd = next(tuple(int(v) for v in d.split(",")) for d, n in _TMJ1["ORRE_SAFARI_GATE"]["inside"].items() if n == "gate")
_s1["into gate"] = walk_to(t, _gd) and t.room == "gate"
frames(t, 2)
pygame.image.save(g.screen, f"{S}/s1_safari_gate.png")


def _til1(cond, n=400):
    for _ in range(n):
        st = g.current_state
        if cond(st):
            return st
        box = getattr(st, "dialogue_box", None)
        if getattr(st, "npc_active", False):
            st.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(640, 600))])
        elif box is not None and getattr(box, "visible", False):
            box.advance()
        st.update(); st.draw()
    return None


def _desk_spot(t):
    return next(s for s, o in t._people().items() if o.get("text") == "Safari Desk")


_dk = _desk_spot(t)
_s1["desk reached"] = t.grid[_dk[1]][_dk[0] - 1] == "m" and walk_to(t, (_dk[0] - 2, _dk[1]))   # (across its counter)
_talk_to(t, "Safari Desk")
_s1["no badges, no entry"] = _til1(lambda s: isinstance(s, _PLS1), 200) is None and story.money == 10000 and g.current_state is t
_tap_through(t)
story.badges = dict(story.badges, ORRE=["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON", "KEY_LAIR", "REALGAM", "CITADARK"])
_at_desk = tuple(t.player)
_talk_to(t, "Safari Desk")
_pl = _til1(lambda s: isinstance(s, _PLS1))
if _pl is not None:
    pygame.image.save(g.screen, f"{S}/s1_safari_desk.png")
    _pl.pick("game")
d = _til1(lambda s: getattr(s, "area_key", None) == "ORRE_SAFARI_ZONE" and hasattr(s, "run"))
_s1["paid $500, in"] = d is not None and story.money == 9500 and (d.run.index, tuple(d.run.player)) == (0, (25, 27))
if d is not None:
    frames(d, 3)
    _til1(lambda s: s is d and not d.dialogue_box.visible, 60)
    pygame.image.save(g.screen, f"{S}/s1_safari_area1.png")
    _s1["30 balls, 500 steps, the screen"] = d.safari is not None and d.safari["balls"] == 30 and d._safari_screen()
    _ids = set(_osf.AREAS[1][1])
    _wild = [m for m in d.run.floor.movers if m.kind == "wild"]
    _s1["area 1's own"] = bool(_wild) and all(int(m.payload.id) in _ids for m in _wild)
    if _wild:
        d._safari_meet(_wild[0])
        _s1["safari screen"] = "Safari" in type(g.current_state).__name__
        frames(g.current_state, 30)
        pygame.image.save(g.screen, f"{S}/s1_safari_meet.png")
        g.change_state(d)
    # the shop
    d.run.jump_floor(1, (6, 9)); d._scene_key = None
    frames(d, 2)
    pygame.image.save(g.screen, f"{S}/s1_safari_shop.png")
    _figs = {(m.payload or {}).get("text") for m in d.run.floor.movers if isinstance(m.payload, dict)}
    _s1["shop people"] = {"SAFARI BALL SHOP", "BABY SELLER", "SMEARGLE SELLER"} <= _figs
    _s1["shop clear"] = not d.run.floor.items
    from src.states.systems import PokeMartState as _PMS1
    d._use_figure(next(m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "SAFARI BALL SHOP"))
    _bm = _til1(lambda s: isinstance(s, _PMS1))
    _s1["ball shop"] = _bm is not None and "MOON_BALL" in _bm._stock_items() and _bm._price("MASTER_BALL") == 5000 and _bm._price("FAST_BALL") == 300
    if _bm is not None:
        pygame.image.save(g.screen, f"{S}/s1_safari_balls.png")
        _bm.exit_shop()
    _til1(lambda s: s is d and not d.dialogue_box.visible, 200)
    _n1 = len(story.player_team) + len(story.pc_pokemon)
    _bs = next(m for m in d.run.floor.movers if m.kind == "figure" and m.payload.get("text") == "BABY SELLER")
    d._use_figure(_bs)
    _pl = _til1(lambda s: isinstance(s, _PLS1))
    if _pl is not None:
        _pl.pick(175)
    _til1(lambda s: s is d and not d.dialogue_box.visible, 200)
    _tog = next((p for p in list(story.player_team) + list(story.pc_pokemon) if p and p.id == 175), None)
    _s1["Togepi for $3,000"] = _tog is not None and int(_tog.level) == 5 and story.money == 6500 and all(v == 31 for v in _tog.ivs.values())
    d.run.jump_floor(0, (25, 27)); d._scene_key = None
    d._leave("ORRE_SAFARI_GATE")
    t2 = _til1(lambda s: getattr(s, "area_key", None) == "ORRE_SAFARI_GATE" and hasattr(s, "room"))
    _s1["out to the desk"] = t2 is not None and t2.room == "gate" and tuple(t2.player) == _at_desk
    # the Gold Pass: $2,000 once, then in free
    if t2 is not None:
        _tap_through(t2)
        _talk_to(t2, "Safari Desk")
        _pl = _til1(lambda s: isinstance(s, _PLS1))
        if _pl is not None:
            _pl.pick("gold")
        d = _til1(lambda s: getattr(s, "area_key", None) == "ORRE_SAFARI_ZONE" and hasattr(s, "run"))
        _s1["gold pass"] = d is not None and story.money == 4500 and story.story_flags.get(_osf.GOLD)
        if d is not None:
            d._leave("ORRE_SAFARI_GATE")
            t3 = _til1(lambda s: getattr(s, "area_key", None) == "ORRE_SAFARI_GATE" and hasattr(s, "room"))
            _tap_through(t3)
            _talk_to(t3, "Safari Desk")
            d = _til1(lambda s: getattr(s, "area_key", None) == "ORRE_SAFARI_ZONE" and hasattr(s, "run") or isinstance(s, _PLS1))
            _s1["gold: in free"] = d is not None and not isinstance(d, _PLS1) and story.money == 4500
story.badges = _badges0
story.story_flags.pop(_osf.GOLD, None)
check(all(_s1.values()) and len(_s1) == 15, f"Safari S1: the Safari Zone - by bike, the desk (eight badges, $500 or the Gold Pass), "
      f"Area 1's own Pokemon on the Safari screen, the shop's Togepi, out to the desk {_s1}")

# ---- Safari S2 (12-14): Areas 2 and 3 beside Area 1, edge to edge; Area 3's lake on the fisherman's Wailmer, its own Water
#      Pokemon; the Magikarp Shop's one shiny Magikarp; the Pokemon Ruin's four floors, each with its own Pokemon, Jirachi on
#      top; the Mega Stones lying in Areas 2 and 3; every area's warp tile back to the gate
_s2 = {}
_badges0 = dict(story.badges)
story.badges = dict(story.badges, ORRE=["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON", "KEY_LAIR", "REALGAM", "CITADARK"])
story.story_flags.pop(_osf.LENT_SURF, None)
story.story_flags.pop(_osf.MAGIKARP_SOLD, None)
story.story_flags.pop("orre_safari_jirachi_done", None)
story.story_flags.pop("orre_safari_pinsirite", None)
story.inventory.pop("PINSIRITE", None)
_team0 = list(story.player_team)
story.player_team = [mk(258)]   # (no Pokemon of yours that knows Surf)
story.player_team[0].moves = ["TACKLE"]
story.money = 20000
g.arrive_floor = (_osf.ZONE, 0, [25, 27])
story.current_area_key, story.last_area_key = _osf.ZONE, "ORRE_SAFARI_GATE"
d = _PS(g); g.change_state(d); frames(d, 3)
_til1(lambda s: s is d and not d.dialogue_box.visible, 80)


def _go(dx, dy, n=40):
    d.anim = 0
    d.step(dx, dy)
    for _ in range(n):
        frames(d)
        if not getattr(d, "anim", 0) and not d.dialogue_box.visible:
            break
    _til1(lambda s: s is d and not d.dialogue_box.visible, 60)


def _at(fl, spot):
    d.run.jump_floor(fl, spot); d._scene_key = None
    d.walk_goal = d.sliding = None
    frames(d, 2)


_at(0, (1, 17)); _go(-1, 0)
_s2["west to Area 2"] = d.run.index == 2
frames(d, 2)
pygame.image.save(g.screen, f"{S}/s2_area2.png")
_a2w = {m.payload.id for m in d.run.floor.movers if m.kind == "wild"}
_s2["area 2's own"] = bool(_a2w) and _a2w <= set(_osf.AREAS[2][1])
_ae = max(int(k.split(",")[0]) for k in _json.load(open("assets/data/town_maps.json", encoding="utf-8"))["ORRE_SAFARI_ZONE"]["floors"][2]["links"])
_at(2, (_ae - 1, 17)); _go(1, 0)
_s2["back east to Area 1"] = d.run.index == 0
_at(0, (49, 17)); _go(1, 0)
_s2["east to Area 3"] = d.run.index == 3
frames(d, 2)
pygame.image.save(g.screen, f"{S}/s2_area3.png")
_s2["no surf yet"] = not d._can_surf()
_fm = next(m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "WAILMER FISHERMAN")
d._use_figure(_fm)
_til1(lambda s: s is d and not d.dialogue_box.visible, 200)
_s2["wailmer lends a ride"] = d._can_surf()
_tm2 = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))["ORRE_SAFARI_ZONE"]["floors"]
_s2["the lake is water"] = sum(r.count("o") for r in _tm2[3]["art"]) == 540
_tbl3 = (_tm2[3].get("wild_tables") or {}).get("ALL", {})
_s2["area 3: water only"] = set(_tbl3) == {"surf"} and {r[0] for r in _tbl3["surf"]} == set(_osf.AREAS[3][1])
_s2["warp tiles to the gate"] = all("v" in "".join(_tm2[i]["art"]) for i in (0, 2, 3, 5, 6, 7, 8))
# the Magikarp Shop: one shiny Magikarp
_at(4, (6, 9))
_ms = next(m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "MAGIKARP SELLER")
d._use_figure(_ms)
_pl = _til1(lambda s: isinstance(s, _PLS1))
if _pl is not None:
    _pl.pick(129)
_til1(lambda s: s is d and not d.dialogue_box.visible, 200)
_kp = next((p for p in list(story.player_team) + list(story.pc_pokemon) if p and p.id == 129), None)
_s2["shiny Magikarp, once"] = (_kp is not None and _kp.is_shiny and "SACRED-FIRE" in _kp.moves and story.money == 17000
                              and story.story_flags.get(_osf.MAGIKARP_SOLD))
d._use_figure(_ms)
_s2["only one"] = _til1(lambda s: isinstance(s, _PLS1), 120) is None and story.money == 17000
_til1(lambda s: s is d and not d.dialogue_box.visible, 200)
# Area 2's Pinsirite
_at(2, (6, 22))
_pn = next((m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "PINSIRITE"), None)
if _pn is not None:
    d._use_figure(_pn)
    _til1(lambda s: s is d and not d.dialogue_box.visible, 200)
_s2["pinsirite"] = story.inventory.get("PINSIRITE", 0) == 1
# the Ruin: in by its door, its floors' own Pokemon, Jirachi on top
_rd = next((tuple(int(v) for v in k.split(",")), t) for k, t in _tm2[2]["links"].items() if t[0] == 5)
_at(2, (_rd[0][0], _rd[0][1] + 1)); _go(0, -1)
_s2["into the Ruin"] = d.run.index == 5
frames(d, 2)
pygame.image.save(g.screen, f"{S}/s2_ruin.png")
_ok = True
for _fi, _key in ((5, "ruin1"), (6, "ruin2"), (7, "ruin3"), (8, "ruinb1")):
    _tb = (_tm2[_fi].get("wild_tables") or {}).get("ALL", {}).get("grass", [])
    _ok = _ok and {r[0] for r in _tb} == set(_osf.AREAS[_key][1])
_s2["ruin floors' own"] = _ok
_at(7, (6, 5))
frames(d, 2)
pygame.image.save(g.screen, f"{S}/s2_jirachi.png")
_jr = next((m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "JIRACHI"), None)
if _jr is not None:
    d._use_figure(_jr)
_s2["jirachi battle"] = _til1(lambda s: "Battle" in type(s).__name__, 300) is not None
g.change_state(d)
story.player_team = _team0
story.badges = _badges0
story.story_flags.pop(_osf.LENT_SURF, None)
check(all(_s2.values()) and len(_s2) == 15, f"Safari S2: Areas 2 and 3 edge to edge with Area 1, the lake on the Wailmer, "
      f"the Magikarp Shop's one shiny Magikarp, the Pinsirite, the Ruin's floors and Jirachi, warp tiles to the gate {_s2}")

# ---- Safari S3 (12-14): the caves off Area 3 - Seafoam Cave (Articuno), the Ice Cave (Regice), the Rock Cave's three floors
#      (Regirock, Aerodactyl, Registeel); each cave's own Pokemon, its items, its warp tile to the gate; the Ice Cave's basement
#      stays shut (Sami's made-up forms)
_s3 = {}
_badges0 = dict(story.badges)
story.badges = dict(story.badges, ORRE=["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON", "KEY_LAIR", "REALGAM", "CITADARK"])
for _f in ("articuno", "regice", "regirock", "aerodactyl", "registeel", "kings_rock", "steelixite", "aggronite", "metagrossite"):
    story.story_flags.pop(f"orre_safari_{_f}" + ("_done" if _f in ("articuno", "regice", "regirock", "aerodactyl", "registeel") else ""), None)
for _it in ("KINGS_ROCK", "STEELIXITE", "AGGRONITE", "METAGROSSITE"):
    story.inventory.pop(_it, None)
g.arrive_floor = (_osf.ZONE, 3, [25, 5])
story.current_area_key, story.last_area_key = _osf.ZONE, "ORRE_SAFARI_GATE"
d = _PS(g); g.change_state(d); frames(d, 3)
_til1(lambda s: s is d and not d.dialogue_box.visible, 80)
_tm3 = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))["ORRE_SAFARI_ZONE"]["floors"]


def _door(fl, to):   # (the tile on floor fl that leads to floor `to`, and the one below it to step up from)
    k = next(k for k, t in _tm3[fl]["links"].items() if t[0] == to)
    return tuple(int(v) for v in k.split(","))


def _into(fl, to, step=(0, -1)):
    x, y = _door(fl, to)
    _at(fl, (x - step[0], y - step[1])); _go(*step)
    return d.run.index == to


_s3["into Seafoam Cave"] = _into(3, 9)
frames(d, 2)
pygame.image.save(g.screen, f"{S}/s3_seafoam.png")
_s3["back out to Area 3"] = _into(9, 3, (0, 1))
_s3["into the Ice Cave"] = _into(3, 10)
_s3["ice basement shut"] = not any(t[0] not in (3,) for t in _tm3[10]["links"].values())
_s3["into the Rock Cave"] = _into(3, 11, (1, 0))
_s3["up to 2F"] = _into(11, 12, (1, 0)) or d.run.index == 12
_ok = True
for _fi, _key in ((9, "seafoam"), (10, "ice"), (11, "rock1"), (12, "rock2"), (13, "rockb1")):
    _tb = (_tm3[_fi].get("wild_tables") or {}).get("ALL", {}).get("grass", [])
    _ok = _ok and {r[0] for r in _tb} == set(_osf.AREAS[_key][1]) and 0 not in {r[0] for r in _tb}
_s3["caves' own Pokemon"] = _ok
_s3["warp tiles to the gate"] = all("v" in "".join(_tm3[i]["art"]) for i in range(9, 14))
# the items
_got = {}
for _fi, _txt, _it, _n in ((9, "KING'S ROCK", "KINGS_ROCK", 6), (11, "STEELIXITE", "STEELIXITE", 1), (13, "AGGRONITE", "AGGRONITE", 1),
                           (13, "METAGROSSITE", "METAGROSSITE", 1)):
    _at(_fi, (10, 10))
    _ib = next((m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == _txt), None)
    if _ib is not None:
        d._use_figure(_ib)
        _til1(lambda s: s is d and not d.dialogue_box.visible, 200)
    _got[_it] = story.inventory.get(_it, 0) == _n
_s3["items"] = all(_got.values())
# the five legendaries: each one's battle
_bt = {}
for _fi, _txt in ((9, "ARTICUNO"), (10, "REGICE"), (11, "REGIROCK"), (12, "AERODACTYL"), (13, "REGISTEEL")):
    _at(_fi, (10, 10))
    if _txt == "REGIROCK":
        pygame.image.save(g.screen, f"{S}/s3_regirock.png")
    _lg = next((m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == _txt), None)
    if _lg is not None:
        d._use_figure(_lg)
    _b = _til1(lambda s: "Battle" in type(s).__name__, 300)
    _bt[_txt] = _b is not None and any(getattr(p, "id", None) == {"ARTICUNO": 144, "REGICE": 378, "REGIROCK": 377,
                                                                  "AERODACTYL": 142, "REGISTEEL": 379}[_txt]
                                       for p in (getattr(_b, "opponent_team", None) or []))
    g.change_state(d); frames(d, 2)
_s3["legendary battles"] = all(_bt.values())
story.badges = _badges0
check(all(_s3.values()) and len(_s3) == 10, f"Safari S3: the caves off Area 3 - in and out, each one's own Pokemon, the King's "
      f"Rocks and Mega Stones, Articuno, Regice, Regirock, Aerodactyl and Registeel, warp tiles to the gate {_s3} {_got} {_bt}")

# ---- Safari S4 (12-14): Areas 4-7 north of Areas 1 and 2, edge to edge; the Safari House (its Pokemon seller, its evolution
#      items, the trade helper's Linking Cord); the Lava Cave's Moltres; the Factory's Zapdos and Regieleki; Area 7's Latias,
#      Latios, Regidrago and two Sudowoodo; the Mega Stones; each area's own Pokemon; warp tiles to the gate
_s4 = {}
_badges0 = dict(story.badges)
story.badges = dict(story.badges, ORRE=["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON", "KEY_LAIR", "REALGAM", "CITADARK"])
for _f in ("moltres", "zapdos", "regieleki", "latias", "latios", "regidrago", "sudowoodo_1", "sudowoodo_2"):
    story.story_flags.pop(f"orre_safari_{_f}_done", None)
for _it in ("SCEPTILITE", "CAMERUPTITE", "LATIASITE", "LATIOSITE", "LINKING_CORD"):
    story.inventory.pop(_it, None)
    story.story_flags.pop(f"orre_safari_{_it.lower()}", None)
story.money = 20000
_tm4 = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))["ORRE_SAFARI_ZONE"]["floors"]
g.arrive_floor = (_osf.ZONE, 0, [25, 2])
story.current_area_key, story.last_area_key = _osf.ZONE, "ORRE_SAFARI_GATE"
d = _PS(g); g.change_state(d); frames(d, 3)
_til1(lambda s: s is d and not d.dialogue_box.visible, 80)


def _north(fl, to):   # (step north off floor fl's top edge, where it joins floor `to`)
    k = next(k for k, t in _tm4[fl]["links"].items() if t[0] == to and k.endswith(",0"))
    x = int(k.split(",")[0])
    _at(fl, (x, 1)); _go(0, -1)
    return d.run.index == to


def _south(fl, to):
    k = next(k for k, t in _tm4[fl]["links"].items() if t[0] == to and int(k.split(",")[1]) == len(_tm4[fl]["art"]) - 1)
    x, y = (int(v) for v in k.split(","))
    _at(fl, (x, y - 1)); _go(0, 1)
    return d.run.index == to


_s4["area 1 north to Area 5"] = _north(0, 16)
frames(d, 2)
pygame.image.save(g.screen, f"{S}/s4_area5.png")
_s4["area 5 back south"] = _south(16, 0)
_s4["area 5 north to Area 7"] = _north(16, 20)
_s4["area 2 north to Area 4"] = _north(2, 14)
_s4["area 4 north to Area 6"] = _north(14, 18)
_s4["area 6 back south"] = _south(18, 14)
_ok = True
for _fi, _key in ((14, 4), (16, 5), (17, "lava"), (18, 6), (19, "factory"), (20, 7)):
    _tb = (_tm4[_fi].get("wild_tables") or {}).get("ALL", {}).get("grass", [])
    _ok = _ok and {r[0] for r in _tb} == set(_osf.AREAS[_key][1]) and None not in {r[0] for r in _tb}
_s4["areas' own Pokemon"] = _ok
_s4["warp tiles to the gate"] = all("v" in "".join(_tm4[i]["art"]) for i in (14, 16, 17, 18, 19, 20))
# the Safari House, through Area 4's door
_hd = next(tuple(int(v) for v in k.split(",")) for k, t in _tm4[14]["links"].items() if t[0] == 15)
_at(14, (_hd[0], _hd[1] + 1)); _go(0, -1)
_s4["into the Safari House"] = d.run.index == 15
frames(d, 2)
pygame.image.save(g.screen, f"{S}/s4_house.png")
_hs = next(m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "HOUSE SELLER")
d._use_figure(_hs)
_pl = _til1(lambda s: isinstance(s, _PLS1))
if _pl is not None:
    _pl.pick(461)
_til1(lambda s: s is d and not d.dialogue_box.visible, 200)
_s4["Weavile for $3,000"] = story.money == 17000 and any(p and p.id == 461 for p in list(story.player_team) + list(story.pc_pokemon))
from src.states.systems import PokeMartState as _PMS4
d._use_figure(next(m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "EVOLUTION SHOP"))
_em = _til1(lambda s: isinstance(s, _PMS4))
_s4["evolution items"] = _em is not None and {"REAPER_CLOTH", "PROTECTOR", "BLACK_AUGURITE"} <= set(_em._stock_items()) and _em._price("MAGMARIZER") == 2000
g.change_state(d); frames(d, 2)
_th = next(m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "TRADE HELPER")
d._use_figure(_th)
_til1(lambda s: s is d and not d.dialogue_box.visible, 200)
_s4["linking cord"] = story.inventory.get("LINKING_CORD", 0) == 1
d._use_figure(_th)
_til1(lambda s: s is d and not d.dialogue_box.visible, 200)
_s4["only one at a time"] = story.inventory.get("LINKING_CORD", 0) == 1
# the Mega Stones
_got4 = {}
for _fi, _it in ((14, "SCEPTILITE"), (17, "CAMERUPTITE"), (20, "LATIASITE"), (20, "LATIOSITE")):
    _at(_fi, (10, 10))
    _ib = next((m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == _it), None)
    if _ib is not None:
        d._use_figure(_ib)
        _til1(lambda s: s is d and not d.dialogue_box.visible, 200)
    _got4[_it] = story.inventory.get(_it, 0) == 1
_s4["mega stones"] = all(_got4.values())
# the battles
_bt4 = {}
for _fi, _txt, _pid in ((17, "MOLTRES", 146), (19, "ZAPDOS", 145), (19, "REGIELEKI", 894), (20, "LATIAS", 380), (20, "LATIOS", 381),
                        (20, "REGIDRAGO", 895), (20, "SUDOWOODO", 185), (20, "OTHER SUDOWOODO", 185)):
    _at(_fi, (10, 10))
    if _txt == "ZAPDOS":
        pygame.image.save(g.screen, f"{S}/s4_factory.png")
    if _txt == "LATIAS":
        _at(_fi, (23, 15)); frames(d, 2)
        pygame.image.save(g.screen, f"{S}/s4_area7.png")
    _lg = next((m for m in d.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == _txt), None)
    if _lg is not None:
        d._use_figure(_lg)
    _b = _til1(lambda s: "Battle" in type(s).__name__, 300)
    _bt4[_txt] = _b is not None and any(getattr(p, "id", None) == _pid for p in (getattr(_b, "opponent_team", None) or []))
    g.change_state(d); frames(d, 2)
_s4["legendary battles"] = all(_bt4.values())
story.badges = _badges0
check(all(_s4.values()) and len(_s4) == 15, f"Safari S4: Areas 4-7 edge to edge, the Safari House's seller, evolution items "
      f"and Linking Cord, the Mega Stones, Moltres, Zapdos, Regieleki, Latias, Latios, Regidrago and the Sudowoodo, warp "
      f"tiles to the gate {_s4} {_got4} {_bt4}")

# ---- P1 (12-14): Pyrite's stronger teams after Dakim - the Pyrite Building's and Pyrite Cave's trainers stand on their own
#      spots with their first teams; once Dakim is beaten at Mt. Battle, the disc's stronger set stands there instead
_p1 = {}
_dk0 = story.story_flags.get("orre_dakim_mt_battle")
_P1A = g.loader.area_data["STORY_PROGRESSION"]


def _pyrite(area, fl, after):
    if after:
        story.story_flags["orre_dakim_mt_battle"] = True
    else:
        story.story_flags.pop("orre_dakim_mt_battle", None)
    for _i in range(len(_P1A[area]["trainer_pool"])):
        story.defeated_trainers.get(area, set()).discard(_i)
    g.arrive_floor = None
    story.current_area_key = area
    dd = _PS(g); g.change_state(dd); frames(dd, 3)
    _til1(lambda s: s is dd and not dd.dialogue_box.visible, 80)
    dd.run.jump_floor(fl, dd.run.floor.start); frames(dd, 2)
    return dd, {(m.payload[1] or {}).get("name"): (m.payload[1] or {}) for m in dd.run.floor.movers if m.kind == "trainer"}


for _area, _fl, _who in (("PYRITE_BUILDING", 1, "Chaser Kai"), ("PYRITE_CAVE", 0, "Rider Twan")):
    _d0, _before = _pyrite(_area, _fl, False)
    _d1, _after = _pyrite(_area, _fl, True)
    _b, _a = _before.get(_who) or {}, _after.get(_who) or {}
    _p1[f"{_area}: same people"] = set(_before) == set(_after) and len(_before) >= 3
    _p1[f"{_area}: {_who} stronger"] = (bool(_b) and bool(_a) and max(_a.get("levels", [0])) > max(_b.get("levels", [99]))
                                        and "orre_dakim_mt_battle" in (_a.get("when_flags") or []))
    _p1[f"{_area}: every one stronger"] = all(max((_after.get(n) or {}).get("levels", [0])) >= max((_before.get(n) or {}).get("levels", [99]))
                                             for n in _before)
pygame.image.save(g.screen, f"{S}/p1_cave_after.png")
_p1["no Shadow in the stronger sets"] = all(p < 9000 for t in _P1A["PYRITE_CAVE"]["trainer_pool"] + _P1A["PYRITE_BUILDING"]["trainer_pool"]
                                            if "orre_dakim_mt_battle" in (t.get("when_flags") or []) for p in t["team"])
if _dk0:
    story.story_flags["orre_dakim_mt_battle"] = _dk0
else:
    story.story_flags.pop("orre_dakim_mt_battle", None)
g.change_state(d)
check(all(_p1.values()) and len(_p1) == 7, f"P1: Pyrite's stronger teams after Dakim - the Building's and Cave's trainers, same "
      f"spots, the disc's second sets {_p1}")

# ---- W1 (12-14): the Poke Spots' wild Pokemon at XD's own levels (Jordan: "XD's own") - each snack visitor at its band
from src.world import poke_snacks as _psn
_W1 = {"ORRE_POKE_SPOTS": {27: (10, 23), 207: (10, 20), 328: (10, 20)},
       "OASIS_POKE_SPOT": {187: (10, 20), 231: (10, 20), 283: (10, 20)},
       "CAVE_POKE_SPOT": {41: (10, 21), 304: (10, 21), 194: (10, 21)}}
_w1 = {}
for _spot, _bands in _W1.items():
    for _pid, (_lo, _hi) in _bands.items():
        _lv = set()
        for _ in range(60):
            _psn.trays(story)[_spot]["visitor"] = {"id": _pid, "kind": "wild"}
            _m = _psn.visitor_mon(g, _spot)
            _lv.add(_m.level if _m is not None and _m.id == _pid else -1)
        _w1[f"{_spot} {_pid}"] = (min(_lv), max(_lv))
    _psn.trays(story)[_spot]["visitor"] = None
_bad = {k: v for k, v in _w1.items() if not (_W1[k.split()[0]][int(k.split()[1])][0] <= v[0] and
                                              v[1] <= _W1[k.split()[0]][int(k.split()[1])][1] and v[1] - v[0] >= 5)}
check(not _bad and len(_w1) == 9, f"W1: the Poke Spots' snack visitors at XD's own levels (Rock 10-23 / 10-20, Oasis 10-20, "
      f"Cave 10-21) {_bad or _w1}")

# ---- AG (12-14, Jordan: "consistent progressive leveling" - Colosseum's after-game opens after Greevil, Lv 48-55): Nett's
#      tip (col_post_nett) and Fein wait for Greevil, not Part 2; the chain's battles sit between Part 2 and the League
import sys as _sys
_sys.path.insert(0, "dev/builders/town_maps")
import orre_levels as _OL
from src.world import col_post as _cp
_SPa = g.loader.area_data["STORY_PROGRESSION"]
_tip = [st for a in _SPa.values() if isinstance(a, dict) for o in a.get("route_menu") or [] + (a.get("explore_options") or [])
        if isinstance(o.get("event"), dict) for st in o["event"].get("stages") or [] if st.get("flag") == "col_post_nett"]
_fl0 = dict(story.story_flags)
_pool0 = _cp._col_pool
_cp._col_pool = lambda _g: []   # (every Colosseum Shadow snagged: only Greevil decides)
story.story_flags = {"orre_part2": True}
_f1 = _cp.fein_due(g)
story.story_flags = {"orre_part2": True, "xd_greevil_beaten": True}
_f2 = _cp.fein_due(g)
story.story_flags = _fl0
_cp._col_pool = _pool0
_agl = []
_TMa = __import__("json").load(open("assets/data/town_maps.json", encoding="utf-8"))
for _src in (_SPa, _TMa):
    for _a, _v in _src.items():
        if not (isinstance(_SPa.get(_a), dict) and _SPa[_a].get("region") == "ORRE"):
            continue
        for _b, _g, _w in _OL.battles(_v, _a):
            if _OL.group(_a, _g, _w) == "ag":
                _agl += _b.get("levels") or [_b.get("level")]
check(len(_tip) == 1 and "xd_greevil_beaten" in _tip[0].get("requires", []) and "orre_part2" not in _tip[0].get("requires", [])
      and _f1 is False and _f2 is True and _agl and 45 <= min(_agl) and max(_agl) <= 55 and len(_agl) > 300,
      f"AG: Colosseum's after-game opens after Greevil - Nett's tip and Fein wait for him; {len(_agl)} Pokemon at Lv "
      f"{min(_agl) if _agl else '?'}-{max(_agl) if _agl else '?'} (Part 2 tops at 48, the Elite Four 54-60)")

# ---- Under Water (12-14): the fan game's map 29 under Safari Area 6's deep pool - surf onto it, Dive, the seabed's five
#      hidden Rare Candies (once), Surface back up; nothing wild down there; the fan's ball-form Electrode left out
from src.world import orre_safari as _osu
_uw = {}
_b0u = dict(story.badges)
story.badges = dict(story.badges, ORRE=["PHENAC", "PYRITE", "AGATE", "SNAGEM", "GATEON", "KEY_LAIR", "REALGAM", "CITADARK"])
story.story_flags["surf_lent_" + _osu.ZONE] = True   # (Area 3's fisherman's Wailmer)
story.story_flags.pop("orre_safari_seabed_candies", None)
_rc0 = story.inventory.get("RARE_CANDY", 0)
_lead = next(p_ for p_ in story.player_team if p_)
_mv0u = list(_lead.moves)
_lead.moves = ["SURF", "DIVE"]
g.dungeon_routes = True
g.walk_towns = True
g.arrive_floor = (_osu.ZONE, 0, [25, 2])
story.current_area_key, story.last_area_key = _osu.ZONE, "ORRE_SAFARI_GATE"
du = _PS(g); g.change_state(du); frames(du, 3)
_til1(lambda s: s is du and not du.dialogue_box.visible, 80)


def _goU(dx, dy, n=40):
    du.anim = 0
    du.step(dx, dy)
    for _ in range(n):
        frames(du)
        if not getattr(du, "anim", 0) and not du.dialogue_box.visible:
            break
    _til1(lambda s: s is du and not du.dialogue_box.visible, 60)


_UWT = _json.load(open("assets/data/town_maps.json", encoding="utf-8"))["ORRE_SAFARI_ZONE"]
_lk = (_UWT["floors"][18].get("dive_links") or [{}])[0]
_up, _dn = tuple(_lk.get("up", [0, 0])[:2]), tuple(_lk.get("down", [0, 0])[:2])
_uw["Under Water is floor 21"] = _UWT["floor_names"][21] == "Under Water" and _UWT["floors"][18].get("dive") == 21 \
    and _UWT["floors"][21].get("surface") == 18
du.run.jump_floor(18, (_up[0], _up[1] - 1)); du._scene_key = None; du.walk_goal = du.sliding = None; frames(du, 2)
_goU(0, 1)
_uw["surf onto the deep pool"] = tuple(du.run.player) == _up
_lbl = (du._act_here() or ("",))[0]
_uw["DIVE offered"] = _lbl == "DIVE"
du.dive_here(); frames(du, 30)
_uw["dived to the seabed"] = du.run.index == 21 and tuple(du.run.player) == _dn
_uw["nothing wild"] = not [m for m in du.run.floor.movers if m.kind == "wild"]
_uw["no Electrode"] = not [m for m in du.run.floor.movers if "ELECTRODE" in str(getattr(m, "payload", "")).upper()]
_cand = next((m for m in du.run.floor.movers if isinstance(m.payload, dict) and m.payload.get("text") == "SEABED CANDIES"), None)
if _cand is not None:
    du._use_figure(_cand)
    _til1(lambda s: s is du and not du.dialogue_box.visible, 200)
_uw["five Rare Candies"] = story.inventory.get("RARE_CANDY", 0) == _rc0 + 5
if _cand is not None and _cand in du.run.floor.movers:
    du._use_figure(_cand)
    _til1(lambda s: s is du and not du.dialogue_box.visible, 200)
_uw["once only"] = story.inventory.get("RARE_CANDY", 0) == _rc0 + 5
du.run.player = _dn
du.surface_here(); frames(du, 10)
_uw["surfaced in the pool"] = du.run.index == 18 and tuple(du.run.player) == _up
_lead.moves = _mv0u
story.badges = _b0u
check(all(_uw.values()), f"Under Water: dive from Area 6's deep pool, five Rare Candies once, surface again {_uw}")

g.walk_towns = False
print(f"##### {fails} failures")
