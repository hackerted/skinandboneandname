# Skin and Bone and Name — Animation Improvement Plan v2

## Immediate fixes applied to the blockout

- The long section strips were split into short acting beats instead of repeating one gesture for an entire verse.
- The black costume entrance is delayed 15 frames past the cut cue so the walk action is already in a valid pose.
- NLA strips begin several frames into the source action to avoid bind-pose flashes at section boundaries.
- White and black actions stay on their matching rest-pose rigs; no unsafe white-to-black action transfer is used.

## Body-performance schedule

| Song area | Body beats |
|---|---|
| Intro | Sad Idle, breathing hold, eyes down then camera. |
| Verse 1 | Thinking → Talking → Sad Idle; mirror hesitation and controlled public face. |
| Pre-chorus 1 | Talking-2 → Dismissing boundary gesture. |
| Chorus 1 | Greeting → defiant gesture → Talking close-up. |
| Post-chorus 1 | Sad Idle → Thinking; image begins to fall away. |
| Verse 2 | Black walking entrance → greeting fans → talking → thinking. |
| Pre-chorus 2 | Thinking → intimate talking, direct eyeline. |
| Chorus 2 | Defiant gesture → talking; move away from the press stage. |
| Bridge | Crying → sad hold → crying return; no collapse or theatrical flailing. |
| Lift | Defiant choice → talking walk toward camera. |
| Final chorus | Talking → greeting → steady idle; public and private self coexist. |
| Outro | Quiet idle, breath, direct look, fade. |

## True lipsync production pass

The next animation pass should author visemes because the source assets do not contain facial controls. The body performance remains usable while the facial layer is built.

### Viseme set

- `viseme_A` — open vowel / Korean ㅏ family.
- `viseme_E` — open-mid vowel / ㅔ/ㅐ family.
- `viseme_I` — narrow smile vowel / ㅣ family.
- `viseme_O` — rounded vowel / ㅗ/ㅓ family.
- `viseme_U` — rounded narrow vowel / ㅜ family.
- `viseme_MBP` — closed lips for m/b/p and phrase closures.

Add jaw, smile/frown, blink and brow controls only after the base visemes deform cleanly.

### Timing method

1. Use the original 48 kHz MP3 as the master audio.
2. Place phrase markers from the supplied lyrics, starting with the repeated hook `이름으로 불러줘` and `I am skin and bone and name`.
3. Mark consonant closures and vowel nuclei, not every phoneme; the face should read naturally at music-video shot scale.
4. Offset blinks and eye-line changes from the mouth by 2–6 frames so the face does not look mechanically synchronized.
5. Keep body action and face action on separate NLA layers and bake only after close-up review.

## Representative shot pass before full song

Render these first:

1. White spotlight close-up — hook phrase and first discomfort.
2. Dressing-room mirror — thinking + first English line.
3. Costume-switch shot — white exit, black entrance, no T-pose.
4. Black fan-lantern close-up — `이름으로 불러줘` with restrained smile.
5. Kitchen/fridge close-up — coffee, photos, quiet private memory.
6. Crying bridge — one tear, lowered shoulders, direct recovery.
7. Lift walk — black dress, warming light, confident approach.
8. Outro — rain street, direct look, title fade.

The current production blockout should not be called final until these shots pass framing, body transition, facial deformation and material QA.
