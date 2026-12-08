# Narration guide: The Eraser War Shorts

## Human voice (default from Episode 3)
The creator records the narration themselves: a deep, slow, warm storyteller voice. AI voices sounded too artificial.

Each day's files:
| File | Use |
|---|---|
| `eraser-war-epNN-short.mp4` | Finished Short with music, no voice (backup upload) |
| `eraser-war-epNN-short-voice.mp4` | Same video with the music lowered: the bed for the narration |
| `eraser-war-epNN-short.script.txt` | Numbered lines to read, with their times |
| `eraser-war-epNN-short.narration.json` | The same lines with start times, for the mixing tool |

**Recording (phone, about 1 minute):** quiet soft room, phone 15–20 cm away and a little to the side; slow, low, warm, like a late-night story; **2 seconds of silence after every line**; one take of the whole script (a mistake means recording the whole script again).

**Mixing:** `python3 tools/mix-recording.py <recording> <narration.json> <...-short-voice.mp4> <...-short-narrated.mp4> [--deeper 1]`
It finds each line on the silences, cleans the voice (rumble, noise, sibilance), adds warmth, gentle compression and a small room echo, places every line at its time (a long line pushes the next one later; it is sped up at most 1.1x, pitch kept), ducks the music under the voice, and normalises to -14 LUFS with peaks below -1 dB. `--deeper 1` lowers the pitch by one semitone if the voice should sound deeper.

**Writing scripts for a human reader:** people read slower than TTS, about 2 words a second. Keep it to about 50–55 words for a 27–30 s Short, at most about 6 words when lines are under 2 s apart, a hook first, "..." for dramatic pauses, and a last line that runs into the first.

## Automatic AI voice (fallback only)
Kokoro text-to-speech via `tools/narrate.py`, used only if the creator asks for it. The creator found it too artificial.

## Doing your own narration instead

Each Short comes as three files:

| File | Use it for |
|---|---|
| `eraser-war-epNN-short.mp4` | Uploading **without** narration (full music, -14 LUFS) |
| `eraser-war-epNN-short-voice.mp4` | Uploading **with** your narration: music turned down so your voice sits on top |
| `eraser-war-epNN-short.beats.txt` | What happens at each second, to paste into ChatGPT |

## Steps

1. Open the episode's `.beats.txt` and copy all of it.
2. Paste it into ChatGPT after the prompt below.
3. Make the voice (ChatGPT voice, or any text-to-speech app), or record it yourself.
4. In CapCut/InShot/YouTube editor: put the voice on top of **`-voice.mp4`** and line each line up with its timestamp.
5. Keep the last line short and make it run into the first line, so the loop feels endless.

## Prompt to paste into ChatGPT

```
Write a voiceover for a 30-second looping YouTube Short called "The Eraser War":
a pencil-sketch stick-figure fight on a school notebook page. Scratch (the scrappy hero)
fights Smudge (smug, cowardly), and the artist's giant hand with an eraser keeps interfering.

Rules:
- About 60–70 words in total. Short punchy lines, funny, plain English, for a 13–30 year old audience.
- One line per beat below. Start each line with its timestamp, e.g. "0:03 — ...".
- The FIRST line must hook in under 2 seconds (a question or a bold claim).
- The LAST line must lead straight back into the first line, so the video loops seamlessly.
- Don't just repeat the on-screen captions; add jokes and attitude.
- Narrator voice: a dramatic sports commentator who takes doodle fights far too seriously.

Here are the story beats with timestamps:
<paste the .beats.txt here>
```

## Tips that make Shorts loop and get watched to the end

- **First 1 second:** the hook line plus the first punch. Don't start with "Hi guys".
- **Don't explain the ending.** The redraw at the end *is* the loop. A line like "...and it starts again" right before the cut makes people rewatch.
- **Leave gaps on the big sounds** (POW, KLANG, SNIKT) so they land.
- **Captions:** the video already shows short captions at the top. Turn off extra auto-captions if they cover the fight.
- **Upload title idea:** `My doodles started a war ✏️ #shorts`. Put the hook in the title.
