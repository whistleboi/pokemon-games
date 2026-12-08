"""Galar's own music (12-07; the region checklist's "the region's own music"): assets/music/galar/music.json for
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
OUT = os.path.join(GAME, "assets", "music", "galar")
# Kinds of place music.py names by what a room is, wherever the map's own event doesn't say (Shield's own events). Battle
# music isn't here yet: Shield picks it by a battle state in another sound bank, not a named event (12-07).
KINDS = {"center": "Play_bgm_or_fc_pokecen", "lab": "Play_bgm_or_fc_labo", "gym_lobby": "Play_bgm_or_fc_stadium_front"}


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
    with open(os.path.join(OUT, "music.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1)
        f.write("\n")
    print(len(areas), "areas,", len(rooms), "rooms,", len(have), "of", len(events), "tracks; none:",
          sorted(set(events) - have))


if __name__ == "__main__":
    main(convert="--json" not in sys.argv)
