"""Environment scene sets for obj3d beats: each scene renders 2 layers (far = opaque sky+skyline/floor, near = transparent foreground props) at 720x1280.
/Applications/Blender.app/Contents/MacOS/Blender -b -P scripts/blender/scenes.py -- city circuit server stage space office factory
Own-generated geometry. Output work/assets3d/scenes/<name>_far.jpg / <name>_near.png -> pack to assets/scenes/ by scripts/blender/pack_scenes.py"""
import math, os, random, sys
import bpy
OUT = os.path.expanduser("~/pro edit/clipping-autopilot/work/assets3d/scenes")
W, H = 720, 1280
def lin(h): return [((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)] + [1]
def mat(h, metal=0.1, rough=0.4, emit=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(h); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = lin(h); b.inputs["Emission Strength"].default_value = emit
    return m
def box(coll, m, loc, sc):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.scale = sc; o.data.materials.append(m); mv(o, coll); return o
def sph(coll, m, loc, r):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); mv(o, coll); return o
def cyl(coll, m, loc, r, h):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=32); o = bpy.context.object; o.data.materials.append(m); mv(o, coll); return o
def tor(coll, m, loc, R, r, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=[math.radians(x) for x in rot]); o = bpy.context.object; o.data.materials.append(m); mv(o, coll); return o
def mv(o, coll):
    for c in o.users_collection: c.objects.unlink(o)
    coll.objects.link(o)
def ground(coll, h="#101426", grid=None):
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0)); o = bpy.context.object; o.data.materials.append(mat(h, .6, .25)); mv(o, coll)
    if grid:
        for i in range(-20, 21, 2):
            box(coll, mat(grid, 0, .5, 3), (i, 0, .01), (.03, 40, .005)); box(coll, mat(grid, 0, .5, 3), (0, i * 1.0, .01), (40, .03, .005))
def sky(top, bot):
    w = bpy.context.scene.world = bpy.data.worlds.new("w"); w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links
    for x in list(n): n.remove(x)
    tc, sp, cr, bg, out = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB"), n.new("ShaderNodeBackground"), n.new("ShaderNodeOutputWorld")
    l.new(tc.outputs["Generated"], sp.inputs[0]); l.new(sp.outputs["Z"], cr.inputs[0]); l.new(cr.outputs[0], bg.inputs[0]); l.new(bg.outputs[0], out.inputs[0])
    cr.color_ramp.elements[0].color = lin(bot); cr.color_ramp.elements[1].color = lin(top); bg.inputs[1].default_value = 1.2
def city(far, near):
    sky("#0b1030", "#ff7a59"); ground(far, "#0d1226")
    r = random.Random(3)
    for i in range(-9, 10):
        for row, (y0, hmax) in enumerate(((14, 9), (9, 6))):
            h = r.uniform(2, hmax); box(far, mat("#1a2250", .3, .4), (i * 1.6 + r.uniform(-.3, .3), y0 + r.uniform(0, 3), h / 2), (.7, .7, h / 2))
            for k in range(int(h * 2)): box(far, mat("#ffd36b", 0, .5, 4), (i * 1.6 + .0, y0 - .72, .4 + k * .5), (.45, .02, .08)) if r.random() < .5 else None
    for x in (-3.2, 3.4): box(near, mat("#16d9c0", .3, .3, 1.2), (x, 2.2, .4), (.5, .5, .4)); cyl(near, mat("#fbbf24", 1, .25), (x * .5, 1.4, .35), .3, .7)
def circuit(far, near):
    sky("#06122a", "#0a3a52"); ground(far, "#061a22", "#16d9c0")
    r = random.Random(5)
    for i in range(14):
        x, y = r.uniform(-8, 8), r.uniform(4, 22); box(far, mat("#10243a", .6, .2), (x, y, .3), (r.uniform(.6, 1.4), r.uniform(.6, 1.4), .3)); box(far, mat("#7cf5e0", 0, .2, 5), (x, y, .62), (.3, .3, .02))
    for x in (-3, 3): box(near, mat("#10243a", .6, .2), (x, 2.5, .25), (.8, .8, .25)); box(near, mat("#fbbf24", 1, .3), (x + .9, 2.5, .15), (.15, .5, .08))
def server(far, near):
    sky("#0a0820", "#1b1450"); ground(far, "#0b0a1c", "#7c3aed")
    for row in range(-3, 4):
        for d in range(0, 8):
            box(far, mat("#171335", .5, .3), (row * 2.2, 5 + d * 2.0, 1.4), (.8, .8, 1.4))
            for k in range(6): box(far, mat(("#16d9c0", "#ff4d6d", "#fbbf24")[(row + d + k) % 3], 0, .4, 5), (row * 2.2 - .0, 5 + d * 2.0 - .82, .5 + k * .4), (.55, .02, .05))
    box(near, mat("#171335", .5, .3), (-3.2, 2, 1.2), (.7, .7, 1.2)); box(near, mat("#16d9c0", 0, .4, 4), (-3.2, 1.28, 1.8), (.45, .02, .06))
def stage(far, near):
    sky("#120620", "#2a0f3a"); ground(far, "#1a1030"); cyl(far, mat("#2b1a55", .8, .15), (0, 5, .12), 5, .24)
    for x in (-6, 6): box(far, mat("#7a1233", 0, .8), (x, 8, 3.5), (1.4, .3, 3.5))
    l = bpy.data.lights.new("sp", "SPOT"); l.energy = 40000; l.spot_size = math.radians(40); l.color = (1, .85, .6); lo = bpy.data.objects.new("sp", l); lo.location = (0, 5, 14); lo.rotation_euler = (0, 0, 0); bpy.context.scene.collection.objects.link(lo)
    tor(far, mat("#fbbf24", 1, .2, 2), (0, 5, .28), 4.9, .08)
    for x in (-3.6, 3.6): cyl(near, mat("#10131f", .8, .3), (x, 1.6, .5), .35, 1.0)
def space(far, near):
    sky("#02030c", "#0a0f33"); r = random.Random(7)
    for i in range(160): sph(far, mat("#ffffff", 0, .5, 6), (r.uniform(-30, 30), r.uniform(10, 40), r.uniform(0, 30)), r.uniform(.03, .09))
    sph(far, mat("#7c3aed", .1, .5), (-6, 22, 9), 5); tor(far, mat("#fbbf24", .5, .4), (-6, 22, 9), 8, .15, (75, 0, 20)); sph(far, mat("#16d9c0", .1, .6), (9, 30, 20), 3)
    ground(far, "#05060f")
    sph(near, mat("#ff4d6d", .2, .5), (3.4, 1.8, 1.4), .5)
def office(far, near):
    sky("#16122e", "#3a2a5a"); ground(far, "#201a3a"); box(far, mat("#2d2350", .3, .4), (0, 9, 3), (9, .2, 3))
    box(far, mat("#7c5cff", 0, .3, 1.5), (-4, 8.8, 3.2), (1.5, .05, 1.1)); box(far, mat("#16d9c0", 0, .3, 1.5), (3, 8.8, 3.2), (2.2, .05, 1.1)); box(far, mat("#6b4a2b", .2, .6), (0, 4.5, .6), (3.2, 1.2, .6))
    box(far, mat("#111827", .5, .3), (-1.3, 4.5, 1.6), (.9, .08, .6)); box(far, mat("#16d9c0", 0, .3, 2), (-1.3, 4.42, 1.6), (.8, .02, .52)); cyl(far, mat("#fbbf24", 0, .3, 6), (1.8, 4.5, 1.5), .22, .5)
    box(near, mat("#6b4a2b", .2, .6), (3, 1.8, .25), (.9, .5, .25))
def factory(far, near):
    sky("#1a0f1a", "#e8704a"); ground(far, "#1b1420")
    for i, x in enumerate((-8, -4, 0, 4, 8)): box(far, mat("#2a2236", .4, .5), (x, 12, 2.2), (1.6, 1.6, 2.2)); cyl(far, mat("#3a2f4a", .3, .5), (x + 1, 13, 5), .5, 3.5); cyl(far, mat("#ffb36b", 0, .4, 3), (x + 1, 13, 6.8), .45, .15)
    for i in range(-6, 7): box(far, mat("#222832", .8, .3), (i * 1.3, 5, .3), (.5, 1.5, .1)); box(far, mat("#fbbf24", 0, .4, 2), (i * 1.3, 5, .42), (.5, .08, .03))
    box(near, mat("#fbbf24", .3, .4), (-3.3, 2, .5), (.5, .5, .5))
PACK = os.path.expanduser("~/pro edit/clipping-autopilot/work/packs/kenney_city")
def put(coll, name, x, y, rz=0, sc=1.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PACK, name + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.ops.object.empty_add(location=(x, y, 0)); e = bpy.context.object; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (sc, sc, sc); mv(e, coll)
    for o in new:
        if o.parent is None: o.parent = e
        mv(o, coll)
    return e
def town(far, near):
    """Kenney CC0 city-builder pieces (work/packs/kenney_city) along a perspective street."""
    sky("#1d2b64", "#f8b27a"); ground(far, "#2b3a2f")
    r = random.Random(11); S = 2.0
    for i in range(-1, 13):
        put(far, "road-straight-lightposts" if i % 3 == 0 else "road-straight", 0, i * S * 2, 90, 2.0)
        for side in (-1, 1):
            put(far, "pavement", side * 2.6, i * S * 2, 90, 2.0)
            put(far, r.choice(["building-small-a", "building-small-b", "building-small-c", "building-small-d"]), side * 6.0, i * S * 2, 90 * side, 2.6 + r.random() * .8)
            if i % 2: put(far, r.choice(["grass-trees", "grass-trees-tall"]), side * 9.5, i * S * 2, 0, 2.2)
    put(near, "pavement-fountain", 3.6, 1.2, 0, 1.6)
skyline = city      # original night skyline stays as its own scene
if os.path.exists(os.path.join(PACK, "road-straight.glb")): city = town      # nicer pieces when the pack is cached

def putf(coll, pack, name, x, y, z=0, rz=0, sc=1.0):
    """FBX piece from work/packs/<pack> (Kenney CC0), alpha forced opaque."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.expanduser(f"~/pro edit/clipping-autopilot/work/packs/{pack}/{name}.fbx"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.ops.object.empty_add(location=(x, y, z)); e = bpy.context.object; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (sc, sc, sc); mv(e, coll)
    for o in new:
        if o.type == "MESH":
            for m in o.data.materials:
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED": n.inputs["Alpha"].default_value = 1.0
        if o.parent is None: o.parent = e
        mv(o, coll)
    return e
def moonbase(far, near):
    sky("#02030d", "#2b2f6b"); ground(far, "#6b6f85")
    r = random.Random(21)
    for i in range(-5, 6):
        for j in range(0, 9):
            putf(far, "kenney_space", "groundTileRough", i * 4.0, 2 + j * 4.0, 0, 0, 2.0)
    for k in range(14):
        putf(far, "kenney_space", r.choice(["rocks", "rocksTall", "rocksOre", "crater", "craterLarge"]), r.uniform(-9, 9), r.uniform(5, 30), 0, r.uniform(0, 360), 2.4)
    putf(far, "kenney_space", "stationLarge", -7, 24, 0, 160, 3.0); putf(far, "kenney_space", "satelliteDishLarge", 8, 18, 0, 200, 2.6); putf(far, "kenney_space", "spaceCraft3", 1, 20, 0, 180, 3.2)
    for k in range(5): putf(far, "kenney_space", "meteorFull", r.uniform(-12, 12), r.uniform(22, 40), r.uniform(7, 16), r.uniform(0, 360), 2.5)
    putf(near, "kenney_space", "astronaut", 3.2, 2.0, 0, 200, 2.2); putf(near, "kenney_space", "robot", -3.4, 2.4, 0, 160, 2.0)

SC = dict(skyline=skyline, city=city, circuit=circuit, server=server, stage=stage, space=space, office=office, factory=factory)
def render(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    far, near = bpy.data.collections.new("far"), bpy.data.collections.new("near"); sc.collection.children.link(far); sc.collection.children.link(near)
    SC[name](far, near)
    cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; co.location = (0, -7, 3.2); co.rotation_euler = (math.radians(80), 0, 0); cam.lens = 30
    for loc, e in (((3, -3, 8), 1200), ((-4, 3, 5), 600)):
        l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = 6; lo = bpy.data.objects.new("l", l); lo.location = loc; lo.rotation_euler = (math.radians(50), 0, 0); sc.collection.objects.link(lo)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.0; sun.color = (1, .92, .8); so = bpy.data.objects.new('sun', sun); so.rotation_euler = (math.radians(55), 0, math.radians(30)); sc.collection.objects.link(so)
    try: sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    except Exception: pass
    eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in eng else "BLENDER_EEVEE_NEXT"
    try: sc.eevee.taa_render_samples = 24
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = W, H; os.makedirs(OUT, exist_ok=True)
    for layer, hide, fmt in (("far", near, "JPEG"), ("near", far, "PNG")):
        far.hide_render = layer == "near"; near.hide_render = layer == "far"
        sc.render.film_transparent = layer == "near"; sc.render.image_settings.file_format = fmt; sc.render.image_settings.color_mode = "RGBA" if fmt == "PNG" else "RGB"
        sc.render.filepath = os.path.join(OUT, f"{name}_{layer}"); sc.render.use_file_extension = True
        bpy.ops.render.render(write_still=True)
    print("DONE", name)
names = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(SC)
for n in names: render(n)
