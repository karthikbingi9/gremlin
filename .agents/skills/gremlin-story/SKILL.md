---
name: gremlin-story
description: Write and validate original Gremlin chat comedies, shot prompts and YouTube copy for a five or ten episode batch. Use before voice or image production.
---

# Write for a phone screen

Aim at English speakers aged 16–30. Start with the punchline, plant an innocent clue, then open on a ridiculous question or the photographic evidence in seconds 0–3. Give the two characters conflicting explanations. Escalate through concrete discoveries. End on one sharp reply that changes what the clue meant. No reaction after it. Make the story work on mute.

Give each episode a fresh premise, two unused names, different relationship and different comic mechanism. Compare with available earlier episodes. Avoid remaking reference plots. Try a neighbor, sibling, ex, buyer, gaming friend, roommate, coworker, date, coach or cousin. Use natural American phrasing and punctuation, 28–42 short turns, 160–210 spoken words. Read aloud and trim awkward lines.

Write UTF-8 story.json in each episode directory. This fragment shows the fields. Expand messages and supply unique copy before validation.

```json
{
  "contact":"June", "sender":"Cal", "relationship":"bandmates",
  "premise":"The drummer has hired a substitute for rehearsal.",
  "biome":"frost peaks", "seed":8741, "look":"ice shelf at dawn",
  "messages":[
    {"side":"in","text":"Why is there a metronome in my chair?","photo":true},
    {"side":"out","text":"It showed up on time."}
  ],
  "titles":["Who Replaced the Drummer?","He Was Late Once","Rehearsal Got Personal"],
  "description":"A drummer arrives to find someone else keeping time.",
  "tags":["#Shorts","#BandLife","#TextComedy","#Drums","#ChatStory"]
}
```

Incoming is contact, outgoing is sender. Each message is one spoken turn. Optionally set spoken for pronunciation, amounts or silent emoji. Mark exactly one message with photo true. Default to the first turn as in the five references. For a later reveal, attach it to the revealing turn. Generate photo.jpg as a new realistic amateur phone snapshot of that evidence, square-safe, slightly off-center, natural available light, no text overlays, logos, watermarks or studio finish. Verify the prop matches the joke.

Select emerald canyon, cherry blossom, frost peaks, lava ruins, golden mesa or sky islands. Use distinct biomes for five. For ten cover all six and design four distinct variations, setting "variant" to 1 on the second use of each repeated biome. The default is 0. This changes the palette, tree density and bridge spacing. Use unique seeds and look descriptions throughout. Run `python scripts/batch.py "$B" 5` or replace 5 with 10. Manually check originality, sentence count, copy quality and visual variety.
