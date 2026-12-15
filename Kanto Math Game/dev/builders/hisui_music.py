"""Hisui's own music (12-02, hisui-2; the close-out's "the region's own music"): assets/audio/music/hisui/music.json for
src/core/music.py region_track - each walked map plays its Legends: Arceus area's theme.

The tracks (assets/audio/music/hisui/*.ogg) come from kanto_handoff/hisui_rom_tools/plamusic.py ("ogg"), Legends: Arceus's own
Wwise banks: each area's field event (AreaSettings' BGM table) -> its own music switch, never its parent (the areas'
switches share one parent: climbing it reached every area's music). Which map is which area: the builder's
hisui_geo.json "area" (ha_area01, ha_area02_s01 ...). Time of day (12-02, the hub's clock fix 328fbfb23: region_track picks
DAY / EVE / NIGHT by the game clock): each field area's AreaSettings slots are its own DAY theme, then the five areas'
shared HA_FI_CMN_MORNING, HA_FI_CMN_NIGHT and HA_FI_CMN_NIGHT_LATE. A field area is {"DAY": its theme, "NIGHT":
ha_fi_cmn_night, "MORNING": ha_fi_cmn_morning, "LATE_NIGHT": ha_fi_cmn_night_late} (canon gaps, 12-14: Systems'
game_clock.music_pick plays MORNING 4:00-9:59 and LATE_NIGHT 0:00-3:59; the events are PLAY_BGM_HA_FI_CMN_MORNING /
_NIGHT_LATE); PLA has no evening piece (EVE falls back to DAY). No sub-area has time slots: they keep one track.
Where the file reuses one piece, so does this (TRACK below): the cave theme of ha_area01_s01 also in ha_area02_s02 and
ha_area05_s03; the settlement theme of ha_area02_s01 (Diamond) also in ha_area05_s04 (Pearl). Areas whose event reaches
no stream of its own (ha_area03_s01, ha_area03_s04, ha_area04_s04, ha_area05_s02) play their field area's theme.

    python dev/builders/hisui_music.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

NIGHT = "ha_fi_cmn_night"


def _field(day):
    return {"DAY": day, "NIGHT": NIGHT, "MORNING": "ha_fi_cmn_morning", "LATE_NIGHT": "ha_fi_cmn_night_late"}


TRACK = {"ha_area00": "ha_fi_area00", "ha_area00_s01": "ha_fi_area00_s01",
         "ha_area01": _field("ha_fi_area01_day"), "ha_area01_s01": "ha_fi_area01_s01",
         "ha_area02": _field("ha_fi_area02_day"), "ha_area02_s01": "ha_fi_area02_r07", "ha_area02_s02": "ha_fi_area01_s01",
         "ha_area03": _field("ha_fi_area03_day"), "ha_area03_s02": "ha_fi_area03_s02", "ha_area03_s03": "ha_fi_area03_r08",
         "ha_area04": _field("ha_fi_area04_day"), "ha_area04_s01": "ha_fi_area04_s01", "ha_area04_s02": "ha_fi_area04_s02",
         "ha_area04_s03": "ha_fi_area04_r16",
         "ha_area05": _field("ha_fi_area05_day"), "ha_area05_s01": "ha_fi_area05_s01", "ha_area05_s03": "ha_fi_area01_s01",
         "ha_area05_s04": "ha_fi_area02_r07",
         "ha_area06": "ha_fi_area06"}
ROOMS = {"HISUI_JUBILIFE:hall_1f": "GALAXY_HALL_1F", "HISUI_JUBILIFE:hall_b1": "GALAXY_HALL_B1",
         "HISUI_JUBILIFE:hall_2f": "GALAXY_HALL_2F", "HISUI_JUBILIFE:hall_3f": "GALAXY_HALL_3F",
         # (the clans' tents: rooms of their settlement maps - town_maps/hisui.py _route_room)
         "DIAMOND_SETTLEMENT:tent": "DIAMOND_TENT", "DIAMOND_SETTLEMENT:tent_b": "DIAMOND_TENT_B",
         "DIAMOND_SETTLEMENT:tent_c": "DIAMOND_TENT_C", "SOLACEON_RUINS:tent_a": "DIAMOND_TENT_A",
         "SOLACEON_RUINS:tent_d": "DIAMOND_TENT_D", "PEARL_SETTLEMENT:tent": "PEARL_TENT", "PEARL_SETTLEMENT:tent_a": "PEARL_TENT_A",
         "PEARL_SETTLEMENT:tent_b": "PEARL_TENT_B", "PEARL_SETTLEMENT:tent_c": "PEARL_TENT_C"}


def track_of(area):
    """An area's track: its own, else its sub-area's base (ha_area02_s01_a -> ha_area02_s01), else its field area's."""
    a = str(area or "")
    while a:
        if a in TRACK:
            return TRACK[a]
        a = a.rsplit("_", 1)[0] if "_" in a[len("ha_area00"):] else ""
    return TRACK.get(str(area)[:9])


def main():
    from town_maps import hisui
    geo = hisui.GEO
    rev = {v: k for k, v in hisui.KEYS.items()}
    sp = json.load(open(os.path.join(GAME, "assets", "data", "hisui_area_data.json"), encoding="utf-8"))["STORY_PROGRESSION"]
    areas, rooms = {}, {}
    for key, a in sp.items():
        if str(a.get("region", "")).upper() != "HISUI":
            continue
        gk = rev.get(key, key)
        t = track_of((geo.get(gk) or {}).get("area"))
        if t:
            areas[key] = t
    for room, gk in ROOMS.items():
        t = track_of((geo.get(gk) or {}).get("area"))
        if t:
            rooms[room] = t
    out_dir = os.path.join(GAME, "assets", "audio", "music", "hisui")
    names = [n for t in list(areas.values()) + list(rooms.values()) for n in (t.values() if isinstance(t, dict) else [t])]
    missing = sorted({t for t in names
                      if not os.path.exists(os.path.join(out_dir, t + ".ogg"))})
    data = {"_about": "Hisui's soundtrack: Legends: Arceus's own field music, each area's own switch's piece (a field area: its DAY theme and, by the clock, PLA's night theme),"
                      " converted by kanto_handoff/hisui_rom_tools/plamusic.py; dev/builders/hisui_music.py (src/core/music.py"
                      " region_track reads this).",
            "areas": dict(sorted(areas.items())), "rooms": rooms}
    json.dump(data, open(os.path.join(out_dir, "music.json"), "w", encoding="utf-8", newline="\n"), indent=1)
    print(len(areas), "areas,", len(rooms), "rooms; missing tracks:", missing)


if __name__ == "__main__":
    main()
