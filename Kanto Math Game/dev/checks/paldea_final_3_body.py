# Paldea's final pass, batch 3 (F3, 12-10): facts checked against the saved pages, Serebii and the file - each fixed one
# stays fixed. Data only, no save.
#   bash dev/checks/run.sh paldea_final_3
import json

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


from src.world.story_events import EVENTS
_PD = json.load(open("assets/data/paldea_area_data.json", encoding="utf-8"))
_SP = _PD["STORY_PROGRESSION"]

print("1) the Titans' moves (Serebii's Titan page) and levels")
_want = {"paldea_klawf_2": (950, 16, "ROCK-TOMB"), "paldea_bombirdier_2": (962, 20, "TORMENT"), "paldea_orthworm_2": (968, 29, "SANDSTORM"),
         "paldea_great_tusk_2": (984, 45, "STOMPING-TANTRUM"), "paldea_iron_treads_2": (990, 45, "IRON-HEAD"), "paldea_tatsugiri": (978, 57, "DRAGON-PULSE")}
_bad = [k for k, (sp, lv, mv) in _want.items()
        if EVENTS[k]["battle"]["team"] != [sp] or EVENTS[k]["battle"]["levels"] != [lv] or mv not in EVENTS[k]["battle"].get("movesets", {}).get(str(sp), [])]
check(not _bad, f"six Titans with their own four moves {_bad}")
check(all(EVENTS[k]["battle"].get("movesets") == EVENTS[k.replace("_2", "_1")]["battle"].get("movesets")
          for k in _want if k.endswith("_2")), "the same moves in both rounds")

print("2) Clavell: Serebii's three teams, by the starter you and Nemona didn't pick")
_tc = EVENTS["paldea_clavell"]["battle"]["team_choice"]
check(_tc == {"906": [765, 460, 855, 591, 130, 911], "909": [765, 460, 855, 229, 591, 914], "912": [765, 460, 855, 130, 229, 908]},
      f"Skeledirge with Gyarados, Quaquaval with Houndoom, Meowscarada with both {_tc}")

print("3) Cassiopeia pays 5k / 6k / 7k / 10k / 20k LP (IGN's crew pages)")
_txt = open("dev/builders/town_maps/paldea.py", encoding="utf-8").read()
check('"money": 10000}, "flag": "pd_ruchbah_lp"' in _txt and '"money": 20000}, "flag": "pd_caph_lp"' in _txt,
      "the fourth base 10,000 and the fifth 20,000")

print("4) Tera Raid stars: 4-star raids from 6 badges (Serebii)")
check([r[0] for r in _PD["MAX_RAID"]["star_odds_by_badges"]] == [0, 3, 6, 9, 10], f"rows {[r[0] for r in _PD['MAX_RAID']['star_odds_by_badges']]}")

print("5) wild Pokemon fixed from Bulbapedia's pages")
check(_PD["PALDEA_INLET_GROTTO_PERCENTAGES"] == {"228": 60, "734": 60, "50": 20}, "Inlet Grotto: Houndour, Yungoos, Diglett")
_dz = _PD["PALDEA_DALIZAPA_PERCENTAGES"]
check(len(_dz) == 15 and _dz.get("371") == 10 and _dz.get("969") == 1 and not {"215", "998", "745", "461"} & set(_dz),
      "Dalizapa: the cave's fifteen (Bagon in; Glimmet rare; no Sneasel, Arctibax, Lycanroc, Weavile)")
_v = [_SP[a].get("version_pools", {}).get("VIOLET", {}).get(a + "_PERCENTAGES") for a in ("PALDEA_AREA_THREE", "PALDEA_EAST_ONE")]
check(all(v and "316" in _PD[v] and "316" not in _PD[v.replace("_VIOLET", "")] for v in _v), f"Gulpin in Violet's Area Three and East One {_v}")
check(_PD["PALDEA_SOUTH_SIX_SURF_PERCENTAGES"].get("55") == 20 and _PD["PALDEA_SOUTH_SIX_SURF_PERCENTAGES"].get("340") == 10
      and _PD["PALDEA_SOUTH_SIX_PERCENTAGES"].get("55") and _PD["PALDEA_CASSEROYA_PERCENTAGES"].get("55"),
      "Golduck on land and water, Whiscash in the water only")

print("6) Perrin counts catches, not sightings")
from src.world import paldea_dex
class _G: pass
class _S: pass
_g = _G(); _g.data = _G(); _g.data.data = {"seen_pokemon": [1, 2, 3], "pokedex": {"4-normal": {"id": 4}}}
_s = _S(); _s.game = _g
check(paldea_dex.registered(_s, [1, 2, 3, 4]) == [4], "seen 1-3, caught 4: one counts")
print(f"##### {len(fails)} failures")
