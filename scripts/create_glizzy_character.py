import bpy
import math
import os
import sys
from mathutils import Vector


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_BLEND = os.path.join(ROOT, "ThreeOneOSFive", "glizzy_character.blend")
OUT_GLB = os.path.join(ROOT, "ThreeOneOSFive", "glizzy_character.glb")


def mat(name, color, metallic=0.0, roughness=0.55):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return m


SKIN = mat("Skin", (0.38, 0.16, 0.09), roughness=0.48)
WHITE = mat("Jersey white", (0.78, 0.8, 0.82), roughness=0.62)
BLACK = mat("Black fabric", (0.012, 0.014, 0.018), roughness=0.62)
RED = mat("Glizzy red", (0.85, 0.015, 0.025), roughness=0.4)
CYAN = mat("Cyan accents", (0.0, 0.45, 0.72), metallic=0.15, roughness=0.35)
BURGUNDY = mat("Face covering", (0.16, 0.008, 0.018), roughness=0.78)
GLASS = mat("Sunglasses", (0.005, 0.008, 0.012), metallic=0.25, roughness=0.12)
YELLOW = mat("Cap letter", (0.95, 0.55, 0.02), roughness=0.34)
GROUND = mat("Studio floor", (0.018, 0.02, 0.028), roughness=0.9)


def smooth(obj):
    if obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def bevel(obj, amount=0.08, segments=3):
    mod = obj.modifiers.new("Soft clothing edges", 'BEVEL')
    mod.width = amount
    mod.segments = segments
    return obj


def cube(name, loc, scale, material, bevel_amount=0.06):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel_amount:
        bevel(o, bevel_amount)
    o.data.materials.append(material)
    return o


def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    smooth(o)
    o.data.materials.append(material)
    return o


def cylinder_between(name, a, b, radius, material, vertices=32):
    a, b = Vector(a), Vector(b)
    direction = b - a
    mid = (a + b) / 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=direction.length, location=mid)
    o = bpy.context.object
    o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = direction.to_track_quat('Z', 'Y')
    bevel(o, radius * 0.22, 3)
    o.data.materials.append(material)
    smooth(o)
    return o


def text_obj(name, body, loc, scale, material, rot=(math.pi / 2, 0, 0)):
    curve = bpy.data.curves.new(name, 'FONT')
    curve.body = body
    curve.align_x = 'CENTER'
    curve.size = 0.42
    curve.extrude = 0.018
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    obj.scale = scale
    obj.rotation_euler = rot
    obj.data.materials.append(material)
    return obj


def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
        for block in list(datablocks):
            if block.users == 0:
                datablocks.remove(block)


def build_character():
    # Feet and shoes.
    for x in (-0.34, 0.34):
        shoe = cube("Cyan detail sneaker", (x, -0.10, 0.18), (0.25, 0.43, 0.14), BLACK, 0.08)
        cube("Blue sole", (x, -0.15, 0.08), (0.26, 0.46, 0.055), CYAN, 0.035)
        cube("Blue heel", (x, 0.16, 0.25), (0.18, 0.16, 0.12), CYAN, 0.04)

    # Legs, pants and cyan/white panels.
    for x in (-0.34, 0.34):
        cylinder_between("Black pants leg", (x, 0, 0.38), (x, 0, 1.47), 0.25, BLACK)
        cube("Cyan leg panel", (x + (0.19 if x < 0 else -0.19), -0.13, 0.86), (0.055, 0.045, 0.42), CYAN, 0.02)
        cube("White graphic panel", (x + (-0.19 if x < 0 else 0.19), -0.16, 0.85), (0.06, 0.03, 0.30), WHITE, 0.02)

    # Waist and jersey torso.
    cube("Black waist", (0, 0, 1.52), (0.55, 0.31, 0.18), BLACK, 0.09)
    cube("White jersey", (0, 0, 2.13), (0.58, 0.31, 0.58), WHITE, 0.13)
    cube("Red left jersey panel", (-0.49, -0.005, 1.95), (0.10, 0.325, 0.33), RED, 0.045)
    cube("Red right jersey panel", (0.49, -0.005, 1.95), (0.10, 0.325, 0.33), RED, 0.045)
    cube("Red hem", (0, -0.02, 1.60), (0.48, 0.325, 0.07), RED, 0.03)
    cube("Red collar", (0, -0.33, 2.61), (0.28, 0.035, 0.045), RED, 0.02)
    text_obj("Glizzy emblem", "G", (0.22, -0.355, 2.20), (0.75, 0.75, 0.75), RED, rot=(math.pi / 2, 0, 0))
    text_obj("Back Glizzy Net", "GLIZZY NET", (0, 0.325, 2.20), (0.56, 0.56, 0.56), BLACK, rot=(math.pi / 2, 0, math.pi))

    # Neck, head, mask, sunglasses.
    cylinder_between("Neck", (0, 0, 2.55), (0, 0, 2.78), 0.18, SKIN)
    sphere("Head", (0, 0, 3.02), (0.32, 0.28, 0.40), SKIN)
    cube("Burgundy face mask", (0, -0.27, 2.96), (0.27, 0.055, 0.16), BURGUNDY, 0.07)
    cube("Sunglasses", (0, -0.28, 3.13), (0.29, 0.04, 0.075), GLASS, 0.035)
    cube("Left lens", (-0.15, -0.325, 3.13), (0.11, 0.02, 0.055), GLASS, 0.02)
    cube("Right lens", (0.15, -0.325, 3.13), (0.11, 0.02, 0.055), GLASS, 0.02)

    # Cap dome, brim, and yellow F.
    sphere("Black cap", (0, 0, 3.40), (0.37, 0.33, 0.18), BLACK)
    cube("Cap brim", (0, -0.28, 3.34), (0.27, 0.20, 0.045), BLACK, 0.045)
    text_obj("Yellow F", "F", (0, -0.49, 3.42), (0.56, 0.56, 0.56), YELLOW, rot=(math.pi / 2, 0, 0))

    # Arms and hands.
    for side in (-1, 1):
        x = side
        cylinder_between("Skin arm", (0.58 * x, 0, 2.45), (0.82 * x, -0.01, 1.92), 0.15, SKIN)
        cylinder_between("Skin forearm", (0.82 * x, -0.01, 1.92), (0.70 * x, -0.22, 1.55), 0.12, SKIN)
        sphere("Hand", (0.70 * x, -0.22, 1.43), (0.13, 0.11, 0.18), SKIN)
        cube("Red sleeve trim", (0.63 * x, -0.01, 2.37), (0.10, 0.18, 0.045), RED, 0.03)

    # Ground for preview only; it is hidden from export.
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, 0))
    floor = bpy.context.object
    floor.name = "Preview floor"
    floor.data.materials.append(GROUND)
    floor.hide_render = True
    floor.hide_viewport = True

    # Camera and soft studio light used by the iOS SceneKit preview.
    bpy.ops.object.camera_add(location=(0, -8.2, 2.15))
    camera = bpy.context.object
    camera.name = "Camera"
    camera.data.lens = 58
    camera.rotation_euler = (Vector((0, 0, 1.85)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = camera
    bpy.ops.object.light_add(type='AREA', location=(3.5, -4.0, 6.0))
    key = bpy.context.object
    key.name = "Key light"
    key.data.energy = 900
    key.data.shape = 'DISK'
    key.data.size = 4.0
    key.rotation_euler = (Vector((0, 0, 1.8)) - key.location).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.object.light_add(type='AREA', location=(-3.0, -2.0, 3.5))
    fill = bpy.context.object
    fill.name = "Fill light"
    fill.data.energy = 450
    fill.data.size = 3.0
    fill.rotation_euler = (Vector((0, 0, 1.8)) - fill.location).to_track_quat('-Z', 'Y').to_euler()


def export():
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_apply=True)
    print("GLIZZY_EXPORT", OUT_GLB)


clear()
build_character()
export()
