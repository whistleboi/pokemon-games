# Hisui step 0 (12-01, the helper): the readers for Jordan's Legends: Arceus file still read it as found.
# The readers are kanto_handoff/hisui_rom_tools: plafs.py (NSP + the v1.1.1 update -> the RomFS, cached once in its
# cache/romfs), gfpak.py (packs; Oodle through ooz), fbs.py (pkNX's schemas), bntx.py (textures, the height maps),
# pltext.py (text), plaexport3d.py (ground + models), plagrid.py (the walk grid), placontent.py, plamusic.py. Hisui's
# batches build on these numbers, so a change to a reader that breaks one shows here first. It reads the file's cache
# only, never the game's data. Skipped (said, not failed) on a PC without the cache. Glue after harness_head.py:
#   bash dev/checks/run.sh hisui_tools
import sys as _sys

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _handoff():
    """kanto_handoff sits beside the game's folders: found by walking up from here (the main folder or a worktree)."""
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return os.path.join(os.getcwd(), "..", "..", "kanto_handoff")


_T = os.path.join(_handoff(), "hisui_rom_tools")
if not os.path.isdir(os.path.join(_T, "cache", "romfs", "bin")):
    print("   (no Legends: Arceus cache on this PC: python -I plafs.py extract first - skipped)")
else:
    _sys.path.insert(0, _T)
    import gfpak as _gp, fbs as _fb, pltext as _tx, plaexport3d as _px, plamusic as _pm, plplace as _pp

    print("1) the RomFS and its packs")
    _n = sum(len(f) for _r, _d, f in os.walk(os.path.join(_T, "cache", "romfs")))
    check(_n == 19095, f"the base game + v1.1.1 update unpack to pkNX's 1.1.0 file count ({_n} of 19,095)")
    _res = _gp.GFPack("bin/archive/field/resident_release.gfpak")
    _d = _res.read("bin/field/resident/AreaSettings.bin")
    check(len(_res) == 2066 and len(_d) > 1000, f"resident_release.gfpak opens, Oodle-packed files decode through ooz ({len(_res)} files)")
    _areas = {a["Name"]: a for a in _fb.read(_d, "AreaSettingsTable")["Table"]}
    check(all("ha_area0%d" % i in _areas for i in range(7)) and len(_areas) == 74,
          f"AreaSettings: Jubilife + the five lands + the Ancient Retreat ({len(_areas)} areas)")
    _pn = _tx.labelled("script/place_name")
    check(_pn.get("PLACENAME_AREA00_R19") == "Prelude Beach" and _pn.get("PLACENAME_AREA01_R02") == "Horseshoe Plains",
          f"place names from the game's own text (R19 {_pn.get('PLACENAME_AREA00_R19')!r}, area 1 R02 {_pn.get('PLACENAME_AREA01_R02')!r})")

    print("2) the ground: a height map a terrain tile, half floats x the tile's height")
    for _a, (_x, _y, _z) in (("ha_area00", (485, 60.4, 447)), ("ha_area01", (365, 52, 136)), ("ha_area02", (243, 56, 436)),
                             ("ha_area03", (71, 45, 625)), ("ha_area04", (893, 37, 923)), ("ha_area05", (534, 31, 912))):
        _h = float(_px.Terrain(_a).heights(_x, _z))
        check(abs(_h - _y) < 1.0, f"{_a}: the ground at its camp / plaza ({_x}, {_z}) is {_h:.1f} m, the placement says {_y}")
    _bp = _px.placed_models("ha_area00")
    _names = {p[0].rsplit("/", 1)[-1] for p in _bp}
    check(len(_bp) == 241 and "objects_area00_house01_a.trmdl" in _names,
          f"Jubilife's placed models through the bg parts catalog ({len(_bp)}, the Galaxy Hall's among them)")

    print("3) content and music")
    import json as _js
    _c = os.path.join(_T, "content")
    if os.path.exists(os.path.join(_c, "trainers.json")):
        _tr = _js.load(open(os.path.join(_c, "trainers.json"), encoding="utf-8"))
        _g = _tr.get("trdata_giratina01", {}).get("team", [{}])[0]
        check(len(_tr) == 377 and _g.get("name") == "Giratina" and _g.get("level") == 70,
              f"trainers through pkNX's TrainerData ({len(_tr)}; Volo's Giratina Lv. {_g.get('level')})")
    _stems = _pm.streams("PLAY_BGM_HA_FI_AREA00")
    check(len(_stems) >= 3, f"Jubilife's music event reaches its streams in Default.pck ({len(_stems)})")

print(f"\n##### {len(fails)} failures")
