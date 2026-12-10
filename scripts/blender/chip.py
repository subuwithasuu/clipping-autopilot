import bpy, math
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,col,metal=0.0,rough=0.4,emit=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=col; b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
    if emit: b.inputs["Emission Color"].default_value=col; b.inputs["Emission Strength"].default_value=emit
    return m
def box(loc,size,m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o=bpy.context.object; o.scale=size; o.data.materials.append(m); return o
body=box((0,0,0.25),(1.6,1.6,0.25),mat("body",(0.05,0.07,0.12,1),0.6,0.25))
die=box((0,0,0.62),(0.85,0.85,0.12),mat("die",(0.1,0.8,1,1),0.2,0.2,2.5))
gold=mat("gold",(1,0.7,0.2,1),1,0.25)
for i in range(-6,7,2):
    for s in (-1,1):
        box((i*0.22,s*1.75,0.2),(0.07,0.22,0.06),gold); box((s*1.75,i*0.22,0.2),(0.22,0.07,0.06),gold)
bpy.ops.object.empty_add(location=(0,0,0.3)); pivot=bpy.context.object
for o in list(bpy.data.objects):
    if o.type=="MESH": o.parent=pivot
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); sc.collection.objects.link(co); sc.camera=co
co.location=(5.2,-5.2,4.4); co.rotation_euler=(math.radians(58),0,math.radians(45)); cam.lens=55
for loc,e in (((4,-3,6),900),((-4,3,3),400)):
    l=bpy.data.lights.new("l","AREA"); l.energy=e; l.size=4; lo=bpy.data.objects.new("l",l); lo.location=loc; sc.collection.objects.link(lo)
sc.render.engine="BLENDER_EEVEE" if "BLENDER_EEVEE" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
sc.render.film_transparent=True; sc.render.resolution_x=640; sc.render.resolution_y=640
sc.render.image_settings.file_format="PNG"; sc.render.image_settings.color_mode="RGBA"
sc.frame_start=1; sc.frame_end=24
pivot.rotation_euler=(0,0,0); pivot.keyframe_insert("rotation_euler",frame=1)
pivot.rotation_euler=(0,0,math.radians(360)); pivot.keyframe_insert("rotation_euler",frame=25)

import os; sc.render.filepath=os.path.expanduser("~/pro edit/clipping-autopilot/work/assets3d/chip_")
bpy.ops.render.render(animation=True)
print("DONE")
