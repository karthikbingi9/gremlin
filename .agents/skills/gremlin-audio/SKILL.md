---
name: gremlin-audio
description: Direct a single expressive two-speaker performance, align Gremlin turns by energy, mix message pops and master mono AAC audio.
---

# Produce the conversation

Read story.json. Cast two contrasting natural American voices, for example a fast, increasingly exasperated questioner and a calm literal responder. Direct the emotional changes, breath, interruptions in thought and final deadpan pause. Generate the entire conversation as one expressive two-speaker take or use a continuous human recording. No robotic local TTS, concatenated line reads, narration, spoken names as role labels, music or effects. Save dialogue.wav. Listen for missing or swapped lines and rerecord if necessary. Keep opening silence under 0.3 seconds and leave a short reaction beat after the last line.

Set D to the episode directory. Start with speed S=1. Only for an overlong take, try the smallest helpful pitch-preserving increase up to 1.18, typically 1.05–1.18. Rerecord if still outside 48–62 seconds.

```sh
S=1
python scripts/audio.py "$D" "$S"
```

The script proposes cues.json with dynamic programming over 10 ms energy valleys. Review every onset against the sped recording with headphones and waveform. Energy alone cannot identify speakers. Correct times in seconds in cues.json, especially after breaths, backchannels and repeated speakers. Never evenly distribute timings. Rerunning without --mix replaces edits. Re-align after every change of take, script or speed.

```sh
python scripts/audio.py "$D" "$S" --mix
```

Copy the printed frame count to the integer frames field in story.json. The first turn appears at zero. Others round to the closest 30 fps frame. Listen to master.m4a for synchronized send, receive and photo pops, preserved vocal dynamics and clear consonants. Master to −15 LUFS integrated and ≤ −1.5 dBTP after encoding, 48 kHz mono AAC at nominal 160 kbps. If limiting is audible, fix the performance or source levels and repeat.
