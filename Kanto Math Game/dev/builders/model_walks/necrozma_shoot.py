"""Blender: Ultra Necrozma from Ultra Moon's model. Its wings are drawn in and swept back so they show from the side too,
its tail is shorter and its head bigger than life; it flies: wings beat, tail sways."""
import bpy, os, sys
src, out = sys.argv[sys.argv.index("--") + 1:][:2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import usum
from mathutils import Vector
from shoot_lib import shoot, still

bpy.ops.wm.read_factory_settings(use_empty=True)
L = usum.load(src, ("Core",))


def fix(s, side):
    def f(p):
        x, y, z = p
        if abs(x) < 150 and z > 572 and y < 150:                  # the head
            x, y, z = x * 1.55, -60 + (y + 60) * 1.45, 572 + (z - 572) * 1.4
        elif abs(x) > 150:                                        # the wings
            w = abs(x) - 150
            x = (150 + w * .58) * (1 if x > 0 else -1)
            y += w * (.5 if side else .25) + (70 if side and z > 520 else 0); z += s * w * .16
        if y > 60 and abs(x) < 150:                               # the tail
            w = y - 60; y = 60 + w * .62; x += s * w * .12; z += w * .12
        if z < 260:
            x *= 1.12
        return Vector((x, y, z)) / 100
    return f


sets = {}
for step in range(3):
    s = (0, 1, -1)[step]
    for v in ("", "left", "right"):
        sets[v, step] = M = []
        for o in L:
            n = still(o, f"{v}{step}", o.name, fix(s, bool(v)))
            n.color = (1, 0, 0, 1) if "Wing" in o.name else (0, 0, 1, 1) if "Eye" in o.name or "Head" in o.name else (0, 1, 0, 1)
            M.append(n)
shoot(out, sets, 64, 4.6, (0, .9, 4.35), usum.texture(src))
