# Skin and Bone and Name — Proper Music Video Plan v1

## Current truth

The first blockout is a technical starting point, not a final music video. It now has the original audio, two rigged Soo-ah costume sources, a 30 fps timeline, named collections, cameras, environment blockouts and a working non-T-pose costume entrance. The first preview exposed the right next work: the environments need shot-level visibility/culling and the cameras need to be composed around Soo-ah rather than the set walls.

## Core story

Soo-ah is not a fallen angel and not a poster. The pressure comes from the public image, cameras, gossip and the demand that she remain flawless. The fans who truly love her are shown as people who give care, space and a name—not as an anonymous crowd attacking her. Ted is a quiet private-memory thread inside the kitchen/candle imagery, never the lead character.

White dress = public idol image.

Black dress = private identity, independence and chosen survival.

The costume change is a controlled cut at the Verse 2 entrance. The black rig becomes visible 15 frames after the cue so its walk action is already in a valid pose; no T-pose is allowed on the cut.

## Music structure

The source MP3 is 356.20 s at 48 kHz stereo. Machine analysis finds a first strong musical entry around 12.96 s, an approximately 76.5 BPM pulse after the intro, major energy candidates around 60–76 s, 110–136 s, 201–247 s, 260–330 s and a final drop from roughly 330 s to the 356.20 s fade.

These times are the first assembly map. The next pass must listen against the lyrics and move the markers to the vocal entrances before final rendering.

## Shot plan

The final video should use 4–8 second shots, with longer holds only for emotional close-ups. A section may reuse an environment, but it must change camera purpose, performance action or lighting state.

| Cue | Time band | World | Performance | Camera purpose |
|---|---:|---|---|---|
| S01 | 00:00–00:13 | Spotlight stage | Sad Idle, breathing hold | Slow push; white Soo-ah isolated. |
| S02 | 00:13–00:25 | Dressing room | Thinking | Mirror close-up; public/private split. |
| S03 | 00:25–00:42 | Dressing room | Talking | Makeup, eyes and reflection inserts. |
| S04 | 00:42–01:00 | Dressing room/window | Sad Idle | Rain window; hold on discomfort. |
| S05 | 01:00–01:16 | Backstage corridor | Talking-2 then boundary gesture | Camera follows her past empty poster frames. |
| S06 | 01:16–01:30 | Stage | Greeting | First chorus reach toward audience. |
| S07 | 01:30–01:40 | Stage | Standing Arguing | Controlled defiance; no dance-video exaggeration. |
| S08 | 01:40–01:50 | Stage | Talking | Close-up, face sharp, flashes fall silent. |
| S09 | 01:50–02:08 | Empty stage / rain threshold | Sad Idle then Thinking | Post-chorus fragments; poster image loses power. |
| S10 | 02:08–02:31 | Rainy street / park | Black Start Walking | Costume cut; black Soo-ah walks toward lanterns. |
| S11 | 02:31–02:53 | Fan autograph line | Black Greeting | Fans wait in the distance, signs and lanterns, no mob. |
| S12 | 02:53–03:07 | Fan line / street | Black Talking | One fan offers a sign; Soo-ah chooses to face the camera. |
| S13 | 03:07–03:21 | Kitchen | Black Thinking | Coffee on counter, candle and fridge photos. |
| S14 | 03:21–03:47 | Kitchen / staircase | Black Talking then Thinking | Slippers, shoes on stairs, warm window, quiet companionship. |
| S15 | 03:47–04:07 | Rain street | Black defiant gesture | Move away from stage; camera tracks, no crowd spectacle. |
| S16 | 04:07–04:20 | Rain street | Black Talking | Second post-chorus; lanterns stay small and human. |
| S17 | 04:20–04:40 | Staircase / rain reflection | Crying | Close, restrained tears and reflections. |
| S18 | 04:40–04:50 | Rain street | Sad Idle | “Same heart, same name” hold; no collapse. |
| S19 | 04:50–05:00 | Rain street | Crying return | Walk through the reflection, then look up. |
| S20 | 05:00–05:15 | Open street | Defiant gesture | Lift begins; environment warms. |
| S21 | 05:15–05:30 | Open street | Talking | Soo-ah walks toward camera by choice. |
| S22 | 05:30–05:40 | Stage + everyday intercut | Talking / Greeting | Public and private images coexist. |
| S23 | 05:40–05:51 | Final street | Standing Idle | Coffee, fridge memory, rain, direct look. |
| S24 | 05:51–05:56.20 | Final street / title | Stillness and breath | “Call me by my name”; fade to title. |

## Animation plan

- Use the matching white FBX clips on the white rig and the matching black FBX clips on the black rig; do not transfer actions across the two rest poses without a retarget test.
- Build each shot from a short action beat, not one 30–65 second strip. Use Thinking, Talking, Sad Idle, Greeting, Dismissing, Walking, Stop, Defiant and Crying in the sequence above.
- Keep root motion separate from acting: bake the clip into a reusable action, then animate the character root through the world with measured travel distances.
- Use 8–12 frame pose-safe offsets at clip changes. The blockout currently uses an 8-frame action lead and a 15-frame costume visibility delay to prevent bind-pose flashes.
- Add breathing, head direction, eye-line and hand offsets after the body blocking passes; do not add random dance motion.
- Validate feet at every walk/stop transition and test Crying at both the bridge start and the return.

## Environment plan

1. Stage: black floor, white spotlight, poster frames, camera flashes and empty audience space.
2. Dressing room: mirror, makeup surface, bulb row and a rain window.
3. Backstage corridor: empty posters, practical strips and a route out of the public image.
4. Rain street / park edge: wet ground, lanterns, handwritten fan signs and distant silhouettes waiting for autographs.
5. Kitchen: coffee counter, candle, fridge photo wall and a warm practical.
6. Staircase: shoes/slippers, warm window, small domestic soundless details.
7. Final street: reflective rain, a peaceful hold, title fade.

Each set must be isolated from the active shot by collection visibility or separate scene/view-layer control. No wall, counter or staircase may cross in front of Soo-ah's face or body.

## Production passes

### Pass 1 — technical blockout

- Finish environment culling and camera composition.
- Render the 24 representative shots at 960 × 540.
- QA white/black mesh, materials, weights, floor contact and no T-poses.

### Pass 2 — performance

- Replace long holds with the shot-specific action schedule.
- Add pose-safe transitions, foot locks and controlled head/hand acting.
- Add the costume switch, lantern reaction and fan autograph blocking.

### Pass 3 — cinematic look

- Cool whites/blues in the public sections.
- Warm amber practicals in the kitchen and memory sections.
- Restrained rain, reflections and camera flashes.
- DOF only after face focus is checked per shot.

### Pass 4 — audio lock and delivery

- Confirm lyric entrances against the original MP3.
- Render a preview MP4 from PNG frames.
- Contact-sheet review and correction pass.
- Final 1920 × 1080 H.264 MP4 with the untouched original song track.

## Current deliverables

- `ASSET_AUDIT.md`
- `audit/asset_audit.json`
- `audit/rig_compatibility.json`
- `AUDIO_ANALYSIS.md`
- `PRODUCTION_BRIEF.md`
- `SkinAndBoneAndName_production.blend`
- `scripts/asset_audit.py`
- `scripts/rig_compatibility.py`
- `scripts/build_production_blockout.py`
