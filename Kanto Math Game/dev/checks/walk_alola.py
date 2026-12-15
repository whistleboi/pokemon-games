
story.badges = {"ALOLA": []}
story.inventory = {}
story.story_flags = {"visited_IKI_TOWN": True}
story.defeated_trainers = {}
story.starting_region = "ALOLA"
# (12-01: the walked game's own flags beside the menu era's - its ferries, boats and gates read these)
WALKED = {"VERDANT_CAVERN_boss_defeated": ["al_normalium"], "FIGHTINIUM_Z": ["al_grand_trial", "al_ride_tauros", "al_bwb_water"], "ROCKIUM_Z": ["al_olivia_trial", "al_rockium", "al_mallow_trial", "al_lana_trial", "al_kiawe_trial"], "DARKINIUM_Z": ["al_darkinium", "al_aether_ub", "al_aether2", "al_aether2_done", "po_town_cleared"], "GROUNDIUM_Z": ["al_hope_hapu", "al_groundium", "al_dragonium", "al_altar_rite", "al_ultra_necrozma", "al_poipole"]}
_badge0 = badge


def badge(region, name):   # noqa: F811
    _badge0(region, name)
    story.story_flags.update({f: True for f in WALKED.get(name, [])})


def _walked_flags():
    for k, fs in WALKED.items():
        if story.story_flags.get(k):
            story.story_flags.update({f: True for f in fs})


# (12-01: ways the walked game has that the reach walk can't read on its own:
#  - the Altar's Ultra Warp Ride (a minigame, src/minigames/ultra_warp_ride.py) lands you in the Ultra Space Wilds and the
#    Ultra Beasts' worlds once you're Champion; each world's wormhole leads back to the Altar;
#  - Poni Wilds' Mantine Surf course 4 to Big Wave Beach runs one way only, as in USUM (no course back from there).)
from src.minigames import ultra_warp_ride as _uwr
_WARP = list(_uwr.WILDS.values()) + sorted({w for side in _uwr.BEAST_WORLDS.values() for w, _sp in side})
_links0, _raw0 = links, _raw_targets


def links(area):   # noqa: F811
    out = _links0(area)
    if area == "ALTAR_SUNNE_MOONE" and story.story_flags.get("beat_alola_champion"):
        out += [w for w in _WARP if w in PROG and w not in out]
    return out


def _raw_targets(area):   # noqa: F811
    out = _raw0(area)
    if area == "ALTAR_SUNNE_MOONE":
        out += [w for w in _WARP if w in PROG and w not in out]
    if area == "PONI_WILDS":
        out = [t for t in out if t != "BIG_WAVE_BEACH"]
    return out


R, S = "ALOLA", "IKI_TOWN"
seen = report("start", S, set())
steps = [("Verdant Cavern", {"VERDANT_CAVERN_boss_defeated": True}, None), ("NORMALIUM (Ilima)", {}, "NORMALIUM_Z"), ("FIGHTINIUM (Hala)", {}, "FIGHTINIUM_Z"),
         ("Akala trials", {"BROOKLET_HILL_boss_defeated": True, "LUSH_JUNGLE_boss_defeated": True,
                           "WELA_VOLCANO_boss_defeated": True}, None),
         ("ROCKIUM (Olivia)", {}, "ROCKIUM_Z"),
         ("Ula'ula trials + Po Town", {"MT_HOKULANI_boss_defeated": True, "THRIFTY_MEGAMART_boss_defeated": True,
                                     "po_town_cleared": True}, None),
         ("DARKINIUM (Nanu)", {}, "DARKINIUM_Z"), ("Vast Poni", {"VAST_PONI_boss_defeated": True}, None),
         ("GROUNDIUM (Hapu)", {}, "GROUNDIUM_Z"), ("champion", {"beat_alola_champion": True}, None)]
for title, flags, b in steps:
    story.story_flags.update(flags)
    _walked_flags()
    if b:
        badge(R, b)
    seen = report(title, S, seen)

# ---- areas expansion (areas_04_alola.patch)
story.badges = {"ALOLA": []}
story.story_flags = {"visited_IKI_TOWN": True}
MELE = ["ALOLA_ROUTE_3", "MELEMELE_MEADOW", "SEAWARD_CAVE", "KALAE_BAY", "HAUOLI_CEMETERY", "BIG_WAVE_BEACH", "SANDY_CAVE"]
AKALA = ["PANIOLA_TOWN", "PANIOLA_RANCH", "ALOLA_ROUTE_6", "ROYAL_AVENUE", "HANO_GRAND_RESORT", "HANO_BEACH", "HEAHEA_BEACH",
         "ALOLA_ROUTE_9", "AKALA_OUTSKIRTS", "DIVIDING_PEAK_TUNNEL"]
ULA = ["MALIE_GARDEN", "ALOLA_ROUTE_12", "ULAULA_BEACH", "BLUSH_MOUNTAIN", "ALOLA_ROUTE_13", "HAINA_DESERT",
       "ULAULA_MEADOW"]   # (12-01: the Hokulani Observatory and the Aether House are rooms of Mount Hokulani / Route 15 now)
PONI = ["EXEGGUTOR_ISLAND", "PONI_WILDS", "ANCIENT_PONI_PATH", "PONI_BREAKER_COAST"]
POST = ["PONI_GROVE", "PONI_PLAINS", "PONI_MEADOW", "PONI_COAST", "PONI_GAUNTLET", "RESOLUTION_CAVE", "BATTLE_TREE", "ROCKET_CASTLE",
        "ULTRA_DEEP_SEA", "ULTRA_JUNGLE", "ULTRA_DESERT", "ULTRA_PLANT", "ULTRA_CRATER", "ULTRA_FOREST", "ULTRA_RUIN"]
story.story_flags.update({"VERDANT_CAVERN_boss_defeated": True})
badge(R, "NORMALIUM_Z")
badge(R, "FIGHTINIUM_Z")
expansion_check("melemele+akala expansion", MELE + AKALA, S)
gate_check("ula'ula expansion", ULA, S, "ROCKIUM_Z")
story.story_flags.update({"BROOKLET_HILL_boss_defeated": True, "LUSH_JUNGLE_boss_defeated": True, "WELA_VOLCANO_boss_defeated": True})
badge(R, "ROCKIUM_Z")
expansion_check("ula'ula expansion", ULA, S)
story.story_flags.update({"MT_HOKULANI_boss_defeated": True, "THRIFTY_MEGAMART_boss_defeated": True, "po_town_cleared": True})
badge(R, "DARKINIUM_Z")
story.story_flags["al_hope_hapu"] = True   # (the chief's boat to Exeggutor Island: after Hapu is made kahuna, USUM part 23)
expansion_check("poni expansion", PONI, S)
gate_check("alola post-game", POST, S, "beat_alola_champion")
story.story_flags.update({"VAST_PONI_boss_defeated": True, "beat_alola_champion": True})
story.story_flags["al_rr_plaza"] = True   # (Episode RR: the Rockets thrown out of Festival Plaza, then Lillie at your home)
badge(R, "GROUNDIUM_Z")
expansion_check("alola post-game expansion", POST, S)
# (12-15: the castle both ways in - Lillie at your home the first time, then Lillie on Aether's docks till it's over)
for _f, _from in (({"al_rr_start": False}, "HAUOLI_OUTSKIRTS"), ({"al_rr_start": True}, "AETHER_PARADISE")):
    story.story_flags.update(_f)
    _in = sorted(a for a in ("HAUOLI_OUTSKIRTS", "AETHER_PARADISE") if "ROCKET_CASTLE" in _rides(a, g.current_state))
    if _in != [_from]:
        print(f"   FAIL the castle's way in with {_f}: {_in}, not {_from}")
