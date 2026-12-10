"""3D object kit: parametric low-poly objects rendered headless in Blender as transparent turntable frames, packed to sprite sheets by scripts/blender/pack.py.
  /Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/blender/factory.py -- chip coin rocket ...   (no names = all)
Own-generated geometry only (no third-party models) -> assets/obj3d/ may be committed. Palette: P (primary) S (secondary) A (accent) D (dark) L (light)."""
import math, os, sys
import bpy, mathutils

OUT = os.path.expanduser("~/pro edit/clipping-autopilot/work/assets3d")
FR, RES = 16, 320
PAL = {"P": "#16d9c0", "S": "#7c3aed", "A": "#fbbf24", "D": "#1b1f3a", "L": "#f4f6ff", "R": "#ff4d6d"}


def lin(h):
    return [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)] + [1]


def M(k, metal=0.1, rough=0.35, emit=0.0):
    m = bpy.data.materials.new(k); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(PAL[k]); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = lin(PAL[k]); b.inputs["Emission Strength"].default_value = emit
    return m


def fin(o, m, loc, sc=(1, 1, 1), rot=(0, 0, 0)):
    o.location = loc; o.scale = sc; o.rotation_euler = [math.radians(r) for r in rot]; o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o


def box(m, loc, sc, rot=(0, 0, 0)): bpy.ops.mesh.primitive_cube_add(); return fin(bpy.context.object, m, loc, sc, rot)
def cyl(m, loc, r, h, rot=(0, 0, 0), v=32): bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h); return fin(bpy.context.object, m, loc, rot=rot)
def sph(m, loc, r, sc=(1, 1, 1)): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=16); return fin(bpy.context.object, m, loc, sc)
def cone(m, loc, r, h, rot=(0, 0, 0), r2=0): bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=r, radius2=r2, depth=h); return fin(bpy.context.object, m, loc, rot=rot)
def tor(m, loc, R, r, rot=(0, 0, 0), sc=(1, 1, 1)): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r); return fin(bpy.context.object, m, loc, sc, rot)


def text(m, s, loc, size=1.6, ext=0.25, rot=(90, 0, 0)):
    bpy.ops.object.text_add(); o = bpy.context.object; o.data.body = s; o.data.size = size; o.data.extrude = ext; o.data.bevel_depth = 0.03
    o.data.align_x = "CENTER"; o.data.align_y = "CENTER"; o.location = loc; o.rotation_euler = [math.radians(r) for r in rot]; o.data.materials.append(m)
    return o


def chip():
    box(M("D", .6, .25), (0, 0, .25), (1.6, 1.6, .25)); box(M("P", .2, .2, 2.5), (0, 0, .62), (.85, .85, .12))
    g = M("A", 1, .25)
    for i in range(-6, 7, 2):
        for s in (-1, 1):
            box(g, (i * .22, s * 1.75, .2), (.07, .22, .06)); box(g, (s * 1.75, i * .22, .2), (.22, .07, .06))
def coin():
    cyl(M("A", 1, .25), (0, 0, 1), 1.3, .3, rot=(90, 0, 0)); tor(M("A", 1, .2), (0, 0, 1), 1.3, .1, rot=(90, 0, 0)); text(M("D", .3, .3), "$", (0, -.22, 1), 1.7, .1)
def stack():
    for i in range(5): cyl(M("A" if i % 2 == 0 else "P", 1, .25), (0, 0, .15 + i * .32), 1.1, .3)
def tower():
    for i, h in enumerate((.8, 1.4, 2.0, 2.7, 3.4)):
        box(M("P" if i < 4 else "A", .3, .3, 0.6 if i == 4 else 0), (-2 + i * 1.0, 0, h / 2), (.42, .42, h / 2))
    cone(M("A", .2, .3, 1.5), (2.0, 0, 4.1), .45, .8)
def rocket():
    R = (0, 0, 0)
    cyl(M("L", .3, .3), (0, 0, 1.4), .6, 2.2); cone(M("R", .2, .3), (0, 0, 2.9), .6, 1.0); sph(M("P", .1, .1, 1.2), (0, -.55, 1.9), .28, (1, .5, 1))
    for a in (0, 120, 240):
        x, y = math.cos(math.radians(a)) * .75, math.sin(math.radians(a)) * .75
        box(M("R", .2, .4), (x, y, .45), (.08, .5, .55), rot=(0, 0, a - 90 + 90))
    cone(M("A", 0, .2, 4), (0, 0, -.25), .45, 1.2, rot=(180, 0, 0), r2=.05)
def globe():
    sph(M("P", .1, .4), (0, 0, 1.2), 1.3); tor(M("A", .8, .3), (0, 0, 1.2), 1.9, .06, rot=(70, 0, 0)); sph(M("S", .2, .3, 1), (1.85, 0, 1.2 + .65), .22)
    for z in (-.5, 0, .5): tor(M("D", 0, .6), (0, 0, 1.2 + z * 1.3), math.sqrt(max(1.69 - (z * 1.3) ** 2, .01)) * 1.0, .03)
def gear():
    cyl(M("P", .8, .3), (0, 0, 1.2), 1.15, .5, rot=(90, 0, 0), v=48)
    for i in range(10):
        a = i * 36; box(M("P", .8, .3), (math.cos(math.radians(a)) * 1.3, 0, 1.2 + math.sin(math.radians(a)) * 1.3), (.28, .25, .28), rot=(0, -a, 0))
    cyl(M("D", .3, .5), (0, 0, 1.2), .45, .62, rot=(90, 0, 0))
def bulb():
    sph(M("A", 0, .1, 4), (0, 0, 1.9), 1.0)
    for i in range(3): cyl(M("L", .8, .3), (0, 0, .75 - i * .22), .5 - i * .03, .16)
    cone(M("D", .5, .4), (0, 0, .0), .3, .3, rot=(180, 0, 0))
def shield():
    cyl(M("P", .5, .25), (0, 0, 1.9), 1.2, .35, rot=(90, 0, 0), v=6); cone(M("P", .5, .25), (0, 0, .85), 1.2, 1.6, rot=(180, 0, 0), r2=.0)
    box(M("L", 0, .3, .5), (-.3, -.3, 1.5), (.14, .1, .45), rot=(0, 0, 0)); box(M("L", 0, .3, .5), (.25, -.3, 1.75), (.14, .1, .8), rot=(0, 40, 0))
def lock():
    box(M("A", .9, .25), (0, 0, .8), (1.1, .6, .85)); tor(M("L", 1, .2), (0, 0, 1.75), .75, .17, rot=(90, 0, 0), sc=(1, 1, 1)); cyl(M("D", 0, .5), (0, -.62, .85), .16, .1, rot=(90, 0, 0))
def trophy():
    cone(M("A", 1, .2), (0, 0, 2.0), 1.1, 1.8, rot=(180, 0, 0), r2=.35); cyl(M("A", 1, .2), (0, 0, .85), .22, 1.0); box(M("D", .3, .4), (0, 0, .15), (.9, .9, .15))
    tor(M("A", 1, .25), (-1.1, 0, 2.2), .45, .09, rot=(90, 0, 0)); tor(M("A", 1, .25), (1.1, 0, 2.2), .45, .09, rot=(90, 0, 0))
def arrow():
    box(M("P", .2, .3, .8), (0, 0, 1.0), (.45, .3, 1.0), rot=(0, 0, 0)); cone(M("P", .2, .3, .8), (0, 0, 2.5), 1.0, 1.2)
def clock():
    cyl(M("L", .1, .3), (0, 0, 1.4), 1.4, .3, rot=(90, 0, 0)); tor(M("S", .6, .25), (0, 0, 1.4), 1.4, .15, rot=(90, 0, 0))
    box(M("D"), (0, -.2, 1.75), (.07, .05, .45)); box(M("R"), (.35, -.2, 1.4), (.45, .05, .06))
def heart():
    sph(M("R", .1, .2, .3), (-.55, 0, 1.9), .8); sph(M("R", .1, .2, .3), (.55, 0, 1.9), .8); cone(M("R", .1, .2, .3), (0, 0, 1.0), 1.28, 1.7, rot=(180, 0, 0), r2=0)
def question():
    text(M("A", .2, .3, 1.2), "?", (0, 0, 1.4), 3.2, .5)
def brain():
    for x, y, z, r in ((-.7, 0, 1.6, .75), (.7, 0, 1.6, .75), (0, 0, 2.0, .7), (-.5, 0, 1.0, .7), (.5, 0, 1.0, .7), (0, -.2, 1.4, .8)): sph(M("R", 0, .5), (x, y, z), r)
    cyl(M("D", 0, .6), (0, 0, .35), .22, .5)
def phone():
    box(M("D", .6, .2), (0, 0, 1.4), (.75, .12, 1.4)); box(M("P", 0, .1, 1.5), (0, -.13, 1.4), (.65, .02, 1.25))
def laptop():
    box(M("D", .6, .25), (0, 0, .15), (1.6, 1.1, .12)); box(M("D", .6, .25), (0, .95, 1.1), (1.6, .08, 1.0), rot=(-12, 0, 0)); box(M("S", 0, .1, 1.6), (0, .86, 1.1), (1.45, .02, .88), rot=(-12, 0, 0))
def factory():
    box(M("S", .2, .5), (0, 0, .7), (1.8, 1.0, .7))
    for x in (-1.0, -.3, .4): cone(M("A", .3, .4), (x, 0, 1.8), .5, .55, r2=.5)
    cyl(M("D", .3, .5), (1.3, 0, 1.8), .3, 1.8); box(M("A", 0, .2, 2), (-.2, -1.02, .6), (.9, .02, .25))
def satellite():
    box(M("L", .6, .3), (0, 0, 1.6), (.5, .5, .5)); box(M("P", .2, .2, 1), (-1.3, 0, 1.6), (.7, .04, .5)); box(M("P", .2, .2, 1), (1.3, 0, 1.6), (.7, .04, .5)); cone(M("A", .8, .3), (0, -.4, 2.2), .45, .35, rot=(-60, 0, 0), r2=.1)
def person():
    sph(M("A", 0, .5), (0, 0, 2.6), .6); cone(M("S", 0, .5), (0, 0, 1.4), .9, 1.8, r2=.5); cyl(M("S", 0, .5), (-.95, 0, 1.7), .2, 1.2, rot=(0, 25, 0)); cyl(M("S", 0, .5), (.95, 0, 2.2), .2, 1.2, rot=(0, -150, 0))
    sph(M("D"), (-.2, -.52, 2.7), .07); sph(M("D"), (.2, -.52, 2.7), .07)
def pointer():
    sph(M("A", 0, .5), (0, 0, 2.6), .6); cone(M("P", 0, .5), (0, 0, 1.4), .9, 1.8, r2=.5); cyl(M("P", 0, .5), (-.95, 0, 1.5), .2, 1.2, rot=(0, 20, 0)); cyl(M("P", 0, .5), (1.1, -.5, 2.0), .2, 1.3, rot=(70, 0, 0))
    sph(M("D"), (-.2, -.52, 2.7), .07); sph(M("D"), (.2, -.52, 2.7), .07)
def chart():
    for i, h in enumerate((1.2, 2.2, 1.6, 3.0)): box(M(("P", "S", "A", "R")[i], .2, .3), (-1.5 + i * 1.0, 0, h / 2), (.4, .4, h / 2))

def _mascot(ra, la, mouth=1.0):
    """Cartoon mascot: pear body, big head, eyes + smile, legs; arms are (angle from straight-down in degrees, length) pairs."""
    sph(M("S", 0, .55), (0, 0, 1.25), .85, (1, .85, 1.15)); sph(M("A", 0, .5), (0, 0, 2.55), .78)
    sph(M("L", 0, .3), (-.28, -.66, 2.65), .19); sph(M("L", 0, .3), (.28, -.66, 2.65), .19); sph(M("D"), (-.28, -.82, 2.65), .09); sph(M("D"), (.28, -.82, 2.65), .09)
    sph(M("D"), (0, -.74, 2.28), .17, (1.2, .3, .5 * mouth)); cyl(M("D", 0, .6), (-.35, 0, .3), .2, .6); cyl(M("D", 0, .6), (.35, 0, .3), .2, .6)
    for side, (a, ln) in ((-1, la), (1, ra)):
        sx, sz = side * .85, 1.6; d = (side * math.sin(math.radians(a)), -math.cos(math.radians(a)))
        cx, cz = sx + d[0] * ln / 2, sz + d[1] * ln / 2
        cyl(M("S", 0, .55), (cx, 0, cz), .17, ln, rot=(0, math.degrees(math.atan2(d[0], d[1])) + 180, 0)); sph(M("A", 0, .5), (sx + d[0] * ln, 0, sz + d[1] * ln), .2)
def m_wave(): _mascot((150, 1.1), (20, 1.1))
def m_point(): _mascot((95, 1.4), (15, 1.1))
def m_cheer(): _mascot((165, 1.1), (165, 1.1), 1.6)
def m_think(): _mascot((140, .8), (20, 1.1), .5)
def m_shrug(): _mascot((70, 1.0), (70, 1.0), .6)

PEOPLE = os.path.expanduser("~/pro edit/clipping-autopilot/work/packs/quat_people")
def _person(fname, mat_tint=None):
    """Quaternius CC0 posed human (FBX): scaled to ~3.2 units tall, feet on z=0, facing the camera (-Y)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(PEOPLE, fname))
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in new:
        if o.type == "ARMATURE": o.scale = (1, 1, 1)
    for o in meshes:                                     # FBX import sets Alpha 0: force opaque
        for m in o.data.materials:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED": n.inputs["Alpha"].default_value = 1.0; n.inputs["Roughness"].default_value = 0.55
            try: m.blend_method = "OPAQUE"
            except Exception: pass
    bpy.context.view_layer.update()
    zs = [(o.matrix_world @ mathutils.Vector(c)).z for o in meshes for c in o.bound_box]
    h = max(zs) - min(zs); k = 3.2 / h if h else 1
    for o in new:
        if o.parent is None: o.scale = (o.scale[0] * k, o.scale[1] * k, o.scale[2] * k)
    bpy.context.view_layer.update()
    zs = [(o.matrix_world @ mathutils.Vector(c)).z for o in meshes for c in o.bound_box]
    for o in new:
        if o.parent is None: o.location.z -= min(zs); o.rotation_euler[2] = math.radians(180)

OBJ = {k: v for k, v in globals().items() if callable(v) and k in "chip coin stack tower rocket globe gear bulb shield lock trophy arrow clock heart question brain phone laptop factory satellite person pointer chart m_wave m_point m_cheer m_think m_shrug".split()}


def render(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    OBJ[name]()
    bpy.ops.object.empty_add(location=(0, 0, 0)); piv = bpy.context.object
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "FONT", "CURVE") and o.parent is None: o.parent = piv
    cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
    tgt = bpy.data.objects.new("t", None); tgt.location = (0, 0, 1.6); sc.collection.objects.link(tgt)
    co.location = (0, -9.5, 4.0); cam.lens = 70
    c = co.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    for loc, e, sz in (((4, -4, 7), 1500, 5), ((-5, -3, 3), 700, 4), ((0, 5, 5), 500, 4)):
        l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = sz; lo = bpy.data.objects.new("l", l); lo.location = loc; sc.collection.objects.link(lo)
        t = lo.constraints.new("TRACK_TO"); t.target = tgt; t.track_axis = "TRACK_NEGATIVE_Z"; t.up_axis = "UP_Y"
    for o in list(bpy.data.objects):                       # realism: bevelled edges, smooth shading, clearcoat PBR
        if o.type == "MESH":
            bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.035; bv.segments = 3; bv.limit_method = "ANGLE"
            for p_ in o.data.polygons: p_.use_smooth = True
            for m_ in o.data.materials:
                for n_ in m_.node_tree.nodes:
                    if n_.type == "BSDF_PRINCIPLED":
                        try: n_.inputs["Coat Weight"].default_value = 0.5; n_.inputs["Coat Roughness"].default_value = 0.08
                        except Exception: pass
    hdr = os.path.expanduser("~/pro edit/clipping-autopilot/work/packs/hdri/studio.hdr")      # Poly Haven CC0 HDRI: real reflections + soft light
    if os.path.exists(hdr):
        w = bpy.data.worlds.new("w"); w.use_nodes = True; sc.world = w; nt = w.node_tree
        env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdr)
        bg = [n for n in nt.nodes if n.type == "BACKGROUND"][0]; bg.inputs["Strength"].default_value = 1.1
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "CYCLES" if "CYCLES" in eng else ("BLENDER_EEVEE" if "BLENDER_EEVEE" in eng else "BLENDER_EEVEE_NEXT")
    if sc.render.engine == "CYCLES":
        sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.device = "CPU"
        try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception: pass
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
    sc.render.film_transparent = True; sc.render.resolution_x = RES; sc.render.resolution_y = RES
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.frame_start = 1; sc.frame_end = FR
    piv.rotation_euler = (0, 0, 0); piv.keyframe_insert("rotation_euler", frame=1)
    piv.rotation_euler = (0, 0, math.radians(360)); piv.keyframe_insert("rotation_euler", frame=FR + 1)
    for fc in piv.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(piv.animation_data.action, "layers") else piv.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True); sc.render.filepath = os.path.join(d, "f_")
    bpy.ops.render.render(animation=True)
    print("DONE", name)


for _k, _f in (("h_wave", "Male_Standing_Waving.fbx"), ("h_think", "Male_LookingUp.fbx"), ("h_cheer", "Male_Sitting_Cheering.fbx"), ("h_shock", "Male_Standing_CoveringEyes.fbx"), ("h_confident", "Male_Standing_Hips.fbx"), ("h_stand", "Male_Standing.fbx")):
    OBJ[_k] = (lambda f=_f: _person(f))

if __name__ == "__main__":
    names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for n in (names or list(OBJ)):
        render(n)
