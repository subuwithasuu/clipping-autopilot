"""Photographic scene backdrops from Poly Haven CC0 HDRIs: camera inside the HDRI world, portrait view -> work/assets3d/scenes/<name>_far.jpg (+ transparent near layer)."""
import math
import os
import sys

import bpy

ROOT = os.path.expanduser("~/pro edit/clipping-autopilot")
OUT = os.path.join(ROOT, "work", "assets3d", "scenes")
YAW = {"vault": 0, "city": 20, "skyline": 150, "office": 0, "server": 40, "factory": 60, "stage": 200, "space": 0, "circuit": 100}   # degrees, tuned by eye


def render(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w"); w.use_nodes = True; sc.world = w; nt = w.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(ROOT, "work", "packs", "hdri2", name + ".hdr"))
    bg = [n for n in nt.nodes if n.type == "BACKGROUND"][0]; nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    cam = bpy.data.cameras.new("c"); cam.lens = 22; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36
    co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
    co.location = (0, 0, 1.6); co.rotation_euler = (math.radians(92), 0, math.radians(YAW.get(name, 0)))
    eng = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "CYCLES" if "CYCLES" in eng else "BLENDER_EEVEE"
    sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.render.resolution_x = 1080; sc.render.resolution_y = 1920
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88
    try: sc.view_settings.view_transform = "AgX"
    except Exception: pass
    os.makedirs(OUT, exist_ok=True)
    sc.render.filepath = os.path.join(OUT, name + "_far.jpg")
    bpy.ops.render.render(write_still=True)
    print("DONE", name)


for n in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else list(YAW)):
    render(n)
