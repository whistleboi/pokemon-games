# Alola after closing (12-01; Jordan: "work on roadmap" - the Dev Map's alola-open-1..6 cards, ROADMAP_ALOLA "Still
# open after closing"). Run by alola.py near its end, in its own namespace (MAPS, GEO and every helper there), after the
# batch 19 parts. Facts from Bulbapedia's USUM walkthrough; game text in our words.

# ---------------------------------------------------------------- A3: Aether Paradise leftovers (USUM part 21)
# B1F, the docks: the Rare Candy against the wall north of the lift; after Nanu's grand trial the X Sp. Atk (south-west,
# by the wall south of the ferry) and TM06 Toxic (the south-west corner). The file's docks hold no item balls of their own.
_ap = MAPS["AETHER_PARADISE"]


def _ball_open(m, x, y, item, flag, cond=()):
    x, y = _art_near(m, x, y)
    name = {"RARE_CANDY": "a Rare Candy", "X_SP_ATK": "an X Sp. Atk", "TM175": "TM175 (Toxic)"}.get(item, item)
    _add_person(m, x, y, {"text": "Poke Ball", "action": "EVENT", "no_tag": True,
                          "condition": list(cond) + ["not:" + flag],
                          "event": {"lines": ["You found %s!" % name], "gift_item": {item: 1}, "flag": flag}})


_ball_open(_ap, 42, 1, "RARE_CANDY", "al_item_aether_docks_rc")
_ball_open(_ap, 37, 55, "X_SP_ATK", "al_item_aether_docks_xspa", ["al_darkinium"])
_ball_open(_ap, 33, 39, "TM175", "al_item_aether_docks_tm06", ["al_darkinium"])   # (Gen 7's TM06 Toxic: ours TM175)

# B2F's lift hall: Hau hands you a Max Revive when you get there.
_b2l = _ap["rooms"]["b2_lift"]
for _i, _o in enumerate(_b2l.get("people") or []):
    if isinstance(_o, dict) and _o.get("text") == "Hau":
        _o["condition"] = ["al_a2_hau_revive"]
        _b2l["people"][_i] = [
            {"text": "Hau", "action": "EVENT", "_look": _HAU, "condition": ["not:al_a2_hau_revive"],
             "event": {"lines": ["Hau: We made it down! Here - take this Max Revive. Whatever's in those labs, "
                                 "we're not going down easy!"],
                       "gift_item": {"MAX_REVIVE": 1}, "flag": "al_a2_hau_revive"}},
            _o]
        break

# 1F, the entrance: an Employee by the north exit gives you a Stick once it's over (Lusamine gone, the staff friendly again).
_ent = _ap["rooms"]["entrance"]
_add_person(_ent, *_art_near(_ent, 61, 48), [
    {"text": "Aether Employee", "action": "EVENT", "_look": "sheet:al_aether_m.png",
     "condition": [AETHER2_DONE, "not:al_a2_stick"],
     "event": {"lines": ["Aether Employee: About before... we were only following orders. I'm sorry.",
                         "Aether Employee: Please take this Stick. A Farfetch'd holding it lands critical hits more often."],
               "gift_item": {"STICK": 1}, "flag": "al_a2_stick"}},
    _say("Aether Employee", "Aether Employee: We'll put Aether Paradise back to what it should be - a place for Pokemon.",
         _look="sheet:al_aether_m.png", condition=["al_a2_stick"])])

# The night in the mansion, then the next morning on the docks: Lillie in her new clothes, coming to Poni with you.
_ap.setdefault("scenes", []).append(
    {"trigger": "enter", "condition": [AETHER2_DONE, "not:al_a2_morning"], "flag": "al_a2_morning",
     "call": ["(You spend the night in a guest room of the mansion. Morning comes over the sea.)"],
     "cast": [{"sheet": _LILLIE, "from": [40, 50], "to": "player",
               "lines": ["Lillie: Good morning! ...Do I look all right? I've decided to stop hiding.",
                         "Lillie: I'm coming to Poni Island with you. I'll find someone who can help my mother - and Nebby.",
                         "Gladion: The ship's ready. Let's go."],
               "stay": True}]})

# ---------------------------------------------------------------- A2: Rainbow Rocket's castle (USUM part 31)
# The West Wing (the file's south-west wing, rooms 347-351 / 348 / 356 - Archie's) is a maze of warp panels: Ultra Moon's
# 14 side rooms (352-355, 357-366) hang off its rooms by panels, some leading on, some dead ends. The file joins them by
# script, not by doors, so the branches here are ours: two off the first room, one off the second, one off the third,
# each a chain of side rooms ending in a dead end; every side room's panel back takes you where you came from. Its items
# where Ultra Moon puts them (side room 4 the Iron Ball, 8 the Guard Spec., 10 the Max Potion, 12 the Rare Candy, 13 the
# Revive); two of its balls are Electrode (side rooms 2 and 11), as is one in the East Wing's side room.
_rc = MAPS["ROCKET_CASTLE"]["rooms"]
_SIDE = [352, 353, 354, 355, 357, 358, 359, 360, 361, 362, 363, 364, 365, 366]
_BRANCH = [("b1", (4, 7), _SIDE[0:4]), ("b1", (15, 7), _SIDE[4:8]), ("b2", (4, 7), _SIDE[8:12]), ("b3", (4, 7), _SIDE[12:14])]


def _electrode(n):
    flag = "al_rr_electrode%d" % n
    return [{"text": "Poke Ball", "action": "EVENT", "no_tag": True, "condition": [RR_START, "not:" + flag],
             "event": {"lines": ["(You reach for the Poke Ball... it's an Electrode!)"], "flag": flag,
                       "battle": {"name": "Wild Pokemon", "class": "POKEMON", "sprite": "sm_skullgrunt.png", "team": [101],
                                  "levels": [58], "movesets": {"101": ["DISCHARGE", "SWIFT", "SCREECH", "SELF-DESTRUCT"]},
                                  "rewards": {"balls": 0}, "is_boss_battle": True, "no_catch": True,
                                  "dialogue": {"player_won": ["(The Electrode rolls away into the castle.)"]}}}}]


for _src, _at, _zs in _BRANCH:
    _home = _rc[_src]
    _land = (_at[0] + (1 if _at[0] < 9 else -1), _at[1])
    for _i, _z in enumerate(_zs):
        _k = "bs%d" % _z
        _rc[_k] = _room("CASTLE_%d" % _z, {}, None, {}, parts=True, title="West Wing")
        _r = _rc[_k]
        if _i == 0:
            _pad15(_home, _at, _k, (7, 10))
            _pad15(_r, (7, 11), _src, _land)
        else:
            _prev = "bs%d" % _zs[_i - 1]
            _pad15(_rc[_prev], (7, 3), _k, (7, 10))
            _pad15(_r, (7, 11), _prev, (7, 4))
        _items(_r, "CASTLE_%d" % _z, "rr_%d" % _z)
        if _z in (353, 363):
            _add_person(_r, 7, 7, _electrode(_z))
_a4 = _rc["a4"]
_add_person(_a4, *_art_near(_a4, 9, 6), _electrode(345))

# East Wing (the file's south-east wing, Maxie's): three memory rooms, runs of 4, 6 and 8 panels; the panel on to the
# next room stays shut till the run is done (src/world/alola_side.py memory / memory_panel).
_MEM_AT = {"RED": (6, 6), "BLUE": (12, 6), "GREEN": (6, 9), "YELLOW": (12, 9)}
for _rk, _n in (("a1", 4), ("a2", 6), ("a3", 8)):
    _r = _rc[_rk]
    _key, _done = "al_rr_mem_" + _rk, "al_rr_mem_%s_done" % _rk
    _add_person(_r, *_art_near(_r, 9, 7), {"text": "Button", "action": "EVENT", "no_tag": True, "_look": "sheet:obj_power_panel.png",
                                           "event": {"world": "alola_side", "memory": {"key": _key, "n": _n, "flag": _done},
                                                     "lines": []}})
    for _c, _xy in _MEM_AT.items():
        _add_person(_r, *_art_near(_r, *_xy), {"text": "%s panel" % _c.title(), "action": "EVENT", "no_tag": True,
                                               "_look": "sheet:obj_power_panel.png",
                                               "event": {"world": "alola_side", "lines": [],
                                                         "memory_panel": {"key": _key, "colour": _c, "flag": _done}}})
    _bar(_r, [(9, 3)], [_done], ["(The warp panel is dark. The floor panels must be lit in the right order first.)"])

# North-west Wing (Cyrus's): spin tiles in every room (walk_town's 3-6: left, right, up, down; "stops" end a slide).
# Each room's floor below is ours (picked by a seeded search, then fixed), checked here by a walk that follows the slides: the way on, the items and the way back
# must all be reachable.
_SPIN_FLOOR = {
    "c1": {6: "666666566"},
    "c2": {5: "656666665", 8: "666665566"},
    "c3": {5: "665664666", 7: "646466666", 9: "566666666"},
    "c4": {4: "363666666", 6: "566666666", 8: "366366666"},
}
_WAY = {"3": (-1, 0), "4": (1, 0), "5": (0, -1), "6": (0, 1)}


def _spin_reach(r, start):
    rows = r["art"]
    H, W = len(rows), len(rows[0])
    stops = {tuple(t) for t in r.get("stops", [])}
    links = {tuple(int(v) for v in k.split(",")) for k in (r.get("links") or {})}
    ok = lambda t: 0 <= t[1] < H and 0 <= t[0] < W and rows[t[1]][t[0]] in '."s3456'   # noqa: E731
    seen, todo = {start}, [start]
    while todo:
        x, y = todo.pop()
        if (x, y) in links and (x, y) != start:
            continue
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            to = (x + d[0], y + d[1])
            if to in links:
                seen.add(to)
                continue
            if not ok(to):
                continue
            if rows[to[1]][to[0]] in _WAY:
                dd, cur = _WAY[rows[to[1]][to[0]]], to
                for _ in range(W * H):
                    nx = (cur[0] + dd[0], cur[1] + dd[1])
                    if not ok(nx) and nx not in links:
                        break
                    cur = nx
                    if cur in links:
                        break
                    if rows[cur[1]][cur[0]] in _WAY:
                        dd = _WAY[rows[cur[1]][cur[0]]]
                    elif cur in stops:
                        break
                to = cur
            if to not in seen:
                seen.add(to)
                todo.append(to)
    return seen


for _rk, _bands in _SPIN_FLOOR.items():
    _r = _rc[_rk]
    _rows = [list(s) for s in _r["art"]]
    for _y, _band in _bands.items():
        for _i, _c in enumerate(_band):
            if _rows[_y][4 + _i] in '."s':
                _rows[_y][4 + _i] = _c
    _r["art"] = ["".join(s) for s in _rows]
    _r["stops"] = [[_x, 10] for _x in range(4, 13)]
    _in = (9, 10)
    _reach = _spin_reach(_r, _in)
    _need = [(9, 3)] + [(a_, b_) for b_, s in enumerate(_r["art"]) for a_, c in enumerate(s) if c == "N"]
    _near = lambda t: any((t[0] + i, t[1] + j) in _reach for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))   # noqa: E731
    assert all(t in _reach or _near(t) for t in _need), (_rk, [t for t in _need if not (t in _reach or _near(t))])
    assert (9, 11) in _spin_reach(_r, (9, 4)), (_rk, "no way back")

# North-east Wing (Lysandre's): two Meowth statues across each room's middle; one that sees you sends you back to the
# room's start. The button on a statue's back turns it a quarter turn (alola_side statue_turn; npc.py "turn").
for _rk in ("d1", "d2", "d3", "d4"):
    _r = _rc[_rk]
    _rows = _r["art"]
    _y = 6
    _scenes = _r.setdefault("scenes", [])
    for _sx, _face, _name in ((8, "l", "Meowth statue"), (9, "r", "Meowth Statue")):
        _sxy = _art_near(_r, _sx, _y)
        _k = "al_rr_meowth_%s_%s" % (_rk, _face)
        _add_person(_r, _sxy[0], _sxy[1], {"text": _name, "action": "EVENT", "no_tag": True, "_look": "mon:52",
                                           "event": {"world": "alola_side", "statue_turn": {"key": _k}, "lines": []}})
        _order = "lurd" if _face == "l" else "rdlu"
        _r.setdefault("moves", {})["%d,%d" % _sxy] = {"m": "face", "d": _face, "s": 8,
                                                     "turn": {"%s_%d" % (_k, i): _order[i] for i in (1, 2, 3)}}
        _scenes.append({"who": _name, "trigger": "sight", "every": True, "reach": 8,
                        "lines": ["(The Meowth statue's eyes flash!)", "(Whoosh - you're back at the start of the room!)"],
                        "room": [_rk, 9, 10]})

# After the castle (part 31): a Janitor outside the mansion hands over whatever castle items you didn't pick up; Lusamine,
# back in her room, battles you (Ultra Moon's trainer 644, Lv. 68).
_RR_ITEMS = []
for _k, _r in _rc.items():
    for _o in _opts19(_r):
        _ev = _o.get("event") or {}
        _f = str(_ev.get("flag") or "")
        if _o.get("text") == "Poke Ball" and _f.startswith(("al_item_castle_", "al_item_rr_")):
            _RR_ITEMS += [[_f, _it] for _it in (_ev.get("gift_item") or {})]
_ent = _ap["rooms"]["entrance"]
_add_person(_ent, *_art_near(_ent, 66, 15), [
    {"text": "Janitor", "action": "EVENT", "_look": "sheet:kx_worker_1.png", "condition": [RR_DONE, "not:al_rr_janitor"],
     "event": {"world": "alola_side", "janitor_items": {"items": sorted(_RR_ITEMS)}, "flag": "al_rr_janitor",
               "lines": ["Janitor: Cleaning up after that castle business, I found all sorts of things lying about."]}},
    _say("Janitor", "Janitor: Back to normal at last. Mostly.", _look="sheet:kx_worker_1.png", condition=["al_rr_janitor"])])

_mr = _ap["rooms"]["mansion_room"]
_add_person(_mr, *_art_near(_mr, 10, 6), [
    {"text": "Lusamine", "action": "EVENT", "_look": "sheet:al_lusamine.png", "condition": [RR_DONE, "not:al_rr_lusamine"],
     "event": {"lines": ["Lusamine: So you're the one who brought my home back. Then show me - battle me, here and now!"],
               "flag": "al_rr_lusamine",
               "battle": _fight("Aether President Lusamine", "AETHER_PRESIDENT", "sm_lusamine.png",
                                [36, 549, 428, 350, 760], [68, 68, 68, 68, 68],
                                {36: ["MOONBLAST", "CHARM", "PSYCHIC", "HYPER-VOICE"],
                                 549: ["PETAL-DANCE", "TEETER-DANCE", "STUN-SPORE"],
                                 428: ["DIZZY-PUNCH", "THUNDER-PUNCH", "ICE-PUNCH", "FIRE-PUNCH"],
                                 350: ["HYDRO-PUMP", "ICY-WIND", "FLAIL", "DRAGON-PULSE"],
                                 760: ["ZEN-HEADBUTT", "DRAIN-PUNCH", "TAKE-DOWN", "DUAL-CHOP"]},
                                "Lusamine: ...Beautiful. Perhaps the world is beautiful just as it is.", balls=5)}},
    _say("Lusamine", "Lusamine: Faba is an intern now. He'll be mopping floors for a good long while.",
         _look="sheet:al_lusamine.png", condition=["al_rr_lusamine"])])

# ---------------------------------------------------------------- A4: Ultra Space and the altar
# Ultra Megalopolis's plaza (Ultra Moon's zone 322), walked: the Warp Ride sets you down at its south end; the lift at
# the tower's foot (its north end) carries you up Megalo Tower (USUM part 25 - the file moves you by cut-scene).
# Its five people (Ultra Moon's 346-349 the Ultra Recon Squad's citizens, 368 a guard by the tower).
_um_rows = GEO["ULTRA_MEGALOPOLIS"]["rows"]
_um_open = [(x, y) for y, r in enumerate(_um_rows) for x, c in enumerate(r) if c in '."s']
_um_top = min(y for x, y in _um_open)
_um_bot = max(y for x, y in _um_open)
_dark = "Citizen: Ever since Necrozma took the light, the city has been dark. Megalo Tower is that way - the lift still runs."
_lit = "Citizen: Light! Real light, after all this time... Thank you, visitor from Alola!"
ULTRA_MEGALOPOLIS = route("ULTRA_MEGALOPOLIS", {
    n: [_say("Citizen", _dark, condition=["not:" + ULTRA_DONE]), _say("Citizen", _lit, condition=[ULTRA_DONE])]
    for n in (1, 2, 3, 4)} | {5: [
        _say("Tower Guard", "Tower Guard: The lift at the end of the plaza goes all the way to the top. Hurry!",
             condition=["not:" + ULTRA_DONE]),
        _say("Tower Guard", "Tower Guard: The light is shining from the top of the tower again. You did that!",
             condition=[ULTRA_DONE])]})
_rows_set(ULTRA_MEGALOPOLIS, [(x, y) for x, y in _um_open if y == _um_top], "e")
ULTRA_MEGALOPOLIS["exits"]["e"] = "MEGALO_TOWER"
ULTRA_MEGALOPOLIS["landings"] = [list(min(((x, y) for x, y in _um_open if y >= _um_bot - 1),
                                          key=lambda t: abs(t[0] - 20)))]
MAPS["ULTRA_MEGALOPOLIS"] = ULTRA_MEGALOPOLIS
for _o in _opts19(MAPS["ALTAR_SUNNE_MOONE"]["rooms"]["top"]):
    if (_o.get("event") or {}).get("travel") == "MEGALO_TOWER":
        _o["event"]["travel"] = "ULTRA_MEGALOPOLIS"
        _o["event"]["land_floor"] = [0] + ULTRA_MEGALOPOLIS["landings"][0]
        _o["event"]["lines"][-1] = "(You fly through Ultra Space... and land in a city without light.)"

# ---------------------------------------------------------------- A6: Zygarde as Ultra Sun / Ultra Moon have it (12-02)
# Jordan: USUM only - no Cells / Cores on the maps (alola.py places none now); the Aether Base's Reassembly Unit splits a
# Zygarde from your party into Cells (alola_side zygarde_split), once you have the Cube.
_abr = MAPS["ALOLA_ROUTE_16"]["rooms"]["aether_base"]
for _o in _opts19(_abr):
    if _o.get("text") == "Aether Scientist":
        _o["condition"] = ["not:al_sina_cube"]
_add_person(_abr, *_art_near(_abr, 12, 6), {"text": "Reassembly Unit", "action": "EVENT", "no_tag": True,
                                            "_look": "sheet:obj_power_panel.png", "condition": ["al_sina_cube"],
                                            "event": {"world": "alola_side", "zygarde_split": True,
                                                      "lines": ["(The Reassembly Unit. Split a Zygarde into Cells?)"]}})

# ---------------------------------------------------------------- A5: the Poke Finder (12-02)
# USUM's 21 photo spots and each one's Pokemon (Bulbapedia's Rotom Dex page; every Pokemon a spot shows at any time of
# day, USUM's lists), played with the Rotom Dex's camera (src/minigames/poke_finder.py). Where on the map: Ultra Moon's
# file gives no spot we could find (its photo spots aren't placed models), so each stands by the page's words - a
# fraction of the map across and down, then the nearest roomy open tile. The Megamart's photos stay Acerola's trial.
_FINDER = [
    ("HAUOLI_CITY", "hauoli_shops", (0.80, 0.35), [25, 58, 206, 744, 52]),        # (a chipped wall to the east, by the Tourist Bureau)
    ("HAUOLI_CITY", "hauoli_beach", (0.75, 0.90), [278, 279, 425, 198]),         # (dark sand at the beach's south-east)
    ("HAUOLI_CEMETERY", "cemetery", (0.85, 0.15), [731, 676, 41, 92]),           # (the grave at the north-east corner)
    ("MELEMELE_MEADOW", "melemele_meadow", (0.10, 0.50), [742, 741, 669, 670]),  # (the cliff farthest west)
    ("KALAE_BAY", "kalae_bay", (0.90, 0.50), [79, 222, 51, 238]),                 # (far east, by a fishing spot)
    ("PIKACHU_VALLEY", "pikachu_valley", (0.50, 0.30), [25]),                    # (in front of the lake)
    ("BROOKLET_HILL", "brooklet_hill", (0.50, 0.55), [54, 60, 186, 751, 283]),   # (the second lake's south shore)
    ("PANIOLA_RANCH", "paniola_ranch", (0.50, 0.90), [133, 179, 506, 196, 197]), # (by the fence near Route 5's way in)
    ("ROYAL_AVENUE", "royal_avenue", (0.50, 0.70), [39, 12, 741]),               # (the ring of flower bushes' southern bush)
    ("WELA_VOLCANO_PARK", "wela", (0.75, 0.35), [104, 240, 757, 661, 663]),      # (east side of the volcano, the east ledge)
    ("ALOLA_ROUTE_8", "route8", (0.55, 0.40), [19, 734, 739, 759]),              # (under the Aether building's beams)
    ("LUSH_JUNGLE", "lush_jungle", (0.20, 0.30), [352, 764, 706, 46, 761, 755, 753]),   # (west area, north-west of the grass)
    ("MOUNT_HOKULANI", "hokulani", (0.50, 0.80), [374, 375, 605, 35, 36, 462]),  # (the cliff north of the southernmost grass)
    ("BLUSH_MOUNTAIN", "blush_mountain", (0.30, 0.40), [777, 82, 239, 474, 702]),   # (the fence west of the power plant)
    ("ALOLA_ROUTE_13", "route13", (0.40, 0.50), [423, 443, 551, 330, 328]),      # (east of the man with the Gastrodon)
    ("ULAULA_MEADOW", "ulaula_meadow", (0.50, 0.80), [741, 166, 168, 670, 671]),   # (the walkway after its first turn)
    ("MOUNT_LANAKILA", "lanakila", (0.75, 0.50), [582, 583, 359, 362, 478, 215]),  # (an inlet east of the road up)
    ("VAST_PONI_CANYON", "vast_poni", (0.30, 0.80), [782, 783, 526, 448, 620]),  # (the middle of the first bridge)
    ("PONI_MEADOW", "poni_meadow", (0.30, 0.50), [743, 429, 741, 149]),          # (west of the tree at the water)
    ("PONI_COAST", "poni_coast", (0.50, 0.20), [760, 22, 108]),                  # (the little hill by Poni Plains' way in)
]
_finder_n = 0
for _mk, _spot, (_fx, _fy), _mons in _FINDER:
    _m = MAPS[_mk]
    _w, _h = len(_m["art"][0]), len(_m["art"])
    _x, _y = _roomy(_m, int(_fx * _w), int(_fy * _h), need=6)
    _add_person(_m, _x, _y, {"text": "Poke Finder spot", "action": "EVENT", "no_tag": True, "_look": "mon:479",
                             "condition": ["received_pokedex_alola"],
                             "event": {"minigame": "poke_finder", "spot": _spot, "mons": _mons,
                                       "lines": ["Rotom Dex: Bzzt! A photo spot! Let's take some pictures, zzt!"]}})
    _finder_n += 1
print("  (after closing A5: %d Poke Finder spots)" % _finder_n)

# Pikachu Valley's trailer (USUM): open it and Pikachu pour out - the guide counts them.
_pv = MAPS["PIKACHU_VALLEY"]
_add_person(_pv, *_roomy(_pv, 33, 27, need=5), {"text": "Trailer", "action": "EVENT", "no_tag": True,
                                                 "_look": "sheet:obj_trash_can.png",
                                                 "event": {"lines": ["(You open the trailer's door...)",
                                                                     "(Pikachu after Pikachu tumbles out, squeaking happily, and scampers off across the valley!)",
                                                                     "(...How did so many fit in there?)"]}})

# ---------------------------------------------------------------- A4: the Lakes, as Ultra Sun / Ultra Moon have them (12-02)
# Bulbapedia's Lake of the Moone page: the meadow's path leads to the OTHER side's lake (Lake of the Moone "can normally
# only be accessed in Sun and Ultra Sun"); your own side's lake is reached through the Ultra Wormhole at the altar, and
# with your legend in the party it gives you a Cosmog and the other legend's Z-Crystal (Ultra Moon: Lake of the Moone,
# Lunala, the Solganium Z). Was (batch 14a): each side walked to its own lake and the two legends met there.
for _b in MAPS["ULAULA_MEADOW"].get("barred") or []:
    _c = _b["until"]["condition"]
    if _c == [ALOLA_CHAMP, SIDE_SUN]:              # (the Lake of the Sunne's tunnel: the Moon side's walk)
        _b["until"]["condition"] = [ALOLA_CHAMP, _SIDE_MOON]
    elif _c == [ALOLA_CHAMP, _SIDE_MOON]:          # (the Lake of the Moone's: the Sun side's)
        _b["until"]["condition"] = [ALOLA_CHAMP, SIDE_SUN]
for _lk, _side, _legend, _lid in (("LAKE_OF_THE_SUNNE_MOONE", SIDE_SUN, "Solgaleo", 791),
                                  ("LAKE_OF_THE_MOONE", _SIDE_MOON, "Lunala", 792)):
    _alt = MAPS[_lk]["rooms"]["lake4"]
    for _o in _opts19(_alt):
        if (_o.get("event") or {}).get("flag") == "got_lake_cosmog":
            _o["condition"] = [ALOLA_CHAMP, _side, "world:alola_side:has_mon:%d" % _lid, "not:got_lake_cosmog"]
            _o["event"]["lines"] = ["Your %s's cry echoes over the lake... and the altar answers with light." % _legend,
                                    "A tiny Pokemon floats down, like a wisp of cloud. Cosmog joined you!",
                                    _o["event"]["lines"][-1]]
        elif _o.get("text") == "The lake" and "not:" + ALOLA_CHAMP in (_o.get("condition") or []):
            _o["condition"] = ["not:got_lake_cosmog"]
            _o["event"]["lines"] = ["(Still water, and an altar beyond it. Something stirs when %s is near...)" % _legend]
for _lk in ("LAKE_OF_THE_SUNNE_MOONE", "LAKE_OF_THE_MOONE"):   # (the Cosmog first: the still-lake line is for anyone else)
    for _i, _o in enumerate(MAPS[_lk]["rooms"]["lake4"]["people"]):
        if isinstance(_o, list) and any((c.get("event") or {}).get("flag") == "got_lake_cosmog" for c in _o if isinstance(c, dict)):
            _o.sort(key=lambda c: 0 if (c.get("event") or {}).get("flag") == "got_lake_cosmog" else 1)
# the altar's Ultra Wormhole to your own side's lake, your legend with you
_top = MAPS["ALTAR_SUNNE_MOONE"]["rooms"]["top"]
_add_person(_top, *_roomy(_top, 23, 50, need=6), [
    {"text": "Ultra Wormhole", "action": "EVENT", "_look": "unseen", "no_tag": True,
     "condition": [ALOLA_CHAMP, _side, "world:alola_side:has_mon:%d" % _lid],
     "event": {"lines": ["(Your %s gazes at the altar. A small Ultra Wormhole opens - beyond it, a lake you've never seen.)" % _legend,
                         "(You step through...)"], "travel": _lk}}
    for _side, _legend, _lid, _lk in ((SIDE_SUN, "Solgaleo", 791, "LAKE_OF_THE_SUNNE_MOONE"),
                                      (_SIDE_MOON, "Lunala", 792, "LAKE_OF_THE_MOONE"))])

# The gathering after the title (Ultra Moon's zone 257: the Champion's chamber afterwards, six people in a row; USUM part
# 28): Kukui leads you up past the throne, where Hau and the Elite Four are waiting to congratulate you - then the Hall
# of Fame and the festival in Iki Town, as before. Was: a line of text in the chamber.
_lg = MAPS["ALOLA_POKEMON_LEAGUE"]
_cr = _lg["rooms"]["champion"]
_hof = next(s for s in _cr["scenes"] if s.get("flag") == "al_hall_of_fame")
_GATHER = {1: ("Hau", _HAU, "Hau: Champion! I knew it'd be you. I'm gonna train even harder - next time, the title's mine!"),
           2: ("Professor Kukui", _KUKUI, "Kukui: Woo! Alola's very first Champion! Every Pokemon on your team gets the Alola Champion Ribbon!"),
           3: ("Elite Four Molayne", _E4_LOOK["molayne"], "Molayne: Congratulations, Champion. Everyone in Alola will be aiming for your title now."),
           4: ("Elite Four Olivia", _E4_LOOK["olivia"], "Olivia: You earned this. Don't let us catch you slacking!"),
           5: ("Elite Four Acerola", _E4_LOOK["acerola"], "Acerola: Yay, Champion! I'm gonna tell everyone back at the Aether House!"),
           6: ("Elite Four Kahili", _E4_LOOK["kahili"], "Kahili: A champion from across the sea. Alola's League is in good hands.")}
_after = _room("ALOLA_LEAGUE_AFTER", {n: _say(t, line, _look=look) for n, (t, look, line) in _GATHER.items()}, None,
               title="Champion's Chamber")
_ax, _ay = _art_near(_after, 10, 39)
_after["scenes"] = [{"trigger": "enter", "condition": [ALOLA_CHAMP, "not:al_hall_of_fame"], "flag": "al_hall_of_fame", "cast": [],
                     "call": [line for _t, _l, line in _GATHER.values()],
                     "event": _hof["event"]}]
_lg["rooms"]["after"] = _after
_abx, _aby = max(((x, y) for y, r in enumerate(_after["art"]) for x, c in enumerate(r) if c in '."s'), key=lambda t: (t[1], -t[0]))
_pad15(_after, (_abx, _aby), "champion", _art_near(_cr, 10, 10))   # (the stairs back down to the chamber)
_hof.update({"flag": "al_hof_gather", "condition": [ALOLA_CHAMP, "not:al_hof_gather", "not:al_hall_of_fame"],   # (the first title only:
             #  a save Champion before the gathering, and every title defense after, skip it - Checks found b18's defense Hall of Fame cut off, 12-06)
             "call": ["Kukui: Come on up, Champion - everyone's waiting!", "(Kukui leads you up the stairs, past the throne...)"],
             "room": ["after", _ax, _ay]})
_hof.pop("event", None)

# (12-06, Jordan: an item ball drew as a stand-in scientist - Alola's balls had no look of their own, so the figure
#  lookup fell back to a townsperson. Every "Poke Ball" on Alola's maps - the Electrode posing as one too - wears Black
#  2's item ball, as Kalos's do.)
_balls_n = 0
for _mk, _mm in MAPS.items():
    for _part in [_mm] + list((_mm.get("rooms") or {}).values()):
        for _o in _opts19(_part):
            if _o.get("text") == "Poke Ball" and not _o.get("_look"):
                _o["_look"] = "sheet:b2_item_ball.png"
                _balls_n += 1
print("  (after closing: %d item balls given the item-ball look)" % _balls_n)

# (12-06, Jordan: who's the Magikarp ferry man? In USUM the S.S. Magikarp is the Seafolk Village chief's boat, and he
#  takes you across himself: the Exeggutor Island "Boatman" is the chief now. Both wear SoulSilver's old ship captain,
#  Jordan's pick of the sheets we have.)
for _mk in ("SEAFOLK_VILLAGE", "EXEGGUTOR_ISLAND"):
    for _o in _opts19(MAPS[_mk]):
        if _o.get("text") in ("Boatman", "Seafolk Chief"):
            _o["text"] = "Seafolk Chief"
            _o["_look"] = "sheet:hg_captain.png"
            _ev = _o.get("event") or {}
            _ev["lines"] = [l.replace("Boatman:", "Chief:") for l in _ev.get("lines") or []]
# (Faba at Aether Paradise wore the Employees' sheet; his own everywhere else.)
for _part in [MAPS["AETHER_PARADISE"]] + list((MAPS["AETHER_PARADISE"].get("rooms") or {}).values()):
    for _o in _opts19(_part):
        if str(_o.get("text", "")).startswith("Aether Branch Chief Faba"):
            _o["_look"] = "sheet:al_faba.png"

# (12-06, alola_pilot's one live-scene loop over every place: a walked tile past the scene's edge in the Shady House's
#  north-west room - beside its doorway - would drop the room to its flat picture. Shut, as alola_holes.json does outdoors.)
_snw = MAPS["PO_TOWN"]["rooms"]["shady_nw"]
_snw["art"][7] = _snw["art"][7][:11] + "c" + _snw["art"][7][12:]

# (12-06, Jordan: Mina says she's on the roof - USUM part 22: she greets you "from the roof of the Wailord ship", the
#  restaurant ship on the village's west side. Ultra Moon's own spot for her is the deck by the village middle. Her spot
#  now: the deck beside the Wailord ship, drawn up on its roof in 3D (walk_town "perch": [x, y, height] - the roof's
#  top from the ship's model, about 6.7 tiles over the deck).)
def _move_person(m, frm, to, extra):
    ns = sorted((b, a) for b, r in enumerate(m["art"]) for a, c in enumerate(r) if c == "N")
    i = ns.index((frm[1], frm[0]))
    opt = m["people"].pop(i)
    m["art"][frm[1]] = m["art"][frm[1]][:frm[0]] + "." + m["art"][frm[1]][frm[0] + 1:]
    for c in (opt if isinstance(opt, list) else [opt]):
        if isinstance(c, dict):
            c.update(extra)
    _add_person(m, to[0], to[1], opt)


_sv = MAPS["SEAFOLK_VILLAGE"]
_mina_at = next((x, y) for y, r in enumerate(_sv["art"]) for x, c in enumerate(r) if c == "N"
                and any(isinstance(o, dict) and o.get("text") == "Mina" for o in (lambda q: q if isinstance(q, list) else [q])(
                    _sv["people"][sorted((b, a) for b, rr in enumerate(_sv["art"]) for a, cc in enumerate(rr) if cc == "N").index((y, x))])))
_move_person(_sv, _mina_at, (15, 29), {"perch": [11, 31, -5.9]})
# ... and when you reach the village middle the camera looks up at her on the roof for her greeting (Jordan's pick:
# walk_town's scene "look" takes a height now - [x, y, height]), then comes back to you.
_mina_opt = next(c for o in _sv["people"] for c in (o if isinstance(o, list) else [o])
                 if isinstance(c, dict) and c.get("text") == "Mina" and "not:al_seafolk_mina" in (c.get("condition") or []))
_sv.setdefault("scenes", []).append(
    {"trigger": {"zone": [29, 18, 38, 28]}, "condition": ["not:al_seafolk_mina"], "flag": "al_seafolk_mina",
     "cast": [{"person": "Mina", "look": [11, 34, -5.9], "lines": list(_mina_opt["event"]["lines"])}]})

# (12-06, Jordan: the Centers' Mart clerks were stand-ins - no look of their own, so the townsperson fallback. No fan-made
#  Sun / Moon clerk sheet found (sources, PokeCommunity); Alola's townsfolk wear Kalos's fan sheets, so the Mart clerks
#  (Centers, the Thrifty Megamart, every "Shop" counter) wear Kalos's Mart clerk, as Seafolk's Z-Noodles already does.)
_clerks = 0
for _mk, _mm in MAPS.items():
    for _part in [_mm] + list((_mm.get("rooms") or {}).values()):
        for _o in _opts19(_part):
            if _o.get("action") == "SHOP" and str(_o.get("text", "")).strip() == "Shop" and not _o.get("_look"):
                _o["_look"] = "sheet:kx_clerk.png"
                _clerks += 1
print("  (after closing: %d Mart clerks in Kalos's clerk sheet)" % _clerks)

# ---------------------------------------------------------------- swimmers in the water, everyone else on land (12-06)
# Jordan (via the hub): "swimming trainers and pokemon cannot be on land, and vice versa". Alola's route trainers stand
# where the build put them (Ultra Moon's own spots are parked, A1), and a few landed wrong:
#  - Swimmers on dry ground move to the nearest open water (Route 14's Keoni beside him; Route 12's Sara to its southern
#    sea). In USUM a Swimmer is always out in the sea; a Surfer walks the beach with a board (stays on land).
#  - Black Belts out at sea: Hano Beach's Ross to the nearest sand; Melemele Sea's Francis onto the rock islet beside him
#    (USUM's Black Belts train on rocks out at sea; the sea map has no shore).
#  - Poni Breaker Coast's Swimmer Derek stays on the shore: the coast's sea isn't walked. (Swimsuit walker, as on a beach.)
# Every Swimmer standing in the water draws as Platinum's swimmer - a head in the water - not Kalos's beach walker
# (dungeon_sprites trainers_ALOLA "name:" sheets / a person's look).
def _move_spot(m, name, to, gk):
    rows = [list(r) for r in m["art"]]
    _g = GEO[gk]["rows"]
    xs = [(x, y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "X"]
    spots = list(zip(xs, m["trainer_spots"]))
    moves = dict(m.get("moves") or {})
    out = []
    for (x, y), n in spots:
        if n == name:
            rows[y][x] = _g[y][x] if _g[y][x] in '."so' else "."   # (the ground the file has there: the sea stays sea)
            mv = moves.pop("%d,%d" % (x, y), None)
            x, y = to
            rows[y][x] = "X"
            if mv is not None:
                moves["%d,%d" % (x, y)] = mv
        out.append((y, x, n))
    m["art"] = ["".join(r) for r in rows]
    m["trainer_spots"] = [n for _y, _x, n in sorted(out)]
    m["moves"] = moves


def _nearest(m, at, ok, sea=0):
    """sea: with water on at least that many sides (Route 14's narrow strip: the beach beside it is sand, 12-17)."""
    art = m["art"]
    wet = lambda x, y: sum(0 <= y + b < len(art) and 0 <= x + a < len(art[y + b]) and art[y + b][x + a] == "o"   # noqa: E731
                           for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    return min(((x, y) for y, r in enumerate(m["art"]) for x, c in enumerate(r) if c in ok and (not sea or wet(x, y) >= sea)),
               key=lambda t: (abs(t[0] - at[0]) + abs(t[1] - at[1]), t[1], t[0]))


_move_spot(MAPS["ALOLA_ROUTE_14"], "Swimmer Keoni", _nearest(MAPS["ALOLA_ROUTE_14"], (68, 24), "o", sea=2), "ALOLA_ROUTE_14")
_move_spot(MAPS["ALOLA_ROUTE_12"], "Swimmer Sara", _nearest(MAPS["ALOLA_ROUTE_12"], (75, 85), "o"), "ALOLA_ROUTE_12")
_move_spot(MAPS["HANO_BEACH"], "Black Belt Ross", _nearest(MAPS["HANO_BEACH"], (50, 41), '."s'), "HANO_BEACH")
_move_spot(MAPS["MELEMELE_SEA"], "Black Belt Francis", (70, 41), "MELEMELE_SEA")   # (the islet's rock, sea all round)
MAPS["MELEMELE_SEA"].setdefault("rock_spots", []).append([70, 41])   # (a trainer standing on a rock out at sea: the land check)
# (Hau'oli Outskirts' Swimmer Natasha out into the sea off the beach; Route 8's Karate Family stand on the rock out in the
#  sea there, as in USUM - reached by Lapras.)
_ho = MAPS["HAUOLI_OUTSKIRTS"]
_nat = next((x, y) for y, r in enumerate(_ho["art"]) for x, c in enumerate(r) if c == "N" and (x, y) == (47, 42))
_move_person(_ho, _nat, _nearest(_ho, _nat, "o"), {})
MAPS["ALOLA_ROUTE_8"].setdefault("rock_spots", []).append([2, 65])
# the Swimmers who are people (a battle of their own) and stand in the water: Platinum's swimmer sheet
_SWIM_SEA = "o"
_sw_people = 0
for _mk, _mm in MAPS.items():
    for _part in [_mm] + list((_mm.get("rooms") or {}).values()):
        _a = _part["art"]
        _ns = sorted((y, x) for y, r in enumerate(_a) for x, c in enumerate(r) if c == "N")
        for (y, x), _p in zip(_ns, _part.get("people") or []):
            for _o in (_p if isinstance(_p, list) else [_p]):
                if not isinstance(_o, dict):
                    continue
                _b = (_o.get("event") or {}).get("battle") or {}
                if "SWIMMER" not in str(_b.get("class") or "").upper():
                    continue
                _sea = sum(1 for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
                           if 0 <= v < len(_a) and 0 <= u < len(_a[v]) and _a[v][u] in _SWIM_SEA)
                if _sea >= 2:
                    _o["_look"] = "sheet:pt_swimmerw.png" if "swimmerf" in str(_b.get("sprite") or "") else "sheet:pt_swimmerm.png"
                    _sw_people += 1
print("  (swimmers: %d in the water as Platinum's swimmer)" % _sw_people)
# Leafeon User Linnea is a Swimmer (Jordan 12-09): out in Hano Beach's sea, on the first sea tile beside the sand, so you
# talk to her from the beach.
_hb = MAPS["HANO_BEACH"]
_ln = next((x, y) for (y, x), _p in zip(sorted((y, x) for y, r in enumerate(_hb["art"]) for x, c in enumerate(r) if c == "N"), _hb["people"])
           if any(isinstance(_o, dict) and _o.get("text") == "Leafeon User Linnea" for _o in (_p if isinstance(_p, list) else [_p])))
_shore = [(x, y) for y, r in enumerate(_hb["art"]) for x, c in enumerate(r) if c == "o"
          and any(0 <= v < len(_hb["art"]) and 0 <= u < len(_hb["art"][v]) and _hb["art"][v][u] in '."s'
                  for u, v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))]
_move_person(_hb, _ln, min(_shore, key=lambda t: (abs(t[0] - _ln[0]) + abs(t[1] - _ln[1]), t[1], t[0])), {})
# Brooklet Hill's den: Sun and Moon's Totem Wishiwashi (a fish) waits in its pool, not on the sand beside it.
_move_person(MAPS["BROOKLET_HILL"]["rooms"]["den"], (32, 25), (41, 24), {})

# ---------------------------------------------------------------------------- route trainers stood sensibly (12-07)
# Jordan 12-07: the exact spots from the file can wait (A1), but trainers should stand in sensible places, not
# spread in reading order or bunched up. Each route's "road" is the walk between its ways out; a trainer stands
# beside it (not on it, never cutting a narrow way), at least 6 tiles from the next, facing across it so you pass
# through their sight. Ones that already fit stay put (only a wall-facing one turns round) - so a side path or a
# meadow's far corner keeps its trainer (12-07: re-spreading Poni's zones along their roads left Poni Plains' west arm
# empty and bunched three in its north-east, so it's off; respread=True still does it); Bulbapedia's
# double-battle pairs (Twins Isa and Nico, Rising Star Duo Lauren and Justin, Capoeira Couple Cara and Douglas,
# Veteran Duo Tsunekazu and Nobuko) stand side by side. Swimmers, fishermen, Team Skull, workers and Trial Guides
# keep their spots, as do the maps whose spots come from the file (Routes 1 and 2, the Cemetery).
import collections  # noqa: E402

_DIRS4 = {"u": (0, -1), "d": (0, 1), "l": (-1, 0), "r": (1, 0)}


def _tidy_trainers(m, keep=(), pairs=(), respread=False, reach=8, gap=6, faces=None):
    art = m["art"]
    H = len(art)
    ex_ch = set((m.get("exits") or {}).keys())
    xs = [(x, y) for y, r in enumerate(art) for x, c in enumerate(r) if c == "X"]
    spots = list(zip(xs, m.get("trainer_spots") or []))
    if not spots:
        return []
    def at(x, y):
        return art[y][x] if 0 <= y < H and 0 <= x < len(art[y]) else "c"
    def passable(x, y):
        c = at(x, y)
        return c not in "coN" and c != "b"
    def bfs(starts, block=()):
        dist, par = {}, {}
        q = collections.deque()
        for s in starts:
            dist[s] = 0
            q.append(s)
        while q:
            p = q.popleft()
            for dx, dy in _DIRS4.values():
                n = (p[0] + dx, p[1] + dy)
                if n not in dist and n not in block and passable(*n):
                    dist[n] = dist[p] + 1
                    par[n] = p
                    q.append(n)
        return dist, par
    groups = collections.defaultdict(list)
    for y, r in enumerate(art):
        for x, c in enumerate(r):
            if c in ex_ch and c not in '."sXcoN':
                groups[c].append((x, y))
    G = list(groups.values())
    if not G:
        return []
    road, seen, d0, done = [], set(), {}, set()
    for gi, g in enumerate(G):   # (each piece of ground with a way out: the walk between its ways out, else to its far end)
        if gi in done:
            continue
        dg, pg = bfs(g)
        d0.update(dg)
        done.add(gi)
        others = [g2 for gj, g2 in enumerate(G) if gj not in done and any(p in dg for p in g2)]
        done |= {gj for gj, g2 in enumerate(G) if any(p in dg for p in g2)}
        targets = [min((p for p in g2 if p in dg), key=lambda p: dg[p]) for g2 in others] or [max(dg, key=dg.get)]
        for t in targets:
            out = []
            while t in pg:
                out.append(t)
                t = pg[t]
            out.append(t)
            for p in out[::-1]:
                if p not in seen:
                    seen.add(p)
                    road.append(p)
    roadset = set(road)
    droad, _ = bfs(road)
    fixed = [(p, n) for p, n in spots if n in keep]
    movers = [(p, n) for p, n in spots if n not in keep]
    partner = {}
    for a, b in pairs:
        partner[b] = a
    placed = {n: p for p, n in fixed}
    face = {}
    taken = set(p for p, _ in fixed)
    walk_all = set(d0)
    def splits(t):
        # standing on t would cut the walkable ground in two (a narrow way through)
        nb = [(t[0] + dx, t[1] + dy) for dx, dy in _DIRS4.values() if passable(t[0] + dx, t[1] + dy) and (t[0] + dx, t[1] + dy) not in taken]
        if len(nb) <= 1:
            return False
        dd, _ = bfs([nb[0]], block=set(taken) | {t})
        return any(n not in dd for n in nb[1:]) or len(dd) < len(walk_all) - len(taken) - 1 - 2
    def look(t):
        best = None
        for d, (dx, dy) in _DIRS4.items():
            for k in range(1, 6):
                q = (t[0] + dx * k, t[1] + dy * k)
                if not passable(*q):
                    break
                if q in roadset:
                    if best is None or k < best[1]:
                        best = (d, k)
                    break
        return best
    orig = {nm: p for p, nm in movers}
    if respread:
        n = len([1 for _p, nm in movers if nm not in partner])
        anchors = [road[int((i + 0.5) * len(road) / n)] for i in range(n)] if n else []
        it = iter(anchors)
        movers = [((next(it) if nm not in partner else p), nm) for p, nm in movers]
    faces = faces or {}
    def run(t, d):
        k = 0
        while passable(t[0] + _DIRS4[d][0] * (k + 1), t[1] + _DIRS4[d][1] * (k + 1)) and k < 8:
            k += 1
        return k
    def ok_as_is(a, nm):
        if not any((a[0] + dx, a[1] + dy) in d0 for dx, dy in _DIRS4.values()):
            return False   # (walled in: no way up to them)
        if nm in partner or any(partner.get(o) == nm for o in partner):
            return False
        if a in roadset:
            return False
        if any(abs(a[0] - q[0]) + abs(a[1] - q[1]) < gap for o, q in placed.items() if o != nm):
            return False
        if any(abs(a[0] - q[0]) + abs(a[1] - q[1]) < gap for q, o in movers if o != nm and q != a and o not in placed):
            return False
        return True
    moved = []
    for a, nm in movers:
        if not respread and ok_as_is(a, nm):
            fd = faces.get(nm)
            if fd is None or run(a, fd) == 0:
                lk = look(a)
                fd = lk[0] if lk else max(_DIRS4, key=lambda d: run(a, d))
            placed[nm], face[nm] = a, fd
            taken.add(a)
            moved.append((a, a, nm, fd))
            continue
        if nm in partner and partner[nm] in placed:
            pa = placed[partner[nm]]
            fd = face.get(partner[nm], "d")
            side = [(1, 0), (-1, 0)] if fd in "ud" else [(0, 1), (0, -1)]
            cand = [(pa[0] + dx, pa[1] + dy) for dx, dy in side]
            cand = [t for t in cand if at(*t) in '."s' and t not in taken and passable(t[0] + _DIRS4[fd][0], t[1] + _DIRS4[fd][1])]
            cand = [t for t in cand if t not in roadset and not splits(t)] or [t for t in cand if not splits(t)]
            if cand:
                t = cand[0]
                placed[nm], face[nm] = t, fd
                taken.add(t)
                moved.append((a, t, nm, fd))
                continue
        best = None
        for R in ((reach, reach * 2, reach * 4) if respread else (reach,)):
            for y in range(a[1] - R, a[1] + R + 1):
                for x in range(a[0] - R, a[0] + R + 1):
                    t = (x, y)
                    if at(x, y) not in '."s' or t in roadset or t in taken or t not in d0:
                        continue
                    dist = abs(x - a[0]) + abs(y - a[1])
                    if dist > R:
                        continue
                    if any(abs(x - q[0]) + abs(y - q[1]) < gap for q in placed.values()):
                        continue
                    lk = look(t)
                    if not lk:
                        lk = (max(_DIRS4, key=lambda d: run(t, d)), 9)   # (no road in view: looking along the open ground)
                        if run(t, lk[0]) < 3:
                            continue
                    sc = dist + 2 * abs(lk[1] - 2) + (1 if at(x, y) == '"' else 0)
                    if best is None or sc < best[0]:
                        if not splits(t):
                            best = (sc, t, lk[0])
            if best:
                break
        if best is None:
            lk = look(a)
            fd = lk[0] if lk else (faces.get(nm) if faces.get(nm) and run(a, faces[nm]) else max(_DIRS4, key=lambda d: run(a, d)))
            placed[nm], face[nm] = a, fd
            taken.add(a)
            moved.append((a, a, nm, fd))
            continue
        _sc, t, fd = best
        placed[nm], face[nm] = t, fd
        taken.add(t)
        moved.append((a, t, nm, fd))
    return [(orig[n], t, n, f) for _a, t, n, f in moved], road


_TIDY_KEEP_WORDS = ("Swimmer ", "Surfer ", "Fisherman ", "Team Skull Grunt", "Worker ", "Trial Guide ")   # (classes: the name's start)
_TIDY_PAIRS = [("Preschooler Isa", "Preschooler Nico"), ("Rising Star Lauren", "Rising Star Justin"),
               ("Black Belt Douglas", "Dancer Cara"), ("Veteran Tsunekazu", "Veteran Nobuko")]
_TIDY_RESPREAD = ("PONI_GROVE", "PONI_PLAINS", "PONI_COAST", "PONI_GAUNTLET", "PONI_MEADOW")
_TIDY_MAPS = ("ALOLA_ROUTE_3", "ALOLA_ROUTE_4", "ALOLA_ROUTE_5", "BROOKLET_HILL", "ALOLA_ROUTE_6", "WELA_VOLCANO_PARK",
              "ALOLA_ROUTE_9", "MEMORIAL_HILL", "AKALA_OUTSKIRTS", "ALOLA_ROUTE_8", "MALIE_GARDEN", "ALOLA_ROUTE_10",
              "MOUNT_HOKULANI", "ALOLA_ROUTE_11", "ALOLA_ROUTE_12", "BLUSH_MOUNTAIN", "ALOLA_ROUTE_15", "ALOLA_ROUTE_14",
              "ALOLA_ROUTE_16", "ULAULA_MEADOW", "PONI_WILDS", "ANCIENT_PONI_PATH", "PONI_BREAKER_COAST",
              "VAST_PONI_CANYON", "PANIOLA_RANCH") + _TIDY_RESPREAD
_tidied = 0
_cvr = MAPS["VAST_PONI_CANYON"]["rooms"]
for _tk, _tm in [(k, MAPS[k]) for k in _TIDY_MAPS] + [("PONI_CAVE_276", _cvr["cave1"]), ("PONI_CAVE_275", _cvr["cave2"]),
                                                    ("PONI_CAVE_278", _cvr["cave3"])]:
    _txs = [(x, y) for y, r in enumerate(_tm["art"]) for x, c in enumerate(r) if c == "X"]
    _tsp = list(zip(_txs, _tm.get("trainer_spots") or []))
    _tmv = dict(_tm.get("moves") or {})
    _tkeep = {n for p, n in _tsp if n.startswith(_TIDY_KEEP_WORDS)}
    _tres = _tidy_trainers(_tm, keep=_tkeep, pairs=_TIDY_PAIRS, respread=False,
                           faces={n: (_tmv.get("%d,%d" % p) or {}).get("d") for p, n in _tsp})
    if not _tres:
        continue
    _trows = [list(r) for r in _tm["art"]]
    _tg = GEO[_tk]["rows"]
    _tout, _tnew = [], {}
    for (a, t, n, fd) in _tres[0]:
        _old = _tmv.pop("%d,%d" % a, None) or {"m": "face", "s": 3}
        _trows[a[1]][a[0]] = _tg[a[1]][a[0]] if _tg[a[1]][a[0]] in '."s' else "."
        if all(_trows[a[1] + dy][a[0] + dx] == "c" for dx, dy in _DIRS4.values()
               if 0 <= a[1] + dy < len(_trows) and 0 <= a[0] + dx < len(_trows[a[1] + dy])):
            _trows[a[1]][a[0]] = "c"   # (a walled-in spot stays shut)
        _old = dict(_old, d=fd or _old.get("d", "d"))
        _tnew[t] = _old
        _tout.append((t[1], t[0], n))
        _tidied += (a != t)
    for t, mv in _tnew.items():
        _trows[t[1]][t[0]] = "X"
        _tmv["%d,%d" % t] = mv
    for p, n in _tsp:   # (the kept ones)
        if n in _tkeep:
            _tout.append((p[1], p[0], n))
    _tm["art"] = ["".join(r) for r in _trows]
    _tm["trainer_spots"] = [n for _y, _x, n in sorted(_tout)]
    _tm["moves"] = _tmv
print("  (route and cave trainers: %d re-stood beside their roads)" % _tidied)

# Swimmers, Fishermen and a trainer on a rock out at sea who stood facing a wall or a rock: turned to the water (a Fisherman
# to the water beside him, else the widest open way). Not the file's own (Routes 1, 2, the Cemetery: the game's facing - a
# mourner faces the grave), Team Skull's gate guards or the tunnel's Workers (at the rock face).
_turned = 0
for _tk in [k for k in MAPS if k in GEO and k not in ("ALOLA_ROUTE_1", "ALOLA_ROUTE_2", "HAUOLI_CEMETERY")]:
    _tm = MAPS[_tk]
    _ta = _tm["art"]
    _tmv = _tm.get("moves") or {}
    _txs = [(x, y) for y, r in enumerate(_ta) for x, c in enumerate(r) if c == "X"]
    for (_x, _y), _n in zip(_txs, _tm.get("trainer_spots") or []):
        _mv = _tmv.get("%d,%d" % (_x, _y))
        if _n.startswith(("Team Skull Grunt", "Worker ")) or not _mv or _mv.get("m") != "face":
            continue
        def _ch(u, v, _ta=_ta):
            return _ta[v][u] if 0 <= v < len(_ta) and 0 <= u < len(_ta[v]) else "c"
        _d = _DIRS4.get(_mv.get("d"), (0, 1))
        if _ch(_x + _d[0], _y + _d[1]) in '."soX':
            continue
        def _ray(d, _x=_x, _y=_y, _ch=_ch):
            k = 0
            while k < 8 and _ch(_x + _DIRS4[d][0] * (k + 1), _y + _DIRS4[d][1] * (k + 1)) in '."so':
                k += 1
            return k
        _sea = [d for d in _DIRS4 if _ch(_x + _DIRS4[d][0], _y + _DIRS4[d][1]) == "o"]
        _mv["d"] = _sea[0] if _n.startswith("Fisherman ") and _sea else max(_DIRS4, key=_ray)
        _turned += 1
print("  (trainers turned from a wall: %d)" % _turned)
# Diglett's Tunnel's Worker Frank stood shut in the rock (his only way up was through the worker beside him): a step down
# the side passage, looking up it.
_move_spot(MAPS["DIGLETTS_TUNNEL"], "Worker Frank", (89, 34), "DIGLETTS_TUNNEL")
MAPS["DIGLETTS_TUNNEL"]["moves"]["89,34"]["d"] = "u"
_dta = MAPS["DIGLETTS_TUNNEL"]["art"]
if all(_dta[32 + v][90 + u] == "c" for u, v in ((1, 0), (-1, 0), (0, -1))):
    _dta[32] = _dta[32][:90] + "c" + _dta[32][91:]   # (his old spot back to rock)

# ---------------------------------------------------------------- the last awkward spots (12-15, closing gap G7)
# Jordan 12-15: the search for the file's own trainer spots is dropped, as long as no one stands awkwardly. Every Alola
# trainer was looked at in live 3D; these moved, the rest stay (the file's own people, the grave visitors and the tunnel's
# workers at the rock face mean to stand as they do).
# Route 12's only "sea" is the sand of the ramp down to Ula'ula Beach, and its real sea lies under the cliffs: Swimmer Sara
# swims off Ula'ula Beach instead, next door (a person with her battle there, as Hau'oli Outskirts' Natasha).
_r12 = MAPS["ALOLA_ROUTE_12"]
_r12["art"] = [r.replace("o", "s") for r in _r12["art"]]
_sx, _sy = [(x, y) for y, r in enumerate(_r12["art"]) for x, c in enumerate(r) if c == "X"][_r12["trainer_spots"].index("Swimmer Sara")]
_r12["art"][_sy] = _r12["art"][_sy][:_sx] + "s" + _r12["art"][_sy][_sx + 1:]
_r12["trainer_spots"].remove("Swimmer Sara")
_r12["moves"].pop("%d,%d" % (_sx, _sy), None)
_ubm = MAPS["ULAULA_BEACH"]
for _y in (18, 19, 20):
    _ubm["art"][_y] = _ubm["art"][_y][:42] + _ubm["art"][_y][42:46].replace("c", "o") + _ubm["art"][_y][46:]
_add_person(_ubm, 43, 19, _town_trainer(
    "Swimmer Sara", "SWIMMER", "sm_swimmerf_gen7.png", "pt_swimmerw.png", [121], [32], "sm_tr_sara",
    "Sara: You made a bigger splash than me!", "Sara: My Starmie swims faster than I do!"))
for _tk, _n, _to, _d in (
        ("HANO_BEACH", "Black Belt Ross", (42, 37), "r"),             # out of the surf, onto dry sand
        ("PONI_COAST", "Youth Athlete Anton", (43, 34), "r"),         # out of a rock pile
        ("PONI_GROVE", "Ace Trainer Jackson", (52, 45), "d"),         # from a strip of shore no path reaches
        ("ALOLA_ROUTE_8", "Backpacker Kiana", (70, 9), "d"),          # off the middle of the road
        ("ALOLA_ROUTE_8", "Rising Star Mikey", (52, 16), "u"),
        ("PO_TOWN", "Team Skull Grunt 10", None, "r"),                # (turned: they faced a wall a step away)
        ("PO_TOWN", "Team Skull Grunt 11", None, "d"),
        ("PO_TOWN", "Team Skull Grunt 12", None, "l"),
        ("PO_TOWN", "Team Skull Grunt 7", None, "l"),
        ("PANIOLA_RANCH", "Rising Star Micah", None, "l"),
        ("MEMORIAL_HILL", "Punk Girl Melissa", None, "l"),
        ("PONI_COAST", "Sightseer Devin", None, "l"),
        ("PONI_GAUNTLET", "Black Belt Tracy", None, "l")):
    _tm = MAPS[_tk]
    if _to:
        _move_spot(_tm, _n, _to, _tk)
    _txs = [(x, y) for y, r in enumerate(_tm["art"]) for x, c in enumerate(r) if c == "X"]
    _tm["moves"]["%d,%d" % _txs[_tm["trainer_spots"].index(_n)]]["d"] = _d
_c1 = MAPS["VAST_PONI_CANYON"]["rooms"]["cave1"]   # (Backpacker Perdy, off the lip of the pit)
_move_spot(_c1, "Backpacker Perdy", (35, 30), "PONI_CAVE_276")
_c1["moves"]["35,30"]["d"] = "l"
# Mount Lanakila's Veteran Breon stood in the one-tile way to TM135's ball and stayed there once beaten: into the hollow
_move_person(MAPS["MOUNT_LANAKILA"]["rooms"]["r205"], (11, 41), (14, 39), {})
# the Rocket castle: two grunts stood in among the display cases, one inside a warp pillar
for _rk, _fr, _to in (("c1", (10, 4), (6, 4)), ("c2", (10, 4), (6, 4)), ("b2", (12, 4), (12, 6))):
    _move_person(MAPS["ROCKET_CASTLE"]["rooms"][_rk], _fr, _to, {})


# ---------------------------------------------------------------- Black 2's class sheets for the basic classes (12-08)
# Jordan (via the hub, kanto_handoff/standin_sprites/README.md): a basic trainer class or townsperson Alola has no sheet of
# its own for walks in Black 2's own class sheet (b2_c*), not a Kalos fan sheet or another game's. Ultra Moon's people are
# 3D, so there is nothing of Alola's to lift; Gen 5 is the look new sheets are drawn in anyway. Named people and classes
# Black 2 lacks (Kantonian Gym, Eevee users, Trial Guide, Mantine Surf staff, Golfer, Punk Girl, Beauty, the hula Dancer,
# Sailor, Teacher, Rainbow Rocket grunts - HGSS's Rocket is closer than Plasma) keep their stand-in, for Gemini.
# The route trainers' sheets are the same swap in dungeon_sprites trainers_ALOLA (battle picture -> sheet).
B2_SHEET = {   # stand-in sheet -> Black 2 sheet (by the person's own class or look, as Unova's maps use them)
    "kx_man_2.png": "b2_c18.png", "kx_man_1.png": "b2_c24.png", "kx_tourist_m.png": "b2_c19.png", "kx_man.png": "b2_c27.png",
    "kx_pokefan_f.png": "b2_c26.png", "kx_woman_1.png": "b2_c22.png", "kx_woman.png": "b2_c23.png",
    "kx_youngster.png": "b2_c11.png", "kx_schoolboy.png": "b2_c14.png", "kx_lass.png": "b2_c16.png",
    "kx_schoolgirl.png": "b2_c16.png", "hg_girl2.png": "b2_c16.png", "kx_teenager.png": "b2_c19.png",
    "kx_roller_m.png": "b2_c12.png", "kx_roller_f.png": "b2_c15.png",
    "kx_preschooler_m.png": "b2_c153.png", "kx_preschooler_f.png": "b2_c154.png", "kx_twins.png": "b2_c9.png",
    "kx_ace_m.png": "b2_c30.png", "kx_ace_f.png": "b2_c31.png",
    "kx_rising_star_m.png": "b2_c30.png", "kx_rising_star_f.png": "b2_c31.png",
    "kx_veteran_m.png": "b2_c32.png", "kx_veteran_f.png": "b2_c33.png", "kx_gentleman.png": "b2_c44.png",
    "kx_blackbelt.png": "b2_c46.png", "kx_hiker.png": "b2_c64.png", "kx_backpacker.png": "b2_c48.png",
    "kx_worker_1.png": "b2_c67.png", "kx_worker_2.png": "b2_c67.png", "kx_fisher.png": "b2_c63.png",
    "kx_scientist_m.png": "b2_c73.png", "kx_scientist_f.png": "b2_c74.png",
    "kx_breeder_m.png": "b2_c34.png", "kx_breeder_f.png": "b2_c35.png", "kx_pokefan_m.png": "b2_c24.png",
    "kx_lady.png": "b2_c17.png", "kx_clerk.png": "b2_c79.png", "hg_policeman.png": "b2_c72.png",
    "hg_delivery.png": "b2_c70.png", "pt_swimmerm.png": "b2_c40.png", "pt_swimmerw.png": "b2_c41.png",
}
B2_BY_NAME = [   # (name starts, stand-in sheet) -> Black 2 sheet: where one stand-in sheet covers several looks
    ("Old man", "kx_gentleman.png", "b2_c25.png"), ("Old man", "kx_veteran_m.png", "b2_c25.png"),
    ("Old woman", "kx_veteran_f.png", "b2_c29.png"), ("Dragon Ascent", "kx_veteran_f.png", "b2_c29.png"),
    ("Draco Meteor", "kx_veteran_m.png", "b2_c25.png"),
    ("Boy", "kx_youngster.png", "b2_c10.png"), ("Girl", "kx_lass.png", "b2_c16.png"), ("Lass", "kx_lass.png", "b2_c15.png"),
    ("Hiker", "kx_backpacker.png", "b2_c64.png"), ("Herb seller", "kx_hiker.png", "b2_c64.png"), ("Backpacker", "kx_backpacker.png", "b2_c49.png"),
    ("Janitor", "kx_worker_1.png", "b2_c69.png"), ("Janitor", "kx_worker_2.png", "b2_c69.png"),
    ("Nursery Lady", "kx_breeder_f.png", "b2_c23.png"), ("Chef", "kx_man_2.png", "b2_c66.png"),
    ("Office Worker", "kx_tourist_m.png", "b2_c52.png"), ("Office Worker", "kx_lady.png", "b2_c53.png"),
    ("Shopkeeper", "kx_clerk.png", "b2_c77.png"), ("Malasada counter", "kx_waitress.png", "b2_c43.png"),
]
B2_KEEP = ("Kagetora", "Kantonian Gym", "Trial Guide", "Fan Club Chairman", "Mantine Surf", "Surf Spot",
           "Glaceon User", "Vaporeon User", "Leafeon User", "Jolteon User", "Umbreon User", "Flareon User", "Espeon User",
           "Sylveon User", "Swimmer")   # (Gemini's, or a beach Swimmer: Black 2's swimmers are in the water)


def _b2_look(text, sheet):
    t = str(text)
    if sheet in ("pt_swimmerm.png", "pt_swimmerw.png"):   # (a Swimmer out at sea: Black 2's head in the water)
        return B2_SHEET[sheet]
    if t.startswith(B2_KEEP):
        return None
    for start, was, now in B2_BY_NAME:
        if sheet == was and t.startswith(start):
            return now
    return B2_SHEET.get(sheet)


_b2n = 0
for _k, _m in MAPS.items():
    _places = [_m] + list((_m.get("rooms") or {}).values())
    for _sm in _m.get("story_maps") or []:
        if isinstance(_sm.get("map"), dict):
            _places += [_sm["map"]] + list((_sm["map"].get("rooms") or {}).values())
    for _pl in _places:
        for _p in _pl.get("people", []):
            for _o in (_p if isinstance(_p, list) else [_p]):
                if isinstance(_o, dict) and str(_o.get("_look", "")).startswith("sheet:"):
                    _new = _b2_look(_o.get("text", ""), _o["_look"][6:])
                    if _new:
                        _o["_look"] = "sheet:" + _new
                        _b2n += 1
print("  (people in Black 2's class sheets: %d)" % _b2n)

# Jordan 12-08 (README "remaining basic trainer classes walk on Gen 4 sheets"): a class Black 2's sheets didn't cover
# walks on the nearest sheet in order Ultra Moon -> Black 2 -> Platinum pt_* / HGSS hg_*; Gemini only for named people,
# per-Eeveelution looks and Rainbow Rocket. The Kantonian Gym is Black 2's Battle Girl / Black Belt. No Gen 4 sheet is
# a Swimmer on the sand (theirs are heads in the water: Jordan 12-09, Kalos's fan-made kx_swimmer sheets suit them) or a
# Punk Girl, so that one stays for Gemini.
LATE_SHEET = [   # (name starts, stand-in sheet or None for any) -> sheet
    ("Kantonian Gym Leader", None, "b2_c46.png"), ("Kantonian Gym", None, "b2_c47.png"),
    ("Mantine Surf", None, "pt_girl4.png"), ("Surf Spot", None, "pt_sportsman.png"),
    ("Trial Guide", "kx_ace_f.png", "hg_picnicgirl.png"), ("Trial Guide", "kx_ace_m.png", "pt_campboy.png"),
    ("Dancer", None, "hg_dancer.png"), ("Masseuse", None, "hg_assistantw.png"),
    ("Golf Buddies", None, "pt_girl4.png"), ("Ferry", None, "pt_seaman.png"), ("Sailor", None, "pt_seaman.png"),
]
_g4n = 0
for _k, _m in MAPS.items():
    _places = [_m] + list((_m.get("rooms") or {}).values())
    for _sm in _m.get("story_maps") or []:
        if isinstance(_sm.get("map"), dict):
            _places += [_sm["map"]] + list((_sm["map"].get("rooms") or {}).values())
    for _pl in _places:
        for _p in _pl.get("people", []):
            for _o in (_p if isinstance(_p, list) else [_p]):
                if isinstance(_o, dict) and str(_o.get("_look", "")).startswith("sheet:"):
                    _t = str(_o.get("text", ""))
                    for _start, _was, _now in LATE_SHEET:
                        if _t.startswith(_start) and (_was is None or _o["_look"][6:] == _was):
                            _o["_look"] = "sheet:" + _now
                            _g4n += 1
                            break
print("  (classes on Black 2 / Gen 4 sheets after the Black 2 pass: %d)" % _g4n)


# ---------------------------------------------------------------- Sharpedo Jet's sea rocks (12-09, Jordan: "do the small extras as one batch")
# Ultra Moon's own placed models 0x0d / 0x0e on Route 15 (kanto_handoff/alola_rom_tools/ride_obstacles.py --all: twelve,
# all at the sea's level): the rocks in the water Sharpedo Jet smashes ("smash through rocks in the water", Bulbapedia's
# Poke Ride page). Each is barred till Grimsley registers Sharpedo Jet, drawn as its own model (smexport3d.py --only:
# assets/3d/unova/prop_sm_r15_rock_<x>_<y>.npz) - the scene was re-exported without them (--skip=0x0d,0x0e), so a smashed
# rock is gone. The four on the walk grid's rock ("c") near the south islands open a channel once smashed.
SEA_ROCKS = [(59, 32), (76, 87), (23, 45), (29, 61), (25, 38), (78, 77), (46, 80), (79, 86), (81, 85), (35, 35), (27, 77), (33, 83)]
_r15 = MAPS["ALOLA_ROUTE_15"]
_rows_set(_r15, [(x, y) for x, y in SEA_ROCKS if _r15["art"][y][x] == "c"], "o")
for _x, _y in SEA_ROCKS:
    _bar(_r15, [(_x, _y)], ["al_ride_sharpedo"], ["(A rock juts out of the sea.)", "(Sharpedo Jet could smash it!)"],
         look="prop:sm_r15_rock_%d_%d" % (_x, _y))


# ---------------------------------------------------------------- Alola's own Gen 5 sheets (12-10, Jordan: RegentOfRaios's)
# dev/builders/import_kanto_regent_sheets.py -> g5_alola_<who>.png. The named people (Acerola, Mina, Ilima, Kahili, Wicke,
# Lusamine) are swapped in src/core/sprite_paths.SWAP; the classes are here (the map people) and in dungeon_sprites.json
# trainers_ALOLA (the route trainers). A Swimmer out at sea keeps Black 2's head in the water.
G5_ALOLA = [   # (name starts, sheet now or None for any) -> Alola's sheet
    ("Veteran", "b2_c32.png", "g5_alola_veteran_m.png"), ("Veteran", "b2_c33.png", "g5_alola_veteran_f.png"),
    ("Veteran", "kx_veteran_m.png", "g5_alola_veteran_m.png"), ("Veteran", "kx_veteran_f.png", "g5_alola_veteran_f.png"),
    ("Rising Star", "b2_c30.png", "g5_alola_rising_star_m.png"), ("Rising Star", "b2_c31.png", "g5_alola_rising_star_f.png"),
    ("Rising Star", "kx_rising_star_m.png", "g5_alola_rising_star_m.png"),
    ("Rising Star", "kx_rising_star_f.png", "g5_alola_rising_star_f.png"),
    ("Swimmer", "kx_swimmer_f.png", "g5_alola_swimmer_f.png"),
    ("Sightseer", "b2_c49.png", "g5_alola_sightseer_f.png"), ("Sightseer", "kx_backpacker.png", "g5_alola_sightseer_f.png"),
    ("Punk Girl", None, "g5_alola_punk_girl.png"), ("Punk Guy", None, "g5_alola_punk_guy.png"),
    ("", "b2_c64.png", "g5_alola_hiker.png"), ("", "b2_c11.png", "g5_alola_youngster.png"),   # (diegowt's, 12-10: anyone in
    ("", "b2_c72.png", "g5_alola_police_officer.png"),                                     #  that Black 2 class sheet)
]
_g5n = 0
for _k, _m in MAPS.items():
    _places = [_m] + list((_m.get("rooms") or {}).values())
    for _sm in _m.get("story_maps") or []:
        if isinstance(_sm.get("map"), dict):
            _places += [_sm["map"]] + list((_sm["map"].get("rooms") or {}).values())
    for _pl in _places:
        for _p in _pl.get("people", []):
            for _o in (_p if isinstance(_p, list) else [_p]):
                if isinstance(_o, dict) and str(_o.get("_look", "")).startswith("sheet:"):
                    _t = str(_o.get("text", "")) or str((_o.get("battle") or {}).get("name", ""))
                    for _start, _was, _now in G5_ALOLA:
                        if _t.startswith(_start) and (_was is None or _o["_look"][6:] == _was):
                            _o["_look"] = "sheet:" + _now
                            _g5n += 1
                            break
print("  (classes on Alola's own Gen 5 sheets: %d)" % _g5n)
