import bpy
import os
from mathutils import Vector

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
glb = os.path.join(root, "ThreeOneOSFive", "glizzy_character.glb")
usda = os.path.join(root, "ThreeOneOSFive", "glizzy_character.usda")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)

meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
if meshes:
    points = [o.matrix_world @ Vector(corner) for o in meshes for corner in o.bound_box]
    minimum = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
    maximum = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
    center = (minimum + maximum) / 2
    height = max(maximum.z - minimum.z, 1.0)
else:
    center = Vector((0, 0, 1.5))
    height = 3.0

bpy.ops.object.camera_add(location=(center.x, center.y - height * 2.6, center.z))
camera = bpy.context.object
camera.name = "Camera"
camera.data.lens = 55
camera.rotation_euler = (center - camera.location).to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = camera

bpy.ops.wm.usd_export(filepath=usda, selected_objects_only=False, export_materials=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root, "ThreeOneOSFive", "glizzy_character.blend"))
print("CONVERTED", usda)
