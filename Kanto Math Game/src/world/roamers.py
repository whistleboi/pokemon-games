"""Roaming legends (Jordan 12-13: "roaming like canon on the walked routes, with the Pokegear map marker and kept HP").

HeartGold / SoulSilver: once Raikou and Entei bolt from the Burned Tower they roam Johto's land routes at Lv 40.
- Each time you arrive somewhere new, each one moves on to a route next to the one it was on; when you fly (or it
  runs from a battle) it jumps to any of them (Gen IV's rule).
- On its route it now and then turns up among the wild Pokemon walking the grass (CHANCE a Pokemon that appears, once a
  visit), as one more Pokemon there.
- In battle it runs on its first turn unless something holds it (Mean Look, Block, Spider Web, a binding move, Shadow Tag,
  Arena Trap) or it is asleep or frozen (battle.py WildBattleState.opponent_attack).
- What you did to it stays: its HP and status are kept from one meeting to the next.
- Caught: gone for good. Knocked out: gone until you next enter the Hall of Fame (Gen IV).
- The Town Map (Pokegear) shows where each one is (region_map.py draws its icon on its route).

Kanto too (Jordan 12-13, with the Kanto lane): the same two - no others - roam Kanto's land routes while you are in Kanto,
once you are Johto's Champion (and they are loose and uncaught). Going from one region to the other, each one comes
along to a random route of the region you are in; back in Johto they roam Johto again.

Sinnoh too (Platinum, Sinnoh G4 12-14): Mesprit, once you meet it in Verity Cavern after the Spear Pillar, and Cresselia,
once you meet it on Fullmoon Island, flee and roam Sinnoh's land routes (201-218, 221, 222) at Lv 50 - each let loose by its
own flag (meeting it: event {"world": "roamers", "flee": species}). Caught or knocked out, each counts as done where you met
it (its old boss flag: the Lake Guardians quest, the Fullmoon Island step).

Hoenn too (Emerald, Hoenn G13 12-14): the Eon Pokemon you weren't given - Latias in Omega Ruby, Latios in Alpha
Sapphire - flees when you meet it on Southern Island and roams Hoenn's routes, land and sea (101-134), at Lv 40 as in
Emerald; caught or knocked out, Southern Island's step is done (southern_island_eon_caught). Event {"world": "roamers",
"flee": "other_eon"} (this story's other Eon Pokemon).

Kalos too (X, Kalos G3 12-14): the Kanto bird of your starter's line (Chespin's -> Articuno, Fennekin's -> Zapdos,
Froakie's -> Moltres) meets you as you leave Lumiose Station with the TMV Pass after the League, flees, and roams Kalos's
routes (1-22) at Lv 70. It always flees; after 11 meetings in all (the first counted) it settles in the Sea Spirit's Den
(SETTLE: its flag "xy_kanto_bird_den"), the one place it stays to battle. Caught while it roams: the den's step is
done (xy_kanto_bird). Knocked out, it isn't: it roams again after the next Hall of Fame.

State: story_flags["roamers"] {"243": {"area": key, "hp": int or None, "status": str or None, "ko_hof": count or None}}.
"""
import random

# region: (the flag that lets them loose, [(species, level)])
ROAMERS = {"JOHTO": ("johto_beasts_fled", [(243, 40), (244, 40)]),
           # (Sinnoh's two have a flag each - (species, level, the flag that lets it loose); None: no flag for the region)
           "SINNOH": (None, [(481, 50, "sinnoh_mesprit_roaming"), (488, 50, "sinnoh_cresselia_roaming")]),
           "HOENN": (None, [(380, 40, "hoenn_latias_roaming"), (381, 40, "hoenn_latios_roaming")]),
           "KALOS": (None, [(144, 70, "xy_bird_roaming_144"), (145, 70, "xy_bird_roaming_145"), (146, 70, "xy_bird_roaming_146")])}
# Meeting a Sinnoh roamer: its lines, its flag, and the flag it sets when caught or knocked out (where it was met).
FLEE = {481: ("MESPRIT", "sinnoh_mesprit_roaming", "LAKE_VERITY_boss_defeated"),
        488: ("CRESSELIA", "sinnoh_cresselia_roaming", "FULLMOON_ISLAND_boss_defeated"),
        380: ("LATIAS", "hoenn_latias_roaming", "southern_island_eon_caught"),
        381: ("LATIOS", "hoenn_latios_roaming", "southern_island_eon_caught"),
        144: ("ARTICUNO", "xy_bird_roaming_144", "xy_kanto_bird"),
        145: ("ZAPDOS", "xy_bird_roaming_145", "xy_kanto_bird"),
        146: ("MOLTRES", "xy_bird_roaming_146", "xy_kanto_bird")}
# A roamer that stops roaming after so many meetings (the first, where it fled, counted) and waits somewhere: X's bird.
SETTLE = {144: (11, "xy_kanto_bird_den"), 145: (11, "xy_kanto_bird_den"), 146: (11, "xy_kanto_bird_den")}

# The routes they roam (HGSS: Johto's land routes 29-39, 42-46) and which are next to which (joined directly or through
# one town, cave or forest between them).
NEXT = {
    "JOHTO_ROUTE_29": ["JOHTO_ROUTE_30", "JOHTO_ROUTE_46"],
    "JOHTO_ROUTE_30": ["JOHTO_ROUTE_29", "JOHTO_ROUTE_31"],
    "JOHTO_ROUTE_31": ["JOHTO_ROUTE_30", "JOHTO_ROUTE_32", "JOHTO_ROUTE_36", "JOHTO_ROUTE_45"],
    "JOHTO_ROUTE_32": ["JOHTO_ROUTE_31", "JOHTO_ROUTE_33", "JOHTO_ROUTE_36"],
    "JOHTO_ROUTE_33": ["JOHTO_ROUTE_32", "JOHTO_ROUTE_34"],
    "JOHTO_ROUTE_34": ["JOHTO_ROUTE_33", "JOHTO_ROUTE_35"],
    "JOHTO_ROUTE_35": ["JOHTO_ROUTE_34", "JOHTO_ROUTE_36"],
    "JOHTO_ROUTE_36": ["JOHTO_ROUTE_31", "JOHTO_ROUTE_32", "JOHTO_ROUTE_35", "JOHTO_ROUTE_37"],
    "JOHTO_ROUTE_37": ["JOHTO_ROUTE_36", "JOHTO_ROUTE_38", "JOHTO_ROUTE_42"],
    "JOHTO_ROUTE_38": ["JOHTO_ROUTE_37", "JOHTO_ROUTE_39", "JOHTO_ROUTE_42"],
    "JOHTO_ROUTE_39": ["JOHTO_ROUTE_38"],
    "JOHTO_ROUTE_42": ["JOHTO_ROUTE_37", "JOHTO_ROUTE_38", "JOHTO_ROUTE_43", "JOHTO_ROUTE_44"],
    "JOHTO_ROUTE_43": ["JOHTO_ROUTE_42", "JOHTO_ROUTE_44"],
    "JOHTO_ROUTE_44": ["JOHTO_ROUTE_42", "JOHTO_ROUTE_43", "JOHTO_ROUTE_45"],
    "JOHTO_ROUTE_45": ["JOHTO_ROUTE_31", "JOHTO_ROUTE_44", "JOHTO_ROUTE_46"],
    "JOHTO_ROUTE_46": ["JOHTO_ROUTE_29", "JOHTO_ROUTE_45"],
}

# Kanto's walked land routes (not 19 and 20, the sea), joined through the towns between them or straight on (FireRed's map).
_KANTO_TOWNS = [("1", "21"), ("1", "2", "22"), ("2", "3"), ("4", "24", "5", "9"), ("6", "11"), ("8", "10_SOUTH", "12"),
                ("7", "16"), ("5", "6", "7", "8"), ("15", "18")]
_KANTO_LINKS = [("3", "4"), ("9", "10"), ("10", "10_SOUTH"), ("11", "12"), ("12", "13"), ("13", "14"), ("14", "15"),
                ("16", "17"), ("17", "18"), ("22", "23"), ("24", "25")]
KANTO_NEXT = {}
for _grp in _KANTO_TOWNS + _KANTO_LINKS:
    for _a in _grp:
        KANTO_NEXT.setdefault(f"KANTO_ROUTE_{_a}", set()).update(f"KANTO_ROUTE_{_b}" for _b in _grp if _b != _a)
KANTO_NEXT = {k: sorted(v) for k, v in KANTO_NEXT.items()}
NEXT.update(KANTO_NEXT)
# Sinnoh's land routes as Platinum's roamers use them, joined directly or through the town, cave or lakefront between them.
_SN = {201: [202, 221], 202: [201, 203, 204, 218, 221], 203: [202, 204, 207, 218], 204: [202, 203, 205, 218], 205: [204, 206, 211],
       206: [205, 207, 211], 207: [203, 206, 208, 211, 216], 208: [207, 209, 211, 212, 216], 209: [208, 210, 212],
       210: [209, 211, 215], 211: [205, 206, 207, 208, 210, 216], 212: [208, 209, 213], 213: [212, 214, 222],
       214: [213, 215, 222], 215: [210, 214], 216: [207, 208, 211, 217], 217: [216], 218: [202, 203, 204], 221: [201, 202],
       222: [213, 214]}
SINNOH_NEXT = {f"SINNOH_ROUTE_{k}": [f"SINNOH_ROUTE_{v}" for v in vs] for k, vs in _SN.items()}
NEXT.update(SINNOH_NEXT)
# Hoenn's routes, land and sea, and which are next to which (Emerald's map: joined directly or through one town)
_HN = {101: [102, 103], 102: [101, 103, 104], 103: [101, 102, 110], 104: [102, 105, 115, 116], 105: [104, 106],
       106: [105, 107], 107: [106, 108], 108: [107, 109], 109: [108, 110, 134], 110: [103, 109, 134, 111, 117, 118],
       111: [110, 117, 118, 112, 113], 112: [111], 113: [111, 114], 114: [113, 115], 115: [114, 104, 116],
       116: [104, 115, 117], 117: [116, 110, 111, 118], 118: [110, 111, 117, 119, 123], 119: [118, 120], 120: [119, 121],
       121: [120, 122, 123, 124], 122: [121], 123: [118, 121], 124: [121, 125, 126, 127], 125: [124, 127], 126: [124, 127],
       127: [124, 125, 126, 128], 128: [127, 129], 129: [128, 130], 130: [129, 131], 131: [130, 132], 132: [131, 133],
       133: [132, 134], 134: [133, 109, 110]}
HOENN_NEXT = {f"HOENN_ROUTE_{k}": [f"HOENN_ROUTE_{v}" for v in vs] for k, vs in _HN.items()}
NEXT.update(HOENN_NEXT)
# Kalos's routes (X's map), joined through the town, forest or cave between them.
_KL_TOWNS = [(1,), (1, 2), (2, 3), (3, 4, 22), (4, 5, 13, 14, 16), (5, 6, 7), (7, 8), (8, 9), (8, 9, 10), (10, 11), (11, 12),
             (12, 13), (14, 15), (15, 16, 17), (17, 18), (18, 19), (19, 20, 21), (21, 22)]
KALOS_NEXT = {}
for _grp in _KL_TOWNS:
    for _a in _grp:
        KALOS_NEXT.setdefault(f"KALOS_ROUTE_{_a}", set()).update(f"KALOS_ROUTE_{_b}" for _b in _grp if _b != _a)
KALOS_NEXT = {k: sorted(v) for k, v in KALOS_NEXT.items()}
NEXT.update(KALOS_NEXT)
ROUTES = {"JOHTO": [k for k in NEXT if k.startswith("JOHTO_")], "KANTO": sorted(KANTO_NEXT), "SINNOH": sorted(SINNOH_NEXT),
          "HOENN": sorted(HOENN_NEXT), "KALOS": sorted(KALOS_NEXT)}
FIELDS = {"JOHTO": "JOHTO", "KANTO": "JOHTO", "SINNOH": "SINNOH", "HOENN": "HOENN", "KALOS": "KALOS"}   # (where they may roam: the region whose roamers they are)


def field_open(story, field):
    """May the roamers be in this region now? Johto: always (once loose); Kanto: only once you're Johto's Champion."""
    if field == "KANTO":
        return story.is_region_champion("JOHTO")
    return field in ROUTES

# Where each route sits on the region's town map (map_points.json "region_maps" JOHTO: the painted map, 1920 x 1149
# pixels, along each route's trail - dev/builders/painted_maps/johto.py ROUTE_AT, printed by its --wire).
MAP_AT = {
    "JOHTO_ROUTE_29": (1202, 748), "JOHTO_ROUTE_30": (1123, 664), "JOHTO_ROUTE_31": (1083, 522),
    "JOHTO_ROUTE_32": (990, 648), "JOHTO_ROUTE_33": (933, 838), "JOHTO_ROUTE_34": (813, 759),
    "JOHTO_ROUTE_35": (800, 593), "JOHTO_ROUTE_36": (901, 497), "JOHTO_ROUTE_37": (876, 430),
    "JOHTO_ROUTE_38": (728, 389), "JOHTO_ROUTE_39": (644, 443), "JOHTO_ROUTE_42": (996, 399),
    "JOHTO_ROUTE_43": (1083, 285), "JOHTO_ROUTE_44": (1186, 389), "JOHTO_ROUTE_45": (1281, 522),
    "JOHTO_ROUTE_46": (1234, 712),
}
# Kanto's (the painted map, 1920 x 1272 pixels, along each route's trail - dev/builders/painted_maps/kanto.py ROUTE_AT, printed by its --wire).
KANTO_AT = {"1": (638, 670), "2": (629, 450), "3": (771, 318), "4": (961, 252), "5": (1149, 363), "6": (1198, 562),
            "7": (1092, 462), "8": (1301, 490), "9": (1234, 280), "10": (1388, 366), "10_SOUTH": (1402, 484), "11": (1318, 678),
            "12": (1413, 707), "13": (1310, 823), "14": (1244, 892), "15": (1108, 897), "16": (871, 455), "17": (811, 694),
            "18": (926, 881), "21": (632, 908), "22": (546, 577), "23": (495, 377), "24": (1109, 165), "25": (1206, 130)}
MAP_AT.update({f"KANTO_ROUTE_{k}": v for k, v in KANTO_AT.items()})
# Sinnoh's: on each route's own square of Platinum's Town Map.
SINNOH_AT = {   # (on the painted map: painted_map.py sinnoh --wire prints these)
    201: (506, 1024), 202: (544, 986), 203: (582, 910), 204: (544, 841), 205: (582, 735), 206: (696, 758),
    207: (727, 872), 208: (841, 872), 209: (985, 872), 210: (1000, 682), 211: (779, 644), 212: (902, 1024),
    213: (1137, 1005), 214: (1190, 830), 215: (1076, 720), 216: (753, 492), 217: (696, 397), 218: (453, 910),
    221: (658, 1100), 222: (1267, 948)}
MAP_AT.update({f"SINNOH_ROUTE_{k}": v for k, v in SINNOH_AT.items()})
# (the same routes on the game's own pixel map, which the Poketch still shows: map_points.json "pixel_file")
POKETCH_AT = {f"SINNOH_ROUTE_{k}": v for k, v in {
    201: (112, 250), 202: (118, 230), 203: (136, 214), 204: (118, 195), 205: (146, 156), 206: (165, 175),
    207: (174, 204), 208: (205, 190), 209: (240, 182), 210: (238, 154), 211: (196, 136), 212: (240, 213),
    213: (300, 240), 214: (300, 195), 215: (273, 163), 216: (200, 90), 217: (184, 70), 218: (96, 209),
    221: (140, 270), 222: (335, 225)}.items()}
# Hoenn's, on its painted Town Map (dev/builders/painted_maps/hoenn.py --wire prints them).
HOENN_AT = {101: (391, 773), 102: (300, 712), 103: (457, 649), 104: (152, 653), 105: (152, 833), 106: (182, 981), 107: (391, 1011),
            108: (545, 1011), 109: (628, 951), 110: (628, 653), 111: (628, 325), 112: (539, 356), 113: (480, 176), 114: (258, 176),
            115: (152, 356), 116: (307, 475), 117: (510, 534), 118: (777, 534), 119: (808, 325), 120: (927, 283), 121: (1075, 356),
            122: (1105, 478), 123: (986, 534), 124: (1433, 415), 125: (1611, 386), 126: (1403, 527), 127: (1581, 593), 128: (1620, 712),
            129: (1611, 773), 130: (1463, 773), 131: (1285, 773), 132: (1075, 773), 133: (927, 773), 134: (747, 773)}
MAP_AT.update({f"HOENN_ROUTE_{k}": v for k, v in HOENN_AT.items()})
# Kalos's, on its painted Town Map (dev/builders/painted_maps/kalos.py --wire prints them).
KALOS_AT = {1: (1227, 981), 2: (1227, 859), 3: (1179, 758), 4: (1075, 623), 5: (863, 633), 6: (678, 644), 7: (618, 723),
            8: (423, 835), 9: (586, 932), 10: (303, 666), 11: (249, 570), 12: (499, 443), 13: (803, 449), 14: (972, 329),
            15: (1124, 302), 16: (1140, 449), 17: (1434, 454), 18: (1652, 546), 19: (1624, 650), 20: (1516, 824), 21: (1445, 699),
            22: (1255, 704)}
MAP_AT.update({f"KALOS_ROUTE_{k}": v for k, v in KALOS_AT.items()})

CHANCE = 0.25   # (ours: a Pokemon appearing on its route is it, once a visit)


def _state(story):
    return story.story_flags.setdefault("roamers", {})


def _hof_count(story, region):
    return sum(1 for r in story.story_flags.get("hall_of_fame_records") or [] if str(r.get("region", "")).upper() == region)


def _owned(story, pid):
    from src.world import beast_hunt
    return beast_hunt.owns(story, pid)


def loose(story, region="JOHTO"):
    """The roamers of a region out now: {species: entry}. Starts them (each on a random route) the first time."""
    spec = ROAMERS.get(region)
    if not spec or (spec[0] and not story.story_flags.get(spec[0])):
        return {}
    st = _state(story)
    out = {}
    for pid, level, *own in spec[1]:
        if own and not story.story_flags.get(own[0]):   # (a Sinnoh roamer: loose once you've met it)
            continue
        e = st.get(str(pid))
        if e is None:
            e = st[str(pid)] = {"area": random.choice(ROUTES[region]), "hp": None, "status": None, "ko_hof": None, "level": level}
        if e.get("caught") or _owned(story, pid):
            e["caught"] = True
            continue
        if e.get("ko_hof") is not None:
            if _hof_count(story, region) <= e["ko_hof"]:
                continue
            e.update(ko_hof=None, hp=None, status=None)   # (back after the next Hall of Fame)
        out[pid] = e
    return out


def region_of(area_key):
    """The region whose roamers roam this route (Kanto's routes: Johto's two), or None."""
    field = field_of(area_key)
    return FIELDS.get(field) if field else None


def field_of(area_key):
    return next((r for r, keys in ROUTES.items() if area_key in keys), None)


def on_arrive(story, area_key, flew=False):
    """You arrived at area_key: each roamer moves on (once per arrival). flew: they scatter anywhere."""
    st = _state(story)
    if st.get("_last") == area_key:
        return
    st["_last"] = area_key
    try:
        where = story.get_current_region()
    except Exception:
        where = None
    where = field_of(area_key) or (where if where in ROUTES else None)
    for region in ROAMERS:
        for pid, e in loose(story, region).items():
            now = field_of(e["area"])
            field = where if where and FIELDS.get(where) == region and field_open(story, where) else now
            if field != now or flew:   # (into the region you came to, or scattered by your flight: anywhere in it)
                e["area"] = random.choice(ROUTES[field])
            else:
                e["area"] = random.choice(NEXT.get(e["area"]) or ROUTES[field])
            e.pop("_seen", None)


def here(story, area_key):
    """The roamers on this route now: [(species, entry)]."""
    region, field = region_of(area_key), field_of(area_key)
    if not region or not field_open(story, field):
        return []
    return [(pid, e) for pid, e in loose(story, region).items() if e["area"] == area_key]


def make(game, pid, e):
    """The roamer as a wild Pokemon, with what it kept from last time."""
    from src.world import beast_hunt
    p = beast_hunt._make(game, pid, e.get("level", 40))
    if p is None:
        return None
    if e.get("hp") is not None:
        p.current_hp = max(1, min(int(e["hp"]), p.get_max_hp()))
    if e.get("status"):
        p.status = e["status"]
    p.roamer = int(pid)
    return p


def roll(game, area_key, rng):
    """A wild Pokemon appearing on a walked route: now and then the roamer there instead (once a visit)."""
    story = game.story_manager
    for pid, e in here(story, area_key):
        if not e.get("_seen") and rng.random() < CHANCE:
            mon = make(game, pid, e)
            if mon is not None:
                e["_seen"] = True
                return mon
    return None


def after_battle(game, mon):
    """Back from a battle with a roamer: keep its HP and status, or put it away (caught / knocked out); it runs off anywhere."""
    pid = getattr(mon, "roamer", None)
    if pid is None:
        return
    story = game.story_manager
    region = next((r for r, spec in ROAMERS.items() if any(p == pid for p, *_ in spec[1])), None)
    e = _state(story).get(str(pid))
    if e is None or region is None:
        return
    done = (FLEE.get(int(pid)) or (None, None, None))[2]
    if _owned(story, pid):
        e["caught"] = True
        if done:
            story.story_flags[done] = True   # (Platinum's two: done where you met them)
        return
    hp = int(getattr(mon, "current_hp", 0) or 0)
    if hp <= 0:
        e.update(ko_hof=_hof_count(story, region), hp=None, status=None)
        if done and int(pid) not in SETTLE:   # (X's bird: still to be caught, so its Journal step stays open)
            story.story_flags[done] = True
        return
    e.update(hp=hp, status=getattr(mon, "status", None) or None)
    if _settle(story, pid, e):
        return
    e["area"] = random.choice(ROUTES[field_of(e["area"]) or region])   # (it runs off anywhere in the region it's in)
    e.pop("_seen", None)


def _settle(story, pid, e):
    """One more meeting with a roamer that settles (SETTLE): enough, and it stops roaming and waits where it settles."""
    if int(pid) not in SETTLE:
        return False
    need, flag = SETTLE[int(pid)]
    e["met"] = int(e.get("met") or 0) + 1
    if e["met"] < need:
        return False
    story.story_flags[flag] = True
    story.story_flags.pop((FLEE.get(int(pid)) or (None, None))[1], None)   # (no longer loose: it waits there now)
    e.update(settled=True, hp=None, status=None)
    return True


def flees(battle):
    """In battle: the roamer runs on its turn unless held, asleep or frozen. Returns its lines, or None."""
    foe = battle.opponent_pokemon
    if getattr(foe, "roamer", None) is None or battle.opponent_hp <= 0 or battle.player_hp <= 0:
        return None
    if getattr(foe, "status", None) in ("sleep", "freeze"):
        return None
    v = battle.vol(foe)
    if v.get("no_escape") or v.get("trapped") or v.get("ingrain"):
        return None
    me = battle.player_pokemon
    if battle.ab(me) == "SHADOWTAG" or (battle.ab(me) == "ARENATRAP" and "FLYING" not in (foe.types or [])):
        return None
    return [f"Foe {foe.display_name.upper()} fled!"]


def markers(story, region, at=None):
    """[(species, map position)] for the Town Map of region (Kanto's shows Johto's two when they roam there). at: another map's
    route spots than the Town Map's (POKETCH_AT)."""
    at = MAP_AT if at is None else at
    owner = FIELDS.get(region)
    if not owner or not field_open(story, region):
        return []
    return [(pid, at[e["area"]]) for pid, e in loose(story, owner).items() if e["area"] in at and field_of(e["area"]) == region]


def event(state_, ev, lines, show):
    """Meeting a roamer where it lives (Platinum's two; Hoenn's other Eon Pokemon): it flees, and roams the region's
    routes from now on. Event {"world": "roamers", "flee": species | "other_eon"}."""
    story = state_.game.story_manager
    pid = ev.get("flee")
    if pid == "other_eon":   # (Hoenn: the Eon Pokemon of the other story)
        from src.world import hoenn as _hoenn
        pid = (_hoenn.info(story) or {}).get("other_eon_id", 380)
    pid = int(pid or 0)
    name, flag, _done = FLEE.get(pid, (None, None, None))
    if not flag:
        show(list(lines or []) or ["..."])
        return
    region = next(r for r, spec in ROAMERS.items() if any(p == pid for p, *_ in spec[1]))
    story.story_flags[flag] = True
    e = loose(story, region).get(pid)
    if e is not None:
        e["area"] = random.choice(ROUTES[region])   # (it flees somewhere in the region)
        if int(pid) in SETTLE:
            e["met"] = 1   # (this meeting counts: X's bird settles after 11 in all)
    show(list(lines or []) + [f"{name} fled!", f"{name} is now roaming {region.title()}!"])
