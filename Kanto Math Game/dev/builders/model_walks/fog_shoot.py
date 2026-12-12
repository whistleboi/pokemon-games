"""Blender: the Black Fog = Haunter's own body (the model in Jordan's Ultra Moon file) made monstrous after the two
pictures Jordan sent (12-12): taller horns, longer side spikes, a ragged mane down its back, glaring eyes under heavy brows, a torn black
hollow for a mouth (no teeth: it is a ghost), huge claws; it floats, the claws reach and the tail sways."""
import bpy, math, os, sys
out = sys.argv[sys.argv.index("--") + 1:][1]; src = sys.argv[sys.argv.index("--") + 1:][0]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import usum
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from shoot_lib import shoot

bpy.ops.wm.read_factory_settings(use_empty=True)
COL = {"body": (.3, .2, .4), "lite": (.6, .45, .8), "mouth": (.1, 0, 0), "eye": (1, 1, .9), "iris": (1, .7, 0), "pupil": (0, 0, 0)}
for n, c in COL.items():
    im = bpy.data.images.new(n, 4, 4); im.pixels = [*c, 1] * 16; im.filepath_raw = f"{out}/ink_{n}.png"; im.file_format = "PNG"; im.save()


def mesh(name, pts, faces, mat, part, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], faces); me.uv_layers.new()
    me.materials.append(bpy.data.materials.get(mat) or bpy.data.materials.new(mat))
    for p in me.polygons:
        p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.color = part
    return o


def ball(at, size, mat, part, shape=lambda p: p, n=20):
    P, F = [], []
    for i in range(n + 1):
        for j in range(n):
            a, b = math.pi * i / n, 2 * math.pi * j / n
            p = shape(Vector((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))))
            P.append([at[k] + p[k] * size[k] for k in range(3)])
            if i < n:
                F.append((i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))
    return mesh("ball", P, F, mat, part)


def spike(a, b, r, mat, part, n=10, flat=1.0, bend=(0, 0, 0), tip=.8):
    """A horn from a to b, r wide at its foot."""
    a, b, w = Vector(a), Vector(b), Vector(bend); d = (b - a).normalized()
    u = d.cross((0, 1, 0)); u = u.normalized() if u.length > .1 else Vector((1, 0, 0)); v = d.cross(u); P, F = [], []
    for i in range(7):
        t = i / 6; c = a.lerp(b, t) + w * math.sin(t * math.pi)
        q = r * (1 - t) ** tip
        for j in range(n):
            g = 2 * math.pi * j / n
            P.append(c + u * math.cos(g) * q + v * math.sin(g) * q * flat)
            if i < 6:
                F.append((i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))
    return mesh("spike", P, F, mat, part)


U = 30                                           # (the model's units to one of ours)
HAUNTER = [o for o in usum.load(src, ("Iris", "Mask"))]
FACE = [tuple(v.co) for o in HAUNTER if "_Eye" in o.name for v in o.data.vertices]
face = lambda x, z: min(FACE, key=lambda q: (q[0] - x) ** 2 + (q[2] - z) ** 2)[1]


def fog(s, side=False):
    R, G, B, RG = (1, 0, 0, 1), (0, 1, 0, 1), (0, 0, 1, 1), (1, 1, 0, 1); L = []

    def fix(p):
        x, y, z = p; m = 1 if x > 0 else -1; a = abs(x)
        if z < 56 and (y < -28 and a > 30 or y < 0 and a > 50):                                     # the claws
            k = 1.35; x, y, z = m * (74 + (a - 73) * k), -62 + (y + 70) * k * (.7 if side else 1) - 12 * s * m, 26 + (z - 25) * k + 5 * s * m
            return Vector((x, y + side * 58, z - side * 16)) / U
        if z > 128 and a > 30:                                                # the horns: taller, straighter
            w = z - 128; z += w * .55; x -= m * w * .12
        elif a > 62 and z > 60:                                               # the side spikes
            x += m * (a - 62) * 1.1
        elif z < 88 and y < 45:                                               # the jaw: dropped wide open
            z = 88 - (88 - z) * 1.75; x *= 1 + .22 * min(1, (88 - p[2]) / 30)
        if y > 30:                                                            # the tail: shorter, swaying
            w = y - 30; y = 30 + w * .78; x += s * w * .1
        return Vector((x, y, z)) / U
    for o in HAUNTER:
        hand = all(v.co.z < 56 and abs(v.co.x) > 30 for v in o.data.vertices)
        mouth = "Body01" in o.name or "Vco01" in o.name
        d = o.data; mats = ["mouth"] if mouth else ["body", "lite"]
        me = bpy.data.meshes.new("h"); me.from_pydata([fix(v.co) for v in d.vertices], [], [list(q.vertices) for q in d.polygons]); me.uv_layers.new()
        for n in mats:
            me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
        for q, r in zip(me.polygons, d.polygons):
            q.use_smooth = True; c = r.center
            q.material_index = int(len(mats) > 1 and (c.z < 56 and (c.y < -28 and abs(c.x) > 30 or c.y < 0 and abs(c.x) > 50) or c.z > 134 and abs(c.x) > 34))
        n = bpy.data.objects.new("h", me); bpy.context.scene.collection.objects.link(n); n.color = R if mouth else B if hand else G; L.append(n)
    trees = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [list(q.vertices) for q in o.data.polygons]) for o in L if tuple(o.color) != B]
    at = lambda x, y, z: Vector((x, y, z)) / U
    for m in (1, -1):                                                         # its ragged mane, back and down
        for x, y, z, tx, ty, tz, r in ((24, 40, 148, 40, 96, 190, 15), (44, 16, 122, 104, 46, 140, 13), (30, 50, 118, 62, 130, 126, 16),
                                       (38, 30, 84, 96, 78, 62, 14), (24, 60, 84, 46, 138, 62, 15), (26, 24, 50, 50, 72, 4, 13), (10, 60, 44, 16, 124, 0, 13)):
            L.append(spike(at(m * x, y, z), at(m * tx + 4 * s, ty, tz + 4 * s * m), r / U, "body", G if z != 118 else RG, tip=1.05))

    def card(pts, mat, up):
        P = [at(x, face(x, z) - up, z) for x, z in pts]; n = len(P); c = sum(P, Vector()) / n
        c.y = min(c.y, (face(c.x * U, c.z * U) - up) / U)
        return mesh("card", P + [c], [(i, (i + 1) % n, n) for i in range(n)], mat, B, False)
    for m in (1, -1):
        L.append(card([(m * x, z) for x, z in ((10, 99), (50, 127), (54, 115), (50, 103), (41, 94), (29, 90), (17, 92))], "eye", 5))
        L.append(spike(at(m * 2, -71, 100), at(m * 64, -32, 145), 9 / U, "lite", RG))

    def skin(x, z, up):                                                       # (the face's own surface, from the front)
        for k in (1, .94, .88, .8, .7):
            hit = [h[0].y for h in (b.ray_cast(Vector((x * k / U, -9, z / U)), Vector((0, 1, 0))) for b in trees) if h[0]]
            if hit:
                return Vector((x * k / U, min(hit) - up / U, z / U))
        return at(x, -40, z)

    def patch(edge, mat, up):                                                 # (laid on the face in rings, so it follows it)
        c = (sum(x for x, _ in edge) / len(edge), sum(z for _, z in edge) / len(edge)); n = len(edge)
        P = [skin(c[0] + (x - c[0]) * k, c[1] + (z - c[1]) * k, up) for k in (1, .75, .5, .25) for x, z in edge] + [skin(*c, up)]
        F = [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for a in range(3) for i in range(n)]
        return mesh("patch", P, F + [(3 * n + i, 3 * n + (i + 1) % n, 4 * n) for i in range(n)], mat, (1, 0, 1, 1), False)
    half = [(0, 84), (12, 80), (24, 85), (36, 82), (54, 94), (47, 78), (56, 68), (44, 62), (48, 46), (36, 48), (33, 28), (23, 40), (15, 20), (8, 34)]
    L.append(patch(half + [(0, 22)] + [(-x, z) for x, z in half[:0:-1]], "mouth", 4))
    return L


if os.environ.get("FOG") == "battle":            # (its battle pictures: bigger, turned a little)
    V = (("front", 24, 4), ("back", 205, 6))
    shoot(out, dict.fromkeys((("", 0), ("", 1), ("", 2)), fog(0)), 96, 9.5, (0, -1.1, 3.3), lambda n, shiny: f"{out}/ink_{n}.png", views=V)
else:
    S = {(v, i): fog((0, 1, -1)[i], bool(v)) for i in range(3) for v in ("", "left")}
    S.update({("right", i): S["left", i] for i in range(3)})
    shoot(out, S, 64, 5.5, (0, .5, 3.3), lambda n, shiny: f"{out}/ink_{n}.png")
