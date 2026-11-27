import json
import math
import os

import bpy
from mathutils import Vector


BASE = "/Users/terryjago/Downloads/skinandboneandname"
PRODUCTION = os.path.join(BASE, "production")
AUDIT_DIR = os.path.join(PRODUCTION, "audit")
os.makedirs(AUDIT_DIR, exist_ok=True)


def new_objects(before):
    return [obj for obj in bpy.data.objects if obj.name not in before]


def bounds(obj):
    points = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    if not points:
        return None
    lo = Vector((min(p.x for p in points), min(p.y for p in points), min(p.z for p in points)))
    hi = Vector((max(p.x for p in points), max(p.y for p in points), max(p.z for p in points)))
    return {"min": [round(v, 5) for v in lo], "max": [round(v, 5) for v in hi], "size": [round(v, 5) for v in hi - lo]}


def action_curves(action):
    curves = []
    if not action:
        return curves
    for layer in action.layers:
        for strip in layer.strips:
            for slot in action.slots:
                try:
                    channelbag = strip.channelbag(slot)
                except Exception:
                    continue
                if channelbag:
                    curves.extend(channelbag.fcurves)
    return curves


def root_motion(action):
    values = {"location": [[], [], []], "rotation": [[], [], [], []]}
    for curve in action_curves(action):
        path = curve.data_path
        if 'pose.bones["mixamorig:Hips"].location' in path and curve.array_index < 3:
            values["location"][curve.array_index].extend(point.co[1] for point in curve.keyframe_points)
        if 'pose.bones["mixamorig:Hips"].rotation_quaternion' in path and curve.array_index < 4:
            values["rotation"][curve.array_index].extend(point.co[1] for point in curve.keyframe_points)
    location_range = []
    for axis in values["location"]:
        location_range.append([round(min(axis), 6), round(max(axis), 6)] if axis else None)
    rotation_range = []
    for axis in values["rotation"]:
        rotation_range.append([round(min(axis), 6), round(max(axis), 6)] if axis else None)
    span = max((r[1] - r[0] for r in location_range if r), default=0.0)
    return {"hips_location_range": location_range, "hips_rotation_range": rotation_range, "likely_root_motion": span > 0.02}


def describe_objects(objects):
    result = []
    for obj in objects:
        row = {"name": obj.name, "type": obj.type, "dimensions": [round(v, 5) for v in obj.dimensions], "bounds": bounds(obj)}
        if obj.type == "MESH":
            row.update({
                "vertices": len(obj.data.vertices),
                "polygons": len(obj.data.polygons),
                "materials": [mat.name for mat in obj.data.materials if mat],
                "armature_modifiers": [mod.object.name for mod in obj.modifiers if mod.type == "ARMATURE" and mod.object],
            })
        if obj.type == "ARMATURE":
            action = obj.animation_data.action if obj.animation_data and obj.animation_data.action else None
            row.update({
                "bones": len(obj.data.bones),
                "bone_names": [bone.name for bone in obj.data.bones],
                "action": action.name if action else None,
                "action_frame_range": [round(v, 3) for v in action.frame_range] if action else None,
                "action_fcurves": len(action_curves(action)) if action else 0,
                "root_motion": root_motion(action) if action else None,
            })
        result.append(row)
    return result


def cleanup(objects):
    for obj in objects:
        bpy.data.objects.remove(obj, do_unlink=True)
    for collection in (bpy.data.actions, bpy.data.meshes, bpy.data.armatures, bpy.data.materials):
        for datablock in list(collection):
            if datablock.users == 0 and not getattr(datablock, "use_fake_user", False):
                collection.remove(datablock)


files = sorted(os.listdir(BASE))
report = {
    "base": BASE,
    "blender_version": bpy.app.version_string,
    "references": [],
    "audio": {},
    "glb": [],
    "fbx": [],
}

for filename in files:
    path = os.path.join(BASE, filename)
    if filename.lower().endswith((".png", ".jpg", ".jpeg")):
        report["references"].append({"file": filename, "path": path})

for filename in files:
    path = os.path.join(BASE, filename)
    if filename.lower().endswith(".glb"):
        before = set(bpy.data.objects.keys())
        bpy.ops.import_scene.gltf(filepath=path)
        imported = new_objects(before)
        report["glb"].append({"file": filename, "objects": describe_objects(imported)})
        cleanup(imported)

for filename in files:
    path = os.path.join(BASE, filename)
    if filename.lower().endswith(".fbx"):
        before = set(bpy.data.objects.keys())
        bpy.ops.import_scene.fbx(filepath=path, use_anim=True)
        imported = new_objects(before)
        report["fbx"].append({
            "file": filename,
            "scene_fps": round(bpy.context.scene.render.fps / bpy.context.scene.render.fps_base, 3),
            "objects": describe_objects(imported),
        })
        cleanup(imported)

report["summary"] = {
    "glb_count": len(report["glb"]),
    "fbx_count": len(report["fbx"]),
    "reference_image_count": len(report["references"]),
    "fbx_bone_counts": sorted({obj["bones"] for item in report["fbx"] for obj in item["objects"] if obj["type"] == "ARMATURE"}),
    "fbx_actions": [
        {"file": item["file"], "action": obj["action"], "frame_range": obj["action_frame_range"], "likely_root_motion": obj["root_motion"]["likely_root_motion"] if obj["root_motion"] else None}
        for item in report["fbx"] for obj in item["objects"] if obj["type"] == "ARMATURE"
    ],
}

json_path = os.path.join(AUDIT_DIR, "asset_audit.json")
with open(json_path, "w", encoding="utf-8") as handle:
    json.dump(report, handle, ensure_ascii=False, indent=2)

lines = [
    "# Skin and Bone and Name — Asset Audit",
    "",
    f"- Blender: `{report['blender_version']}`",
    f"- Source directory: `{BASE}`",
    f"- GLB files: `{report['summary']['glb_count']}`",
    f"- FBX clips: `{report['summary']['fbx_count']}`",
    f"- Reference images: `{report['summary']['reference_image_count']}`",
    f"- FBX bone counts found: `{report['summary']['fbx_bone_counts']}`",
    "",
    "## Production findings",
    "",
    "- The source GLBs are audited as character meshes/materials; the FBXs carry the animated armatures and actions.",
    "- Every FBX is listed with its armature bone names, action range, curve count and Hips root-motion signal in `audit/asset_audit.json`.",
    "- Retargeting must be tested against the GLB skeletons before any full-song NLA assembly; no compatibility is assumed from filenames alone.",
    "",
    "## Animation inventory",
    "",
    "| Source clip | Frames | Likely role | Root-motion signal |",
    "|---|---:|---|---|",
]
role_words = {
    "Walking": "walk cycle / travel",
    "Start Walking": "walk entrance",
    "Stop Walking": "stop / settle",
    "Crying": "bridge emotion",
    "Sad Idle": "sad hold / breathing",
    "Idle": "neutral hold",
    "Thinking": "introspective beat",
    "Talking": "singing gesture base",
    "Greeting": "public appearance",
    "Arguing": "defiant lift",
    "Crazy Gesture": "defiant chorus accent",
    "Dismissing": "rejection / boundary",
    "Rejected": "rejection / emotional turn",
}
for item in report["summary"]["fbx_actions"]:
    name = item["file"].replace(".fbx", "")
    role = next((value for key, value in role_words.items() if key.lower() in name.lower()), "candidate performance clip")
    lines.append(f"| `{item['file']}` | `{item['frame_range']}` | {role} | `{item['likely_root_motion']}` |")

md_path = os.path.join(PRODUCTION, "ASSET_AUDIT.md")
with open(md_path, "w", encoding="utf-8") as handle:
    handle.write("\n".join(lines) + "\n")

print(json.dumps({"json": json_path, "markdown": md_path, "summary": report["summary"]}, ensure_ascii=False, indent=2))
