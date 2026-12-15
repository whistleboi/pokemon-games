"""Hisui's area entries (12-01): assets/data/hisui_area_data.json STORY_PROGRESSION, one per walked map in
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
         "SANDGEM_FLATS_SOUTH": "Sandgem Flats", "THE_HEARTWOOD_NORTH": "The Heartwood (north)", "NATURES_PANTRY": "Nature's Pantry",
         "CASTAWAY_SHORE": "Castaway Shore", "GINKGO_LANDING": "Ginkgo Landing",
         # (batch 4, hisui-2: the Highlands maps whose first place label is a neighbour's)
         "MOONVIEW_ARENA": "Moonview Arena", "SACRED_PLAZA": "Sacred Plaza", "SONOROUS_PATH": "Sonorous Path",
         "ANCIENT_QUARRY": "Ancient Quarry", "WAYWARD_WOOD": "Wayward Wood", "HISUI_WAYWARD_CAVE": "Wayward Cave",
         # (batch 5: the Icelands)
         "WHITEOUT_VALLEY": "Whiteout Valley", "ICEPEAK_CAMP": "Icepeak Camp", "ICEPEAK_ARENA": "Icepeak Arena",
         "ICE_ROCK": "Arena's Approach", "HISUI_LAKE_ACUITY": "Lake Acuity", "SNOWPOINT_TEMPLE_1F": "Snowpoint Temple 1F",
         "SNOWPOINT_TEMPLE_2F": "Snowpoint Temple 2F", "SNOWPOINT_TEMPLE_TOP": "Snowpoint Temple (top)",
         # (batch 6, hisui-2)
         "ANCIENT_RETREAT": "Ancient Retreat", "HISUI_VERITY_CAVERN": "Verity Cavern", "HISUI_VALOR_CAVERN": "Valor Cavern",
         "HISUI_ACUITY_CAVERN": "Acuity Cavern", "STONE_PORTAL": "Stone Portal",
         "TEMPLE_OF_SINNOH": "Mount Coronet (summit)",   # (12-02, the encyclopedia's #8: four maps had one name)
         "TEMPLE_STAIRWAY": "Temple Stairway", "TEMPLE_STAIRWAY_TOP": "Temple Stairway (top)",
         "TEMPLE_OF_SINNOH_SKY": "Temple of Sinnoh",
         # (batch 7, hisui-2)
         "LAVA_DOME_SANCTUM": "Lava Dome Sanctum", "HISUI_TURNBACK_CAVE": "Turnback Cave",
         "SNOWPOINT_TEMPLE_B1": "Snowpoint Temple B1", "SNOWPOINT_TEMPLE_B2": "Snowpoint Temple B2",
         # (12-02, the encyclopedia's #2 / #8: maps whose own place isn't among their labels)
         "WINDSWEPT_RUN": "Windswept Run", "SANDGEM_FLATS_SOUTH": "Sandgem Flats (south)",
         "ICE_ROCK": "Icebound Falls (east)", "ARENAS_APPROACH": "Arena's Approach"}
CONDITIONS = {("HISUI_JUBILIFE", "ASPIRATION_HILL"): "received_starter_hisui",
              ("HISUI_JUBILIFE", "GOLDEN_LOWLANDS"): "world:hisui_story:rank:2",
              ("HISUI_JUBILIFE", "GINKGO_LANDING"): "world:hisui_story:rank:3",
              ("HISUI_JUBILIFE", "WAYWARD_WOOD"): "world:hisui_story:rank:4",   # (batch 4: the Highlands Camp)
              ("HISUI_JUBILIFE", "WHITEOUT_VALLEY"): "world:hisui_story:rank:5"}   # (batch 5: the Snowfields Camp)
BANISHED = "not:world:hisui_story:banished"   # (batch 6, hisui-2: every way back to Jubilife shut while you're banished)
CAMP_MAPS = {"SCARLET_BOG", "TOMBOLO_WALK", "SONOROUS_PATH", "MOONVIEW_ARENA", "ICEPEAK_CAMP"}   # (batch 4: Mountain Camp, Summit Camp)   # (TOMBOLO_WALK: the Coastlands Camp)   # (a second camp in an area, with its own way back to Jubilife: Bogbound Camp)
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
    # (batch 7, hisui-2: the post-game's legends - catchable; levels from the game's own tables)
    # (batch 8, hisui-2: Daybreak - Kochika's alpha Onix, request 258; Lv. 70: a scripted spawn, not in the file's tables)
    "OREBURROW_TUNNEL": {"id": 95, "name": "Alpha Onix", "level": 70, "victory_flag": "hi_db_onix_calmed",
                         "condition": "hi_db_onix_task", "won": ["The alpha Onix stops thrashing... and starts to dig."]},
    # (the mythicals: Shaymin, Darkrai (at night), Phione then Manaphy - PLA's requests; see town_maps/hisui.py batch 7)
    "FLOARO_GARDENS": {"id": 492, "name": "Shaymin", "level": 70, "victory_flag": "hi_shaymin_caught",
                       "condition": "hi_shaymin_task", "won": ["The flowers bloom again."]},
    "CLAMBERCLAW_CLIFFS": {"id": 491, "name": "Darkrai", "level": 70, "victory_flag": "hi_darkrai_caught",
                           "condition": "hi_darkrai_night", "won": ["The nightmare lifts."],
                           "variants": [{"when": ["hi_darkrai_task", "time:night"], "condition": "hi_darkrai_task"}]},
    "SEASIDE_HOLLOW": {"id": 490, "name": "Manaphy", "level": 50, "victory_flag": "hi_manaphy_caught",
                       "condition": "hi_phione1", "won": ["Manaphy's song fades."],
                       "variants": [{"when": ["hi_manaphy_caught"], "id": 489, "name": "Phione", "victory_flag": "hi_phione_again",
                                     "condition": "hi_manaphy_caught", "won": ["Phione swims off."]}]},   # (the first Phione: three at once, a horde - town_maps/hisui.py, Jordan 12-02)
    "GRUELING_GROVE": {"id": 416, "name": "Alpha Vespiquen", "level": 60, "victory_flag": "hi_vespiquen_beaten",
                       "condition": "hi_volo_lead", "won": ["The alpha Vespiquen drops - something gleams where it hovered."]},
    "LAVA_DOME_SANCTUM": {"id": 485, "name": "Heatran", "level": 70, "victory_flag": "hi_heatran_caught",
                          "condition": "hi_heatran_doused", "won": ["Heatran's glow dims. It's calm."]},   # (its four fires out first: Jordan 12-02)
    "SNOWPOINT_TEMPLE_B2": {"id": 486, "name": "Regigigas", "level": 70, "victory_flag": "hi_regigigas_caught",
                            "condition": "hi_plate_door", "won": ["Regigigas goes still."]},
    "HISUI_TURNBACK_CAVE": {"id": 487, "name": "Giratina", "level": 70, "victory_flag": "hi_giratina_caught",
                      "condition": "hi_spooky_plate", "won": ["The cave falls silent."]},
    "BONECHILL_WASTES": {"id": 641, "name": "Tornadus", "level": 70, "victory_flag": "hi_tornadus_caught",
                         "condition": "beat_hisui_champion", "won": ["The wind drops."]},
    "SANDS_REACH": {"id": 642, "name": "Thundurus", "level": 70, "victory_flag": "hi_thundurus_caught",
                    "condition": "beat_hisui_champion", "won": ["The thunderclouds part."]},
    "RAMANAS_ISLAND": {"id": 645, "name": "Landorus", "level": 70, "victory_flag": "hi_landorus_caught",
                       "condition": "beat_hisui_champion", "won": ["The ground stops shaking."]},
    "SCARLET_BOG": {"id": 905, "name": "Enamorus", "level": 70, "victory_flag": "hi_enamorus_caught",
                    "condition": "hi_forces3", "won": ["A warm breeze, and Enamorus settles."],
                    "variants": [{"when": ["hi_tornadus_caught", "hi_thundurus_caught", "hi_landorus_caught"],
                                  "condition": "beat_hisui_champion"}]},
    # (batch 6, hisui-2: Dialga or Palkia at the top of the temple stairway - caught to go on; then the other's Origin Forme
    #  at the altar, a Noble battle. Which is which: your ally (hi_ally_adaman: Dialga first; hi_ally_irida: Palkia))
    "TEMPLE_STAIRWAY_TOP": {"id": 483, "name": "Dialga", "level": 65, "victory_flag": "hi_legend1",
                            "condition": "hi_ultra_balls",
                            "won": ["The Red Chain flares - and the legend is yours."],
                            "variants": [{"when": ["hi_ally_irida"], "id": 484, "name": "Palkia"}]},
    "TEMPLE_OF_SINNOH_SKY": {"id": 484, "name": "Origin Palkia", "form": "origin", "level": 65, "victory_flag": "hi_origin_calmed",
                             "condition": "hi_origin_ball", "no_catch": True,
                             "noble": {"gauge": 6, "balm": "TIME_BALM"},
                             "won": ["The frenzy breaks. You throw the Origin Ball..."],
                             "variants": [{"when": ["hi_azure_flute"], "id": 493, "name": "Arceus", "form": "normal", "level": 75, "victory_flag": "hi_arceus", "condition": "hi_azure_flute", "noble": {"gauge": 7, "balm": "AZURE_BALM"}, "won": ["Arceus lowers its head."]}, {"when": ["hi_giratina1"], "id": 487, "name": "Origin Giratina", "form": "origin", "level": 70, "victory_flag": "hi_giratina2", "condition": "hi_giratina1", "noble": None, "won": ["Giratina sinks back into the rift..."]}, {"when": ["hi_volo7_battled"], "id": 487, "name": "Giratina", "form": "normal", "level": 70, "victory_flag": "hi_giratina1", "condition": "hi_volo7_battled", "noble": None, "won": ["Giratina reels - and changes shape!"]}, {"when": ["hi_ally_irida"], "id": 483, "name": "Origin Dialga", "form": "origin",
                                           "noble": {"gauge": 6, "balm": "SPACE_BALM"}}]},
    # (batch 6, hisui-2: the lake caverns' alphas - catchable, as in the game)
    "HISUI_VERITY_CAVERN": {"id": 2052, "name": "Alpha Goodra", "level": 58, "victory_flag": "hi_goodra_beaten",
                            "condition": "hi_cogita_duty",
                            "won": ["The alpha Goodra settles. Something stirs deeper in the cavern..."],
        "variants": [{"when": ["hi_plate_tasks"], "id": 481, "name": "Mesprit", "level": 70, "victory_flag": "hi_mesprit_caught", "condition": "hi_plate_tasks", "won": ["Mesprit is calm."]}]},
    "HISUI_VALOR_CAVERN": {"id": 904, "name": "Alpha Overqwil", "level": 58, "victory_flag": "hi_overqwil_beaten",
                           "condition": "hi_cogita_duty",
                           "won": ["The alpha Overqwil backs off. Something stirs deeper in the cavern..."],
        "variants": [{"when": ["hi_plate_tasks"], "id": 482, "name": "Azelf", "level": 70, "victory_flag": "hi_azelf_caught", "condition": "hi_plate_tasks", "won": ["Azelf is calm."]}]},
    "HISUI_ACUITY_CAVERN": {"id": 2049, "name": "Alpha Zoroark", "level": 58, "victory_flag": "hi_zoroark_beaten",
                            "condition": "hi_cogita_duty",
                            "won": ["The alpha Zoroark's illusion fades. Something stirs deeper in the cavern..."],
        "variants": [{"when": ["hi_plate_tasks"], "id": 480, "name": "Uxie", "level": 70, "victory_flag": "hi_uxie_caught", "condition": "hi_plate_tasks", "won": ["Uxie is calm."]}]},
    # (batch 4, hisui-2: the Noble Electrode at Moonview Arena)
    "SNOWPOINT_TEMPLE_TOP": {"id": 2050, "name": "Sabi's Braviary", "level": 54, "victory_flag": "hi_braviary_won",
                             "condition": "hi_sabi_battled", "no_catch": True,
                             "won": ["Braviary folds its wings and looks you over... and lowers its head."]},
    "ICEPEAK_ARENA": {"id": 2053, "name": "Noble Avalugg", "level": 56, "victory_flag": "hi_avalugg_calmed",
                      "condition": "hi_snow_balms", "no_catch": True, "noble": {"gauge": 5, "balm": "SNOW_BALM"},
                      "won": ["The great Avalugg's frenzy melts away. It settles, quiet as a glacier.",
                              "Gaeric: Lord Avalugg..."]},
    "MOONVIEW_ARENA": {"id": 2042, "name": "Noble Electrode", "level": 46, "victory_flag": "hi_electrode_calmed",
                       "condition": "hi_mountain_balms", "no_catch": True, "noble": {"gauge": 5, "balm": "MOUNTAIN_BALM"},
                       "won": ["Electrode's crackling dies down. It spins once, slowly... and rolls to a calm stop.",
                               "Melli: Lord Electrode!"],
        "variants": [{"when": ["hi_cresselia_task"], "id": 488, "name": "Cresselia", "level": 70, "victory_flag": "hi_cresselia_caught", "condition": "hi_cresselia_task", "noble": None, "no_catch": False, "won": ["Cresselia's glow softens."]}]},
}


def _plain(s):
    return "".join(c for c in str(s).lower() if c.isalnum())


def name_of(key, geo_key, geo):
    """A map's place name: NAMES, else the file's own place named like the map (a map is cut around its place), else the
    map's own name - never just the first label it holds, which can be a neighbour's (the encyclopedia's #2 / #8, 12-02)."""
    if key in NAMES:
        return NAMES[key]
    places = [str(p["name"]).replace("\ufffd", "'") for p in geo[geo_key].get("places", []) if p.get("name") and "?" not in p["name"]]
    own = next((p for p in places if _plain(p) == _plain(geo_key)), None)
    if own:
        return own
    words = geo_key.replace("_", " ").title().split()
    return " ".join(w.lower() if i and w in ("Of", "The", "And") else w for i, w in enumerate(words))


MMO_STEP = {"ha_area01": 1, "ha_area02": 2, "ha_area03": 3, "ha_area04": 4, "ha_area05": 5}


def outbreaks(hisui, hisui_wild):
    """Batch 8 (hisui-2): the massive mass outbreaks for src/world/hisui_outbreaks.py - town_maps/hisui_outbreaks.json
    (ploutbreaks.py, the file's tables) with our map keys, the Hisuian forms' own ids, and each area's camp."""
    src = json.load(open(os.path.join(HERE, "town_maps", "hisui_outbreaks.json"), encoding="utf-8"))["areas"]
    hisuian = hisui_wild._forms()
    out = {}
    for area, a in src.items():
        groups = {k: [{"rate": g["rate"], "waves": [{"rate": w["rate"], "levels": w["levels"],
                                                     "species": hisui_wild.our_id(w["species"], w["form"], hisuian)}
                                                    for w in g["waves"]]} for g in v]
                  for k, v in a["groups"].items()}
        spots = [[hisui._key(mk), x, y, fl] for mk, x, y, fl in a["spots"] if hisui._key(mk) in hisui.MAPS]
        out[area] = {"camp": hisui._key(hisui.CAMPS[area][0]), "spots": spots, "groups": groups}
    return {"source": src and "kanto_handoff/hisui_rom_tools/ploutbreaks.py", "areas": out}


def training():
    """Batch 8 (hisui-2): the Training Grounds' teams for src/world/hisui_training.py - town_maps/hisui_training.json
    (pltraining.py, the file's trainer files); moves our game lacks dropped (none today)."""
    src = json.load(open(os.path.join(HERE, "town_maps", "hisui_training.json"), encoding="utf-8"))
    moves = set(json.load(open(os.path.join(GAME, "assets", "data", "moves.json"), encoding="utf-8")))

    def keep(e):
        e = dict(e)
        e["moves"] = {k: [m for m in v if m in moves] for k, v in (e.get("moves") or {}).items()}
        if e.get("by_starter"):
            e["by_starter"] = {k: keep(v) for k, v in e["by_starter"].items()}
        return e
    return {"regular": {k: keep(v) for k, v in src["regular"].items()},
            "tenacity": {c: [dict(p, tiers=[keep(t) for t in p["tiers"]]) for p in ps] for c, ps in src["tenacity"].items()},
            "solitude": {k: keep(v) for k, v in src["solitude"].items()}}


# The Eternal Battle Reverie's themes (batch 8, hisui-2): the file's 44 names (script/arceus_challenge msg_arceus_list_000-043),
# in order; the pools are our pick from the Hisui Pokedex (the file keeps its lists in script bytecode). Points: PLA's
# 3-12 range - plain themes 3, harder ones 5-6, the legends 10-12.
TYPES = ["NORMAL", "FIRE", "WATER", "ELECTRIC", "GRASS", "ICE", "FIGHTING", "POISON", "GROUND", "FLYING", "PSYCHIC", "BUG",
         "ROCK", "GHOST", "DRAGON", "DARK", "STEEL", "FAIRY"]
REVERIE_LISTS = {
    "Future beginnings": (6, [387, 388, 389, 390, 391, 392, 393, 394, 395]),
    "Hisuian beginnings": (6, [722, 723, 2054, 155, 156, 2043, 501, 502, 2046]),
    "Nocturnal Pokemon": (5, [41, 42, 169, 92, 93, 94, 198, 430, 200, 429, 355, 356, 477, 197, 570, 571, 2048, 2049, 442, 425, 426]),
    "One-eyed Pokemon": (5, [201, 356, 81, 82, 462]),
    "Large-bodied Pokemon": (5, [143, 95, 208, 713, 2052, 901, 473, 464, 450, 130, 445, 2051]),
    "Climbing claws": (5, [215, 461, 903, 207, 472, 190, 424]),
    "Mechanical Pokemon": (5, [81, 82, 462, 137, 233, 474, 479, 436, 437, 100, 101, 2041, 2042, 476]),
    "Space and time": (12, [483, 484]),
    "Strange-shaped Pokemon": (6, [201, 442, 437, 433, 358, 476, 122]),
    "The banished Pokemon": (12, [487]),
    "Pokemon of the lakes": (10, [480, 481, 482]),
    "Tropical snow": (5, [459, 460, 712, 713, 361, 362, 478]),
    "Spear and shield": (6, [408, 409, 410, 411]),
    "Scythe and axe": (6, [123, 212, 900]),
    "The forbidden Pokemon": (12, [491]),
    "The lunar Pokemon": (12, [488]),
    "The might of Sinnoh": (12, [485, 486]),
    "Primordial chaos": (12, [483, 484, 487]),
    "Incarnate Pokemon": (10, [641, 642, 645, 905]),
    "Therian Pokemon": (10, [641, 642, 645, 905]),
}


def distortions(hisui_wild):
    """The close-out's species gaps (hisui-2, 12-02): the file's space-time distortions for src/world/hisui_distortions.py -
    town_maps/hisui_collect.json "distortions" (plcollect.py), with our map keys and the Hisuian forms' own ids."""
    from town_maps import hisui
    src = json.load(open(os.path.join(HERE, "town_maps", "hisui_collect.json"), encoding="utf-8")).get("distortions") or {}
    hisuian = hisui_wild._forms()
    out = {}
    for area, a in src.items():
        mons = {}
        for k, v in a["mons"].items():
            sp, _, form = k.partition("_")
            sid = hisui_wild.our_id(sp, form or 0, hisuian)
            mons[str(sid)] = v
        out[area] = {"spots": [[hisui._key(m), x, y] for m, x, y in a["spots"]], "mons": mons}
    return out


def reverie(data):
    """Batch 8 (hisui-2): the Reverie's themes for src/world/hisui_reverie.py, in the file's order."""
    ms = json.load(open(os.path.join(GAME, "assets", "data", "pokemon_movesets.json"), encoding="utf-8"))
    forms = json.load(open(os.path.join(GAME, "assets", "data", "pokemon_area_data.json"), encoding="utf-8")).get("FORM_MAP", {})
    dex = [s for s in data["REGION_START"]["HISUI"]["dex_list"] if s not in (480, 481, 482, 483, 484, 485, 486, 487, 488,
                                                                              489, 490, 491, 492, 493, 641, 642, 645, 905)]

    def info(s):
        e = ms.get(str(s)) or {}
        f = forms.get(str(s)) or {}
        base = ms.get(str(f.get("id"))) or {}
        return {"types": f.get("types") or e.get("types") or [], "stats": e.get("stats") or base.get("stats") or {}}

    def total(s):
        return sum(info(s)["stats"].values())
    themes = [{"name": t.title() + "-type", "points": 3, "pool": [s for s in dex if t in info(s)["types"]]} for t in TYPES]
    st = lambda s, *k: max(info(s)["stats"].get(x, 0) for x in k)
    themes += [{"name": "Strong offense", "points": 5, "pool": [s for s in dex if st(s, "ATTACK", "SPECIAL-ATTACK") >= 110]},
               {"name": "Impressive speed", "points": 5, "pool": [s for s in dex if st(s, "SPEED") >= 100]},
               {"name": "Strong defense", "points": 5, "pool": [s for s in dex if st(s, "DEFENSE", "SPECIAL-DEFENSE") >= 110]},
               {"name": "Male Pokemon", "points": 3, "pool": [s for s in dex if total(s) >= 400]},   # (gender isn't in the
               {"name": "Female Pokemon", "points": 3, "pool": [s for s in dex if total(s) >= 400]}]   #  data: any evolved one)
    names = ["Future beginnings", "Hisuian beginnings"]
    themes += [{"name": n, "points": REVERIE_LISTS[n][0], "pool": REVERIE_LISTS[n][1]} for n in names]
    themes.append({"name": "Little Pokemon", "points": 4, "pool": [s for s in dex if 0 < total(s) <= 300]})
    for n in ("Nocturnal Pokemon", "One-eyed Pokemon", "Large-bodied Pokemon", "Climbing claws", "Mechanical Pokemon",
              "Space and time", "Strange-shaped Pokemon", "The banished Pokemon", "Pokemon of the lakes", "Tropical snow",
              "Spear and shield", "Scythe and axe", "The forbidden Pokemon", "The lunar Pokemon", "The might of Sinnoh",
              "Primordial chaos", "Incarnate Pokemon", "Therian Pokemon"):
        pts, pool = REVERIE_LISTS[n]
        themes.append({"name": n, "points": pts, "pool": [s for s in pool if s in data["REGION_START"]["HISUI"]["dex_list"]]})
    return {"themes": [t for t in themes if t["pool"]]}


# (batch 9: what PLA crafts, sold in Jubilife and the camps; Choy's new wares as hisui-2's requests 23 / 43 / 61 / 71 win
#  them: hi_store_wares_1..4)
EXTRA_STOCK = [{"item": k} for k in ("STEALTH_SPRAY", "SCATTER_BANG", "SMOKE_BOMB", "STICKY_GLOB", "BEAN_CAKE",
                                     "GRAIN_CAKE", "MUSHROOM_CAKE", "HONEY_CAKE")] + [
    {"item": "X_ATTACK", "condition": "hi_store_wares_1"}, {"item": "X_DEFENSE", "condition": "hi_store_wares_2"},
    {"item": "X_SPEED", "condition": "hi_store_wares_3"}, {"item": "MAX_REVIVE", "condition": "hi_store_wares_4"},
    # (G5, 12-14: PLA's General Store - Heavy and Feather Balls after request 23, Leaden and Wing after 61; Gigaton and Jet
    #  are crafted only)
    {"item": "HISUI_HEAVY_BALL", "condition": "hi_store_wares_1"}, {"item": "FEATHER_BALL", "condition": "hi_store_wares_1"},
    {"item": "LEADEN_BALL", "condition": "hi_store_wares_3"}, {"item": "WING_BALL", "condition": "hi_store_wares_3"}]


def main():
    from town_maps import hisui
    import hisui_wild
    geo = hisui.GEO
    rev = {v: k for k, v in hisui.KEYS.items()}
    p = os.path.join(GAME, "assets", "data", "hisui_area_data.json")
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
                       **({"condition": CONDITIONS[(key, t)]} if (key, t) in CONDITIONS else
                          {"condition": [BANISHED]} if t == "HISUI_JUBILIFE" else {})) for t in targets]
        e = {"area_type": "town" if key in TOWNS else "wild_route", "route_name": name_of(key, gk, geo), "region": "HISUI",
             "travel_options": travel, "next_area": targets[0] if targets else None}
        if key not in TOWNS:
            routes.append((key, gk))
            e.update({"battle_type": "cave" if m.get("theme") == "cave" else "grass",
                      "wild_pool_percentages": key + "_PERCENTAGES", "min_rounds": 1, "trainer_pool": [],
                      "wild_world": "hisui_grit"})   # (a beaten wild Pokemon may drop Grit: src/world/hisui_grit.py, 12-14)
            e["route_menu"] = ([{"text": "CATCH WILD PKMN", "action": "CATCH", "condition": "has_balls", "color": "BLUE"},
                                {"text": "BATTLE WILD PKMN", "action": "BATTLE", "condition": "can_battle", "color": "GREEN"}]
                               + [{"text": t["text"], "action": "EXIT", "target_area": t["target_area"],
                                   "condition": "can_exit", "color": "RED"} for t in travel])
        if key in BOSSES:
            b = dict(BOSSES[key])
            if str(b.get("name", "")).startswith("Alpha "):   # (Jordan 12-02: alphas fight as alphas - bigger, stronger;
                b["alpha"] = True                                #  a variant that isn't one says so)
                b["variants"] = [dict(v, alpha=str(v.get("name", b["name"])).startswith("Alpha ")) for v in b.get("variants") or []]
                if not b["variants"]:
                    b.pop("variants")
            e["area_boss"] = b
            e["route_menu"].insert(0, {"text": "FACE " + b["name"].upper(), "action": "BOSS", "color": "PURPLE",
                                       "condition": b["condition"], "flag_condition": "not " + b["victory_flag"]})
        _ar = (geo.get(gk) or {}).get("area", "")[:9]
        if _ar and key not in TOWNS:
            e["hisui_area"] = _ar   # (its PLA area: the outbreaks' and distortions' clock, src/world/hisui_field.py; 12-14)
        _w = {}
        if _ar == "ha_area03":   # (Jordan 12-02, #45: the Coastlands' Shellos are the East Sea's)
            _w.update({"422_east": 1.0, "423_east": 1.0})
        if _ar in ("ha_area02", "ha_area03"):   # (Jordan 12-02, #73: Burmy's cloaks - Sandy in the Mirelands and Coastlands,
            _w["412_sandy"] = 1.0                #  Trash in the Highlands and Icelands, Plant in the Fieldlands: ours)
        elif _ar in ("ha_area04", "ha_area05"):
            _w["412_trash"] = 1.0
        if _w and key not in TOWNS:
            e["alt_forms"] = {"enabled": True, "weights": _w}
        if (geo.get(gk) or {}).get("area", "")[:9] in MMO_STEP:   # (batch 8: Mai's investigation there - the storm, PLA's)
            ar = geo[gk]["area"][:9]
            e["story_weather"] = [{"when": ["hi_db_mmo%d_brief" % MMO_STEP[ar], "not:hi_mmo_done_" + ar],
                                   "weather": "SNOW" if ar == "ha_area05" else "RAIN", "show": True}]
        _camp = any(isinstance(c, dict) and c.get("action") == "SHOP" for o in m.get("people", [])
                    for c in (o if isinstance(o, list) else [o]))   # (a camp: its supplies person)
        if key == "HISUI_JUBILIFE" or _camp:
            e["extra_stock"] = EXTRA_STOCK   # (crafting is out: its goods sold - Jordan 12-02; the store's new wares by flag)
        sp[key] = e
    data["HISUI_OUTBREAKS"] = outbreaks(hisui, hisui_wild)
    data["HISUI_TRAINING"] = training()
    data["HISUI_REVERIE"] = reverie(data)
    data["HISUI_DISTORTIONS"] = distortions(hisui_wild)
    data["HISUI_COLLECT"] = json.load(open(os.path.join(HERE, "town_maps", "hisui_collect.json"), encoding="utf-8"))   # (batch 9)
    hisui_wild.dump_area_data(data, p)   # (the Journal lane's missions kept in their own layout)
    hisui_wild.PLACES.clear()
    hisui_wild.PLACES.update(dict(routes))
    hisui_wild.main()


if __name__ == "__main__":
    main()
