"""
Builds a futuristic *kinetic* (bullet-firing) assault rifle in Blender.

Run headless:
  blender --background --factory-startup --python make_kinetic_rifle.py

Outputs (next to this script):
  KineticRifle.blend      editable Blender file
  SM_KineticRifle.fbx     static mesh for Unreal (origin at the grip)
  preview.png             3/4 view render

Axes: barrel points along +X, up is +Z, units are meters (real-world size, ~0.95 m long).
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
RENDER = "--no-render" not in sys.argv

# ---------------------------------------------------------------- scene reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

# ---------------------------------------------------------------- materials
def make_mat(name, color, metallic=0.0, rough=0.5, emission=None, strength=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1.0)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    if emission:
        p.inputs["Emission Color"].default_value = (*emission, 1.0)
        p.inputs["Emission Strength"].default_value = strength
    if alpha < 1.0:
        p.inputs["Alpha"].default_value = alpha
        try:
            m.surface_render_method = "BLENDED"
        except AttributeError:
            pass
    m.diffuse_color = (*color, 1.0)
    return m

M = {
    "shell":   make_mat("M_Shell",   (0.42, 0.44, 0.47), 0.0, 0.45),   # light composite armor
    "frame":   make_mat("M_Frame",   (0.035, 0.037, 0.04), 0.9, 0.35),  # dark gunmetal
    "polymer": make_mat("M_Polymer", (0.02, 0.02, 0.022), 0.0, 0.7),    # grips, stock
    "accent":  make_mat("M_Accent",  (0.85, 0.18, 0.015), 0.0, 0.4),    # orange paint
    "inset":   make_mat("M_Inset",   (0.006, 0.006, 0.007), 0.2, 0.8),  # vents, ports
    "brass":   make_mat("M_Brass",   (0.85, 0.58, 0.22), 1.0, 0.25),    # cartridges
    "copper":  make_mat("M_Copper",  (0.78, 0.38, 0.22), 1.0, 0.3),     # bullet tips
    "glow":    make_mat("M_Glow",    (0.0, 0.0, 0.0), 0.0, 0.5, (0.1, 0.85, 1.0), 12.0),
    "glass":   make_mat("M_Glass",   (0.2, 0.9, 1.0), 0.0, 0.05, (0.1, 0.8, 1.0), 0.4, alpha=0.25),
}

parts = []

def finish(obj, mat, bevel=0.0, smooth=False):
    obj.data.materials.append(M[mat])
    if bevel > 0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
    if smooth:
        for poly in obj.data.polygons:
            poly.use_smooth = True
    parts.append(obj)
    return obj

def box(name, center, size, mat, bevel=0.002, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center, rotation=[math.radians(a) for a in rot])
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return finish(o, mat, bevel)

def cyl(name, center, radius, depth, mat, axis="X", verts=32, bevel=0.0):
    rot = {"X": (0, math.radians(90), 0), "Y": (math.radians(90), 0, 0), "Z": (0, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=center, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat, bevel, smooth=True)

def cone(name, center, r1, r2, depth, mat, axis="X", verts=24):
    rot = {"X": (0, math.radians(90), 0), "Z": (0, 0, 0)}[axis]
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=center, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    return finish(o, mat, 0.0, smooth=True)

# ---------------------------------------------------------------- receiver
box("Receiver_Lower", (0.00, 0, -0.012), (0.34, 0.058, 0.060), "frame", 0.004)
box("Receiver_Upper", (0.03, 0, 0.038), (0.40, 0.062, 0.045), "shell", 0.006)
box("Receiver_Spine", (0.03, 0, 0.064), (0.38, 0.030, 0.010), "frame", 0.002)

# picatinny-style rail on top
for i in range(14):
    box(f"Rail_{i:02d}", (-0.13 + i * 0.024, 0, 0.073), (0.012, 0.036, 0.008), "frame", 0.0008)

# accent stripe + glow strip on both sides
for side in (1, -1):
    box(f"Accent_{side}", (0.06, side * 0.0315, 0.040), (0.20, 0.002, 0.012), "accent", 0.0)
    box(f"GlowStrip_{side}", (-0.06, side * 0.0315, 0.022), (0.12, 0.002, 0.004), "glow", 0.0)

# ejection port (right side, -Y) with a brass casing peeking out
box("EjectionPort", (0.07, -0.031, 0.020), (0.07, 0.004, 0.022), "inset", 0.0)
cyl("PortCasing", (0.07, -0.031, 0.020), 0.0055, 0.034, "brass", axis="X", verts=16)

# charging handle (left side, +Y)
box("ChargingHandle", (-0.02, 0.040, 0.045), (0.030, 0.020, 0.012), "accent", 0.002)

# ---------------------------------------------------------------- handguard / shroud
box("Handguard", (0.32, 0, 0.012), (0.26, 0.066, 0.078), "shell", 0.008)
box("Handguard_Belly", (0.32, 0, -0.034), (0.24, 0.050, 0.016), "frame", 0.003)
for i in range(5):  # side vents
    box(f"Vent_{i}", (0.235 + i * 0.042, 0, 0.022), (0.026, 0.0685, 0.010), "inset", 0.0)
box("Handguard_Glow", (0.32, 0, 0.0525), (0.20, 0.012, 0.0025), "glow", 0.0)

# ---------------------------------------------------------------- barrel + muzzle
cyl("Barrel", (0.50, 0, 0.018), 0.013, 0.14, "frame", axis="X")
cyl("Barrel_Collar", (0.455, 0, 0.018), 0.019, 0.012, "accent", axis="X")
cyl("MuzzleBrake", (0.59, 0, 0.018), 0.021, 0.055, "frame", axis="X", verts=8, bevel=0.002)
for i in range(3):  # brake ports
    box(f"BrakePort_{i}", (0.575 + i * 0.014, 0, 0.018), (0.006, 0.045, 0.024), "inset", 0.0)
cyl("MuzzleBore", (0.6185, 0, 0.018), 0.0075, 0.004, "inset", axis="X", verts=16)

# ---------------------------------------------------------------- magazine (real bullets!)
mag_tilt = -10.0
box("Magazine", (0.085, 0, -0.115), (0.070, 0.034, 0.160), "polymer", 0.004, rot=(0, mag_tilt, 0))
box("Mag_Baseplate", (0.098, 0, -0.197), (0.078, 0.040, 0.014), "accent", 0.003, rot=(0, mag_tilt, 0))
# witness window on the left side showing stacked brass cartridges
tilt = math.radians(mag_tilt)
win_z = -0.098
for side in (1, -1):  # a window on each side of the magazine
    box(f"Mag_Window_{side}", (0.085 + (win_z + 0.115) * math.sin(tilt), side * 0.0178, win_z),
        (0.060, 0.0012, 0.095), "inset", 0.0, rot=(0, mag_tilt, 0))
    for i in range(5):
        cz = -0.062 - i * 0.018
        cx = 0.080 + (cz + 0.115) * math.sin(tilt)  # follow the magazine's forward tilt
        cyl(f"Cartridge_{side}_{i}", (cx - 0.004, side * 0.0135, cz), 0.0062, 0.040, "brass", axis="X", verts=16)
        cone(f"Bullet_{side}_{i}", (cx + 0.024, side * 0.0135, cz), 0.0058, 0.0015, 0.016, "copper", axis="X", verts=16)
box("Magwell", (0.075, 0, -0.050), (0.090, 0.050, 0.020), "frame", 0.003)

# ---------------------------------------------------------------- grip + trigger
box("Grip", (-0.075, 0, -0.098), (0.046, 0.040, 0.125), "polymer", 0.008, rot=(0, 16, 0))
box("Grip_Accent", (-0.062, 0, -0.098), (0.004, 0.0405, 0.10), "accent", 0.0, rot=(0, 16, 0))
box("TriggerGuard", (-0.005, 0, -0.072), (0.080, 0.014, 0.008), "frame", 0.002)
box("TriggerGuard_Front", (0.032, 0, -0.058), (0.008, 0.014, 0.030), "frame", 0.002)
box("Trigger", (-0.002, 0, -0.054), (0.008, 0.008, 0.026), "accent", 0.001, rot=(0, -12, 0))

# ---------------------------------------------------------------- stock
cyl("StockTube", (-0.235, 0, 0.012), 0.014, 0.16, "frame", axis="X")
box("Stock_Body", (-0.30, 0, -0.008), (0.17, 0.046, 0.070), "polymer", 0.010)
box("Stock_Cheek", (-0.29, 0, 0.040), (0.13, 0.040, 0.022), "shell", 0.006)
box("Stock_Glow", (-0.30, 0, -0.008), (0.10, 0.0465, 0.004), "glow", 0.0)
box("ButtPad", (-0.395, 0, -0.012), (0.022, 0.052, 0.120), "accent", 0.006)

# ---------------------------------------------------------------- holographic sight
box("Sight_Base", (0.000, 0, 0.085), (0.070, 0.034, 0.010), "frame", 0.002)
box("Sight_Body", (-0.022, 0, 0.096), (0.026, 0.034, 0.014), "frame", 0.002)
box("Sight_Post_L", (0.022, 0.0155, 0.108), (0.010, 0.003, 0.036), "frame", 0.001)
box("Sight_Post_R", (0.022, -0.0155, 0.108), (0.010, 0.003, 0.036), "frame", 0.001)
box("Sight_Top", (0.022, 0, 0.1275), (0.010, 0.034, 0.004), "accent", 0.001)
box("Sight_Glass", (0.022, 0, 0.108), (0.0015, 0.028, 0.034), "glass", 0.0)
box("Sight_Emitter", (-0.006, 0, 0.1045), (0.006, 0.005, 0.004), "glow", 0.0)

# ---------------------------------------------------------------- bake modifiers + join
depsgraph = bpy.context.evaluated_depsgraph_get()
for o in parts:
    if o.modifiers:
        baked = bpy.data.meshes.new_from_object(o.evaluated_get(depsgraph))
        old = o.data
        o.modifiers.clear()
        o.data = baked
        bpy.data.meshes.remove(old)

bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
rifle = bpy.context.active_object
rifle.name = "SM_KineticRifle"
rifle.data.name = "SM_KineticRifle"

# put the origin where the hand holds the grip (top of the grip)
pivot = Vector((-0.06, 0.0, -0.045))
rifle.data.transform(Matrix.Translation(-pivot))
rifle.location = (0, 0, 0)

# ---------------------------------------------------------------- save + export
blend_path = os.path.join(OUT_DIR, "KineticRifle.blend")
fbx_path = os.path.join(OUT_DIR, "SM_KineticRifle.fbx")

bpy.ops.object.select_all(action="DESELECT")
rifle.select_set(True)
bpy.ops.export_scene.fbx(
    filepath=fbx_path,
    use_selection=True,
    object_types={"MESH"},
    apply_scale_options="FBX_SCALE_UNITS",
    mesh_smooth_type="FACE",
    use_mesh_modifiers=True,
    add_leaf_bones=False,
    bake_anim=False,
)

# ---------------------------------------------------------------- preview render setup
world = bpy.data.worlds.new("World")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.022, 0.026, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0

def area_light(name, loc, energy, size, color=(1, 1, 1)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    scene.collection.objects.link(obj)
    direction = Vector((0.1, 0, 0)) - Vector(loc)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return obj

area_light("Key", (0.4, -1.0, 0.8), 70, 0.8)
area_light("Fill", (-0.6, -0.6, 0.2), 30, 1.0, (0.8, 0.9, 1.0))
area_light("Rim", (0.2, 0.9, 0.6), 80, 0.6, (1.0, 0.85, 0.7))

cam_data = bpy.data.cameras.new("Cam")
cam_data.lens = 40
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
cam.location = (0.42, -1.45, 0.38)
target = Vector((0.11, 0, -0.03))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

scene.render.engine = "CYCLES"
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.render.resolution_x = 1600
scene.render.resolution_y = 900
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.render.filepath = os.path.join(OUT_DIR, "preview.png")

bpy.ops.wm.save_as_mainfile(filepath=blend_path)

if RENDER:
    bpy.ops.render.render(write_still=True)

print("DONE", blend_path, fbx_path, len(rifle.data.polygons), "faces")
