---
name: gremlin-render
description: Render a seeded first-person voxel course and composite a compact opaque dark iMessage panel over it using reviewed dialogue cues.
---

# Build two layers

Set D to the private episode folder with story.json including frames, photo.jpg, reviewed cues.json and master.m4a. Start with two test frames. Inspect framing and adjust scenery for the planned look. Then render all frames, including the first, and encode.

```sh
blender -b --python-exit-code 1 -P scripts/world.py -f 1,15 -- "$D"
blender -b --python-exit-code 1 -P scripts/world.py -a -- "$D"
python scripts/render.py "$D"
```

The output is short.mp4. Use a fresh world directory if the course changes. For an interrupted render, resume with Blender -s followed by the first missing frame before -a. Retain the seed and inputs until approval.

1. Fill the 1080×1920 frame with continuously animated original 3D first-person parkour. Use directional lighting, shadows, distance fog, lanterns, bridges and reachable voxel platforms. Maintain smooth ballistic jumps and forward motion. Check landings and sightlines. No game assets, HUD or crosshair.
2. Add only the floating chat panel. Opaque square black #000000, x 97, width 886, variable height, bottom strictly above y 1400. Group zero starts at y 222 with a 160 px dark header, circular avatar, name, blue back arrow and video icon. Later groups omit the header and start at y 338 with a photo or 454 for text. Show the first message and any opening photo fully on frame zero. Subsequent bubbles slide in over four frames with ease-out.

Use 558×558 rounded photos. Incoming left #262628, outgoing right #1389FF. White Inter Regular 400 at 42 px with 48 px line height and color emoji. Bubble radius 34, padding 25 horizontal and 12 vertical, width up to 605, outer margin 33, consecutive gap 8, speaker change 14. Curve the tail only on the last visible bubble of each speaker run. Shorten crowded lines and regenerate audio if dialogue changes.

No phone frame, borders, outer shadows, rounded panel corners, extra subtitles, watermarks, logos, intro, outro or black opening. Verify 30 fps CFR H.264 yuv420p and copied AAC with gremlin-qa.
