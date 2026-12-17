"""Paldea's music (F14, 12-12): assets/audio/music/paldea/*.ogg and music.json, from Scarlet's own tables
(kanto_handoff/paldea_rom_tools/svmusic.py): which state each area sets (audio/fb/bgm/bgm_event), which theme each Trainer's
class plays (world/data/trainer/trtype: VS_TRAINER_TYPE_...), and where each battle event points.

    python -I -X utf8 dev/builders/paldea_music.py [--json] [track ...]     (--json: music.json only; else the missing tracks)

The place tracks of 12-06..12-10 (south_normal ... west_t05) stay as they were exported; this adds the League, Area Zero,
Kitakami, the Terarium and Blueberry Academy, the seas, and every battle theme (an intro played once, then its loop, cut at
the segment's own entry and exit cues).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
TOOLS = os.path.normpath(os.path.join(GAME, "..", "..", "kanto_handoff", "paldea_rom_tools"))
if not os.path.isdir(TOOLS):   # (a worktree: the handoff folder sits beside the main checkout)
    TOOLS = os.path.normpath(os.path.join(GAME, *[".."] * 5, "kanto_handoff", "paldea_rom_tools"))
OUT = os.path.join(GAME, "assets", "audio", "music", "paldea")
S = "SET_STATE_"
SILENCE = "(silence)"   # (src/core/music.py)

F0, F1, F2 = "PLAY_BGM_FIELD", "PLAY_BGM_FIELD_SDC01", "PLAY_BGM_FIELD_SDC02"
EXC, EXC1, EXC2 = "PLAY_BGM_TI_VS_TRAINER_EXC", "PLAY_BGM_TI_VS_TRAINER_EXC_SDC01", "PLAY_BGM_TI_VS_TRAINER_EXC_SDC02"
GYM = "PLAY_BGM_TI_VS_GYM_LEADER"
G1, G2 = ((S + "VS_INIT", S + "GYM_TYPE_" + t) for t in ("KUSA", "KOORI"))   # (GYM_TYPE resets the others: it goes first)
ON = S + "VS_TRAINER_ON"
T2 = (0x49BF4294, 0xD994291A)   # (the Terarium once its arrival scene is over)
# track: (the play event, the states set, rendered whole = a fanfare)
TRACKS = {
    # places
    "league_hall": ("PLAY_BGM_TI_FC_PL02", ()), "league_rooms": ("PLAY_BGM_TI_FC_PL11", ()),
    "area_zero": (F0, (S + "A_W23_NORMAL",)), "underdepths": (F0, (S + "A_W23_D10", S + "VS_W23_D10_EV_OFF")),
    "kitakami": (F1, (S + "SDC01_NORMAL",)), "kitakami_town": (F1, (S + "SDC01_TOWN",)),
    "crystal_pool": (F1, (S + "SDC01_SU106",)), "mask_festival": (F1, (S + "SDC01_CENTER", S + "EV_SDC01_0130_A")),
    "terarium": (F2, (S + "SDC02_TOWN", T2)), "savanna": (F2, (S + "SDC02_SU0201", T2)), "coastal": (F2, (S + "SDC02_SU0202", T2)),
    "canyon": (F2, (S + "SDC02_SU0203", T2)), "polar": (F2, (S + "SDC02_SU0204", T2)),
    "blueberry": (F2, (S + "BB_SCH_LIVELY",)), "blueberry_dorm": (F2, (S + "BB_SCH_QUIET",)),
    # wild Pokemon, by province
    "wild_south": (F0, (S + "SOUTH_NORMAL", S + "VS_CMN_ON")), "wild_east": (F0, (S + "EAST_NORMAL", S + "VS_CMN_ON")),
    "wild_west": (F0, (S + "WEST_MOUNTAIN", S + "VS_CMN_ON")), "wild_north": (F0, (S + "NORTH_NORMAL", S + "VS_CMN_ON")),
    "wild_start": (F0, (S + "SOUTH_T01_OUTDOOR", S + "VS_CMN_ON")), "wild_zero": (F0, (S + "A_W23_NORMAL", S + "VS_CMN_ON")),
    "wild_kitakami": (F1, (S + "SDC01_NORMAL", S + "VS_CMN_ON")),
    "wild_terarium": (F2, (S + "SDC02_SU0201", S + "VS_CMN_ON", S + "VS_WILD_TYPE_NORMAL")),
    # Trainers
    "eyes": (EXC, (S + "TYPE_CMN", S + "VS_TRAINER_EYE")),
    "vs_trainer": (EXC, (S + "TYPE_CMN", ON)), "vs_nemona": (EXC, (S + "TYPE_MAIN_A", ON)),
    "vs_nemona_last": (EXC, (S + "TYPE_MAIN_A_LAST", ON)), "vs_arven": (EXC, (S + "TYPE_MAIN_B", ON)),
    "vs_penny": (EXC, (S + "TYPE_MAIN_C", ON)), "vs_teacher": (EXC, (S + "TYPE_TEACHER", ON)),
    "vs_star": (EXC, (S + "TYPE_TEAM", ON)), "vs_tournament": (EXC, (S + "TYPE_SCH_FES", ON)),
    "vs_elite": (EXC, (S + "TYPE_E4", ON)), "vs_geeta": (EXC, (S + "TYPE_TOP_CHAMPION", ON)),
    "vs_star_boss": ("PLAY_BGM_TI_VS_TEAM_BOSS", (S + "VS_TEAM_BOSS_START",)),
    "star_barrage": ("PLAY_BGM_TI_VS_TEAM_RUSH_WILD", (S + "TEAM_RUSH_START",)),
    # a Gym Leader: their first Pokemon (Iono, Tulip and Grusha open with a piece of their own), the next ones, and the last
    "vs_gym": (GYM, G1 + (S + "VS_GYM_ON",)), "vs_gym_late": (GYM, G2 + (S + "VS_GYM_ON",)),
    "vs_gym_next": (GYM, G1 + (S + "VS_GYM_ON", S + "VS_GYM_START_3RD")), "vs_gym_last": (GYM, G1 + (S + "VS_GYM_ON", (0x622118E6, 0x1F1A6CFF))),
    "vs_carmine": (EXC1, (S + "TYPE_SISTER", ON)), "vs_kieran": (EXC1, (S + "TYPE_BROTHER_01", ON)),
    "vs_kieran_2": (EXC1, (S + "TYPE_BROTHER_02", ON)), "vs_kieran_champion": (EXC2, (S + "TYPE_BBCP", ON)),
    "vs_bb_elite": (EXC2, (S + "TYPE_4KINGS", ON)), "vs_bb_trainer": ("PLAY_BGM_TI_VS_TRAINER_CMN_SDC02", (ON,)),
    "vs_possessed": ("PLAY_BGM_SU2_EV_CMN_08_VS", (ON,)),
    # big Pokemon
    "vs_titan": ("PLAY_BGM_TI_VS_NS", (S + "VS_NS_ON",)), "vs_raid": ("PLAY_BGM_TI_VS_RAID", (S + "VS_RAID_ON",)),
    "vs_houndoom": ("PLAY_BGM_D050", (S + "D050_VS",)), "vs_ruinous": ("PLAY_BGM_TI_VS_BOSS_MID", (S + "BOSS_MID_ON",)),
    "vs_professor": ("PLAY_BGM_TI_VS_BOSS_01", (S + "VS_BOSS01_ON",)),
    "vs_paradise": ("PLAY_BGM_D440", ((0xDD724F0C, 0xC544865F),)),
    "vs_loyal_three": ("PLAY_BGM_SU1_VS_TOMOKKO", (S + "VS_TOMOKKO_ON",)), "vs_ogerpon": ("PLAY_BGM_SU1_VS_KAMENONI", (S + "VS_KAMENONI_ON",)),
    "vs_bloodmoon": ("PLAY_BGM_SU1_VS_SIDE02", (S + "VS_S1_SIDE02_ON",)),
    "vs_terapagos": ("PLAY_BGM_SU2_VS_KODAIGAME", ((0xA2818026, 0x660E4E60),)),   # (Kieran's, in its usual form)
    "vs_terapagos_stellar": ("PLAY_BGM_SU2_VS_KODAIGAME", ((0xA2818026, 0xCB243454), S + "BARRIER_ON")),
    **{"vs_legend_%02d" % i: ("PLAY_BGM_SU2_VS_DO", (S + "DO_TYPE_%02d" % i, S + "VS_DO_ON")) for i in range(1, 16)},   # (Snacksworth's)
    "vs_pecharunt": ("PLAY_BGM_SU2_VS_S2_SIDE01", (S + "VS_S2_SIDE01_ON",)),
    # the wins
    "win_wild": ("PLAY_BGM_TI_WN_CMN", (), True), "win_trainer": (EXC, (S + "TYPE_CMN", S + "VS_TRAINER_WIN"), True),
    "win_gym": (GYM, G1 + (S + "VS_GYM_WIN",), True),
}

KITAKAMI = {"MOSSUI_TOWN": "kitakami_town", **{k: "kitakami" for k in (
    "KITAKAMI_HALL", "KITAKAMI", "KITAKAMI_REVELERS_ROAD", "APPLE_HILLS", "INFERNAL_PASS", "ONI_MOUNTAIN", "WISTFUL_FIELDS",
    "MOSSFELL_CONFLUENCE", "FELLHORN_GORGE", "KITAKAMI_PARADISE_BARRENS", "KITAKAMI_TIMELESS_WOODS", "ONI_MOUNTAIN_CAVE",
    "ONI_MOUNTAIN_CAVE_MIDDLE", "ONI_MOUNTAIN_CAVE_TOP",
    "CHILLING_WATERHEAD", "ONIS_MAW", "DREADED_DEN")}}
TERARIUM = {"TERARIUM_CENTRAL_PLAZA": "terarium", "SAVANNA_BIOME": "savanna", "COASTAL_BIOME": "coastal",
            "CANYON_BIOME": "canyon", "POLAR_BIOME": "polar", "CHARGESTONE_CAVERN": "canyon",   # (A_SU02D01 plays SU0203,
            "TORCHLIT_LABYRINTH": "coastal"}                                                    #  A_SU02D02 SU0202)
AREAS = {**KITAKAMI, **TERARIUM,
         "PALDEA_LEAGUE": SILENCE, "PALDEA_LEAGUE_ROOF": SILENCE,   # (A_W03: SOUTH_NO_BGM)
         "PALDEA_AREA_ZERO_UPPER": "area_zero", "PALDEA_AREA_ZERO_LOWER": "area_zero", "PALDEA_AREA_ZERO_DEPTHS": "area_zero",
         **{"PALDEA_OTHER_AREA_ZERO_" + p: "area_zero" for p in ("UPPER", "LOWER", "DEPTHS")},   # (the rift, 12-17)
         "PALDEA_ZERO_LAB": SILENCE, "PALDEA_OTHER_ZERO_LAB": SILENCE,   # (A_W23_I21..I23: NO_BGM_B)
         "UNDERDEPTHS_UPPER": "underdepths", "UNDERDEPTHS_LOWER": "underdepths", "UNDERDEPTHS_CHAMBER": "underdepths",
         **{"PALDEA_EAST_SEA_%d" % i: "east_normal" for i in (1, 2)}, **{"PALDEA_NORTH_SEA_%d" % i: "north_normal" for i in (1, 2, 3, 4)},
         **{"PALDEA_WEST_SEA_%d" % i: "west_mountain" for i in (1, 2)}, **{"PALDEA_SOUTH_SEA_%d" % i: "south_normal" for i in (1, 2, 3, 4)}}
ROOMS = {"PALDEA_ROUTE_1:lighthouse": SILENCE, "PALDEA_LEAGUE:lobby": "league_hall", "PALDEA_LEAGUE:elite": "league_rooms",
         "PALDEA_WEST_THREE:zero_gate": SILENCE, "PALDEA_WEST_THREE:zero_lift": SILENCE,   # (A_W23_I01 / I02: NO_BGM_A)
         "PALDEA_AREA_ZERO_DEPTHS:station4": SILENCE, "PALDEA_OTHER_AREA_ZERO_DEPTHS:station4": SILENCE,   # (A_W23_I14: NO_BGM_B)
         **{"TERARIUM_CENTRAL_PLAZA:" + r: "blueberry" for r in ("entrance", "class_1", "class_2", "cafe", "shop", "club")},
         **{"TERARIUM_CENTRAL_PLAZA:dorm_%d" % i: "blueberry_dorm" for i in (1, 2, 3)}}
# Who plays what: each Trainer's class in trtype (VS_TRAINER_TYPE_*), under the name they battle as here.
LEADERS = ("Katy", "Brassius", "Iono", "Kofu", "Larry", "Ryme", "Tulip", "Grusha")
STAR = ("Giacomo", "Mela", "Atticus", "Ortega", "Eri")
TRAINERS = {
    "Nemona": "vs_nemona", "Champion Nemona": "vs_nemona_last", "Arven": "vs_arven", "Penny": "vs_penny",
    "Director Clavell": "vs_teacher", "Clavell": "vs_teacher", "Geeta": "vs_geeta", "Top Champion Geeta": "vs_geeta",
    "Team Star Grunt": "vs_star", **{n: "vs_star_boss" for n in STAR},
    **{n + " Starmobile": "vs_star_boss" for n in ("Segin", "Schedar", "Navi", "Ruchbah", "Caph")},
    **{n: "vs_gym_late" if n in ("Iono", "Tulip", "Grusha") else "vs_gym" for n in LEADERS}, **{n: "vs_elite" for n in ("Rika", "Poppy", *("Elite Four " + e for e in ("Rika", "Poppy", "Larry", "Hassel")))},
    **{n: "vs_trainer" for n in ("Hassel", "Jacq", "Dendra", "Miriam", "Raifort", "Saguaro", "Salvatore", "Tyme")},   # (CLUB_CMN)
    **{n: "vs_titan" for n in ("Klawf", "Bombirdier", "Orthworm", "Great Tusk", "Iron Treads", "Dondozo", "Tatsugiri")},
    "AI Professor Sada": "vs_professor", "AI Professor Turo": "vs_professor", "Protection System": "vs_professor", "POKEMON/Koraidon": "vs_paradise",
    "POKEMON/Miraidon": "vs_paradise", **{"POKEMON/" + n: "wild_zero" for n in (
        "Glimmora", "Scream Tail", "Iron Bundle", "Paradox Pokemon", "Stellar Sandy Shocks", "Stellar Iron Thorns", "Stellar Garchomp",
        "Stellar Noivern", "Stellar Glimmora", "Stellar Garganacl")},
    "POKEMON/Milotic": "wild_kitakami", "POKEMON/Ariados": "wild_kitakami",
    "Carmine": "vs_carmine", "Kieran": "vs_kieran", "BB_CHAMPION/Kieran": "vs_kieran_champion", "UNDERDEPTHS_CHAMBER/Kieran": "vs_terapagos",
    "TERARIUM_CENTRAL_PLAZA/Kieran": "vs_kieran_2", **{"POKEMON/" + n: "vs_loyal_three" for n in ("Munkidori", "Okidogi", "Fezandipiti")},
    "POKEMON/Ogerpon": "vs_ogerpon", "POKEMON/Terapagos": "vs_terapagos_stellar",
}
FLAGS = {"pd_kt_kieran5": "vs_kieran_2", "pd_bb_lacey1": "vs_bb_trainer", "pd_mochi_*": "vs_possessed"}   # (su2_taro_01: CMN_SDC02)
CLASSES = {"BB_ELITE_FOUR": "vs_bb_elite", "LEAGUE_CLUB": "vs_bb_trainer", "BB_STUDENT": "vs_bb_trainer"}
LEGENDS = {**{str(i): "vs_ruinous" for i in (1001, 1002, 1003, 1004)}, **{str(i): "vs_loyal_three" for i in (1014, 1015, 1016)},
           "1017": "vs_ogerpon", "1024": "vs_terapagos_stellar", "1025": "vs_pecharunt", "9001": "vs_bloodmoon",
           # (Snacksworth's legends, F11b 12-12: FSYS_BGM_VS_SELECT_41-55 in s2_sub_013-037, VS_LEG_TYPE_* in the BGM table)
           **{str(i): "vs_legend_%02d" % n for n, ids in enumerate((
               (144, 145, 146), (243,), (244,), (245,), (249,), (250,), (380, 381), (382, 383, 384), (638, 639, 640), (643,), (644,),
               (646,), (791, 792, 800), (891,), (896, 897)), 1) for i in ids}}
KINDS = {"wild": "wild_south", "trainer": "vs_trainer", "rival": "vs_nemona", "gym": "vs_gym", "final": "vs_elite", "champion": "vs_geeta",
         "raid": "vs_raid", "barrage": "star_barrage", "victory": "win_trainer", "victory_wild": "win_wild", "victory_gym": "win_gym"}


def wild_areas(areas):
    """Each area's wild theme: its province's, by the place track it plays (the state decides both in Scarlet)."""
    start = ("south_t01_outdoor", "south_r01", "south_d01")
    out = {}
    for k, t in areas.items():
        if k in KITAKAMI:
            out[k] = "wild_kitakami"
        elif k in TERARIUM:
            out[k] = "wild_terarium"
        elif k.startswith(("PALDEA_AREA_ZERO", "PALDEA_OTHER_AREA_ZERO", "UNDERDEPTHS", "PALDEA_ZERO_LAB", "PALDEA_OTHER_ZERO_LAB")):
            out[k] = "wild_zero"
        elif t in start:
            out[k] = "wild_start"
        elif t.startswith(("east_", "west_", "north_")):
            out[k] = "wild_" + t.split("_")[0]
    return out


def main(argv):
    only = [a for a in argv if not a.startswith("--")]
    if "--json" not in argv:
        sys.path.insert(0, TOOLS)
        import svmusic
        for name, (play, states, *whole) in TRACKS.items():
            if (name in only) if only else not os.path.exists(os.path.join(OUT, name + ".ogg")):
                svmusic.theme(OUT, name, play, states, whole=bool(whole))
    path = os.path.join(OUT, "music.json")
    with open(path, encoding="utf-8") as f:
        table = json.load(f)
    have = {f[:-4] for f in os.listdir(OUT) if f.endswith(".ogg")}
    for name in TRACKS:
        if name not in have:
            print("MISSING", name)
    table["areas"].update(AREAS)
    table["rooms"].update(ROOMS)
    table.update({"kinds": KINDS, "wild_areas": wild_areas(table["areas"]), "boss_is_wild": True, "flags": FLAGS, "trainers": TRAINERS,
                  "trainer_classes": CLASSES, "trainer_areas": {k: "vs_bb_trainer" for k in TERARIUM},
                  "legends": LEGENDS, "classes": {"HoundoomBattle": "vs_houndoom"}, "eyes": {"*": "eyes"},
                  "phases": {g: {"next": "vs_gym_next", "last": "vs_gym_last"} for g in ("vs_gym", "vs_gym_late")}})
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(table, f, indent=1, ensure_ascii=False)
        f.write("\n")
    used = set()

    def walk(o):
        for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else ()):
            used.add(v) if isinstance(v, str) else walk(v)
    walk({k: v for k, v in table.items() if k != "_about"})
    print(len(have), "tracks;", "named but not there:", sorted(used - have - {SILENCE}))


if __name__ == "__main__":
    main(sys.argv[1:])
