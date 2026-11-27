import json
import os

import bpy
from mathutils import Vector


BASE = "/Users/terryjago/Downloads/skinandboneandname"
OUT = os.path.join(BASE, "production", "audit", "rig_compatibility.json")


def import_pair(path):
    before = set(bpy.data.objects.keys())
    bpy.ops.import_scene.fbx(filepath=path, use_anim=True)
    created = [obj for obj in bpy.data.objects if obj.name not in before]
    arm = next(obj for obj in created if obj.type == "ARMATURE")
    mesh = next(obj for obj in created if obj.type == "MESH")
    return arm, mesh, created


white_arm, white_mesh, white_objects = import_pair(os.path.join(BASE, "Standing Greeting.fbx"))
black_arm, black_mesh, black_objects = import_pair(os.path.join(BASE, "blackdresssooahIdle.fbx"))

white_bones = list(white_arm.data.bones)
black_bones = list(black_arm.data.bones)
white_names = [bone.name for bone in white_bones]
black_names = [bone.name for bone in black_bones]
name_mismatches = [
    {"index": i, "white": white_names[i] if i < len(white_names) else None, "black": black_names[i] if i < len(black_names) else None}
    for i in range(max(len(white_names), len(black_names)))
    if (white_names[i] if i < len(white_names) else None) != (black_names[i] if i < len(black_names) else None)
]

rest_deltas = []
for name in sorted(set(white_names) & set(black_names)):
    a = white_arm.data.bones[name]
    b = black_arm.data.bones[name]
    rest_deltas.append({
        "bone": name,
        "head_delta_m": round((a.head_local - b.head_local).length, 8),
        "tail_delta_m": round((a.tail_local - b.tail_local).length, 8),
    })

report = {
    "white_source": "Standing Greeting.fbx",
    "black_source": "blackdresssooahIdle.fbx",
    "white_armature": {"location": [round(v, 6) for v in white_arm.location], "scale": [round(v, 6) for v in white_arm.scale], "rotation": [round(v, 6) for v in white_arm.rotation_euler]},
    "black_armature": {"location": [round(v, 6) for v in black_arm.location], "scale": [round(v, 6) for v in black_arm.scale], "rotation": [round(v, 6) for v in black_arm.rotation_euler]},
    "white_bones": len(white_names),
    "black_bones": len(black_names),
    "name_order_identical": white_names == black_names,
    "name_mismatches": name_mismatches,
    "max_rest_head_delta_m": max((item["head_delta_m"] for item in rest_deltas), default=0),
    "max_rest_tail_delta_m": max((item["tail_delta_m"] for item in rest_deltas), default=0),
    "sample_bones": {
        name: {
            "white_head": [round(v, 6) for v in white_arm.data.bones[name].head_local],
            "black_head": [round(v, 6) for v in black_arm.data.bones[name].head_local],
            "white_tail": [round(v, 6) for v in white_arm.data.bones[name].tail_local],
            "black_tail": [round(v, 6) for v in black_arm.data.bones[name].tail_local],
        }
        for name in ["mixamorig:Hips", "mixamorig:Spine", "mixamorig:Head", "mixamorig:LeftFoot"]
    },
    "white_mesh": {"vertices": len(white_mesh.data.vertices), "polygons": len(white_mesh.data.polygons), "dimensions": [round(v, 5) for v in white_mesh.dimensions]},
    "black_mesh": {"vertices": len(black_mesh.data.vertices), "polygons": len(black_mesh.data.polygons), "dimensions": [round(v, 5) for v in black_mesh.dimensions]},
    "decision": "compatible_same_skeleton_use_shared_action_map" if not name_mismatches else "requires_explicit_retarget_map",
}

with open(OUT, "w", encoding="utf-8") as handle:
    json.dump(report, handle, ensure_ascii=False, indent=2)
print(json.dumps(report, ensure_ascii=False, indent=2))

for obj in white_objects + black_objects:
    bpy.data.objects.remove(obj, do_unlink=True)
