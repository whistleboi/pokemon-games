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
ROUTES = {"JOHTO": list(NEXT)}

# Where each route sits on the region's town map (map_points.json "region_maps" JOHTO, 480 x 320 pixels).
MAP_AT = {
    "JOHTO_ROUTE_29": (355, 220), "JOHTO_ROUTE_30": (323, 178), "JOHTO_ROUTE_31": (306, 140),
    "JOHTO_ROUTE_32": (277, 190), "JOHTO_ROUTE_33": (272, 245), "JOHTO_ROUTE_34": (178, 240),
    "JOHTO_ROUTE_35": (200, 155), "JOHTO_ROUTE_36": (240, 122), "JOHTO_ROUTE_37": (233, 100),
    "JOHTO_ROUTE_38": (175, 83), "JOHTO_ROUTE_39": (136, 95), "JOHTO_ROUTE_42": (275, 82),
    "JOHTO_ROUTE_43": (310, 40), "JOHTO_ROUTE_44": (340, 87), "JOHTO_ROUTE_45": (373, 130),
    "JOHTO_ROUTE_46": (353, 190),
}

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
    return next((r for r, keys in ROUTES.items() if area_key in keys), None)


def on_arrive(story, area_key, flew=False):
    """You arrived at area_key: each roamer moves on (once per arrival). flew: they scatter anywhere."""
    st = _state(story)
    if st.get("_last") == area_key:
        return
    st["_last"] = area_key
    for region in ROAMERS:
        for pid, e in loose(story, region).items():
            e["area"] = random.choice(ROUTES[region]) if flew else random.choice(NEXT.get(e["area"]) or ROUTES[region])
            e.pop("_seen", None)


def here(story, area_key):
    """The roamers on this route now: [(species, entry)]."""
    region = region_of(area_key)
    return [(pid, e) for pid, e in loose(story, region).items() if e["area"] == area_key] if region else []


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
    e["area"] = random.choice(ROUTES[region])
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
    """[(species, map position)] for the Town Map."""
    return [(pid, MAP_AT[e["area"]]) for pid, e in loose(story, region).items() if e["area"] in MAP_AT]
