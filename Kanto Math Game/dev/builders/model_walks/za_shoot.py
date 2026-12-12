"""Blender: the Mega Dimension Megas from their Legends: Z-A models (Jordan 12-12), each posed and stepped in POSES below.
za_shoot.py -- <model folder> <pictures folder> <name in POSES>. The models stand with their arms straight out, facing -Y, Z up."""
import bpy, glob, math, os, sys
from mathutils import Matrix, Vector
src, out, who = sys.argv[sys.argv.index("--") + 1:][:3]; who = who.replace("_mega", "")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shoot_lib import shoot, still
from za_poses import POSES

P = POSES[who]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob(src + "/*.fbx")[0])
ARM = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
MESH = [o for o in bpy.context.scene.objects if o.type == "MESH"]
short = lambda n: n.split("_00_", 1)[1].split("_mesh")[0]
A = ARM.matrix_world


def turn(name, axis, deg):
    """Turns a bone (and all that hangs on it) about its own head, round one of the world's axes."""
    pb = ARM.pose.bones[name]; bpy.context.view_layer.update(); h = A @ pb.head
    m = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-h)
    pb.matrix = A.inverted() @ m @ A @ pb.matrix; bpy.context.view_layer.update()


def texture(name, shiny):
    n = name.split(".")[0]; r = "rare_" if shiny else ""
    stems = [n, n.rsplit("_", 1)[0], n[2:], "eye"]          # (body_a_00 -> body_a, l_eye -> eye)
    for s in stems:
        f = glob.glob(f"{src}/*_{s}_{r}alb (Composite).png")
        f = [x for x in f if os.path.basename(x).split("_", 3)[3] == f"{s}_{r}alb (Composite).png"]
        if f:
            return f[0]
    raise SystemExit("no picture for " + name)


COLS = [(a, b, c, 1) for a in (0, 1) for b in (0, 1) for c in (0, 1)][1:]
names = sorted({short(o.name) for o in MESH})
sets = {}
for step in range(3):
    s = (0, 1, -1)[step]
    for view in P.get("views", ("",)):
        for pb in ARM.pose.bones:
            pb.matrix_basis = Matrix()
        for t in P["turns"](s):
            turn(*t)
        sets[view, step] = L = []
        for o in MESH:
            n = short(o.name)
            if n in P.get("hide", ()):
                continue
            c = still(o, f"{view}{step}", o.name, lambda p, n=n: Vector(P["fix"](n, *p, s, view)))
            c.color = COLS[names.index(n) % 7]; L.append(c)
pts = {v: [o.matrix_world @ p.co for o in sets.get((v, 0)) or sets["", 0] for p in o.data.vertices] for v in ("front", "left")}
box = lambda L, i: (min(p[i] for p in L), max(p[i] for p in L))
(x0, x1), (y0, y1), (z0, z1) = box(pts["front"], 0), box(pts["left"], 1), box(pts["front"] + pts["left"], 2)
px = P["size"] / max(x1 - x0, y1 - y0, z1 - z0)                 # (its feet on one line, 5 pixels from the cell's foot)
mid = (0, (y0 + y1) / 2, z0 + (P["cell"] / 2 - 5) / px)
open(out + "/px.txt", "w").write(str(px))
shoot(out, sets, P["cell"], px, mid, texture, **({"views": P["angles"]} if "angles" in P else {}))
