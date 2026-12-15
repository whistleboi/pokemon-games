"""python -I dev/builders/galar_fx/turffield_bales.py   (12-10, Galar's Gym puzzles: Turffield's Wooloo herding)

Turffield Gym's straw-bale fences, from Shield's own file. The mission field (a_t0301_g0102) has four bale walls across
its channel - unit_obj_brokenfence01 at y 234, 195 and 130, the taller brokenfence02 at 54 (galar_geo.json TURFFIELD_GYM
file_gates Fence_00..03) - each standing behind a blue Wooloo mat. Shield drops a wall once the flock is on its mat.
Our first export baked the walls into the room's scene, so they could never open. This script:
  - exports the room's scene again (galar_import.room, as before) with the bale walls left out (swexport3d.UNIT_SKIP
    plus "brokenfence") -> assets/3d/galar/G_TURFFIELD_GYM.npz;
  - writes each wall model alone as a live-3D prop (live3d.prop: assets/3d/unova/prop_gl_tf_fence01.npz / 02.npz, its
    origin the model's own: the middle of its foot, in tiles - the room is 1 m a tile), with its own pictures from its
    pack bin/archive/field/model/unit_obj_brokenfence0N.gfpak.
src/world/galar_wooloo.py stands a prop at each wall still shut (and sinks it as it opens).
Needs Shield's romfs extracted (kanto_handoff/galar_rom_tools/cache/romfs). POKEMATH_GAME is set to this checkout."""
import os, sys
import numpy as np

GAME = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.environ["POKEMATH_GAME"] = GAME   # (swexport3d writes into this checkout, not the main one)
TOOLS = r"C:/Users/Dad/Games/Python Games/pokemon-games/kanto_handoff/galar_rom_tools"
sys.path.insert(0, os.path.join(TOOLS, "..", "hisui_rom_tools"))
sys.path.insert(0, TOOLS)
import gfbmdl, swfs, swexport3d, plcompact   # noqa: E402

FENCES = ("unit_obj_brokenfence01", "unit_obj_brokenfence02")


def prop(name):
    pack = swfs.path("bin/archive/field/model/%s.gfpak" % name)
    pk = swexport3d._pack(pack)
    m = gfbmdl.Model(pk.read(pk.index(name + ".gfbmdl")))
    by_tex = {}
    for gi, mat, pos, uv, nrm, col, tri in m.meshes():
        if mat is None or not mat.textures.get("BaseColor0") or uv is None:
            continue
        t = pos[tri]   # (metres = tiles here)
        u = uv[:, :2][tri]
        v = np.concatenate([t, np.stack([u[..., 0], 1.0 - u[..., 1]], -1)], -1).reshape(-1, 5)
        d = by_tex.setdefault(mat.textures["BaseColor0"], {"v": [], "s": []})
        d["v"].append(v)
        d["s"].append(np.repeat(swexport3d.shade(t.astype(np.float64)), 3))
    res = {}
    for i, (tn, d) in enumerate(sorted(by_tex.items())):
        rgba = swexport3d.texture(tn, [pack])
        res["t%d" % i] = rgba
        res["v%d" % i] = np.concatenate(d["v"]).astype(np.float32)
        res["k%d" % i] = np.array(1, np.int8)
        res["c%d" % i] = np.repeat(np.concatenate(d["s"])[:, None], 3, 1).astype(np.float32)
    res["cam"] = np.array(swexport3d.CAMERA, np.float32)
    res["indoor"] = np.array(1)
    out = os.path.join(GAME, "assets", "3d", "unova", "prop_gl_tf_%s.npz" % name[-7:])
    np.savez_compressed(out, **plcompact.compact(res, smooth=True))
    a = np.concatenate([res[k] for k in res if k[:1] == "v"])
    print("wrote", out, len(a) // 3, "triangles; x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (
        a[:, 0].min(), a[:, 0].max(), a[:, 1].min(), a[:, 1].max(), a[:, 2].min(), a[:, 2].max()))


def scene():
    import galar_import
    swexport3d.UNIT_SKIP = tuple(swexport3d.UNIT_SKIP) + ("brokenfence",)
    galar_import.room("TURFFIELD_GYM", scenes=True)


if __name__ == "__main__":
    for f in FENCES:
        prop(f)
    if "--props" not in sys.argv:
        scene()
