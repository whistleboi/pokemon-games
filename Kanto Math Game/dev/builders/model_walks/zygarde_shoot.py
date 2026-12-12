"""Blender: pose Mega Zygarde's Z-A model and shoot flat colour, light, part and depth pictures of each view and step."""
import bpy,sys,math,os
from mathutils import Vector,Matrix
src,out=sys.argv[sys.argv.index("--")+1:][:2]
CELL,K=64,8; PX=4.1              # native cell, supersample, px a unit
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src+"/pm0770_51_00.fbx")
S=bpy.context.scene; arm=[o for o in S.objects if o.type=="ARMATURE"][0]; A=arm.matrix_world
def turn(name,axis,deg):
    pb=arm.pose.bones[name]; bpy.context.view_layer.update(); h=A@pb.head
    M=Matrix.Translation(h)@Matrix.Rotation(math.radians(deg),4,axis)@Matrix.Translation(-h)
    pb.matrix=A.inverted()@M@A@pb.matrix; bpy.context.view_layer.update()
def fix(v,cannon,tail,head,lean):
    x,y,z=v
    if head and z>2.7: x,y,z=x*1.45,.1+(y-.1)*1.2-.25,3.25+(z-3.25)*1.25; x+=2.2*(lean>0)-2.2*(lean<0); y-=.35*(lean!=0)
    if tail and lean and y>1: z+=x*lean*min(1,y-1)
    if cannon: return Vector((x*1.3,(y-.6)*(.66 if y<.6 else .8)+.5,6+(z-6)*1.25+1.6))
    k=1.35 if z<4 else max(1,1.35-(z-4)*.3)
    if tail and y>1.2: y=1.2+(y-1.2)*.6
    return Vector((x*k,.2+(y-.2)*k,4+(z-4)*1.35 if z<4 else z+(z-4)*.45))
def snap(step,lean):
    for pb in arm.pose.bones: pb.matrix_basis=Matrix()
    s={0:0,1:1,2:-1}[step]
    for side,q in (("left",s),("right",-s)):
        turn(side+"_leg_01","Y",-5 if side=="left" else 5); turn(side+"_leg_01","X",15*q); turn(side+"_leg_02","X",(-12 if q<0 else 0))
    for b in ("tail_02","tail_04","tail_06"): turn(b,"Z",4*s)
    turn("tail_01","X",9)
    dg=bpy.context.evaluated_depsgraph_get(); L=[]
    for o in [o for o in S.objects if o.type=="MESH" and o.parent==arm and "static" not in o]:
        m=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); w=o.matrix_world
        for v in m.vertices: v.co=fix(w@v.co,"buster" in o.name or "energy" in o.name,"tail" in o.name,any(k in o.name for k in ("head","hair")),lean)
        n=bpy.data.objects.new("s%d_%s"%(step,o.name),m); n["static"]=1; n["step"]=step; S.collection.objects.link(n); L.append(n)
    return L
sets=[snap(i,l) for l in (0,1.0,-1.0) for i in range(3)]
for o in S.objects:
    if o.type=="MESH" and "static" not in o: o.hide_render=True
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam
cam.data.type="ORTHO"; cam.data.ortho_scale=CELL/PX; cam.data.clip_end=200
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes["Background"]
sun=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); S.collection.objects.link(sun); sun.data.energy=2.4; sun.data.angle=.2
S.render.engine="CYCLES"; S.cycles.device="CPU"; S.render.film_transparent=True; S.render.resolution_x=S.render.resolution_y=CELL*K
S.view_settings.view_transform="Standard"; S.cycles.pixel_filter_type="BOX"; S.cycles.filter_width=.01; S.cycles.use_denoising=False
def tree(m):
    m.use_nodes=True; t=m.node_tree; t.nodes.clear(); return t,t.nodes.new("ShaderNodeOutputMaterial")
def emit(t,o,sock=None,col=None):
    e=t.nodes.new("ShaderNodeEmission"); t.links.new(e.outputs[0],o.inputs[0])
    if sock: t.links.new(sock,e.inputs[0])
    else: e.inputs[0].default_value=(*col,1)
ALL=list(bpy.data.materials); NAMES=sorted({m.name for m in ALL})
def passes(kind):
    S.view_settings.view_transform="Raw" if kind in ("depth","part","light") else "Standard"
    for m in ALL:
        t,o=tree(m); k=m.name.split(".")[0][5]
        if kind in ("alb","rare"):
            for suf in ("(Composite)","(Composite_AO)"):
                f=f"{src}/pm0770_51_00_body_{k}_{'rare_' if kind=='rare' else ''}alb {suf}.png"
                if os.path.exists(f): break
            i=t.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(f,check_existing=True); emit(t,o,i.outputs[0])
        elif kind=="part":
            i=t.nodes.new("ShaderNodeObjectInfo"); emit(t,o,i.outputs["Color"])
        elif kind=="depth":
            c=t.nodes.new("ShaderNodeCameraData"); d=t.nodes.new("ShaderNodeMapRange"); d.inputs[1].default_value=30; d.inputs[2].default_value=50
            t.links.new(c.outputs["View Z Depth"],d.inputs[0]); emit(t,o,d.outputs[0])
        else:
            g=t.nodes.new("ShaderNodeNewGeometry"); d=t.nodes.new("ShaderNodeVectorMath"); d.operation="DOT_PRODUCT"; d.name="DOT"; t.links.new(g.outputs["Normal"],d.inputs[0])
            h=t.nodes.new("ShaderNodeMath"); h.operation="MULTIPLY_ADD"; h.inputs[1].default_value=.5; h.inputs[2].default_value=.5; t.links.new(d.outputs["Value"],h.inputs[0]); emit(t,o,h.outputs[0])
for L in sets:
    for i,o in enumerate(L):
        n=o.name; o.color=((.9,0,.9,1) if "buster_b" in n else (.9,0,0,1) if "buster" in n or "energy" in n else (0,.9,0,1) if "tail" in n else (0,0,.9,1) if "head" in n or "hair" in n else (.5,.5,0,1) if "claw" in n else (0,.5,.5,1))
mid=Vector((0,0,4.45))
for kind in ("alb","rare","part","depth","light"):
    passes(kind); S.cycles.samples=1
    S.render.image_settings.color_depth="16" if kind=="depth" else "8"
    bg.inputs[1].default_value=.55 if kind=="light" else 0; bg.inputs[0].default_value=(1,1,1,1)
    for n,a,tl in (("front",0,4),("left",90,8),("right",-90,8),("back",180,8)):
        r=math.radians(a); ti=math.radians(tl); c=mid+Vector((0,0 if n in("front","back") else .35,.2 if n=="back" else .1 if n=="front" else .2))
        d=Vector((math.sin(r)*math.cos(ti),-math.cos(r)*math.cos(ti),math.sin(ti)))
        cam.location=c+d*40; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler()
        d2=Vector((math.sin(r-.6),-math.cos(r-.6),1.5)); sun.rotation_euler=(-d2).to_track_quat("-Z","Y").to_euler()
        if kind=="light":
            for m in ALL: m.node_tree.nodes["DOT"].inputs[1].default_value=d2.normalized()
        for s in range(3):
            for j,L in enumerate(sets):
                for o in L: o.hide_render=j!=s+(3 if n=='left' else 6 if n=='right' else 0)
            S.render.filepath=f"{out}/{n}{s}_{kind}.png"; bpy.ops.render.render(write_still=True)
