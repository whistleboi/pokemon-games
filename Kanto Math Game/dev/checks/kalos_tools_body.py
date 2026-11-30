# Kalos step 0 (11-29): the readers for Jordan's Pokemon X file still read it as found. The readers are
# kanto_handoff/kalos_map_tools: kalosmap.py (zones, matrices, the 40-tile walk grid) and xentities.py (each zone's
# people, warps, signs and step triggers; pk3DS's layout, checked on X). Kalos's batches build on these numbers, so a
# change to a reader that breaks one shows here first. It reads the X file only (sources/kalos), never the game's data.
# Glue after harness_head.py:
#   bash dev/checks/run.sh kalos_tools
import importlib.util as _u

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


_H = _handoff()
_tools = os.path.join(_H, "kalos_map_tools")
_X = os.path.join(os.path.dirname(_H), "sources", "kalos", "Pokemon X (USA) (EnJaFrDeEsItKo)",
                  "Pokemon X (USA) (En,Ja,Fr,De,Es,It,Ko).cci")
check(os.path.exists(os.path.join(_tools, "xentities.py")), f"the readers are in the handoff folder ({_tools})")
check(os.path.exists(_X), f"Jordan's X file is in sources/kalos ({_X})")
if not fails:
    sys.path[:0] = [_tools]
    _spec = _u.spec_from_file_location("xentities", os.path.join(_tools, "xentities.py"))
    XE = _u.module_from_spec(_spec); _spec.loader.exec_module(XE)
    KM = XE.km
    rom = KM.Rom(_X)
    zs, E = XE.all_zones(rom)
    byz = {z["zone"]: z for z in zs}

    # -- the zones and the grid (kalosmap)
    check(len(zs) == 360, f"X has 360 zones ({len(zs)})")
    check(byz[0]["name"] == "Vaniville Town" and byz[0]["matrix"] == 0, "zone 0 is Vaniville Town on matrix 0 (the world)")
    w, h, _ids = KM.matrix(rom, 0)
    check((w, h) == (18, 21), f"matrix 0 is 18 x 21 blocks ({w} x {h})")
    G, have = KM.grid(rom, 4)
    check({int(v) & 0xFF for v in G[have].ravel()} >= {0x20, 0x21, 0x04}, "Coumarine's grid (matrix 4) has walk, solid and tall grass")

    # -- the records (xentities)
    s = XE.survey(rom)
    check(s["length_ok"] == 360, f"every zone's record block is the length its header says ({s['length_ok']}/360)")
    check(s["warp_links"] == 871 and s["warp_links_paired"] == 871 and not s["unpaired"],
          f"all 871 warps lead to a warp that leads back ({s['warp_links_paired']}/{s['warp_links']}; {s['unpaired'][:5]})")
    off = {k: v for k, v in s.items() if k.endswith("_off_grid")}
    check(not off, f"every tile position lies on its zone's grid (off: {off})")
    check(s["persons_on_open_tile"] >= 0.8 * s["persons_on_grid"],
          f"most people stand on open tiles ({s['persons_on_open_tile']}/{s['persons_on_grid']}; the rest behind counters, on furniture)")
    check(s["item_ball"] == 181 and s.get("ball_other") == 10, f"181 item balls (script = flag + 5694) and 10 other balls ({s['item_ball']}, {s.get('ball_other')})")
    check(s["rock"] == 61 and s["boulder"] == 37, f"61 rocks and 37 boulders ({s['rock']}, {s['boulder']})")
    rail_names = {byz[z]["name"] for z in s["rail_zones"]}
    check(set(range(63, 70)) <= set(s["rail_zones"]) and len(s["rail_zones"]) == 12,
          f"rail positions: Lumiose's boulevards and plazas (63-69) and 5 more ({len(s['rail_zones'])}: {sorted(rail_names)})")

    # -- Vaniville, by hand (the pilot batch leans on these)
    e0 = E[0]
    check([w_["to"] for w_ in e0["warps"]] == [2, 4, 6], f"Vaniville's three doors lead to zones 2, 4, 6 ({[w_['to'] for w_ in e0['warps']]})")
    home = E[4]
    check(home["warps"][0]["to"] == 0 and home["warps"][0]["to_warp"] == 1 and home["warps"][1]["to"] == 5,
          "zone 4 (the player's house downstairs) goes out to Vaniville's door 1 and up to zone 5")
    door = e0["warps"][1]
    check(abs(door["x"] - 475) <= 1 and abs(door["y"] - 596) <= 1, f"Vaniville's door 1 is at about (475, 596) on the world grid ({door['x']}, {door['y']})")
    near = [p for p in e0["people"] if p["x"] is not None and abs(p["x"] - door["x"]) <= 30 and abs(p["y"] - door["y"]) <= 30]
    check(len(near) == len(e0["people"]) == 7, f"Vaniville's 7 people stand within 30 tiles of its doors ({len(near)}/{len(e0['people'])})")
    hd = XE.header(rom, 4)
    check(hd["matrix"] == 11 and hd["name_no"] == 6, f"zone 4's header: matrix 11, place name 6 ({hd['matrix']}, {hd['name_no']})")

    # -- content (xcontent, step 0b): names, wild tables, trainers
    _spec = _u.spec_from_file_location("xcontent", os.path.join(_tools, "xcontent.py"))
    XC = _u.module_from_spec(_spec); _spec.loader.exec_module(XC)
    check(XC.text(rom, "species")[1] == "Bulbasaur" and XC.text(rom, "items")[1] == "Master Ball",
          "the species and item names read from X's text")
    r2 = XC.wild(rom, 259)
    names = {s["name"] for s in r2.get("grass", [])}
    check(byz[259]["name"] == "Route 2" and {"Bunnelby", "Fletchling", "Scatterbug", "Pidgey"} <= names,
          f"Route 2's grass has Bunnelby, Fletchling, Scatterbug and Pidgey ({sorted(names)})")
    T = XC.trainers(rom)
    viola = [t for t in T if t["name"] == "Viola" and t["class_name"] == "Leader"]
    check(len(viola) == 1 and [(m["name"], m["level"]) for m in viola[0]["team"]] == [("Surskit", 10), ("Vivillon", 12)],
          f"Leader Viola: Surskit 10, Vivillon 12 ({viola[0]['team'] if viola else None})")
    check(len(T) > 700 and sum(t["battle"] == "double" for t in T) > 20, f"X's trainers read ({len(T)}, doubles {sum(t['battle'] == 'double' for t in T)})")

    # -- Pokemon Y beside X (step 0e, xycompare.py: only the wild tables differ, 26 places; kalos_check/XY_DIFFS.md)
    _Y = os.path.join(os.path.dirname(_H), "sources", "kalos", "Pokemon Y (USA) (En,Ja,Fr,De,Es,It,Ko)",
                      "Pokemon Y (USA) (En,Ja,Fr,De,Es,It,Ko).cci")
    check(os.path.exists(_Y), f"Jordan's Y file is in sources/kalos ({_Y})")
    if os.path.exists(_Y):
        KM.om._cache.clear(); XC._texts.clear()
        _ry = KM.Rom(_Y)
        _y2 = {s_["name"] for s_ in XC.wild(_ry, 259).get("grass", [])}
        check("Caterpie" in _y2 and "Weedle" not in _y2 and "Weedle" in names,
              f"Y's Route 2 has Caterpie where X has Weedle (Y: {sorted(_y2)})")
        KM.om._cache.clear(); XC._texts.clear()   # (back to X for what follows)

    # -- Lumiose's rails (xrails, step 0c): the boulevards are chains of points and lines
    _spec = _u.spec_from_file_location("xrails", os.path.join(_tools, "xrails.py"))
    XR = _u.module_from_spec(_spec); _spec.loader.exec_module(XR)
    for m_, nm in ((128, "South"), (129, "North")):
        S_ = XR.survey(rom, m_)
        pts = {p["id"]: (b["block"][0] * 720 + p["pos"][0], b["block"][1] * 720 + p["pos"][2]) for b in S_ for p in b["points"]
               if p["prev"] != 0xFFFFFFFF and all(v == v for v in p["pos"])}
        same = all(abs(pts[p["id"]][0] - (b["block"][0] * 720 + p["pos"][0])) < 1 for b in S_ for p in b["points"] if p["id"] in pts)
        lines = {ln["id"] for b in S_ for ln in b["lines"]}
        check(len(pts) >= 15 and len(lines) >= 14 and same,
              f"{nm} Boulevard (matrix {m_}): {len(pts)} rail points and {len(lines)} lines, one world spot each")
        # the strips laid onto tiles (fit 11-29 against X's 3D road: 99.5% of walk cells on road / pavement)
        G_, cov_ = XR.walk_grid(rom, m_)
        open_ = int((cov_ & ((G_ & 0xFF) != 0x21)).sum())
        want = {128: 6732, 129: 8731}[m_]
        check(abs(open_ - want) <= want // 50, f"{nm} Boulevard's walk grid: about {want} open tiles ({open_})")
        D_ = XR.doors(rom, m_)
        bld = [d_ for d_ in D_ if byz[d_["to"]]["matrix"] not in (128, 129, 130, 131) and "Gate" not in byz[d_["to"]]["name"]]
        near = 0
        for d_ in bld:
            x_, y_ = d_["tile"]
            win = G_[max(0, y_ - 3):y_ + 4, max(0, x_ - 3):x_ + 4]
            near += bool(((win & 0xFF) != 0x21).any())
        check(len(D_) >= 25 and len(bld) >= 10 and near == len(bld),
              f"{nm} Boulevard's {len(D_)} doors placed from their rail positions; every building door beside open ground ({near}/{len(bld)})")

    # -- live 3D (xexport3d, step 0d): Vaniville's blocks as a scene, X's own floor under every open tile
    import tempfile as _tf
    import contextlib as _cl, io as _io
    _spec = _u.spec_from_file_location("xexport3d", os.path.join(_tools, "xexport3d.py"))
    XX = _u.module_from_spec(_spec); _spec.loader.exec_module(XX)
    with _tf.TemporaryDirectory() as _td, _cl.redirect_stdout(_io.StringIO()):
        _p = XX.export(rom, "vaniville_check", 0, (11, 14, 13, 16), ring=1, out=_td)
        import numpy as _np
        _d = dict(_np.load(_p))   # (read whole and closed: Windows can't delete an open file)
        _keys = [k for k in _d if k.startswith("v")]
        _tris = sum(len(_d[k]) for k in _keys) // 3
        _kinds = {int(_d["k" + k[1:]]) for k in _keys}
        _key_left = sum(int(((_np.abs(_d["t" + k[1:]][..., :3].astype(int) - XX.KEY).max(-1) <= 24) & (_d["t" + k[1:]][..., 3] > 0)).sum()) for k in _keys)
        _f = _d["bdhc"][..., 0].copy()
        _cols = all("c" + k[1:] in _d and len(_d["c" + k[1:]]) == len(_d[k]) for k in _keys)
        _cmin = min(float(_d["c" + k[1:]].min()) for k in _keys if "c" + k[1:] in _d)
        _cam = [round(float(v), 1) for v in _d["cam"]] if "cam" in _d else None
    G0, have0 = KM.grid(rom, 0, (11, 14, 13, 16))
    op0 = have0 & ((G0 & 0xFF) != 0x21)
    check(len(_keys) >= 40 and _tris >= 20000 and {0, 1, 5} <= _kinds,
          f"Vaniville's scene: X's models with their textures ({len(_keys)} textures, {_tris} triangles, kinds {sorted(_kinds)})")
    check(_cols and 0.0 <= _cmin < 0.9, f"X's shading: a colour on every corner (X's vertex colours x a soft light; darkest {_cmin:.2f})")
    check(_cam == [52.0, 22.0, 30.0, 0.0, 0.0, 0.0], f"the scene carries Jordan's camera (52 down, 22 back, 30 view: {_cam})")
    check(_key_left == 0, f"X's magenta key colour is see-through in every texture ({_key_left} pixels left)")
    check(int((op0 & _np.isfinite(_f)).sum()) == int(op0.sum()) > 600,
          f"X's own floor height under every open tile of Vaniville ({int((op0 & _np.isfinite(_f)).sum())}/{int(op0.sum())})")

    # -- 11-30 (steps 0b / 0g closed): X's item-ball table, its map-track table, line breaks in its lines
    import xscript as _XS, xmusic as _XMU, xcontent as _XC
    _B = _XS.balls(rom)
    _it = _XC.text(rom, "items")
    check(len(_B) == 406 and [_it[_B[n][0]] for n in (45, 46, 47, 48)] == ["TM73", "Mind Plate", "X Accuracy", "Thunder Stone"],
          f"X's ball table: 406 balls; Route 10's four as X has them ({[_it[_B[n][0]] for n in (45, 46, 47, 48)]})")
    _tt = _XMU.track_table(rom, _X)
    check(_tt[5] == "t_01" and _tt[0x0B] == "r_a" and _tt[0x0C] == "r_b" and _tt[0x3F] == "d_05" and _tt[0x47] == "gate",
          f"X's map-track table: Vaniville t_01, Route 1 r_a, Routes 2-3 r_b, the Power Plant d_05, gates ({_tt[0x0B]}, {_tt[0x3F]})")
    _ln = _XC.zone_lines(rom, 270)[1]
    check(chr(10) in _ln and "city" + chr(10) + "when" in _ln, f"X's lines keep their line breaks ({_ln[:60]!r})")

print(f"##### {len(fails)} failures")
