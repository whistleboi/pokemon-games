"""Galar's own music (12-07; the region checklist's "the region's own music"): assets/audio/music/galar/music.json for
src/core/music.py region_track - each walked map and room plays the music Shield gives its place.

Which music a place plays: galar_geo.json's "bgm" for the map (the Wwise event its zone names: Play_bgm_or_fi_t01
Postwick, ...), found from each built map's picture (its "scene", G_<KEY>) so rooms get their own too. The tracks come
from kanto_handoff/galar_rom_tools/swmusic.py ("ogg": the event's field-music piece, its stems mixed), written as
<event without play_bgm_>.ogg. An event that reaches no stream of its own is left out (the place keeps the shared themes).
A whole-area map (the Wild Area, the Isle, the Tundra) takes its own map's event, not each zone's.

    python -I dev/builders/galar_music.py            (needs the Shield file swfs.py reads, vgmstream + ffmpeg)
    python -I dev/builders/galar_music.py --json     music.json only, from the tracks already there
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
TOOLS = os.path.normpath(os.path.join(GAME, "..", "..", "kanto_handoff", "galar_rom_tools"))
if not os.path.isdir(TOOLS):   # (a worktree: the handoff folder sits beside the main checkout)
    TOOLS = os.path.normpath(os.path.join(GAME, *[".."] * 5, "kanto_handoff", "galar_rom_tools"))
sys.path.insert(0, HERE)
OUT = os.path.join(GAME, "assets", "audio", "music", "galar")
# Kinds of place music.py names by what a room is, wherever the map's own event doesn't say (Shield's own events).
KINDS = {"center": "Play_bgm_or_fc_pokecen", "lab": "Play_bgm_or_fc_labo", "gym_lobby": "Play_bgm_or_fc_stadium_front"}

# Battle themes (12-08). Shield's own list of them: bin/appli/eraberu_bgm (each event) + message common/btl_bgm_select (its
# name) - vs01 Wild, vs02 Max Raid, vs03 Trainer, vs04 Hop, vs05 Gym Leader, vs06 Team Yell, vs07 Team Yell's captain
# (Piers), vs08 Marnie, vs09 Bede, vs11 Tournament, vs13 Oleana, vs14 Zacian and Zamazenta, vs15 Rose, vs16 Champion,
# vs17 / vs19 Eternatus 1 / 2, vs20 In the Fog, vs22 Battle Tower, rtower Rose Tower; the DLC's ri_vs_vs25 Mustard, vs27
# Klara, vs28 Avery, tower01 / 02 the Towers of Darkness / Waters, vs30 Calyrex, vs31 Glastrier and Spectrier, vs32 Calyrex
# riding, vs35 Peony; G2 12-14 (by the soundtrack's titles and lengths): vs21 / vs23 Decisive Battle! (Hop / Marnie) for
# their Champion Cup semi-finals and Hop's last battle, ri vs26 Serious Mustard (the Isle's last trial, a switch of two:
# the theme and its Dynamax layer), ri vs33 The Giant of Legend (the Regis), ri vs34 The Bird Pokemon of Legend (the
# Galarian birds), ri vs36 Dynamax Adventure (the Max Lair). Still not used: vs18 (a 2 min intro + 15 s loop - which
# Eternatus battle isn't sure). Each becomes <track>.ogg (the loop)
# + <track>_intro.ogg (played once first; src/core/music.py), from kanto_handoff/galar_rom_tools/swmusic.py battle_ogg.
BATTLE = {   # track: (event, which of a switch's playlists: None = the event's own playlist)
    **{"or_vs_" + v: ("Play_bgm_or_vs_" + v, None) for v in (
        "vs01", "vs02", "vs03", "vs04", "vs06", "vs07", "vs08", "vs09", "vs13", "vs14", "vs15", "vs16", "vs17",
        "vs19", "vs20", "vs22", "rtower")},
    **{"ri_vs_" + v: ("Play_bgm_ri_vs_" + v, None) for v in (
        "vs25", "vs27", "vs28", "tower01", "tower02", "vs30", "vs31", "vs32", "vs35", "vs33", "vs34", "vs36")},
    "or_vs_vs21": ("Play_bgm_or_vs_vs21", None), "or_vs_vs23": ("Play_bgm_or_vs_vs23", None),
    "ri_vs_vs26": ("Play_bgm_ri_vs_vs26", 1), "ri_vs_vs26_dynamax": ("Play_bgm_ri_vs_vs26", 0),
    "or_vs_vs05": ("Play_bgm_or_vs_vs05", 2),           # (the Gym Leader's switch: its theme...
    "or_vs_vs05_dynamax": ("Play_bgm_or_vs_vs05", 0),   #  ...and the crowd version once the Leader Dynamaxes: music.py
    "or_vs_vs11": ("Play_bgm_or_vs_vs11", 1),           #  foe_dynamax plays <theme>_dynamax beside the theme playing)
    "or_vs_vs11_dynamax": ("Play_bgm_or_vs_vs11", 0),   # (the Tournament's switch: the same two)
    # (the victory fanfares, each paired with its battles in bin/battle/data_table/battle_effect.prmb: win01 after wild
    #  battles, win02 after Trainers, win03 after the Gym Leaders and the Champion; rendered whole, played once)
    "or_wn_win01": ("Play_bgm_or_wn_win01", "whole"), "or_wn_win02": ("Play_bgm_or_wn_win02", "whole"),
    "or_wn_win03": ("Play_bgm_or_wn_win03", "whole"),
}
BATTLE_KINDS = {"wild": "or_vs_vs01", "trainer": "or_vs_vs03", "raid": "or_vs_vs02", "gym": "or_vs_vs05", "rival": "or_vs_vs04", "champion": "or_vs_vs16", "final": "or_vs_vs16",
                "victory": "or_wn_win02", "victory_wild": "or_wn_win01", "victory_gym": "or_wn_win03"}
TRAINERS = {"Hop": "or_vs_vs04", "Marnie": "or_vs_vs08", "Bede": "or_vs_vs09", "Piers": "or_vs_vs07",
            "Team Yell Grunt": "or_vs_vs06", "Oleana": "or_vs_vs13", "Chairman Rose": "or_vs_vs15",
            "Eternatus": "or_vs_vs17", "Eternatus - Eternamax": "or_vs_vs19", "Leon": "or_vs_vs16", "Champion Leon": "or_vs_vs16",
            "Klara": "ri_vs_vs27", "Avery": "ri_vs_vs28", "Mustard": "ri_vs_vs25", "Peony": "ri_vs_vs35",
            "Calyrex - Ice Rider": "ri_vs_vs32", "Calyrex - Shadow Rider": "ri_vs_vs32"}
TRAINER_CLASSES = {"MACRO_COSMOSS": "or_vs_rtower"}   # (Macro Cosmos's staff: the Rose Tower theme, by each one's name)
LEGENDS = {"888": "or_vs_vs14", "889": "or_vs_vs14", "890": "or_vs_vs17", "896": "ri_vs_vs31", "897": "ri_vs_vs31",
           "898": "ri_vs_vs30",
           **{str(_n): "ri_vs_vs33" for _n in (377, 378, 379, 486, 894, 895)},   # (the Regis: G2 12-14)
           **{str(_n): "ri_vs_vs34" for _n in (2027, 2028, 2029)}}             # (the Galarian birds)
CLASSES = {"MistBattle": "or_vs_vs20", "LairBattleState": "ri_vs_vs36"}   # (the Max Lair: src/states/max_lair.py)
FLAGS = {"defeated_hop_semis": "or_vs_vs21", "gl_pg_hop_final": "or_vs_vs21", "defeated_marnie_semis": "or_vs_vs23",
         "gl_ioa_final": "ri_vs_vs26"}   # (one story battle's own theme, by its win flag: src/core/music.py "flags")   # (the Weald's fog battle: src/world/galar_story.mist_battle_class)
BATTLE_ROOMS = {"WYNDON:battle_tower": "or_vs_vs22", "WYNDON:pitch": "or_vs_vs11", "WYNDON:stadium": "or_vs_vs11",
                "ISLE_OF_ARMOR_NORTH:darkness": "ri_vs_tower01", "ISLE_OF_ARMOR_NORTH:waters": "ri_vs_tower02"}


def battle_tracks(convert=True):
    """Export the battle themes (missing ones only) -> the set of tracks there."""
    if convert:
        sys.path.insert(0, TOOLS)
        import swmusic
        for name, (event, which) in BATTLE.items():
            if os.path.exists(os.path.join(OUT, name + ".ogg")):
                continue
            try:
                node = swmusic.battle_node(event)
                if which == "whole":
                    swmusic.battle_ogg(OUT, name, node, whole=True)
                else:
                    swmusic.battle_ogg(OUT, name, swmusic.switch_lists(node)[which] if which is not None else node)
            except Exception as ex:
                print(event, "failed:", ex)
    return {n for n in BATTLE if os.path.exists(os.path.join(OUT, n + ".ogg"))}


def macro_names():
    """Every Macro Cosmos trainer's name on Galar's maps and in its area data."""
    names = set()

    def walk(o):
        if isinstance(o, dict):
            if str(o.get("class")) in TRAINER_CLASSES and o.get("name"):
                names.add(o["name"])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    for f in ("galar_area_data.json", "town_maps.json"):
        with open(os.path.join(GAME, "assets", "data", f), encoding="utf-8") as fh:
            walk(json.load(fh) if f != "town_maps.json" else {k: m for k, m in json.load(fh).items()
                                                               if "sw_" in json.dumps(m.get("roofs", {}).get("_picture", {}))})
    return names


def track_name(event):
    return str(event).lower().replace("play_bgm_", "")


def places():
    """{(area, room or None): event} for every built Galar map and room."""
    from town_maps import galar
    by_scene = {g.get("scene"): g.get("bgm") for g in galar.GEO.values() if g.get("scene")}

    def ev(m):
        f = (((m.get("roofs") or {}).get("_picture") or {}).get("f")) or ""
        return by_scene.get(os.path.splitext(os.path.basename(f))[0])
    out = {}
    for area, m in galar.MAPS.items():
        if ev(m):
            out[(area, None)] = ev(m)
        for rn, r in (m.get("rooms") or {}).items():
            if ev(r):
                out[(area, rn)] = ev(r)
    return out


def main(convert=True):
    pl = places()
    events = sorted({e for e in pl.values() if e} | set(KINDS.values()))
    os.makedirs(OUT, exist_ok=True)
    if convert:
        sys.path.insert(0, TOOLS)
        import swmusic
        for e in events:
            if not os.path.exists(os.path.join(OUT, track_name(e) + ".ogg")):
                try:
                    swmusic.ogg(OUT, e)
                except Exception as ex:   # (one bad piece shouldn't stop the rest)
                    print(e, "failed:", ex)
    have = {e for e in events if os.path.exists(os.path.join(OUT, track_name(e) + ".ogg"))}
    areas = {a: track_name(e) for (a, r), e in pl.items() if r is None and e in have}
    rooms = {"%s:%s" % (a, r): track_name(e) for (a, r), e in pl.items() if r is not None and e in have
             and track_name(e) != areas.get(a)}
    data = {"_about": "Galar's soundtrack: Pokemon Shield's own place music (each map's and room's zone event, its field-music"
                      " piece), converted by kanto_handoff/galar_rom_tools/swmusic.py; dev/builders/galar_music.py"
                      " (src/core/music.py region_track reads this).",
            "areas": dict(sorted(areas.items())), "rooms": dict(sorted(rooms.items())),
            "kinds": {k: track_name(e) for k, e in sorted(KINDS.items()) if e in have}}
    bt = battle_tracks(convert)
    own = lambda d: {k: v for k, v in sorted(d.items()) if v in bt}   # noqa: E731
    data["kinds"].update(own(BATTLE_KINDS))
    data["kinds"] = dict(sorted(data["kinds"].items()))
    data["trainers"] = own(dict(TRAINERS, **{n: TRAINER_CLASSES["MACRO_COSMOSS"] for n in macro_names() if n not in TRAINERS}))
    data["legends"] = own(LEGENDS)
    data["classes"] = own(CLASSES)
    data["flags"] = own(FLAGS)
    data["battle_rooms"] = own(BATTLE_ROOMS)
    data["_about"] += (" Battle themes (12-08): Shield's battle music list (eraberu_bgm), each an intro played once then its"
                       " loop (swmusic.py battle_ogg); kinds, trainers by name, legends, classes and the rooms battles begin in.")
    with open(os.path.join(OUT, "music.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    print(len(areas), "areas,", len(rooms), "rooms,", len(have), "of", len(events), "tracks; none:",
          sorted(set(events) - have))


if __name__ == "__main__":
    main(convert="--json" not in sys.argv)
