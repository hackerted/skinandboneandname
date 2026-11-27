# Skin and Bone and Name — Asset Audit

- Blender: `5.2.2 LTS`
- Source directory: `/Users/terryjago/Downloads/skinandboneandname`
- GLB files: `2`
- FBX clips: `22`
- Reference images: `3`
- FBX bone counts found: `[41, 65]`

## Production findings

- The source GLBs are audited as character meshes/materials; the FBXs carry the animated armatures and actions.
- Every FBX is listed with its armature bone names, action range, curve count and Hips root-motion signal in `audit/asset_audit.json`.
- Retargeting must be tested against the GLB skeletons before any full-song NLA assembly; no compatibility is assumed from filenames alone.

## Animation inventory

| Source clip | Frames | Likely role | Root-motion signal |
|---|---:|---|---|
| `Crying.fbx` | `[1.0, 189.0]` | bridge emotion | `True` |
| `Dismissing Gesture.fbx` | `[1.0, 99.0]` | rejection / boundary | `True` |
| `Female Start Walking.fbx` | `[1.0, 57.0]` | walk cycle / travel | `True` |
| `Female Stop Walking.fbx` | `[1.0, 47.0]` | walk cycle / travel | `True` |
| `Idle.fbx` | `[1.0, 100.0]` | neutral hold | `True` |
| `Rejected.fbx` | `[1.0, 145.0]` | rejection / emotional turn | `True` |
| `Sad Idle.fbx` | `[1.0, 85.0]` | sad hold / breathing | `True` |
| `Standing Arguing.fbx` | `[1.0, 625.0]` | defiant lift | `True` |
| `Standing Greeting-2.fbx` | `[1.0, 154.0]` | public appearance | `True` |
| `Standing Greeting.fbx` | `[1.0, 154.0]` | public appearance | `True` |
| `Talking-2.fbx` | `[1.0, 156.0]` | singing gesture base | `True` |
| `Talking.fbx` | `[1.0, 179.0]` | singing gesture base | `True` |
| `Thinking.fbx` | `[1.0, 128.0]` | introspective beat | `True` |
| `Walking.fbx` | `[1.0, 30.0]` | walk cycle / travel | `True` |
| `blackdresssooahCrazy Gesture.fbx` | `[1.0, 151.0]` | defiant chorus accent | `True` |
| `blackdresssooahFemale Start Walking.fbx` | `[1.0, 57.0]` | walk cycle / travel | `True` |
| `blackdresssooahIdle.fbx` | `[1.0, 100.0]` | neutral hold | `True` |
| `blackdresssooahStanding Greeting.fbx` | `[1.0, 154.0]` | public appearance | `True` |
| `blackdresssooahStanding Idle.fbx` | `[1.0, 181.0]` | neutral hold | `True` |
| `blackdresssooahTalking.fbx` | `[1.0, 179.0]` | singing gesture base | `True` |
| `blackdresssooahThinking.fbx` | `[1.0, 128.0]` | introspective beat | `True` |
| `tedwalking.fbx` | `[1.0, 32.0]` | walk cycle / travel | `True` |
