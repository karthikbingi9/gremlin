# Gremlin

Repository skills for private, original two-person chat comedy over procedural voxel parkour.

Open the repository in a skill-aware agent and invoke **$gremlin-shorts** with a batch size. For example, “Use $gremlin-shorts to produce 5 finished Shorts and return each MP4 with its upload copy.” For a manual start, read [the production workflow](.agents/skills/gremlin-shorts/SKILL.md). Each stage can also run independently.

| Skill | Responsibility |
| --- | --- |
| [gremlin-story](.agents/skills/gremlin-story/SKILL.md) | Original scripts, photo direction, titles and batch validation |
| [gremlin-audio](.agents/skills/gremlin-audio/SKILL.md) | Directed dialogue, energy alignment, pops and mastering |
| [gremlin-render](.agents/skills/gremlin-render/SKILL.md) | Procedural 3D course, timed chat and MP4 encoding |
| [gremlin-qa](.agents/skills/gremlin-qa/SKILL.md) | Encoded file measurements, inspection and private delivery |

## Runtime

Use Python 3.10+, NumPy, Pillow 10+ with color FreeType and RAQM, fontconfig with Inter Regular and Noto Color Emoji, Blender 4.3 with Cycles, FFmpeg 5.1+ with libx264 and AAC, and ffprobe. Run from the repository root.

```sh
python -m pip install numpy 'Pillow>=10'
python -m unittest discover -s tests
```

The agent needs access to original image generation and continuous two-speaker audio generation or recorded performances. The scripts process those assets locally. No hosted generation service, credentials, fonts, reference clips or publishing clients are bundled. A full-resolution Cycles sequence can take hours on CPU. Check disk space with a few frames before committing to a batch.

## Private work

Keep scripts for individual episodes, generated media, and QA reports under the ignored directory `private/<batch>/<episode>/`. Never stage that directory. This repository contains reusable code and instructions only.
