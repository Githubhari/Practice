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
    "MOM": "His mother as a glowing golden memory: a gentle thin Indian village woman in a simple cotton saree, warm brown eyes like Devansh, a loving tired smile.",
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

# (title, time, camera, action, [(time, speaker, line, how)], sound, chars, place, prompt)
# Every clip now carries 2-3 short lines (each under ~7 words), timed inside the 8 seconds.
SHOTS = [
    ("They left the world", "0–8 s", "Slow push-in on him and the lamps.",
     "Grey dawn. Little Devansh sits before **four small oil lamps**. Above them his father, mother, brother and sister appear as glowing golden memories, smiling. "
     "His mother's memory speaks; he answers; one by one the memories fade and the lamps go out.",
     [("0–3 s", "HIS MOTHER (glowing memory)", "Eat, kanna. We already ate.", "soft, loving, a gentle lie"),
      ("4–7 s", "LITTLE DEVANSH", "Amma... don't leave me.", "a broken whisper, tears")],
     "Wind, the river, each flame going out with a soft hiss.", ["LDEV", "MOM", "FAM"], "STEPS",
     "Little Devansh sits alone on the stone steps in grey misty dawn in front of four small oil lamps. Above the lamps, four soft glowing see-through "
     "memories of his family appear in warm golden light: his father in a soldier's armour, his mother, his older brother and his older sister, smiling "
     "gently at him. His mother's glowing memory leans toward him and speaks; Devansh answers in a whisper with tears in his eyes. Then one by one the "
     "glowing figures fade into the light and the lamps flicker out. Gentle, sad, beautiful, not scary."),
    ("Beggars don't belong here", "8–15 s", "Tracking with him, then low angle on the princes.",
     "The royal festival. Hungry Devansh picks up a mango that rolled to his feet. Three spoiled visiting princes block his way and knock it out of his hand.",
     [("0–3 s", "THE SPOILED PRINCE", "Beggars don't belong here.", "sneering"),
      ("3–5 s", "LITTLE DEVANSH", "I only picked it up.", "quiet, tired"),
      ("5–8 s", "THE SPOILED PRINCE", "Then let's teach you, beggar!", "angry, raising his staff")],
     "Festival drums, a mango hitting stone, mocking laughter.", ["LDEV", "BRATS"], "FEST",
     "At a busy colourful royal festival, barefoot little Devansh picks up a ripe mango that rolled to his feet. Three spoiled visiting princes in maroon "
     "and gold silk with wooden training staffs surround him; their leader knocks the mango out of his hand and it rolls on the stone. The leader sneers "
     "and speaks, Devansh answers quietly, then the leader angrily raises his wooden staff and speaks again."),
    ("The fight", "15–22 s", "Handheld, close and fast, cutting with every move.",
     "A real fight. 0–2 s: the first staff swings, Devansh **ducks**. 2–4 s: he **blocks** the second with his wooden sword and twists it out of his hands. "
     "4–6 s: he **sweeps the third's legs**; he lands in the dust. 6–8 s: Devansh in a fighting stance, breathing hard.",
     [("0–1 s", "THE SPOILED PRINCE", "Get him!", "shouting"),
      ("6–8 s", "LITTLE DEVANSH", "Leave me alone.", "breathing hard, calm, dangerous")],
     "Staff whooshing, a hard wooden crack, a thud in the dust, the crowd gasping.", ["LDEV", "BRATS"], "FEST",
     "A realistic fast fight in the festival square, like a real martial arts scene. The leader shouts and a spoiled prince swings a wooden staff at little "
     "Devansh; Devansh ducks under it. A second prince swings; Devansh pulls the small wooden sword from his back, blocks with a hard crack, twists and "
     "knocks the staff out of his hands. The third prince charges; Devansh steps aside and sweeps his legs and the prince falls onto his back in the dust, "
     "unhurt. Devansh stands in a fighting stance, breathing hard, and speaks. Realistic body weight, real martial arts footwork, no magic. Nobody is hurt."),
    ("Three against one?", "22–29 s", "Low angle, then whip-pan to the princess.",
     "Two angry princes throw purple fireballs at Devansh; a **wall of glowing water** rises and they vanish in steam. Little **Tara** steps in front of him.",
     [("2–3 s", "THE SPOILED PRINCE", "Who dares?!", "furious"),
      ("3–6 s", "LITTLE TARA", "Three against one? How brave.", "teasing, fearless"),
      ("6–8 s", "THE SPOILED PRINCE", "The princess...!", "suddenly scared")],
     "Fireballs, water splashing, steam hissing, the crowd gasping.", ["LTARA", "BRATS"], "FEST",
     "Two angry spoiled princes throw small purple fireballs; a curved wall of glowing blue water suddenly rises and the fireballs vanish in white steam. "
     "The leader shouts angrily; little princess Tara steps in front of the water wall with one hand raised, one eyebrow lifted, a bold teasing smile, "
     "and speaks; the leader's face turns scared as he recognises her and speaks."),
    ("I'm Tara", "29–36 s", "Slow motion for the fireball, then close two-shot.",
     "0–2 s: One prince throws a fireball at Tara's back; Devansh lifts two fingers, a **flick of blue lightning**, and it **vanishes**. The princes run. "
     "2–8 s: Tara turns, amazed:",
     [("2–4 s", "LITTLE TARA", "How did you do that?", "amazed"),
      ("4–5 s", "LITTLE DEVANSH", "You helped me first.", "shy, small smile"),
      ("5–8 s", "LITTLE TARA", "I'm Tara. You're coming with me.", "bright, bossy, holding out the mango")],
     "A whoosh, a tiny electric snap, silence, then soft festival drums.", ["LDEV", "LTARA"], "FEST",
     "Slow motion: a purple fireball flies toward little Tara's back; little Devansh calmly lifts two fingers, a small flick of blue-white lightning "
     "crackles and the fireball disappears; the princes run away. Back to normal speed: Tara turns with wide amazed eyes and speaks; Devansh answers "
     "shyly with a small smile; Tara smiles brightly, holds out the mango with one hand and her other open hand, and speaks."),
    ("Welcome home", "36–42 s", "Medium, the king kneels to their height.",
     "Tara pulls Devansh by the hand to **King Suryavardhan** (middle age). The king kneels, sees the wooden sword on his back, and rests a hand on his shoulder.",
     [("0–3 s", "LITTLE TARA", "Appa, he stays with us!", "excited, pulling his hand"),
      ("4–8 s", "KING SURYAVARDHAN", "Then welcome home... little warrior.", "warm, smiling")],
     "Warm crowd murmur, a temple bell.", ["MKING", "LTARA", "LDEV"], "FEST",
     "Little Tara pulls little Devansh by the hand to King Suryavardhan in the festival square and speaks excitedly. The king kneels down to their height "
     "with a warm smile, looks at the wooden sword on Devansh's back, gently rests his hand on Devansh's shoulder and speaks. Devansh's eyes fill with happy tears."),
]

END = ("42–45 s: **Mitra's edit, no new clip needed:** a match cut from the wooden sword to grown-up Devansh's lightning sword "
       "(Part 1A), then grown-up Tara's smile, and the text **\"HE PROTECTED HER KINGDOM... AND HER SMILE.\"** "
       "→ **\"TOMORROW · PART 1A: THE COMMANDER & THE PRINCESS · 6:30 PM\"**. It loops back to the four lamps.")

MULTI = ("Dialogue: the characters speak these lines in this exact order and timing, quickly and naturally like a real film scene. "
         "Each character's mouth moves ONLY during their own line; everyone else's mouth stays closed. Speak each line exactly as written.")


def prompt(s):
    title, sec, cam, act, dlg, snd, chars, place, pact = s
    out = [STYLE, P[place]] + [C[c] for c in chars] + [pact + " Camera: " + cam, MULTI]
    out += [f"[{t}] {who.title()}, {how}: \"{line}\"" for t, who, line, how in dlg]
    out += [f"Audio: {snd}", "No background music.", AVOID]
    return "\n".join(out)


def main():
    o = ["# SPECIAL SHORT: \"THE FIRST MEETING\" (45 s)", "",
         "**Upload: TODAY, Tuesday 15 Dec, 6:30 PM IST**, the day before Part 1A: Tuesday shows their past, Wednesday their present. "
         "How the commander met the princess. Devansh is 12, Tara is 10, King Suryavardhan is about 40 (16 years before Part 1A).",
         "Vertical 9:16. 6 Gemini clips, **2–3 lines of dialogue in every clip**. Save as `fm_01.mp4 … fm_06.mp4`.", "",
         "## Mitra's text cards in the edit (not in the prompts)",
         "- 0 s: **\"HIS FATHER AND MOTHER LEFT THE WORLD IN THE GREAT WAR.\"**",
         "- 2 s: **\"HIS BROTHER AND SISTER GAVE HIM THEIR LAST FOOD... AND LEFT TOO.\"**",
         "- 7 s (last lamp out): **\"NOW HE WAS ALONE.\"** → the festival drums hit.", "",
         "## Character images (make these first)"]
    for name, k in [("Little Devansh (12)", "LDEV"), ("Little Tara (10)", "LTARA"),
                    ("The three spoiled princes", "BRATS"), ("King Suryavardhan, middle age", "MKING")]:
        o += [f"**{name}:**", "```", STYLE.split(",")[0] + ", full body character sheet, plain background. " + C[k], "```"]
    o += ["", "## The full dialogue", "| Clip | Time | Who | Line |", "|---|---|---|---|"]
    for i, s in enumerate(SHOTS, 1):
        for t, who, line, how in s[4]:
            o.append(f"| fm_{i:02d} | {t} | {who.title()} | *\"{line}\"* |")
    o += ["", END, ""]
    bad = []
    for i, s in enumerate(SHOTS, 1):
        p = prompt(s)
        bad += [(i, w) for w in re.findall(BANNED, p, re.I)]
        o += [f"## SHOT {i}: {s[0]}  (`fm_{i:02d}.mp4`)", f"* **Time in the Short:** {s[1]}", f"* **Camera:** {s[2]}",
              f"* **Action:** {s[3]}", "* **Dialogue:**"] + [f"  - {t}: {who.title()}: *\"{line}\"*" for t, who, line, how in s[4]] + [
              f"* **Sound:** {s[5]}", "", "```", p, "```", ""]
    for k in C:
        bad += [(k, w) for w in re.findall(BANNED, C[k], re.I)]
    assert not bad, bad
    open(os.path.join(HERE, "first_meeting_short.md"), "w").write("\n".join(o) + "\n")
    print("ok", len(SHOTS), "shots")


if __name__ == "__main__":
    main()
