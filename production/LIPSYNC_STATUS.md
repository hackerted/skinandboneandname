# Lip-sync status and safe plan

## Audit result

The supplied Soo-ah meshes currently have:

- 0 shape keys on the white mesh.
- 0 shape keys on the black mesh.
- 0 jaw, eye, eyelid, brow, lip or tongue bones.
- 34 body vertex groups used by the imported armature deformation.

The supplied FBX clips are body-performance clips only. They do not contain facial animation.

## What can be done safely now

- Use the existing Talking, Talking-2, Thinking, Greeting, Sad Idle and Crying clips as body/acting performances.
- Add shot-specific head direction, shoulder release, breath holds and hand emphasis.
- Place lyric phrase markers against the original MP3 and drive a future viseme action from those markers.
- Keep the Three.js preview clip mixer for body animation, but do not present it as true lip-sync.

## True lipsync pass

1. Duplicate the white and black head meshes into a facial-authoring collection; never alter the Basis topology.
2. Isolate the mouth and eyelid regions and verify the neutral face at frame 1.
3. Author a restrained six-key viseme set on each costume mesh: `viseme_A`, `viseme_E`, `viseme_I`, `viseme_O`, `viseme_U`, `viseme_MBP`.
4. Add `jawOpen`, `mouthSmile`, `mouthFrown`, `eyeBlinkLeft`, `eyeBlinkRight` and two brow controls only if the topology supports clean deformation.
5. Use corrective tests for jaw-open plus smile/frown combinations before any performance bake.
6. Create one viseme action per character, then bake it against phrase-level timing from the MP3 and lyrics. Keep the body action on a separate NLA layer.
7. Review Korean and English phrase close-ups at 960 × 540 before the full render.

## Quality gate

Do not proceed to full-song lipsync until a close-up test proves that the mouth opens, closes and rounds without teeth/skin collapse, eyelid penetration or visible texture swimming. If the head topology cannot support those keys, the correct fallback is expressive body acting plus lyric typography—not a broken mouth rig.
