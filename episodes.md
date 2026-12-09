# The Eraser War — episode log

> **Retired on 9 Dec 2026.** The daily format is now the stick-man series: see `stick-series.md`. This file is kept as the log of the Eraser War episodes.

One 40-second pencil-sketch video per day, uploaded by the creator at 6:30 PM IST.
Topic is always **The Eraser War**: notebook doodles fighting, and an artist's eraser/pencil interfering.
Mix of **continuing** episodes (pick up from the last one) and **standalone** episodes (a fresh fight on a new page, possibly new doodles), roughly alternating, never three standalones in a row.

## How an episode is made
- Engine and Episode 1 script: `eraser-war.html`. Each new episode is a copy at `episodes/epNN.html` with a new script section (title card says `Episode NN · Page <n>`; end card teases the next one).
- Render: `node tools/render-video.js /abs/path/episodes/epNN.html /abs/path/videos/eraser-war-epNN.mp4` (exactly 40.0 s, 1920×1080, 30 fps; the script pads the timeline to 40 s with the end card).
- Music: the render step also composes original BGM and sound effects with `tools/make-bgm.py` (pure numpy synthesis, no samples, so no copyright issues) and muxes them in at -14 LUFS. The melody is seeded by the episode number, so every episode gets its own tune. Structure: bells over the title card, playful section, tense minor section from the first eraser appearance, triumphant section from the first SHING/YES, bells over the end card.
- Sound effects follow the engine's cues automatically: red fx text = punch thump, KLANG/TINK/KRAK = metal clang, SHING/SNIKT = blade shimmer, other fx = pop, eraser scrubs = rubbing, pencil drawing = graphite scratch. New props should reuse `fx(...)` and the `kind:'scrub'`/`kind:'pencil'` parts so they get sound.

## Shorts (the main daily format)
- Daily episodes are **vertical 9:16 looping Shorts** (1080×1920, about 28–35 s). Template: `shorts/ep01.html` (`<html data-format="vertical">`, `LOOP=true`, `TAG`, `ONRESET`).
- Hook in the first second: open mid-action with the first caption fully visible (no title card). End by putting both doodles back in exactly the opening pose (for example the artist redraws them) so the last frame flows into the first.
- Keep the action in the middle; YouTube's buttons cover the right edge and the bottom ~25%.
- Render: `node tools/render-video.js /abs/path/shorts/epNN.html /abs/path/videos/shorts/eraser-war-epNN-short.mp4`. This writes `-short.mp4` (full mix, -14 LUFS), `-short-voice.mp4` (music lowered for narration), `.beats.txt` (timestamped beats for writing narration in ChatGPT, see narration-guide.md) and `.cues.json`. Loop mode fits the tempo to whole bars and wraps the audio tails, so the music loops seamlessly too.
- Narration: a **human** storyteller voice recorded by the creator (see narration-guide.md). Each day write `eraser-war-epNN-short.narration.json` plus `eraser-war-epNN-short.script.txt` for recording (about 2 words a second). When the recording arrives, `tools/mix-recording.py` makes `-short-narrated.mp4`.
- The horizontal 16:9 version (`eraser-war.html`) is kept for longer compilations.

## Cast
- **Scratch**: left side, angry eyebrows, the scrappy hero. Learned he can draw his own arms and weapons.
- **Smudge**: right side, smug, cowardly when losing. Draws shields.
- **The Artist**: only a giant hand with a pink-and-blue eraser (and sometimes a big yellow pencil). Always gets the last word.

## Episodes
| # | Type | Page | Story |
|---|------|------|-------|
| 1 | continuing (pilot); Short version loops by having the artist redraw both doodles | 47 | Scratch and Smudge get drawn and fight. The artist erases Scratch's arm; Scratch draws a new arm and a sword, Smudge draws a shield. Scratch cuts the eraser in half; the half lands on Smudge and erases him. Scratch wins, then the artist erases Scratch too. Page turns. |
| 2 | standalone | 12 | "Detention": mid-fight in class, the teacher's red pen draws a red-ink DETENTION cage around Scratch and Smudge; Smudge snitches, Scratch gets bonked, and the artist's eraser can't rub out red ink. (Made by the 7 Dec scheduled run; its source file was lost because that session couldn't push. Only the delivered video exists.) |
| 3 | continuing | 47 | "The Door": round 1,000 of the fight; the eraser forces a truce. Scratch draws a door and they both walk out of the story; the artist erases the door, but a door draws itself from the inside and they come back. "Best friends forever" lasts two seconds; Smudge punches, Scratch punches back, and they end in the opening pose (round 1,001), so it loops. |
| 4 | standalone | 88 | "Tic-Tac-Toe": mid-fight, the bored artist draws a tic-tac-toe grid between them, winner keeps the page. Scratch takes the middle and sets a trap; Smudge takes two turns in a row and claims the win; the eraser rubs out his cheat. Scratch wins on the diagonal and his winning line overshoots the grid and bonks Smudge. The artist wipes the board ("Best of three?") and round two starts in the opening pose, so it loops. |
