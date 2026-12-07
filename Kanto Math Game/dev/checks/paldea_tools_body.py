# Paldea step 0 (12-06, paldea-2): the readers for Jordan's Pokemon Scarlet file still read it as found.
# The readers are kanto_handoff/paldea_rom_tools (they import hisui_rom_tools' plafs / trinity / plamusic and
# galar_rom_tools' fb): svpak (the Trinity archive), svarea (the file's area outlines + heights), svscene (placed things),
# svgrid (the walk grid), svcontent (trainers, wild tables), svmusic (area -> music), svmodel (models; UVs need no flip).
# Paldea's batches build on these numbers, so a change to a reader that breaks one shows here first. It reads the
# file's cache only, never the game's data. Skipped (said, not failed) on a PC without the cache. Lean: the pilot only
# (Cabo Poco to Los Platos). Glue after harness_head.py:
#   bash dev/checks/run.sh paldea_tools
import sys as _sys

fails = []


def check(c, m):
    print(("   ok  " if c else "   FAIL ") + m)
    if not c:
        fails.append(m)


def _handoff():
    d = os.getcwd()
    for _ in range(8):
        cand = os.path.join(d, "kanto_handoff")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    return os.path.join(os.getcwd(), "..", "..", "kanto_handoff")


_T = os.path.join(_handoff(), "paldea_rom_tools")
if not os.path.exists(os.path.join(_T, "cache", "placements.json")):
    print("   (no Pokemon Scarlet cache on this PC: python -I svscene.py index first - skipped)")
else:
    _sys.path.insert(0, os.path.join(_handoff(), "galar_rom_tools"))
    _sys.path.insert(0, os.path.join(_handoff(), "hisui_rom_tools"))
    _sys.path.insert(0, _T)
    import svarea as _ar, svscene as _sc, svgrid as _gr, svcontent as _ct, svmusic as _sm

    print("1) the area outlines line up with the ground")
    _b = _ar.box("subarea_t01")
    check(2240 < _b[0] < 2260 and 640 < _b[1] < 655, f"Cabo Poco's outline sits in the south-west ({_b[0]:.0f}, {_b[1]:.0f})")
    _h, _c = _ar.height_grid(2290, 730, 2310, 750, 2.0)
    check(1.0 < float(_h.mean()) < 200.0, f"Cabo Poco's ground is above the sea ({float(_h.mean()):.1f} m)")

    print("2) placed things and the walk grid")
    _near = [r for r in _sc.placements() if r["kind"] == "npc" and "0060_mama" in r["name"]]
    check(_near and abs(_near[0]["pos"][0] - 2303) < 15, f"Mum stands at your door in event 0060 ({len(_near)} stands)")
    _g = _gr.build((2250, 646, 2624, 806), [(2303.6, 742.0)], "subarea_t01")
    check(800 < _g["stats"]["walk"] < 4000, f"Cabo Poco's walk grid from your door ({_g['stats']['walk']} open tiles)")

    print("3) content and music")
    _nem = [t for t in _ct.trainers() if t["id"] == "rival_01_hono"]
    check(_nem and _nem[0]["team"] and _nem[0]["team"][0]["species"] == "Sprigatito" and _nem[0]["team"][0]["level"] == 5,
          "Nemona's first battle (you took Fuecoco): Sprigatito Lv. 5")
    _w = {w["species"] for w in _ct.wild() if 1 in w["areas"]}
    check("Pawmi" in _w and len(_w) >= 15, f"South Province (Area One)'s wild species ({len(_w)}, Pawmi among them)")
    _ms = [_sm.streams(e) for e in ("SET_STATE_SOUTH_T01_OUTDOOR", "SET_STATE_SOUTH_R01", "SET_STATE_SOUTH_TOWN")]
    check(all(_ms) and len({m[0] for m in _ms}) == 3, f"Cabo Poco, Poco Path and Los Platos each reach their own music ({[m[0] for m in _ms if m]})")

print(f"\n##### {len(fails)} failures")
