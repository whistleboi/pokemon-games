# Hisui batch 7 (12-02, hisui-2): the post-game - PLA's missions 20-27: Volo's lead (the alpha Vespiquen, the Stone
# Plate), Cogita's five plates (the lake trio, Heatran in the Lava Dome Sanctum, Cresselia at Moonview, Regigigas behind
# Snowpoint's Plate Door, Kamado at Prelude Beach), the Pixie Plate, Volo and Giratina at the temple, the Azure Flute and
# Arceus; Turnback Cave's Giratina and the Forces of Nature (Enamorus once the other three are caught).
# Glue after harness_head.py:  bash dev/checks/run.sh hisui_b7
import json
from src.states.overworld import CityState, PlayState   # noqa: F401 (unova_lib uses them)

fails = []
said = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


exec(open("dev/checks/unova_lib.py", encoding="utf-8").read())
g.live3d_headless = True; g.dungeon_routes = True; g.walk_towns = True
_tm = json.load(open("assets/data/town_maps.json", encoding="utf-8"))
_sp = g.loader.area_data["STORY_PROGRESSION"]
flags = story.story_flags


def opts(m, text=None):
    return [c for o in m["people"] for c in (o if isinstance(o, list) else [o]) if text is None or c.get("text") == text]


def gift(m, flag):
    return next((c["event"].get("gift_item") for c in opts(m) if (c.get("event") or {}).get("flag") == flag), None)


def boss(key):
    story.current_area_key = key
    b = story.get_current_area_data().get("area_boss") or {}
    return b.get("id"), b.get("name"), b.get("level"), b.get("victory_flag"), b.get("condition"), bool(b.get("no_catch"))


print("1) the places opened for the post-game")
check("LAVA_DOME_SANCTUM" in _tm["FIRESPIT_ISLAND"]["exits"].values() and "FIRESPIT_ISLAND" in _tm["LAVA_DOME_SANCTUM"]["exits"].values(),
      "the Lava Dome Sanctum off Firespit Island, both ways")
check("HISUI_TURNBACK_CAVE" in _tm["SPRING_PATH"]["exits"].values() and "SPRING_PATH" in _tm["HISUI_TURNBACK_CAVE"]["exits"].values(),
      "Turnback Cave off Spring Path, both ways")
t1 = _tm["SNOWPOINT_TEMPLE_1F"]
check("SNOWPOINT_TEMPLE_B1" in t1["exits"].values() and "SNOWPOINT_TEMPLE_B2" in _tm["SNOWPOINT_TEMPLE_B1"]["exits"].values()
      and any((b.get("until") or {}).get("condition") == ["hi_plate_door"] for b in t1.get("barred", [])),
      "Snowpoint's Plate Door: 1F -> B1 -> B2, barred till the plates open it")

print("2) missions 20-25: Volo's lead, the five plates")
for _f in ("received_starter_hisui", "hi_credits", "beat_hisui_champion", "hi_ally_adaman", "hi_electrode_calmed",
           "hi_origin_calmed", "hi_goodra_beaten", "hi_overqwil_beaten", "hi_zoroark_beaten"):
    flags[_f] = True
check(bool(opts(_tm["DEERTRACK_HEIGHTS"], "Volo")) and boss("GRUELING_GROVE")[:5] == (416, "Alpha Vespiquen", 60, "hi_vespiquen_beaten", "hi_volo_lead")
      and gift(_tm["GRUELING_GROVE"], "hi_stone_plate") == {"STONE_PLATE": 1},
      "Volo at the Heights Camp; the alpha Vespiquen in Grueling Grove; the Stone Plate")
flags.update({"hi_volo_lead": True, "hi_vespiquen_beaten": True, "hi_stone_plate": True, "hi_plate_tasks": True})
trio = [boss(k)[:4] for k in ("HISUI_VERITY_CAVERN", "HISUI_VALOR_CAVERN", "HISUI_ACUITY_CAVERN")]
check(trio == [(481, "Mesprit", 70, "hi_mesprit_caught"), (482, "Azelf", 70, "hi_azelf_caught"), (480, "Uxie", 70, "hi_uxie_caught")]
      and gift(_tm["HISUI_VERITY_CAVERN"], "hi_draco_plate") == {"DRACO_PLATE": 1},
      f"the lake trio in their caverns now (Lv. 70, catchable), then the Draco Plate ({trio})")
check(boss("LAVA_DOME_SANCTUM")[:4] == (485, "Heatran", 70, "hi_heatran_caught")
      and gift(_tm["LAVA_DOME_SANCTUM"], "hi_iron_plate") == {"IRON_PLATE": 1}, "Heatran in the Lava Dome Sanctum; the Iron Plate")
flags["hi_cresselia_task"] = True
mv = boss("MOONVIEW_ARENA")
check(mv[:4] == (488, "Cresselia", 70, "hi_cresselia_caught") and not mv[5] and gift(_tm["MOONVIEW_ARENA"], "hi_dread_plate") == {"DREAD_PLATE": 1},
      f"Cresselia at Moonview Arena (a catch, not the Noble); the Dread Plate ({mv})")
check(boss("SNOWPOINT_TEMPLE_B2")[:4] == (486, "Regigigas", 70, "hi_regigigas_caught")
      and gift(_tm["SNOWPOINT_TEMPLE_B2"], "hi_blank_plate") == {"BLANK_PLATE": 1}, "Regigigas behind the Plate Door; the Blank Plate")
km = [c["event"]["battle"] for c in opts(_tm["PRELUDE_BEACH"], "Commander Kamado") if (c.get("event") or {}).get("battle")]
check(bool(km) and km[0]["team"] == [76, 36, 2050, 214, 143] and km[0]["levels"] == [65, 65, 65, 65, 66]
      and gift(_tm["PRELUDE_BEACH"], "hi_fist_plate") == {"FIST_PLATE": 1},
      "Kamado at Prelude Beach: Golem, Clefable, Hisuian Braviary, Heracross 65, Snorlax 66; the Fist Plate")

print("3) missions 26-27: Volo, Giratina, Arceus")
flags.update({"hi_draco_plate": True, "hi_iron_plate": True, "hi_dread_plate": True, "hi_blank_plate": True, "hi_fist_plate": True})
check(gift(_tm["ANCIENT_RETREAT"], "hi_pixie_plate") == {"PIXIE_PLATE": 1} and bool(opts(_tm["SACRED_PLAZA"], "Volo")),
      "Cogita's Pixie Plate; Volo at the Sacred Plaza")
vo = [c["event"]["battle"] for c in opts(_tm["TEMPLE_OF_SINNOH_SKY"], "Volo") if (c.get("event") or {}).get("battle")]
check(bool(vo) and vo[0]["team"] == [442, 407, 468, 2040, 448, 445] and vo[0]["levels"] == [68] * 6,
      "Volo at the temple: Spiritomb, Roserade, Togekiss, Hisuian Arcanine, Lucario, Garchomp, all 68")
flags["hi_volo7_battled"] = True
g1 = boss("TEMPLE_OF_SINNOH_SKY")
flags["hi_giratina1"] = True
g2 = boss("TEMPLE_OF_SINNOH_SKY")
flags.update({"hi_giratina2": True, "hi_spooky_plate": True, "hi_azure_flute": True})
ar = boss("TEMPLE_OF_SINNOH_SKY")
check(g1[:4] == (487, "Giratina", 70, "hi_giratina1") and g2[:4] == (487, "Origin Giratina", 70, "hi_giratina2")
      and ar[:4] == (493, "Arceus", 75, "hi_arceus") and gift(_tm["TEMPLE_OF_SINNOH_SKY"], "hi_spooky_plate") == {"SPOOKY_PLATE": 1},
      f"the altar after the credits: Giratina, its Origin Forme, the Spooky Plate; Arceus with the Azure Flute ({g1}, {g2}, {ar})")
fl = [c for c in opts(_tm["HISUI_JUBILIFE"], "Professor Laventon") if (c.get("event") or {}).get("flag") == "hi_azure_flute"]
check(bool(fl) and "world:hisui_story:dex_complete" in fl[0]["condition"], "Laventon's Azure Flute waits on the Hisui Pokedex")
story.current_area_key = "TEMPLE_OF_SINNOH_SKY"
_nb = (story.get_current_area_data().get("area_boss") or {}).get("noble") or {}
check(_nb.get("balm") == "AZURE_BALM" and fl and fl[0]["event"]["gift_item"].get("AZURE_BALM") == 10,
      f"Arceus: a Noble battle with the Azure Balms Laventon gives with the flute ({_nb})")
from src.world import noble as _noble
check("AZURE_BALM" in _noble.BALMS, "noble.BALMS knows the Azure Balm")
arc = [c for c in opts(_tm["TEMPLE_OF_SINNOH_SKY"]) if (c.get("event") or {}).get("gift_pokemon") == 493]
check(bool(arc) and arc[0]["event"]["gift_level"] == 75, "Arceus gives itself to you, Lv. 75")

print("4) Turnback Cave and the Forces of Nature")
check(boss("HISUI_TURNBACK_CAVE")[:5] == (487, "Giratina", 70, "hi_giratina_caught", "hi_spooky_plate"), "Turnback Cave: Giratina to catch")
forces = [boss(k)[:2] for k in ("BONECHILL_WASTES", "SANDS_REACH", "RAMANAS_ISLAND")]
en0 = boss("SCARLET_BOG")[4]
flags.update({"hi_tornadus_caught": True, "hi_thundurus_caught": True, "hi_landorus_caught": True})
en1 = boss("SCARLET_BOG")[4]
check(forces == [(641, "Tornadus"), (642, "Thundurus"), (645, "Landorus")] and en0 == "hi_forces3" and en1 == "beat_hisui_champion",
      f"Tornadus, Thundurus, Landorus where the file's spawners stand; Enamorus only once they're caught ({forces})")
print("5) the mythicals (Jordan 12-02: PLA has all four)")
medi = [c for c in opts(_tm["DEERTRACK_HEIGHTS"], "Medi") if (c.get("event") or {}).get("flag") == "hi_shaymin_task"]
check(bool(medi) and "beat_sinnoh_champion" in medi[0]["condition"] and medi[0]["event"]["gift_item"] == {"GRACIDEA": 1},
      "Medi's Gracidea once you've been to Galar (PLA: a Sword / Shield save)")
flags["hi_shaymin_task"] = True
check(boss("FLOARO_GARDENS")[:5] == (492, "Shaymin", 70, "hi_shaymin_caught", "hi_shaymin_task"), "Shaymin in Floaro Gardens, Lv. 70")
cael = [c for c in opts(_tm["HISUI_JUBILIFE"], "Cael") if (c.get("event") or {}).get("flag") == "hi_darkrai_task"]
dk = _sp["CLAMBERCLAW_CLIFFS"]["area_boss"]
check(bool(cael) and "beat_sinnoh_champion" in cael[0]["condition"] and dk["id"] == 491 and dk["level"] == 70
      and dk["condition"] == "hi_darkrai_night" and dk["variants"][0]["when"] == ["hi_darkrai_task", "time:night"],
      "Cael's nightmare once you've been to Sinnoh (PLA: a BDSP save); Darkrai Lv. 70 on Clamberclaw Cliffs at night only")
sh = _sp["SEASIDE_HOLLOW"]["area_boss"]
three = [c for c in opts(_tm["SEASIDE_HOLLOW"]) if (c.get("event") or {}).get("horde")]
check(sh["id"] == 490 and sh["level"] == 50 and sh["condition"] == "hi_phione1" and sh["variants"][0]["id"] == 489
      and three and three[0]["event"]["horde"] == [489, 489, 489] and three[0]["event"]["flag"] == "hi_phione1"
      and {"beat_hoenn_champion", "party_has:418", "party_has:458", "party_has:904", "time:night"} <= set(three[0]["condition"]),
      "Seaside Hollow: with Buizel, Mantyke and Overqwil, three Phione at night (a horde; Jordan 12-02), then Manaphy Lv. 50,"
      " then a Phione again")
print(f"##### {len(fails)} failures")
