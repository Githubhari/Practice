# Narration guide: The Eraser War Shorts

## Automatic storytelling voice (default)
Every episode now gets a voiced, storytelling narration: **`eraser-war-epNN-short-narrated.mp4`** is ready to upload as is.

- Script: `videos/shorts/eraser-war-epNN-short.narration.json` (a list of `{"t": seconds, "text": "..."}` lines).
- Voice: Kokoro text-to-speech (Apache-2.0, fine for monetized videos), default `bm_george` (British male storyteller). Other voices: `am_michael` (US male), `bm_fable` (British male, lighter), `af_heart` (US female). Hear them in `videos/shorts/voice-samples.mp3`.
- Setup once per machine: `tools/get-voice-models.sh`. Then: `python3 tools/narrate.py <narration.json> <...-short-voice.mp4> <...-short-narrated.mp4> [--voice bm_george]`.
- Writing rules: about 50–60 words for a 30 s Short (the voice speaks about 2.7 words a second), one line per story beat, short sentences, a hook first, a twist line slowed with "...", and a last line that runs straight into the first so the loop never ends. Lines never overlap; a long line is sped up at most 1.12x and pushes the next one later, so if the tool prints "late" or "CUT", shorten the text.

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
