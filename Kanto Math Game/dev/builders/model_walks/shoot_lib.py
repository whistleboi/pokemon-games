"""Blender side of the walking sheets made from 3D models: shoot posed meshes as flat colour, shiny, light, part and
depth pictures for pixel_lib.py. A model's own script loads and poses it, then calls shoot()."""
import bpy, math
from mathutils import Vector

K = 8                                            # (picture pixels to one sheet pixel)
VIEWS = (("front", 0, 6), ("left", 90, 8), ("right", -90, 8), ("back", 180, 8))


def still(o, step, name, fix):
    """A copy of mesh o as posed now, each point (in the world) through fix()."""
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    w = o.matrix_world
    for v in m.vertices:
        v.co = fix(w @ v.co)
    n = bpy.data.objects.new("s%s_%s" % (step, name), m)
    n["static"] = 1
    bpy.context.scene.collection.objects.link(n)
    return n


def shoot(out, sets, cell, px, mid, texture, views=VIEWS, near=20, far=60):
    """sets: {(view or "", step): [objects]}, each object with color = its part (R, G, B on or off).
    texture(material name, shiny) -> picture file."""
    S = bpy.context.scene
    mine = [o for L in sets.values() for o in L]
    for o in S.objects:
        if o.type == "MESH" and o not in mine:
            o.hide_render = True
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera = cam
    cam.data.type = "ORTHO"; cam.data.ortho_scale = cell / px; cam.data.clip_end = 400
    S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = 1; S.cycles.use_denoising = False
    S.cycles.pixel_filter_type = "BOX"; S.cycles.filter_width = .01
    S.cycles.transparent_max_bounces = 16
    S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = cell * K
    S.render.image_settings.color_mode = "RGBA"
    mats = {m for o in mine for m in o.data.materials if m}
    for kind in ("alb", "rare", "part", "depth", "light"):
        S.view_settings.view_transform = "Standard" if kind in ("alb", "rare") else "Raw"
        S.render.image_settings.color_depth = "16" if kind == "depth" else "8"
        for m in mats:
            m.use_nodes = True; t = m.node_tree; t.nodes.clear()
            o = t.nodes.new("ShaderNodeOutputMaterial"); e = t.nodes.new("ShaderNodeEmission")
            t.links.new(e.outputs[0], o.inputs[0])
            if kind in ("alb", "rare"):
                i = t.nodes.new("ShaderNodeTexImage"); i.interpolation = "Closest"
                f = texture(m.name, kind == "rare"); f, i.extension = f if isinstance(f, tuple) else (f, "REPEAT")
                i.image = bpy.data.images.load(f, check_existing=True)
                t.links.new(i.outputs[0], e.inputs[0])
            elif kind == "part":
                i = t.nodes.new("ShaderNodeObjectInfo"); t.links.new(i.outputs["Color"], e.inputs[0])
            elif kind == "depth":
                c = t.nodes.new("ShaderNodeCameraData"); d = t.nodes.new("ShaderNodeMapRange")
                d.inputs[1].default_value = near; d.inputs[2].default_value = far
                t.links.new(c.outputs["View Z Depth"], d.inputs[0]); t.links.new(d.outputs[0], e.inputs[0])
            else:
                g = t.nodes.new("ShaderNodeNewGeometry"); d = t.nodes.new("ShaderNodeVectorMath"); d.name = "DOT"
                d.operation = "DOT_PRODUCT"; t.links.new(g.outputs["Normal"], d.inputs[0])
                h = t.nodes.new("ShaderNodeMath"); h.operation = "MULTIPLY_ADD"
                h.inputs[1].default_value = h.inputs[2].default_value = .5
                t.links.new(d.outputs["Value"], h.inputs[0]); t.links.new(h.outputs[0], e.inputs[0])
        for n, a, tilt in views:
            r, ti = math.radians(a), math.radians(tilt)
            d = Vector((math.sin(r) * math.cos(ti), -math.cos(r) * math.cos(ti), math.sin(ti)))
            cam.location = Vector(mid) + d * 40; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
            if kind == "light":                  # (from up and the left, as on every sheet)
                sun = Vector((math.sin(r - .6), -math.cos(r - .6), 1.5)).normalized()
                for m in mats:
                    m.node_tree.nodes["DOT"].inputs[1].default_value = sun
            for s in range(3):
                show = sets.get((n, s)) or sets["", s]
                for o in mine:
                    o.hide_render = o not in show
                S.render.filepath = f"{out}/{n}{s}_{kind}.png"
                bpy.ops.render.render(write_still=True)
