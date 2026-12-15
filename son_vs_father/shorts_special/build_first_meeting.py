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
    "BRATS": "Three spoiled princes from neighbouring kingdoms, about age 13, taller and well fed, in rich maroon and gold silk with gold chains and small gold crowns, proud sneering faces, each carrying a polished wooden training staff; small purple flames "
             "flicker in their palms.",
    "FAM": "His family as glowing golden memories: a strong kind father in a soldier's silver armour, a gentle mother in a simple cotton saree, "
           "an older brother of about 16 and an older sister of about 14 in simple village clothes, all with warm brown eyes like Devansh.",
    "MKING": "King Suryavardhan in his middle age, about 40: a kind noble Indian king, black beard with the first grey strands, warm smile, "
             "white and gold royal robes, a simple gold crown.",
}
P = {
    "STEPS": "Place: the empty stone steps of the river ghat of Rudrapura at grey dawn, mist on the water, four small oil lamps flickering "
             "in a row on the bottom step, a few fallen marigold petals.",
    "FEST": "Place: the grand royal festival in the palace temple square of Rudrapura: tall carved temple towers, saffron flags, marigold "
            "garlands everywhere, food stalls with fruit and sweets, a crowd in festive colourful clothes, drums, morning sunlight.",
    "_YARD": "Place: the royal training courtyard of the palace at golden evening, a big neem tree, carved stone pillars, wooden practice swords on a rack.",
}

# (title, seconds_in_edit, camera, action, dialogue (who, line, how) or None, sound, chars, place, prompt)
SHOTS = [
    ("They left the world", "0–7 s", "Slow push-in from behind, then close on the lamps.",
     "Grey dawn. Little Devansh sits on the ghat steps in front of **four small oil lamps**. In the light of each flame, a soft glowing memory appears: "
     "**his father, his mother, his brother and his sister**, smiling at him. One by one they fade into the light and the flames go out. "
     "He stands up with empty eyes and walks away, alone.",
     None, "Wind, the river, each flame going out with a soft hiss. Then silence.", ["LDEV", "FAM"], "STEPS",
     "Little Devansh sits alone on the stone steps in grey misty dawn in front of four small oil lamps. Above the lamps, four soft glowing "
     "see-through memories of his family appear in warm golden light: his father in a soldier's armour, his mother, his older brother and his "
     "older sister, all smiling gently at him. One by one each glowing figure fades away into the light and its lamp flickers out. Devansh slowly "
     "stands up with sad empty eyes and walks away up the steps. Gentle, sad, beautiful, not scary."),
    ("Beggars don't belong here", "7–14 s", "Tracking with him, then low angle on the nobles.",
     "0–3 s: The royal festival; hungry Devansh picks up a mango that rolled to his feet. 3–8 s: Three spoiled visiting princes knock it out of his hand; their leader, purple fire in his palm:",
     ("THE SPOILED PRINCE", "Beggars don't belong at the king's festival.", "sneering, arrogant"),
     "Festival drums, a mango hitting stone, mocking laughter.", ["LDEV", "BRATS"], "FEST",
     "At a busy colourful royal festival, barefoot little Devansh picks up a ripe mango that rolled to his feet. Three spoiled visiting princes in maroon "
     "and gold silk surround him; one knocks the mango out of his hand and it rolls on the stone. Their leader holds a small purple flame in his "
     "palm, sneers down at Devansh and speaks."),
    ("The fight", "14–20 s", "Handheld, close and fast, cutting with every move.",
     "A real fight. 0–2 s: The first prince swings his wooden staff at Devansh; Devansh **ducks** and it whistles over his head. "
     "2–4 s: The second swings; Devansh pulls the **wooden sword from his back and blocks** with a hard crack, twists, and the staff flies out of his hands. "
     "4–6 s: The third charges; Devansh **steps aside and sweeps his legs**; he lands on his back in the dust. "
     "6–8 s: Devansh stands breathing hard, wooden sword ready, dust around him. Thin, tired, but **he has trained since he could walk**.",
     None, "Staff whooshing, a hard wooden crack, a thud in the dust, the crowd gasping.", ["LDEV", "BRATS"], "FEST",
     "A realistic fast fight in the festival square, like a real martial arts scene. A spoiled prince swings a wooden staff at little Devansh; "
     "Devansh ducks under it. A second prince swings; Devansh quickly pulls the small wooden sword from his back and blocks with a hard crack, "
     "twists and knocks the staff out of his hands. The third prince charges; Devansh steps aside and sweeps his legs and the prince falls onto "
     "his back in the dust, unhurt. Devansh stands ready in a fighting stance, breathing hard, dust swirling around his bare feet. Realistic "
     "body weight, real martial arts footwork, no magic. Nobody is hurt."),
    ("Three against one?", "20–25 s", "Low angle, then whip-pan to the princess.",
     "0–3 s: Angry and embarrassed, two princes throw purple fireballs at him; a **wall of glowing water** rises in front of Devansh and they vanish in steam. "
     "3–8 s: Little **Tara** steps in, one eyebrow up:",
     ("TARA", "Three against one? How brave.", "teasing, fearless"),
     "Fireballs, water splashing, steam hissing, the crowd gasping.", ["LTARA", "BRATS"], "FEST",
     "Two angry spoiled princes throw small purple fireballs; a curved wall of glowing blue water suddenly rises and the fireballs vanish in white "
     "steam. Little princess Tara steps in front of the water wall with one hand raised, one eyebrow lifted, a bold teasing smile, and speaks to the princes."),
    ("I'm Tara", "25–32 s", "Slow motion, then close two-shot.",
     "0–3 s: Behind Tara a fireball flies at her back; Devansh lifts two fingers, a **flick of blue lightning**, and it **just vanishes**. The nobles run. "
     "3–8 s: Tara, amazed, holds out the mango and her open hand:",
     ("TARA", "I'm Tara. You're coming with me.", "bright, bossy, sweet"),
     "A whoosh, a tiny electric snap, silence, then soft festival drums.", ["LDEV", "LTARA"], "FEST",
     "Slow motion: a purple fireball flies toward little Tara's back; little Devansh calmly lifts two fingers, a small flick of blue-white lightning "
     "crackles and the fireball simply disappears. Tara turns with wide amazed silver-grey eyes, then smiles brightly, holds out the mango to "
     "Devansh with one hand and offers her other open hand as she speaks. Devansh smiles for the first time."),
    ("He stays", "32–37 s", "Medium, the king kneels to their height.",
     "Tara pulls Devansh by the hand to **King Suryavardhan** (middle age). The king kneels, looks at the wooden sword on the lad's back, and rests his hand on his shoulder. A warm nod: he stays.",
     None, "Warm crowd murmur, a temple bell.", ["MKING", "LTARA", "LDEV"], "FEST",
     "Little Tara pulls little Devansh by the hand to King Suryavardhan in the festival square. The king kneels down to their height with a warm smile, "
     "looks at the wooden sword on Devansh's back and gently rests his hand on Devansh's shoulder, nodding kindly."),
]

END = ("37–40 s: **Mitra's edit, no new clip needed:** a match cut from the wooden sword to grown-up Devansh's lightning sword "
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
         "Vertical 9:16. Only 6 Gemini clips; Mitra uses the best 6–8 s of each, so it moves fast with no lag. "
         "Save as `fm_01.mp4 … fm_06.mp4`.", "",
         "## Mitra's text cards in the edit (not in the prompts)",
         "- 0 s (father and mother fade): **\"HIS FATHER AND MOTHER LEFT THE WORLD IN THE GREAT WAR.\"**",
         "- 3 s (brother and sister fade): **\"HIS BROTHER AND SISTER GAVE HIM THEIR LAST FOOD... AND LEFT TOO.\"**",
         "- 6 s (last lamp out): **\"NOW HE WAS ALONE.\"** → the festival drums hit.", "",
         "## Character images (make these first)"]
    for name, k in [("Little Devansh (12)", "LDEV"), ("Little Tara (10)", "LTARA"),
                    ("The three spoiled princes", "BRATS"), ("King Suryavardhan, middle age", "MKING")]:
        o += [f"**{name}:**", "```", STYLE.split(",")[0] + ", full body character sheet, plain background. " + C[k], "```"]
    o += ["", "## Shot list", "| # | Time | Shot | Line |", "|---|---|---|---|"]
    for i, s in enumerate(SHOTS, 1):
        o.append(f"| {i} | {s[1]} | {s[0]} | " + (f"*\"{s[4][1]}\"*" if s[4] else "—") + " |")
    o.append("| end | 37–40 s | Match cut to grown-up Devansh and Tara (Mitra's edit) | — |")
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
