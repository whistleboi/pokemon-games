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

State: story_flags["roamers"] {"243": {"area": key, "hp": int or None, "status": str or None, "ko_hof": count or None}}.
"""
import random

# region: (the flag that lets them loose, [(species, level)])
ROAMERS = {"JOHTO": ("johto_beasts_fled", [(243, 40), (244, 40)])}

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
ROUTES = {"JOHTO": [k for k in NEXT if k.startswith("JOHTO_")], "KANTO": sorted(KANTO_NEXT)}
FIELDS = {"JOHTO": "JOHTO", "KANTO": "JOHTO"}   # (where they may roam: the region whose roamers they are)


def field_open(story, field):
    """May the roamers be in this region now? Johto: always (once loose); Kanto: only once you're Johto's Champion."""
    if field == "KANTO":
        return story.is_region_champion("JOHTO")
    return field in ROUTES

# Where each route sits on the region's town map (map_points.json "region_maps" JOHTO, 480 x 320 pixels).
MAP_AT = {
    "JOHTO_ROUTE_29": (355, 220), "JOHTO_ROUTE_30": (323, 178), "JOHTO_ROUTE_31": (306, 140),
    "JOHTO_ROUTE_32": (277, 190), "JOHTO_ROUTE_33": (272, 245), "JOHTO_ROUTE_34": (178, 240),
    "JOHTO_ROUTE_35": (200, 155), "JOHTO_ROUTE_36": (240, 122), "JOHTO_ROUTE_37": (233, 100),
    "JOHTO_ROUTE_38": (175, 83), "JOHTO_ROUTE_39": (136, 95), "JOHTO_ROUTE_42": (275, 82),
    "JOHTO_ROUTE_43": (310, 40), "JOHTO_ROUTE_44": (340, 87), "JOHTO_ROUTE_45": (373, 130),
    "JOHTO_ROUTE_46": (353, 190),
}
# Kanto's (its own map's 480 x 320 pixels): between the towns each route joins.
_KT = {"PALLET": (102, 238), "VIRIDIAN": (102, 174), "PEWTER": (110, 57), "CERULEAN": (322, 50), "VERMILION": (322, 192),
       "LAVENDER": (378, 128), "CELADON": (259, 128), "SAFFRON": (322, 126), "FUCHSIA": (284, 258), "CINNABAR": (102, 296),
       "LEAGUE": (29, 42)}
KANTO_AT = {"1": (102, 206), "2": (106, 115), "3": (170, 52), "4": (260, 48), "5": (322, 88), "6": (322, 160), "7": (290, 128),
            "8": (350, 128), "9": (360, 50), "10": (380, 80), "10_SOUTH": (380, 105), "11": (350, 192), "12": (380, 175),
            "13": (360, 225), "14": (335, 245), "15": (310, 258), "16": (215, 128), "17": (215, 200), "18": (250, 258),
            "21": (102, 268), "22": (65, 174), "23": (29, 105), "24": (322, 25), "25": (380, 15)}
MAP_AT.update({f"KANTO_ROUTE_{k}": v for k, v in KANTO_AT.items()})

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
    if not spec or not story.story_flags.get(spec[0]):
        return {}
    st = _state(story)
    out = {}
    for pid, level in spec[1]:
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
    region = next((r for r, spec in ROAMERS.items() if any(p == pid for p, _ in spec[1])), None)
    e = _state(story).get(str(pid))
    if e is None or region is None:
        return
    if _owned(story, pid):
        e["caught"] = True
        return
    hp = int(getattr(mon, "current_hp", 0) or 0)
    if hp <= 0:
        e.update(ko_hof=_hof_count(story, region), hp=None, status=None)
        return
    e.update(hp=hp, status=getattr(mon, "status", None) or None)
    e["area"] = random.choice(ROUTES[field_of(e["area"]) or region])   # (it runs off anywhere in the region it's in)
    e.pop("_seen", None)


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


def markers(story, region):
    """[(species, map position)] for the Town Map of region (Kanto's shows Johto's two when they roam there)."""
    owner = FIELDS.get(region)
    if not owner or not field_open(story, region):
        return []
    return [(pid, MAP_AT[e["area"]]) for pid, e in loose(story, owner).items() if e["area"] in MAP_AT and field_of(e["area"]) == region]
