"""Hisui's area entries (12-01): assets/hisui_area_data.json STORY_PROGRESSION, one per walked map in
dev/builders/town_maps/hisui.py - its name (the game's own place name), town or route, its ways out (travel options
and the route menu's exits, as the walker needs them: an exit only works if the area lists its target), its wild pool
(dev/builders/hisui_wild.py), and story bosses (the Nobles: "area_boss"). Then the wild pools.

    python dev/builders/hisui_areas.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, GAME)

TOWNS = {"PRELUDE_BEACH", "HISUI_JUBILIFE"}
NAMES = {"HISUI_JUBILIFE": "Jubilife Village", "OREBURROW_TUNNEL": "Oreburrow Tunnel", "HISUI_LAKE_VERITY": "Lake Verity",
         "SANDGEM_FLATS_SOUTH": "Sandgem Flats", "THE_HEARTWOOD_NORTH": "The Heartwood", "NATURES_PANTRY": "Nature's Pantry",
         "CASTAWAY_SHORE": "Castaway Shore", "GINKGO_LANDING": "Ginkgo Landing",
         # (batch 4, hisui-2: the Highlands maps whose first place label is a neighbour's)
         "MOONVIEW_ARENA": "Moonview Arena", "SACRED_PLAZA": "Sacred Plaza", "SONOROUS_PATH": "Sonorous Path",
         "ANCIENT_QUARRY": "Ancient Quarry", "WAYWARD_WOOD": "Wayward Wood", "WAYWARD_CAVE": "Wayward Cave"}
CONDITIONS = {("HISUI_JUBILIFE", "ASPIRATION_HILL"): "received_starter_hisui",
              ("HISUI_JUBILIFE", "GOLDEN_LOWLANDS"): "world:hisui_story:rank:2",
              ("HISUI_JUBILIFE", "GINKGO_LANDING"): "world:hisui_story:rank:3",
              ("HISUI_JUBILIFE", "WAYWARD_WOOD"): "world:hisui_story:rank:4"}   # (batch 4: the Highlands Camp)
CAMP_MAPS = {"SCARLET_BOG", "TOMBOLO_WALK", "SONOROUS_PATH", "MOONVIEW_ARENA"}   # (batch 4: Mountain Camp, Summit Camp)   # (TOMBOLO_WALK: the Coastlands Camp)   # (a second camp in an area, with its own way back to Jubilife: Bogbound Camp)
BOSSES = {   # (the Nobles: a boss battle on the map's boss_spot, fought as a Noble battle - src/world/noble.py)
    "GRANDTREE_ARENA": {"id": 900, "name": "Noble Kleavor", "level": 18, "victory_flag": "hi_kleavor_calmed",
                        "condition": "hi_irida_battled", "no_catch": True,
                        "noble": {"gauge": 4, "balm": "FOREST_BALM"},
                        "won": ["Kleavor's frenzy fades. It shakes its axes, looks at you... and lowers them.",
                                "Lian: Lord Kleavor! You're yourself again!"]},
    "URSAS_RING": {"id": 901, "name": "Calaba's Ursaluna", "level": 26, "victory_flag": "hi_ursaluna_calmed",
                   "condition": "hi_calaba_task", "no_catch": True, "noble": {"gauge": 3, "balm": "MARSH_BALM"},
                   "won": ["Ursaluna's growling stops. It sniffs the balm... and sits down with a happy huff."]},
    "DIAMOND_SETTLEMENT": {"id": 2047, "name": "Noble Lilligant", "level": 30, "victory_flag": "hi_lilligant_calmed",
                           "condition": "hi_ride_ursaluna", "no_catch": True, "noble": {"gauge": 5, "balm": "MARSH_BALM"},
                           "won": ["Lilligant's wild dance slows... and it bows, calm again.",
                                   "Arezu: Lord Lilligant!"]},
    "FIRESPIT_ISLAND": {"id": 2040, "name": "Noble Arcanine", "level": 36, "victory_flag": "hi_arcanine_calmed",
                        "condition": "hi_volcano_balms", "no_catch": True, "noble": {"gauge": 5, "balm": "VOLCANO_BALM"},
                        "won": ["The fire round Arcanine dies down. It lifts its head - a lord, calm at last.",
                                "Palina: Lord Arcanine!"]},
    # (batch 4, hisui-2: the Noble Electrode at Moonview Arena)
    "MOONVIEW_ARENA": {"id": 2042, "name": "Noble Electrode", "level": 46, "victory_flag": "hi_electrode_calmed",
                       "condition": "hi_mountain_balms", "no_catch": True, "noble": {"gauge": 5, "balm": "MOUNTAIN_BALM"},
                       "won": ["Electrode's crackling dies down. It spins once, slowly... and rolls to a calm stop.",
                               "Melli: Lord Electrode!"]},
}


def name_of(key, geo_key, geo):
    if key in NAMES:
        return NAMES[key]
    places = [p["name"] for p in geo[geo_key].get("places", []) if p.get("name") and "?" not in p["name"]]
    return (places[0] if places else key.replace("_", " ").title()).replace("�", "'")


def main():
    from town_maps import hisui
    import hisui_wild
    geo = hisui.GEO
    rev = {v: k for k, v in hisui.KEYS.items()}
    p = os.path.join(GAME, "assets", "hisui_area_data.json")
    data = json.load(open(p, encoding="utf-8"))
    sp = data.setdefault("STORY_PROGRESSION", {})
    routes = []
    for key, m in hisui.MAPS.items():
        gk = rev.get(key, key)
        targets = list(dict.fromkeys(t for t in m["exits"].values() if not str(t).startswith(("OUT:", "ROOM:", "BOSS"))))
        for camp, _xy, rank, _name in hisui.CAMPS.values():   # (travel between the areas: Jubilife's gate, the camps)
            if key == "HISUI_JUBILIFE" and camp not in targets:
                targets.append(camp)
        if key in {c for c, _xy, _r, _n in hisui.CAMPS.values()} | CAMP_MAPS and "HISUI_JUBILIFE" not in targets:
            targets.append("HISUI_JUBILIFE")
        travel = [dict({"text": name_of(t, rev.get(t, t), geo), "target_area": t},
                       **({"condition": CONDITIONS[(key, t)]} if (key, t) in CONDITIONS else {})) for t in targets]
        e = {"area_type": "town" if key in TOWNS else "wild_route", "route_name": name_of(key, gk, geo), "region": "HISUI",
             "travel_options": travel, "next_area": targets[0] if targets else None}
        if key not in TOWNS:
            routes.append((key, gk))
            e.update({"battle_type": "cave" if m.get("theme") == "cave" else "grass",
                      "wild_pool_percentages": key + "_PERCENTAGES", "min_rounds": 1, "trainer_pool": []})
            e["route_menu"] = ([{"text": "CATCH WILD PKMN", "action": "CATCH", "condition": "has_balls", "color": "BLUE"},
                                {"text": "BATTLE WILD PKMN", "action": "BATTLE", "condition": "can_battle", "color": "GREEN"}]
                               + [{"text": t["text"], "action": "EXIT", "target_area": t["target_area"],
                                   "condition": "can_exit", "color": "RED"} for t in travel])
        if key in BOSSES:
            b = BOSSES[key]
            e["area_boss"] = b
            e["route_menu"].insert(0, {"text": "FACE " + b["name"].upper(), "action": "BOSS", "color": "PURPLE",
                                       "condition": b["condition"], "flag_condition": "not " + b["victory_flag"]})
        sp[key] = e
    json.dump(data, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hisui_wild.PLACES.clear()
    hisui_wild.PLACES.update(dict(routes))
    hisui_wild.main()


if __name__ == "__main__":
    main()
