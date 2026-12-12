"""Blender: School Form Wishiwashi from Ultra Moon's model: the tail shorter and the fins closer than life; it swims."""
import bpy, math, os, sys
src, out = sys.argv[sys.argv.index("--") + 1:][:2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import usum
from mathutils import Vector
from shoot_lib import shoot, still

bpy.ops.wm.read_factory_settings(use_empty=True)
L = usum.load(src, ("Effect",))


def fix(s):
    def f(p):
        x, y, z = p
        if abs(x) > 130:                                          # the two fish that are its fins
            w = abs(x) - 130
            x = (138 + w * .72) * (1 if x > 0 else -1); z += s * w * .3 - w * .12
        else:
            x *= 1.12
        if y > 20:                                                # the tail
            w = y - 20
            x += s * w * w * .0004; z += s * 16 * math.sin(w / 110); y = 20 + w * .62
        return Vector((x, y, z)) / 100
    return f


sets = {}
for step in range(3):
    sets["", step] = M = []
    for o in L:
        n = still(o, step, o.name, fix((0, 1, -1)[step]))
        n.color = (1, 0, 0, 1) if "Vco01" in o.name else (0, 0, 1, 1) if "Body02" in o.name else (0, 1, 0, 1)
        M.append(n)
shoot(out, sets, 64, 6.4, (0, -.8, 2.55), usum.texture(src))
