import json
import os
import sys

import bpy

sys.path.insert(0, "/Users/terryjago/.agents/skills/blender-asset-qa/scripts")
import qa_check

scene = bpy.context.scene
out = {}
common = ["SM_Stage_Floor", "SM_Stage_Backdrop", "SM_Stage_PosterFrame_0", "SM_Stage_PosterFrame_1", "SM_Stage_PosterFrame_2"]
for frame, character in [(1, "SK_SooAh_White"), (4096, "SK_SooAh_Black")]:
    scene.frame_set(frame)
    out[str(frame)] = qa_check.run(objects=[character] + common, profile="render", no_modifiers=True, max_tris=300000)

path = "/Users/terryjago/Downloads/skinandboneandname/production/audit/production_qa.json"
with open(path, "w", encoding="utf-8") as handle:
    json.dump(out, handle, ensure_ascii=False, indent=2)
print(json.dumps({"path": path, "pass": {frame: result.get("pass") for frame, result in out.items()}, "warnings": {frame: result.get("warnings", []) for frame, result in out.items()}}, ensure_ascii=False, indent=2))
