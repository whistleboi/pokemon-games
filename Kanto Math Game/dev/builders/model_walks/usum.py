"""A Pokemon's model out of Jordan's Ultra Moon file (a/0/9/4: nine entries a form: model, normal, shiny pictures, ...),
written for Blender: model.npz (points z up, facing -y) and <n|s>_<picture>.png."""
import glob, os, struct, sys

import numpy as np

HOME = "C:/Users/Dad/Games/Python Games/pokemon-games/"
A = "a/0/9/4"


def unpack(species, form):
    def go(folder):
        sys.path.insert(0, HOME + "kanto_handoff/alola_rom_tools")
        import gfmodel
        from PIL import Image
        from garc import garc_entries, lz11, mini
        from romfs import Rom
        rom = Rom(glob.glob(HOME + "sources/alola/Pokemon Ultra Moon*/*.3ds")[0])
        table = garc_entries(rom.read(A, 0, struct.unpack("<I", rom.read(A, 0x10, 4))[0]))
        entry = lambda i: lz11(rom.read(A, *table[i][0]))
        first = struct.unpack_from("<H", entry(0), (species - 1) * 4)[0] + form
        n = first * 9 + 1
        meshes, _ = gfmodel.model(mini(entry(n))[1][0])
        data = {}
        for i, m in enumerate(meshes):
            data[f"{i}_pos"] = np.stack([m.pos[:, 0], -m.pos[:, 2], m.pos[:, 1]], 1)
            data[f"{i}_uv"], data[f"{i}_tri"], data[f"{i}_col"] = m.uv, m.tris, m.col
            u = m.units[0] if m.units else {"wrap": (2, 2), "scale": (1, 1), "translation": (0, 0)}
            data[f"{i}_info"] = np.array([m.name, m.material, m.texture or "", str(u["wrap"][0]), str(u["wrap"][1])])
            data[f"{i}_map"] = np.array([*u["scale"], *u["translation"]], float)
        np.savez(folder + "/model.npz", **data)
        for k, j in (("n", n + 1), ("s", n + 2)):
            for s in mini(entry(j))[1]:
                if s[:4] == b"\x13\x12\x04\x15":
                    name, a = gfmodel.texture(s)
                    Image.fromarray(np.asarray(a).astype("uint8")).save(f"{folder}/{k}_{name}.png")
    return go


def load(folder, skip=()):
    """In Blender: the meshes as objects, skipping names that hold one of skip."""
    import bpy
    d = np.load(folder + "/model.npz"); out = []
    for i in range(sum(k.endswith("_pos") for k in d.files)):
        name, mat, tex, wu, wv = (str(x) for x in d[f"{i}_info"])
        if any(s in name for s in skip) or not len(d[f"{i}_tri"]):
            continue
        tri = d[f"{i}_tri"]; tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]
        me = bpy.data.meshes.new(name); me.from_pydata(d[f"{i}_pos"].tolist(), [], tri.tolist())
        uv = d[f"{i}_uv"] * d[f"{i}_map"][:2] + d[f"{i}_map"][2:] * (-1, 1)
        ul = me.uv_layers.new()
        for lp in me.loops:
            ul.data[lp.index].uv = uv[lp.vertex_index]
        for p in me.polygons:
            p.use_smooth = True
        key = tex + "|" + wu
        me.materials.append(bpy.data.materials.get(key) or bpy.data.materials.new(key))
        o = bpy.data.objects.new(f"{i}_{name}_{mat}", me); bpy.context.scene.collection.objects.link(o); out.append(o)
    return out


def texture(folder):
    def f(name, shiny):
        tex, wu = name.rsplit("|", 1)
        return f"{folder}/{'s' if shiny else 'n'}_{tex}.png", {"2": "REPEAT", "3": "MIRROR"}.get(wu, "EXTEND")
    return f
