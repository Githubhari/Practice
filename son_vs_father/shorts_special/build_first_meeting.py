"""Special Short: "THE FIRST MEETING" - how the commander met the princess (40 s).
Builds first_meeting_short.md with copy-paste Gemini prompts and a filter check."""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "episodes"))
from build_origin import STYLE, AVOID, LIPS, BANNED  # noqa: E402

STYLE = STYLE.replace("8 seconds.", "8 seconds, fast energetic pacing.")

C = {
    "LDEV": "Little Devansh, age 12: a thin Indian lad with fair skin, warm brown eyes that look tired and sad, messy shoulder-length black hair, "
            "a faded torn white kurta and a frayed blue cloth tied around his waist, bare feet, a small wooden practice sword tied at his back; "
            "when he uses his Shakti, tiny blue-white sparks of lightning and a gust of wind flicker around his hand.",
    "LTARA": "Little Tara, age 10: a princess with fair skin, big bright silver-grey eyes, long wavy black hair with tiny silver stars woven in, a small "
             "silver crescent mark on her forehead, a deep blue and silver silk pavadai (long skirt and blouse), silver anklets, a bold fearless smile; "
             "when she uses her Shakti, glowing ribbons of water and soft blue-white light flow from her palms.",
    "BRATS": "Three spoiled noble lads, about age 13, in rich maroon and gold silk with gold chains, proud sneering faces; small purple flames "
             "flicker in their palms.",
    "MKING": "King Suryavardhan in his middle age, about 40: a kind noble Indian king, black beard with the first grey strands, warm smile, "
             "white and gold royal robes, a simple gold crown.",
}
P = {
    "STEPS": "Place: the empty stone steps of the river ghat of Rudrapura at grey dawn, mist on the water, four small oil lamps flickering "
             "in a row on the bottom step, a few fallen marigold petals.",
    "FEST": "Place: the grand royal festival in the palace temple square of Rudrapura: tall carved temple towers, saffron flags, marigold "
            "garlands everywhere, food stalls with fruit and sweets, a crowd in festive colourful clothes, drums, morning sunlight.",
    "YARD": "Place: the royal training courtyard of the palace at golden evening, a big neem tree, carved stone pillars, wooden practice swords on a rack.",
}

# (title, seconds_in_edit, camera, action, dialogue (who, line, how) or None, sound, chars, place, prompt)
SHOTS = [
    ("Alone", "0–5 s", "Slow push-in from behind, then side profile.",
     "Grey dawn. Little Devansh sits alone on the ghat steps in front of **four small oil lamps**: one for his father, one for his mother, "
     "two for his brother and sister. One by one the lamps flicker out. He stands up, empty eyes, and walks away from the river.",
     None, "Wind, the river, one flame hissing out. Then silence.", ["LDEV"], "STEPS",
     "Little Devansh sits alone on the stone steps in grey misty dawn, looking at four small oil lamps flickering in a row in front of him. "
     "One by one the small flames flicker out. He slowly stands up with sad empty eyes, turns and walks away up the steps."),
    ("The festival", "5–9 s", "Tracking beside him through the crowd.",
     "The royal festival. Drums, colour, laughter. Devansh walks through it all like a ghost, hungry. A mango rolls off a stall to his feet; he picks it up.",
     None, "Festival drums, crowd laughter, a bell.", ["LDEV"], "FEST",
     "Little Devansh walks barefoot through a busy colourful royal festival, nobody noticing him, looking hungry and lost among happy people. "
     "A ripe mango rolls off a fruit stall and stops at his feet; he slowly bends down and picks it up."),
    ("Beggars don't belong here", "9–14 s", "Low angle on the three nobles.",
     "Three spoiled noble lads knock the mango out of his hand and shove him. Their leader, with purple fire in his palm:",
     ("THE NOBLE LAD", "Beggars don't belong at the king's festival.", "sneering, arrogant"),
     "A slap of the mango hitting the stone, mocking laughter.", ["BRATS", "LDEV"], "FEST",
     "Low angle: three spoiled noble lads in maroon and gold silk surround little Devansh. One knocks the mango out of his hand; it rolls on the stone. "
     "Their leader holds a small purple flame in his palm, sneers down at Devansh and speaks."),
    ("Weak, not small", "14–18 s", "Medium, quick.",
     "The leader shoves him again... but this time Devansh **catches his wrist** without moving his feet. Calm brown eyes. The leader cannot pull free.",
     None, "A thud, a surprised gasp, the crowd going quiet.", ["LDEV", "BRATS"], "FEST",
     "Medium shot: the noble lad pushes at little Devansh again, but Devansh calmly catches his wrist in one hand without moving his feet. "
     "The noble lad strains and cannot pull free. Devansh's tired brown eyes are calm and steady."),
    ("Three against one?", "18–23 s", "Whip-pan to the princess.",
     "The other two throw small purple fireballs. A **wall of glowing water** rises between them and puts them out with a hiss. Little **Tara** steps in, one eyebrow up:",
     ("TARA", "Three against one? How brave.", "teasing, fearless"),
     "Water splashing, steam hissing, the crowd gasping.", ["LTARA", "BRATS"], "FEST",
     "Two small purple fireballs fly toward Devansh; a curved wall of glowing blue water suddenly rises in front of him and they vanish in white steam. "
     "Little princess Tara steps in front with one hand raised, one eyebrow lifted, a bold teasing smile, and speaks to the three noble lads."),
    ("Behind you", "23–27 s", "Slow motion, then snap to speed.",
     "Tara turns to Devansh, and behind her one noble throws a purple fireball at her back. Devansh lifts two fingers: a **flick of blue lightning** and the fireball **just vanishes**, like nothing. Tara turns, wide-eyed.",
     None, "A whoosh, a tiny electric snap, then total silence.", ["LDEV", "LTARA"], "FEST",
     "Slow motion: behind little Tara a purple fireball flies toward her back. Little Devansh calmly lifts two fingers; a small flick of blue-white "
     "lightning crackles from them and the fireball simply disappears into nothing. Tara turns around with wide amazed silver-grey eyes. "
     "The noble lads run away into the crowd in fear."),
    ("I'm Tara", "27–31 s", "Close two-shot.",
     "The nobles run. Tara picks up the mango, wipes it on her silk and holds it out with her other hand open, smiling:",
     ("TARA", "I'm Tara. You're coming with me.", "bright, bossy, sweet"),
     "Festival drums return softly.", ["LTARA", "LDEV"], "FEST",
     "Close two-shot: little Tara holds out the mango to little Devansh with one hand and offers her other open hand, smiling brightly as she speaks. "
     "Devansh looks at her hand, surprised, a tiny smile appearing for the first time."),
    ("Appa, he stays", "31–35 s", "Medium, the king kneels to their height.",
     "Tara pulls Devansh by the hand to the king. **King Suryavardhan** (middle age) kneels, looks at the wooden sword on the lad's back, and rests his hand on his shoulder. A warm nod: he stays.",
     None, "Warm crowd murmur, a temple bell.", ["MKING", "LTARA", "LDEV"], "FEST",
     "Little Tara pulls little Devansh by the hand to King Suryavardhan in the festival square. The king kneels down to their height with a warm smile, "
     "looks at the wooden sword on Devansh's back and gently rests his hand on Devansh's shoulder, nodding kindly."),
    ("Friends", "35–38 s", "Wide, golden light, slow crane up.",
     "Years fly by in one shot: under the neem tree the two of them train with wooden swords, Tara's water splashing him, both laughing.",
     None, "Wooden swords clacking, both laughing.", ["LDEV", "LTARA"], "YARD",
     "Golden evening in the palace training courtyard under a big neem tree: little Devansh and little Tara practise with wooden swords, laughing; "
     "Tara flicks a ribbon of glowing water that splashes his face and he laughs. Warm, happy."),
]

END = ("38–40 s: **Mitra's edit, no new clip needed:** a match cut from the wooden sword to grown-up Devansh's lightning sword "
       "(Part 1A), then grown-up Tara's smile, and the text **\"HE PROTECTED HER KINGDOM... AND HER SMILE.\"** "
       "→ **\"TOMORROW · PART 1A: THE COMMANDER & THE PRINCESS · 6:30 PM\"**. It loops back to the four lamps.")


def prompt(s):
    title, sec, cam, act, dlg, snd, chars, place, pact = s
    out = [STYLE, P[place]] + [C[c] for c in chars] + [pact + " Camera: " + cam]
    out += [LIPS, f"{dlg[0].title()}, {dlg[2]}: \"{dlg[1]}\""] if dlg else ["No dialogue. Nobody speaks."]
    out += [f"Audio: {snd}", "No background music.", AVOID]
    return "\n".join(out)


def main():
    o = ["# SPECIAL SHORT: \"THE FIRST MEETING\" (40 s)", "",
         "**Upload: TODAY, Tuesday 15 Dec, 6:30 PM IST**, the day before Part 1A: Tuesday shows their past, Wednesday their present. "
         "How the commander met the princess. Devansh is 12, Tara is 10, King Suryavardhan is about 40 (16 years before Part 1A).",
         "Vertical 9:16. 9 Gemini clips; Mitra uses the best 3–5 s of each, so it moves fast with no lag. "
         "Save as `fm_01.mp4 … fm_09.mp4`.", "",
         "## Mitra's text cards in the edit (not in the prompts)",
         "- 0 s: **\"HE LOST HIS FATHER AND MOTHER IN THE GREAT WAR.\"**",
         "- 2 s: **\"HIS BROTHER AND SISTER GAVE HIM THEIR LAST FOOD.\"**",
         "- 4 s: **\"HE HAD NOTHING LEFT...\"** → the festival drums hit.", "",
         "## Character images (make these first)"]
    for name, k in [("Little Devansh (12)", "LDEV"), ("Little Tara (10)", "LTARA"),
                    ("The three noble lads", "BRATS"), ("King Suryavardhan, middle age", "MKING")]:
        o += [f"**{name}:**", "```", STYLE.split(",")[0] + ", full body character sheet, plain background. " + C[k], "```"]
    o += ["", "## Shot list", "| # | Time | Shot | Line |", "|---|---|---|---|"]
    for i, s in enumerate(SHOTS, 1):
        o.append(f"| {i} | {s[1]} | {s[0]} | " + (f"*\"{s[4][1]}\"*" if s[4] else "—") + " |")
    o.append("| end | 38–40 s | Match cut to grown-up Devansh and Tara (Mitra's edit) | — |")
    o += ["", END, ""]
    bad = []
    for i, s in enumerate(SHOTS, 1):
        p = prompt(s)
        bad += [(i, w) for w in re.findall(BANNED, p, re.I)]
        o += [f"## SHOT {i}: {s[0]}  (`fm_{i:02d}.mp4`)", f"* **Time in the Short:** {s[1]}", f"* **Camera:** {s[2]}",
              f"* **Action:** {s[3]}", "* **Dialogue:** " + (f"{s[4][0]}: *\"{s[4][1]}\"*" if s[4] else "none"),
              f"* **Sound:** {s[5]}", "", "```", p, "```", ""]
    for k in C:
        bad += [(k, w) for w in re.findall(BANNED, C[k], re.I)]
    assert not bad, bad
    open(os.path.join(HERE, "first_meeting_short.md"), "w").write("\n".join(o) + "\n")
    print("ok", len(SHOTS), "shots")


if __name__ == "__main__":
    main()
