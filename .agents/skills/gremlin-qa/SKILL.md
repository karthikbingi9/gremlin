---
name: gremlin-qa
description: Check final Gremlin MP4 timing, codecs, loudness, motion, visual quality and dialogue sync, then deliver private files with upload metadata and APPROVED or REVIEW status.
---

# Verify every encoded file

Run `python scripts/qa.py "$B"/*/short.mp4` with B set to the private batch directory. Check file count independently against the requested 5 or 10. For one repair, pass just its MP4 path. Inspect each adjacent short.qa/report.json and its frame PNGs. A tool error, missing file or failed test blocks approval. Never use a stale report.

- Require 1080×1920, H.264 yuv420p MP4, all presentation timestamps at 30 fps CFR, matching audio and video, 48–62 seconds target. Outside 45–65 seconds is a hard failure. Repair out-of-target durations.
- Require mono AAC 48 kHz nominal 160 kbps. Flag measured average bitrate outside ±5% for investigation. Measure decoded integrated loudness at −15.0 LUFS with ±0.2 LU tolerance. Enforce ≤ −1.5 dBTP, stricter than the −1.0 dBTP outer limit. Check for clipping by ear too.
- Inspect frame zero, early frames, spread samples, group changes, photo reveal and final line at phone size and full resolution. Check text wrapping, emoji, margins, tails, photo realism, contrast, panel height, continuous motion and absence of extra UI. Watch through once muted to verify the story and punchline.
- Listen through the final MP4. Verify both roles, natural delivery, every bubble against the spoken turn and each corresponding pop. Check that the last line finishes cleanly. Compare across episodes for repeats.

Fix failures and rerun checks on the new encode. Mark APPROVED only after all automated and manual checks pass. Mark unresolved items REVIEW with a specific reason. Identify missing or unplayable outputs as incomplete. Never claim the batch finished while episodes are missing.

Return every finished MP4 directly in private chat as an individual attachment or downloadable file link. For each, include its status, Primary Title, Alternate Title 1, Alternate Title 2 and Description. Paste one sentence followed by exactly five relevant hashtags. Use the episode's validated copy. Never publish or schedule.
