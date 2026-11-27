import math
import os
import re

import bpy
from mathutils import Vector

BASE = "/Users/terryjago/Downloads/skinandboneandname"
PRODUCTION = os.path.join(BASE, "production")
BLEND_OUT = os.path.join(PRODUCTION, "SkinAndBoneAndName_production.blend")
AUDIO = os.path.join(BASE, "이름으로 불러줘 (Skin and Bone and Name).mp3")
FPS = 30
DURATION = 356.2
START = 1
END = START + round(DURATION * FPS)
SWITCH_SEC = 136.0
SWITCH_FRAME = START + round(SWITCH_SEC * FPS)
BLACK_VISIBLE_FRAME = SWITCH_FRAME + 15

def make_collection(name):
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col

def move_to(obj, col):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    col.objects.link(obj)

def mat(name, color, roughness=0.6, metallic=0.0, emission=None):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    principled = next(node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    principled.inputs["Base Color"].default_value = (*color, 1.0)
    principled.inputs["Roughness"].default_value = roughness
    principled.inputs["Metallic"].default_value = metallic
    if emission:
        principled.inputs["Emission Color"].default_value = (*emission[0], 1.0)
        principled.inputs["Emission Strength"].default_value = emission[1]
    return material

def box(name, location, dimensions, material, col, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(material)
    move_to(obj, col)
    if bevel:
        modifier = obj.modifiers.new("Bevel", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
    return obj

def cylinder(name, location, radius, depth, material, col, vertices=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    move_to(obj, col)
    return obj

def area_light(name, location, energy, color, size, col):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    col.objects.link(obj)
    obj.location = location
    return obj

def point_light(name, location, energy, color, radius, col):
    data = bpy.data.lights.new(name, "POINT")
    data.energy = energy
    data.color = color
    data.shadow_soft_size = radius
    obj = bpy.data.objects.new(name, data)
    col.objects.link(obj)
    obj.location = location
    return obj

def look_at(camera, target):
    camera.rotation_euler = (Vector(target) - camera.location).to_track_quat("-Z", "Y").to_euler()

def import_character(filename, col, rig_name, mesh_name):
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.fbx(filepath=os.path.join(BASE, filename), use_anim=True)
    objects = [obj for obj in bpy.data.objects if obj.name not in before]
    armature = next(obj for obj in objects if obj.type == "ARMATURE")
    mesh_obj = next(obj for obj in objects if obj.type == "MESH")
    armature.name = rig_name
    mesh_obj.name = mesh_name
    move_to(armature, col)
    move_to(mesh_obj, col)
    armature.scale = tuple(value * 1.45 for value in armature.scale)
    if armature.animation_data and armature.animation_data.action:
        armature.animation_data.action.use_fake_user = True
        armature.animation_data.action.name = f"ACT_{rig_name}_Base"
    armature.animation_data_clear()
    return armature, mesh_obj, objects

def safe_label(filename):
    stem = os.path.splitext(filename)[0]
    return re.sub(r"[^A-Za-z0-9]+", "_", stem).strip("_")

def import_actions(skip_files):
    actions = {}
    for filename in sorted(os.listdir(BASE)):
        if not filename.lower().endswith(".fbx") or filename in skip_files:
            continue
        before = set(bpy.data.objects.keys())
        bpy.ops.import_scene.fbx(filepath=os.path.join(BASE, filename), use_anim=True)
        objects = [obj for obj in bpy.data.objects if obj.name not in before]
        armature = next(obj for obj in objects if obj.type == "ARMATURE")
        action = armature.animation_data.action if armature.animation_data else None
        if action:
            label = safe_label(filename)
            action.name = f"ACT_SooAh_{label}"
            action.use_fake_user = True
            actions[label] = action
        for obj in objects:
            bpy.data.objects.remove(obj, do_unlink=True)
        for datablocks in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials):
            for datablock in list(datablocks):
                if datablock.users == 0 and not getattr(datablock, "use_fake_user", False):
                    datablocks.remove(datablock)
    return actions

def add_track(armature, sections, actions, variant):
    armature.animation_data_clear()
    animation = armature.animation_data_create()
    track = animation.nla_tracks.new()
    track.name = f"NLA_{variant}"
    for section, s0, s1, white_clip, black_clip in sections:
        label = white_clip if variant == "White" else black_clip
        action = actions.get(label)
        if not action:
            continue
        a0, a1 = map(float, action.frame_range)
        lead = 8
        strip = track.strips.new(section, START + round(s0 * FPS), action)
        strip.action_frame_start = min(a0 + lead, a1 - 1.0)
        strip.action_frame_end = a1
        strip.frame_end = START + round(s1 * FPS)
        strip.repeat = max(1.0, (strip.frame_end - strip.frame_start) / max(1.0, a1 - a0))
        strip.frame_end = START + round(s1 * FPS)
        strip.influence = 1.0
        strip.blend_type = "REPLACE"
        strip.extrapolation = "NOTHING"
        strip.blend_in = 0.0
        strip.blend_out = 0.0
        if len(action.slots):
            try:
                strip.action_slot = action.slots[0]
            except Exception:
                pass

def key_visibility(objects, visible_before):
    states = [(START, visible_before), (BLACK_VISIBLE_FRAME - 1, visible_before), (BLACK_VISIBLE_FRAME, not visible_before), (END, not visible_before)]
    for obj in objects:
        for frame, visible in states:
            obj.hide_viewport = not visible
            obj.hide_render = not visible
            obj.keyframe_insert("hide_viewport", frame=frame)
            obj.keyframe_insert("hide_render", frame=frame)

def key_environment_visibility(collection, intervals):
    events = {START: False, END: False}
    for start, end in intervals:
        events[START + round(start * FPS)] = True
        events[START + round(end * FPS)] = False
    for obj in collection.objects:
        for frame, visible in sorted(events.items()):
            obj.hide_viewport = not visible
            obj.hide_render = not visible
            obj.keyframe_insert("hide_viewport", frame=frame)
            obj.keyframe_insert("hide_render", frame=frame)

def add_text(name, body, location, size, material, col):
    bpy.ops.object.text_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.body = body
    obj.data.align_x = "CENTER"
    obj.data.size = size
    obj.data.extrude = 0.004
    obj.data.materials.append(material)
    move_to(obj, col)
    return obj

scene = bpy.context.scene
scene.name = "MV_Production"
for obj in list(scene.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
for child in list(scene.collection.children):
    scene.collection.children.unlink(child)

scene.render.fps = FPS
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.engine = "BLENDER_EEVEE"
scene.frame_start = START
scene.frame_end = END
scene["final_resolution"] = "1920x1080"
scene["preview_resolution"] = "960x540"
scene["song_duration_seconds"] = DURATION
scene["cue_status"] = "provisional_audio_markers_pending_lyric_listen"
scene["costume_switch_seconds"] = SWITCH_SEC

collections = {name: make_collection(name) for name in [
    "COL_Characters_White", "COL_Characters_Black", "COL_Environment_Stage", "COL_Environment_DressingRoom",
    "COL_Environment_Corridor", "COL_Environment_RainStreet", "COL_Environment_Kitchen", "COL_Environment_Staircase",
    "COL_Environment_FinalStreet", "COL_Props", "COL_Lighting", "COL_Cameras", "COL_FX", "COL_Title",
]}

M = {
    "stage": mat("M_Stage_Black", (0.012, 0.016, 0.03), 0.72, 0.18),
    "wall": mat("M_Wall_Blue", (0.02, 0.028, 0.055), 0.88),
    "frame": mat("M_Frame_Steel", (0.06, 0.07, 0.09), 0.45, 0.45),
    "warm": mat("M_Warm_Wood", (0.18, 0.07, 0.05), 0.72),
    "paper": mat("M_Paper_Photo", (0.32, 0.22, 0.25), 0.9),
    "glass": mat("M_Mirror", (0.08, 0.12, 0.17), 0.08, 0.65),
    "rain": mat("M_WetStreet", (0.03, 0.05, 0.09), 0.22, 0.45),
    "amber": mat("M_Amber", (0.48, 0.14, 0.045), 0.44, 0.0, ((1.0, 0.22, 0.08), 3.0)),
    "white": mat("M_Title_White", (0.7, 0.78, 0.9), 0.35, 0.0, ((0.4, 0.5, 0.9), 1.2)),
}

stage = collections["COL_Environment_Stage"]
box("SM_Stage_Floor", (0, 0, -0.05), (8, 6, 0.1), M["stage"], stage)
box("SM_Stage_Backdrop", (0, 2.5, 2.5), (8, 0.15, 5), M["wall"], stage)
for i, x in enumerate((-2.4, 0, 2.4)):
    box(f"SM_Stage_PosterFrame_{i}", (x, 2.38, 1.5), (1.55, 0.08, 2.15), M["frame"], stage, 0.02)

dress = collections["COL_Environment_DressingRoom"]
box("SM_Dressing_BackWall", (-10, 1.8, 2.2), (5.5, 0.12, 4.4), M["wall"], dress)
box("SM_Dressing_Vanity", (-10, 0.6, 0.4), (3.5, 0.7, 0.75), M["warm"], dress, 0.04)
box("SM_Dressing_Mirror", (-10, 1.55, 1.85), (2.7, 0.05, 2.0), M["glass"], dress)
for i in range(6):
    point_light(f"LGT_Dressing_Bulb_{i}", (-11.15 + i * 0.46, 1.5, 2.45), 28, (1.0, 0.65, 0.46), 0.08, collections["COL_Lighting"])

corridor = collections["COL_Environment_Corridor"]
box("SM_Corridor_Left", (-15, 0.8, 1.5), (0.15, 5, 3), M["wall"], corridor)
box("SM_Corridor_Right", (-11.5, 0.8, 1.5), (0.15, 5, 3), M["wall"], corridor)
box("SM_Corridor_Floor", (-13.25, 0, -0.04), (3.6, 5, 0.08), M["stage"], corridor)
for i in range(4):
    box(f"SM_Corridor_Poster_{i}", (-14.65 + i * 1.0, -0.02, 1.8), (0.58, 0.03, 1.05), M["paper"], corridor)

street = collections["COL_Environment_RainStreet"]
box("SM_RainStreet_WetGround", (10, 0, -0.04), (8, 6, 0.08), M["rain"], street)
box("SM_RainStreet_BackWall", (10, 2.4, 4.2), (8, 0.1, 4.8), M["wall"], street)
for i in range(6):
    x = 6.8 + i * 0.8
    cylinder(f"SM_RainStreet_Lamp_{i}", (x, 1.2, 3.5), 0.035, 2.4, M["frame"], street, 8)
    point_light(f"LGT_RainStreet_Lamp_{i}", (x, 2.4, 3.5), 24, (1.0, 0.45, 0.18), 0.12, collections["COL_Lighting"])
    cylinder(f"PROP_FanLantern_{i}", (x, 0.8, 0.9), 0.1, 0.16, M["amber"], collections["COL_Props"], 12)
for i in range(5):
    box(f"PROP_FanSilhouette_{i}", (6.6 + i * 0.75, 4.6, 0.85), (0.28, 0.04, 0.95), M["stage"], collections["COL_Props"])
    box(f"PROP_AutographSign_{i}", (6.45 + i * 0.78, 4.0, 0.9), (0.42, 0.04, 0.28), M["paper"], collections["COL_Props"])

kitchen = collections["COL_Environment_Kitchen"]
box("SM_Kitchen_Wall", (10, -9.7, 2.0), (6, 0.12, 4), M["warm"], kitchen)
box("SM_Kitchen_Counter", (9.4, -8.95, 0.52), (3.2, 0.9, 0.8), M["warm"], kitchen, 0.04)
box("SM_Kitchen_Fridge", (11.4, -9.15, 1.3), (1.1, 2.2, 0.75), M["frame"], kitchen, 0.03)
for i in range(5):
    box(f"PROP_FridgePhoto_{i}", (11.15 + (i % 2) * 0.42, -8.75, 0.65 + (i // 2) * 0.42), (0.32, 0.025, 0.25), M["paper"], collections["COL_Props"])
cylinder("PROP_CoffeeCup", (8.65, -8.95, 1.02), 0.11, 0.16, M["paper"], collections["COL_Props"], 16)
point_light("LGT_Kitchen_Practical", (9.6, -8.8, 2.4), 180, (1.0, 0.46, 0.22), 0.35, collections["COL_Lighting"])
cylinder("PROP_Candle", (8.25, -8.95, 1.05), 0.025, 0.12, M["amber"], collections["COL_Props"], 10)

stairs = collections["COL_Environment_Staircase"]
for i in range(6):
    box(f"SM_Stair_{i}", (3.0 + i * 0.28, -9.2 - i * 0.36, 0.09 + i * 0.18), (1.6, 0.55, 0.18), M["warm"], stairs)
shoe_left = cylinder("PROP_Shoe_Left", (3.05, -9.0, 0.2), 0.1, 0.3, M["stage"], collections["COL_Props"], 12)
shoe_right = cylinder("PROP_Shoe_Right", (3.38, -9.0, 0.2), 0.1, 0.3, M["stage"], collections["COL_Props"], 12)
shoe_left.rotation_euler[1] = math.radians(90)
shoe_right.rotation_euler[1] = math.radians(90)
box("SM_Stair_Window", (5.0, -10.8, 2.0), (1.5, 0.08, 1.6), M["glass"], stairs)
point_light("LGT_Stair_Window", (5.0, -10.0, 1.5), 180, (0.55, 0.66, 1.0), 0.3, collections["COL_Lighting"])

final_street = collections["COL_Environment_FinalStreet"]
box("SM_FinalStreet_Ground", (-5, -20.5, -0.04), (7, 6, 0.08), M["rain"], final_street)
box("SM_FinalStreet_Wall", (-5, -17.5, 2.4), (7, 0.1, 4.8), M["wall"], final_street)
for i in range(36):
    x = -5.3 + (i * 17 % 70) / 10
    y = -22.4 + (i * 23 % 24) / 10
    z = 0.6 + (i * 11 % 30) / 10
    drop = box(f"FX_Rain_{i}", (x, y, z), (0.006, 0.006, 0.28), M["white"], collections["COL_FX"])
    drop.rotation_euler[0] = math.radians(12)
add_text("TXT_FinalTitle", "SKIN AND BONE AND NAME", (-5, -17.4, 2.1), 0.35, M["white"], collections["COL_Title"])
add_text("TXT_FinalTitleKR", "이름으로 불러줘", (-5, -17.4, 1.65), 0.2, M["white"], collections["COL_Title"])
point_light("LGT_FinalStreet_Practical", (-4.0, -19.0, 2.0), 140, (0.38, 0.5, 0.9), 0.5, collections["COL_Lighting"])

white_col = collections["COL_Characters_White"]
black_col = collections["COL_Characters_Black"]
white_arm, white_mesh, white_objects = import_character("Standing Greeting.fbx", white_col, "RIG_SooAh_White", "SK_SooAh_White")
black_arm, black_mesh, black_objects = import_character("blackdresssooahIdle.fbx", black_col, "RIG_SooAh_Black", "SK_SooAh_Black")
actions = import_actions({"Standing Greeting.fbx", "blackdresssooahIdle.fbx"})
actions["Standing_Greeting"] = bpy.data.actions.get("ACT_RIG_SooAh_White_Base")
actions["blackdresssooahIdle"] = bpy.data.actions.get("ACT_RIG_SooAh_Black_Base")

sections = [
    ("INTRO", 0.0, 13.0, "Sad_Idle", "blackdresssooahIdle"),
    ("VERSE_1_THINKING", 13.0, 25.0, "Thinking", "blackdresssooahThinking"),
    ("VERSE_1_TALKING", 25.0, 42.0, "Talking", "blackdresssooahTalking"),
    ("VERSE_1_SAD_HOLD", 42.0, 60.0, "Sad_Idle", "blackdresssooahIdle"),
    ("PRE_1_TALKING", 60.0, 68.0, "Talking_2", "blackdresssooahTalking"),
    ("PRE_1_BOUNDARY", 68.0, 76.0, "Dismissing_Gesture", "blackdresssooahStanding_Idle"),
    ("CHORUS_1_GREETING", 76.0, 90.0, "Standing_Greeting", "blackdresssooahStanding_Greeting"),
    ("CHORUS_1_DEFY", 90.0, 100.0, "Standing_Arguing", "blackdresssooahCrazy_Gesture"),
    ("CHORUS_1_TALKING", 100.0, 110.0, "Talking", "blackdresssooahTalking"),
    ("POST_1_SAD", 110.0, 122.0, "Sad_Idle", "blackdresssooahIdle"),
    ("POST_1_THINKING", 122.0, 136.0, "Thinking", "blackdresssooahThinking"),
    ("VERSE_2_WALK", 136.0, 151.0, "Walking", "blackdresssooahFemale_Start_Walking"),
    ("VERSE_2_GREETING", 151.0, 173.0, "Standing_Greeting", "blackdresssooahStanding_Greeting"),
    ("VERSE_2_TALKING", 173.0, 187.0, "Talking", "blackdresssooahTalking"),
    ("VERSE_2_THINKING", 187.0, 201.0, "Thinking", "blackdresssooahThinking"),
    ("PRE_2_THINKING", 201.0, 214.0, "Thinking", "blackdresssooahThinking"),
    ("PRE_2_TALKING", 214.0, 227.0, "Talking_2", "blackdresssooahTalking"),
    ("CHORUS_2_DEFY", 227.0, 237.0, "Standing_Arguing", "blackdresssooahCrazy_Gesture"),
    ("CHORUS_2_TALKING", 237.0, 247.0, "Talking", "blackdresssooahTalking"),
    ("POST_2_GREETING", 247.0, 253.0, "Standing_Greeting", "blackdresssooahStanding_Greeting"),
    ("POST_2_IDLE", 253.0, 260.0, "Sad_Idle", "blackdresssooahStanding_Idle"),
    ("BRIDGE_CRY", 260.0, 280.0, "Crying", "Crying"),
    ("BRIDGE_SAD", 280.0, 290.0, "Sad_Idle", "blackdresssooahIdle"),
    ("BRIDGE_CRY_RETURN", 290.0, 300.0, "Crying", "Crying"),
    ("LIFT_DEFY", 300.0, 315.0, "Standing_Arguing", "blackdresssooahCrazy_Gesture"),
    ("LIFT_TALKING", 315.0, 330.0, "Talking", "blackdresssooahTalking"),
    ("FINAL_TALKING", 330.0, 340.0, "Talking", "blackdresssooahTalking"),
    ("FINAL_GREETING", 340.0, 346.0, "Standing_Greeting", "blackdresssooahStanding_Greeting"),
    ("FINAL_IDLE", 346.0, 351.0, "Sad_Idle", "blackdresssooahStanding_Idle"),
    ("OUTRO", 351.0, DURATION, "Sad_Idle", "blackdresssooahStanding_Idle"),
]
add_track(white_arm, sections, actions, "White")
add_track(black_arm, sections, actions, "Black")
key_visibility([white_arm, white_mesh], True)
key_visibility([black_arm, black_mesh], False)

environment_intervals = {
    "COL_Environment_Stage": [(0.0, 13.0), (76.0, 110.0), (330.0, 351.0)],
    "COL_Environment_DressingRoom": [(13.0, 60.0)],
    "COL_Environment_Corridor": [(60.0, 76.0)],
    "COL_Environment_RainStreet": [(136.0, 201.0), (280.0, 300.0)],
    "COL_Environment_Kitchen": [(201.0, 260.0)],
    "COL_Environment_Staircase": [(260.0, 300.0)],
    "COL_Environment_FinalStreet": [(300.0, DURATION)],
}
for collection_name, intervals in environment_intervals.items():
    key_environment_visibility(collections[collection_name], intervals)

for arm in (white_arm, black_arm):
    arm.location = (0, 0, 0)
    arm.keyframe_insert("location", frame=START)
    arm.location = (-10, 0, 0)
    arm.keyframe_insert("location", frame=START + round(13 * FPS))
    arm.location = (0, 0, 0)
    arm.keyframe_insert("location", frame=START + round(76 * FPS))
    arm.location = (10, 0, 0)
    arm.keyframe_insert("location", frame=START + round(136 * FPS))
    arm.location = (10, -10, 0)
    arm.keyframe_insert("location", frame=START + round(201 * FPS))
    arm.location = (0.2, -10, 0)
    arm.keyframe_insert("location", frame=START + round(260 * FPS))
    arm.location = (-5, -20.5, 0)
    arm.keyframe_insert("location", frame=START + round(330 * FPS))

scene.sequence_editor_create()
scene.sequence_editor.strips.new_sound("AUD_SkinAndBoneAndName", AUDIO, 1, START)

camera_defs = [
    ("CAM_IntroSpotlight", (3.4, -6.2, 2.15), (0, 0, 0.85), 50),
    ("CAM_DressingMirror", (-8.0, -5.3, 1.75), (-10, 0, 1.2), 58),
    ("CAM_RainWindow", (-13.0, -4.5, 1.65), (-13.5, 0, 1.0), 55),
    ("CAM_ChorusStage", (0.8, -6.6, 1.65), (0, 0, 0.85), 60),
    ("CAM_FanStreet", (12.0, -6.0, 1.55), (10, 0, 1.0), 52),
    ("CAM_Kitchen", (12.0, -16.0, 1.6), (10, -10, 0.95), 55),
    ("CAM_StairBridge", (2.5, -15.0, 1.35), (0.2, -10, 1.0), 50),
    ("CAM_FinalStreet", (-3.0, -25.0, 1.8), (-5, -20.5, 0.95), 58),
]
cameras = {}
for name, location, target, lens in camera_defs:
    data = bpy.data.cameras.new(name)
    data.lens = lens
    obj = bpy.data.objects.new(name, data)
    collections["COL_Cameras"].objects.link(obj)
    obj.location = location
    look_at(obj, target)
    cameras[name] = obj

shot_markers = [
    ("C01_INTRO", 0.0, "CAM_IntroSpotlight"),
    ("C02_DRESSING", 13.0, "CAM_DressingMirror"),
    ("C03_RAIN_WINDOW", 60.0, "CAM_RainWindow"),
    ("C04_CHORUS_STAGE", 76.0, "CAM_ChorusStage"),
    ("C05_COSTUME_SWITCH", SWITCH_SEC, "CAM_FanStreet"),
    ("C06_FAN_STREET", 136.0, "CAM_FanStreet"),
    ("C07_KITCHEN_MEMORY", 201.0, "CAM_Kitchen"),
    ("C08_STAIR_BRIDGE", 260.0, "CAM_StairBridge"),
    ("C09_LIFT_FINAL_WALK", 300.0, "CAM_FinalStreet"),
    ("C10_OUTRO_TITLE", 351.0, "CAM_FinalStreet"),
]
for name, seconds, camera_name in shot_markers:
    marker = scene.timeline_markers.new(name, frame=START + round(seconds * FPS))
    marker.camera = cameras[camera_name]

key = area_light("LGT_Stage_Key", (2.5, -2.8, 4.5), 800, (0.78, 0.86, 1.0), 3.0, collections["COL_Lighting"])
fill = area_light("LGT_Stage_Fill", (-2.5, -1.5, 2.8), 260, (0.42, 0.55, 1.0), 3.5, collections["COL_Lighting"])
rim = area_light("LGT_Stage_Rim", (0, 2.0, 3.5), 500, (0.65, 0.12, 0.18), 2.0, collections["COL_Lighting"])
moon_data = bpy.data.lights.new("LGT_Global_MoonFill", "SUN")
moon_data.energy = 1.8
moon_data.color = (0.32, 0.42, 0.72)
moon_data.angle = math.radians(8.0)
moon = bpy.data.objects.new("LGT_Global_MoonFill", moon_data)
collections["COL_Lighting"].objects.link(moon)
moon.rotation_euler = (math.radians(28), math.radians(-18), math.radians(-32))
key.rotation_euler = (math.radians(22), math.radians(-18), math.radians(28))
fill.rotation_euler = (math.radians(28), math.radians(22), math.radians(-30))
rim.rotation_euler = (math.radians(-18), 0, math.radians(180))

world = bpy.data.worlds.new("WLD_SkinAndBoneAndName")
scene.world = world
world.use_nodes = True
background = next(node for node in world.node_tree.nodes if node.type == "BACKGROUND")
background.inputs["Color"].default_value = (0.004, 0.006, 0.018, 1)
background.inputs["Strength"].default_value = 0.3

scene.frame_set(START)
scene.camera = cameras["CAM_IntroSpotlight"]
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
print({"saved": BLEND_OUT, "frames": [START, END], "actions": len(actions), "objects": len(scene.objects), "collections": len(scene.collection.children), "audio": AUDIO})

