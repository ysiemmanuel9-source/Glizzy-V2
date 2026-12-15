import bpy
import os

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(root, "ThreeOneOSFive", "glizzy_character.usda")
bpy.ops.wm.usd_export(filepath=path, selected_objects_only=False, export_materials=True)
print("USD_EXPORT", path)
