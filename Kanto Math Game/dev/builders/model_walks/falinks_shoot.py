"""Blender: Mega Falinks from its Z-A model. The file keeps the six troopers in a line; here they stand as in battle: the
biggest is the body, two are the arms (one the lance, one with the shield), one the waist, two the feet."""
import bpy, os, sys
from mathutils import Matrix, Vector
src, out = sys.argv[sys.argv.index("--") + 1:][:2]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shoot_lib import shoot, still
from math import radians as rad

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src + "/pm0923_51_00.fbx")
MESH = [o for o in bpy.context.scene.objects if o.type == "MESH"]
R, T, Z = Matrix.Rotation, Matrix.Translation, Matrix.Scale


def put(frm, to, size, *turns):
    m = T(Vector(to))
    for axis, deg in turns:
        m = m @ R(rad(deg), 4, axis)
    return m @ Z(size, 4) @ T(-Vector(frm))


def pose(step):
    """part name -> (meshes, matrix, part colour)"""
    s = (0, 1, -1)[step]
    lean = 4 * s
    return (
        (("body_a", "foot_a", "arm_a"), put((0, 0, .5), (0, 0, 2.2), 1.7, ("Z", lean)), (1, 0, 0, 1)),
        (("body_b", "horn_a", "foot_b"), put((0, 1.5, .35), (1.08, -.1, 2.0), 1.3, ("Z", lean), ("X", 35), ("Y", 80)), (0, 1, 0, 1)),
        (("body_c", "horn_b", "foot_c"), put((0, 3, .35), (-1.08, -.1, 2.05), 1.5, ("Z", lean), ("X", 34 + 8 * s), ("Y", -72)), (0, 1, 0, 1)),
        (("body_d", "arm_b", "foot_d"), put((0, 4, .3), (0, 0, 1.22), 1.4), (0, 0, 1, 1)),
        (("body_e", "foot_e"), put((0, 5, .3), (.4, -.05 - .3 * s, .47 + .12 * (s > 0)), 1.3, ("Z", 10)), (1, 1, 0, 1)),
        (("body_f", "foot_f"), put((0, 6, .3), (-.4, -.05 + .3 * s, .47 + .12 * (s < 0)), 1.3, ("Z", -10)), (1, 1, 0, 1)),
        (("shield_b",), put((0, 1.5, 1.75), (1.22, -.8, 1.7), 1.35, ("Z", 35 + lean), ("X", 90)), (1, 0, 1, 1)),
        (("shield_a",), put((0, 1.5, 2.3), (1.48, -1.16, 1.7), 1.45, ("Z", 35 + lean), ("X", 90)), (0, 1, 1, 1)),
    )


sets = {}
for step in range(3):
    sets["", step] = L = []
    for names, m, col in pose(step):
        for o in MESH:
            if any(o.name.startswith("pm0923_51_00_" + n + "_mesh") for n in names):
                n = still(o, step, o.name, lambda p, m=m: m @ p); n.color = col; L.append(n)


def texture(name, shiny):
    k = "body_a" if "body_a" in name else "body_b" if "body_b" in name else "eye"
    return f"{src}/pm0923_51_{k}_{'rare_' if shiny else ''}alb (Composite).png"


shoot(out, sets, 48, 10.6, (-.1, 0, 2.05), texture)
