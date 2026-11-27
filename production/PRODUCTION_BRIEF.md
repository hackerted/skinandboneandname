# Skin and Bone and Name — Blender Production Brief

## Direction

This is a cinematic Korean-drama / K-pop music video about Soo-ah refusing the perfect public image imposed on her. The scandal pressure is represented by cameras, mirrors, flashes, posters and empty spaces; the fans who truly care are represented by distance, lanterns, signs and quiet support. Ted remains a private memory and source of warmth, never the central subject or a second protagonist.

## Technical target

- Primary environment: Blender 5.2.2 LTS.
- Delivery: 1920 × 1080, 16:9, 30 fps, H.264 MP4 with the original MP3.
- Preview render: EEVEE at 960 × 540; final render settings are raised only after representative shots pass.
- Character source: the supplied FBX rigs, not the static GLBs, because the GLBs contain no armatures.
- Character rigs: all 21 Soo-ah FBX files share an identical 41-bone `mixamorig` skeleton; `tedwalking.fbx` is isolated as a 65-bone reference asset.
- Costume system: two matching 41-bone Soo-ah rigs, white public persona and black private identity, aligned to one measured floor pivot and switched only at designed cuts or reflection moments.

## Active Blender skills

1. `blender-director` — production orchestration and scene ownership.
2. `blender-core` — Blender 5.2.2 API, units, collections and verification.
3. `blender-animation` — action library, NLA, retiming, baking and transitions.
4. `blender-asset-qa` — mesh, material, weights and deformation review.
5. `blender-lighting-lookdev` — cool public lighting to warm self-owned lighting.
6. `blender-rendering` — preview/final render and H.264 delivery.
7. `blender-export-pipelines` — final MP4 and optional GLB/FBX exports.

## Pipeline gates

- [x] Source inventory and Blender import audit.
- [x] Audio metadata and machine energy/tempo analysis.
- [ ] White and black rig compatibility pose test.
- [ ] Animation library cleanup and root-motion decision per clip.
- [ ] Dressing room / mirror blockout.
- [ ] Stage / rain street / kitchen / staircase environments.
- [ ] Camera and lighting representative-shot test.
- [ ] Contact sheet review.
- [ ] Full-song assembly with original MP3.
- [ ] Preview MP4.
- [ ] Final MP4 and delivery verification.

## Non-negotiable quality rules

- Never show a T-pose, detached mesh, visible skeleton or missing material.
- Never use the white or black static GLB as the final animated character when the matched FBX rig is available.
- Preserve Soo-ah's face, hair, proportions and dress materials across every environment.
- Do not stretch clips to fill time; loop only compatible holds and transition by matching pose/root.
- Keep faces unobstructed in every shot and use depth of field only after focus is verified.
