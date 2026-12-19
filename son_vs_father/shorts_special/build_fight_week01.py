"""Weekly 15-second fight Short #1: DEVANSH vs THE MOUNTAIN BEAST.
3 Gemini clips (best ~5 s of each) -> 15 s. Builds fight_week01.md with copy-paste prompts and a filter check."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "episodes"))
from build_origin import STYLE, AVOID, BANNED, C  # noqa: E402

STYLE = STYLE.replace("8 seconds.", "8 seconds, Hollywood blockbuster camera work, epic scale.")
DEV = C["DEV"]
BEAST = ("The mountain beast: a colossal creature as tall as a hill, made of black stone and moss with glowing purple cracks "
         "across its body, two glowing purple eyes, huge horns, long stone arms; trees and rocks fall from its shoulders when it moves.")
PLACE = ("Place: a wide green valley between tall rocky hills at golden dusk, storm clouds gathering, a high stone cliff in front, "
         "the distant towers of Rudrapura far behind.")
LIPS = ("Lip-sync: Devansh speaks ONLY this one line, slowly and clearly, mouth moving exactly with the words; "
        "silent before and after the line.")

SHOTS = [
    ("The beast rises", "0–5 s", "A slow 360-degree orbit around Devansh, then tilt up to the beast.",
     "Devansh stands alone on the cliff edge. Behind the hills, the **mountain beast rises**, taller than the hills, and roars. "
     "The camera **circles all the way around him** while lightning crackles along his sword and his blue sash whips in the wind. "
     "He looks up at it, unafraid, and smirks.",
     ("DEVANSH", "You picked the wrong kingdom.", "calm, a small smirk"),
     "A deep earth-shaking roar, rocks falling, wind, crackling lightning.", [DEV, BEAST],
     "Devansh stands alone on the edge of a high stone cliff at golden dusk. Behind the hills in front of him, the colossal mountain "
     "beast slowly rises, taller than the hills, rocks and trees falling from its shoulders, and roars. The camera makes a slow, "
     "smooth 360-degree orbit around Devansh while blue-white lightning crackles along his sword and his blue sash whips in the "
     "wind. He looks up at the beast, unafraid, and speaks with a small smirk."),
    ("He flies", "5–10 s", "Low angle launch, then a fast tracking shot flying beside him.",
     "He bends his knees and **launches into the sky** in a streak of blue lightning; the cliff cracks under his feet. "
     "The camera **flies beside him** as he rockets up toward the beast's face. The beast swings a giant stone arm; "
     "he **spins past it in the air**. Slow motion: he pulls back his right fist and it fills with blinding lightning.",
     None, "A thunder crack on take-off, rushing wind, a huge stone arm whooshing past, electricity building.", [DEV, BEAST],
     "Devansh bends his knees and launches into the sky in a streak of blue-white lightning, the stone cliff cracking under his feet. "
     "The camera flies alongside him as he rockets upward toward the colossal mountain beast's face. The beast swings a giant stone "
     "arm at him; he spins past it in mid-air. In slow motion he pulls back his right fist, which fills with blinding blue-white lightning."),
    ("The punch", "10–15 s", "Slow motion on the impact, then a huge wide shot.",
     "He **punches the beast in the chest**: a white flash and a giant ring of lightning shockwave. The beast is **blasted backwards "
     "through two hills**, which **shatter into rocks and dust**. Wide shot: Devansh hovers in the air, lightning fading from his fist, "
     "the dust rolling across the valley below him.",
     None, "A deafening impact boom, thunder, hills cracking and crashing down, then wind and silence.", [DEV, BEAST],
     "In slow motion Devansh punches the colossal mountain beast in the chest with his lightning-filled fist; a blinding white flash and "
     "a giant ring of blue-white shockwave burst outward. The beast is blasted backwards across the valley, smashing through two rocky "
     "hills which shatter into huge rocks and clouds of dust. Wide shot: Devansh hovers calmly in the air above the valley, lightning "
     "fading from his fist, dust rolling below him. The beast lies far away in the rubble, defeated."),
]


def prompt(s):
    title, sec, cam, act, dlg, snd, chars, pact = s
    out = [STYLE, PLACE] + chars + [pact + " Camera: " + cam]
    out += [LIPS, f"Devansh, {dlg[2]}: \"{dlg[1]}\""] if dlg else ["No dialogue. Nobody speaks."]
    out += [f"Audio: {snd}", "No background music.", AVOID]
    return "\n".join(out)


def main():
    o = ["# WEEKLY FIGHT SHORT #1: DEVANSH vs THE MOUNTAIN BEAST (15 s)", "",
         "A new 15-second fight every week, to show Devansh's power. Vertical 9:16.",
         "**3 Gemini clips** → Mitra uses the best ~5 s of each and adds the VFX (shockwaves, impact frames, bars, speed lines, "
         "dust, camera shake) and a mass BGM. Save as `fw1_01.mp4 … fw1_03.mp4`.", "",
         "**Tip for the SAME Devansh and the SAME beast in all 3 clips:** make clip 1, then make clips 2 and 3 with **Extend** "
         "in Flow (or attach clip 1's last frame as the start image). Attach the Devansh (commander) image every time.", "",
         "## Shot list", "| # | Time | Shot | Line |", "|---|---|---|---|"]
    for i, s in enumerate(SHOTS, 1):
        o.append(f"| {i} | {s[1]} | {s[0]} | " + (f"*\"{s[4][1]}\"*" if s[4] else "—") + " |")
    o.append("")
    bad = []
    for i, s in enumerate(SHOTS, 1):
        p = prompt(s)
        bad += [(i, w) for w in re.findall(BANNED, p, re.I)]
        o += [f"## SHOT {i}: {s[0]}  (`fw1_{i:02d}.mp4`)", f"* **Time in the Short:** {s[1]}", f"* **Camera:** {s[2]}",
              f"* **Action:** {s[3]}", "* **Dialogue:** " + (f"Devansh: *\"{s[4][1]}\"*" if s[4] else "none"),
              f"* **Sound:** {s[5]}", "* **Attach:** Devansh (commander)", "", "```", p, "```", ""]
    assert not bad, bad
    open(os.path.join(HERE, "fight_week01.md"), "w").write("\n".join(o) + "\n")
    print("ok", len(SHOTS), "shots")


if __name__ == "__main__":
    main()
