"""Builds part2_script.md: ORIGIN PART 2 - THE NIGHT OF ASHES (19 shots, Wed 30 Dec).
New style: 2-3 timed dialogue lines per clip, a CHARACTER LOCK (faces, heights, voices) in every prompt, and a second,
richer PREMIUM prompt for the 6 big-effect shots (premium video AI; Gemini prompt kept as a backup).
Every prompt is checked against the video-filter word list. Usage: python build_part2.py
"""
import os
import re

import build_origin as B

HERE = os.path.dirname(os.path.abspath(__file__))
C, P, AVOID, BANNED = B.C, B.P, B.AVOID, B.BANNED
STYLE = B.STYLE.replace("8 seconds.", "10 seconds.")
PSTYLE = ("Epic semi-realistic 2D anime film style, like a high-budget Korean manhwa adaptation and Indian mythological cinema, "
          "cinematic lighting, dynamic camera, smooth powerful natural motion, vertical 9:16, 10 seconds.")
MULTI = ("Dialogue: the characters speak these lines in this exact order and timing, naturally like a real film scene. Each "
         "character's mouth moves ONLY during their own line; everyone else's mouth stays closed. Speak each line exactly as written.")
OFF = "Voices from off screen: nobody visible speaks and no mouth moves."
LOCK = {
    "DEV": "Devansh is tall, a head taller than Tara; deep, warm, calm male voice.",
    "DEVR": "Devansh is tall; deep, warm male voice, now quiet and cold.",
    "TARA": "Tara is a head shorter than Devansh; soft, clear, warm female voice.",
    "KING": "King Dhurjaya is shorter than Devansh and heavy; slow, heavy, gravelly older male voice.",
    "VAJ": "Vajraketu towers twice the height of a man and floats in the air; booming, echoing, arrogant voice.",
    "AMMA": "The old flower woman is small and bent; thin, shaky elderly voice.",
}


def lock(chars):
    return ("CHARACTER LOCK: keep every character exactly as described, the same face, hair, clothes and height in every shot. "
            + " ".join(LOCK[c] for c in chars if c in LOCK)) if chars else ""


def Sh(title, typ, cam, act, dlg, snd, chars, place, pact, prem=None, attach=None):
    return dict(title=title, typ=typ, cam=cam, act=act, dlg=dlg or [], snd=snd, chars=chars, place=place, pact=pact,
                prem=prem, attach=attach)


SHOTS = [
    Sh("Two pairs of sandals", "INSERT", "Slow tilt across the doorway.",
       "Seven years later, a warm morning. Two big pairs of sandals and **two small pairs** at the door, two wooden toy horses "
       "on the step, then **two big and two small turmeric handprints** on the wall. Two happy voices off screen.",
       [("4–6 s", "Two small happy voices (off screen)", "Appa! Appa is home!", "excited, laughing")],
       "Laughter echoing, the swing creaking, birdsong.", [], "HOME",
       "Slow tilt across the doorway of the home in warm morning sun: two big pairs of leather sandals and two small pairs of "
       "sandals side by side, two painted wooden toy horses on the step. Then on the mud wall beside the door: two big yellow "
       "turmeric handprints and two small handprints. Nobody is visible. Warm, happy, peaceful."),
    Sh("Appa is home", "MEDIUM", "From behind the two running figures; their faces are never shown.",
       "Devansh walks in through the gate in armour, kneels and opens his arms. **Ishaan and Diya** run into them (seen only from "
       "behind, out of focus). He lifts both and spins. Tara laughs at the door.",
       [("3–5 s", "Devansh", "Who missed me more?", "laughing, warm"),
        ("5–6 s", "Two small voices (off screen)", "Me! No, me!", "giggling"),
        ("7–9 s", "Tara", "Both of them... and me the most.", "smiling from the doorway")],
       "Footsteps, giggles, the gate creaking.", ["DEV", "TARA"], "HOME",
       "Devansh walks in through the courtyard gate in his armour, drops to one knee and opens his arms wide. Two small figures in "
       "simple cotton clothes, seen only from behind and out of focus, run into his arms. He lifts them both and spins around "
       "laughing. Tara stands in the doorway, smiling with love. The faces of the two small figures are never shown."),
    Sh("The sky breaks", "WIDE", "Low angle from the village, looking up.",
       "Evening. Far away the sky splits: a golden army of gods on one side, a storm of horned shadow demons on the other. A war "
       "horn shakes the earth. Tara grips the red thread on her wrist.",
       [("5–7 s", "Tara", "Devansh... the gods are at war.", "worried, quiet"),
        ("7–9 s", "Devansh", "Not here. They may fight only on the sacred ground.", "calm, protective")],
       "A giant war horn, thunder, villagers running.", ["TARA", "DEV"], "HOME",
       "Low angle from the village looking up: the evening sky far away splits open. On the left, a golden army of glowing armoured "
       "gods appears in the clouds; on the right, a storm of horned shadow demons pours out of black smoke. Thunder. Villagers run "
       "inside. Tara and Devansh stand at their door; she grips the red thread on her wrist, he puts his arm around her.",
       prem=("[0-3s] Extreme low angle from the village street: the evening sky far away tears open like cloth; a blinding golden "
             "light pours through. [3-6s] The camera tilts up and pushes into the sky: on the LEFT side of the frame a vast golden army of "
             "glowing armoured gods rises out of the clouds with banners of light; on the RIGHT side a storm of horned shadow demons pours "
             "out of rolling black smoke with glowing yellow eyes. The two armies face each other across the sky. [6-10s] The camera "
             "drops back down to the village: Tara and Devansh stand at their doorway looking up, golden and black light flickering on "
             "their faces; she grips the red thread on her wrist and he puts his arm around her.")),
    Sh("Gods against demons", "WIDE", "Epic aerial over the battleground.",
       "On the sacred battleground, golden light and black smoke crash together.", [],
       "Thunder, roars, clashing metal, war horns.", ["VAJ"], "FIELD",
       "Epic aerial shot over the sacred battleground: a golden army of glowing gods charges into a storm of horned shadow demons. "
       "Golden light and black smoke crash together, glowing weapons flash, shadow creatures scatter into smoke and reform. Vajraketu "
       "flies at the front, laughing, throwing lightning.",
       prem=("[0-3s] A sweeping aerial shot flies low over an endless plain of cracked grey earth between two mountains: the golden army "
             "of gods charges from the LEFT, the storm of horned shadow demons charges from the RIGHT. [3-6s] They crash together in the "
             "centre: a shockwave of golden light and black smoke rolls across the plain; glowing spears and swords flash, shadow "
             "creatures scatter into smoke and reform. [6-10s] The camera rises and circles around Vajraketu flying at the front of the "
             "gods, laughing, hurling bolts of blue-white lightning down into the demons, his white-gold hair blazing.")),
    Sh("Sent away", "MEDIUM", "Over Devansh's shoulder to the throne, then close on the king.",
       "Devansh kneels before the throne. The king is sending him far away on purpose.",
       [("1–4 s", "King Dhurjaya", "The invaders gather in the east. Only you can guard the border, Commander.", "warm, false"),
        ("5–6 s", "Devansh", "My family, Maharaj...", "hesitant"),
        ("7–9 s", "King Dhurjaya", "Will be safe... under my eye.", "slow, a thin smile")],
       "Silence in the hall, a lamp flickering.", ["KING", "DEV"], "HALL",
       "King Dhurjaya sits on his golden throne smiling falsely down at Devansh, who kneels below in armour with his head bowed, then "
       "looks up worried."),
    Sh("Come back before the lamp goes out", "CLOSE TWO-SHOT", "Close two-shot at the door, dusk.",
       "At the door, Devansh touches the red thread on Tara's wrist. She holds his face. An oil lamp flickers beside them.",
       [("1–3 s", "Tara", "Come back before the lamp goes out.", "soft, a little afraid"),
        ("4–7 s", "Devansh", "I will always come back to you. Always.", "gentle, touching the thread"),
        ("8–9 s", "Tara", "Then I'll keep it lit.", "a brave small smile")],
       "Evening wind, the lamp flame fluttering.", ["TARA", "DEV"], "HOME",
       "Close two-shot at the door of the home at dusk: Devansh in armour touches the red thread on Tara's wrist; she holds his face "
       "in both hands and looks into his eyes. A small brass oil lamp flickers beside the door."),
    Sh("The god breaks the law", "WIDE", "Fast tracking shot down the village street.",
       "A shadow imp flees into the village; **Vajraketu** chases it, laughing, and hurls his lightning spear. It misses the imp and "
       "**strikes the ground right in front of Tara's home**. Villagers scream and hide.",
       [("4–6 s", "Vajraketu", "You cannot hide from the storm!", "laughing, booming")],
       "Wind, a lightning crack, screams, the imp shrieking.", ["VAJ", "TARA"], "HOME",
       "A small shadow imp with horns and glowing yellow eyes flees down the village street. Vajraketu flies after it, laughing, and "
       "hurls his golden lightning spear. The imp dodges and the lightning strikes the ground right in front of the home with a "
       "blinding flash; golden sparks crackle over the stones. Villagers hide behind doors. Tara is not hurt; she stares from the "
       "doorway in shock.",
       prem=("SCREEN DIRECTION: everything moves from the RIGHT of the frame toward the LEFT. [0-3s] Fast tracking shot down the narrow "
             "village street at dusk: a small shadow imp with horns and glowing yellow eyes runs toward the LEFT, looking back in fear. "
             "[3-5s] Vajraketu swoops in from the RIGHT, flying low above the rooftops, laughing, golden lightning spear raised. "
             "[5-7s] He hurls the spear; slow motion as it streaks toward the imp, which leaps aside at the last moment. [7-10s] The "
             "lightning strikes the ground right in front of the small mud house with a blinding white-gold flash and a shockwave that "
             "blows dust and leaves outward; golden sparks crackle over the stones. Villagers duck behind doors. Tara, unhurt, stares "
             "from the doorway in shock.")),
    Sh("Dust under my feet", "LOW ANGLE", "Low angle on the god, Tara small at her door.",
       "Tara steps out and faces the god. She does **not** use her Shakti (her promise). He looks down at the humans with disgust.",
       [("1–4 s", "Tara", "This is not the sacred ground! You broke the law!", "fearless, angry"),
        ("5–6 s", "Vajraketu", "Law?", "amused"),
        ("7–9 s", "Vajraketu", "Humans... dust under my feet.", "bored, arrogant")],
       "Wind, sparks fizzling.", ["TARA", "VAJ"], "HOME",
       "Tara steps out of her doorway onto the scorched street and points up at Vajraketu, who floats above the rooftops with lightning "
       "crackling in his eyes. He looks down at her and the frightened villagers with disgust, then turns away and flies up into the "
       "clouds."),
    Sh("The fallen god", "WIDE", "From the ground looking up.",
       "A giant demon strikes a golden god; the god fades into **golden sparks**. His golden helmet falls and rolls. The gods win and "
       "**leave without looking back**.", [],
       "A final thunderclap, then wind.", [], "FIELD",
       "On the battleground, a giant horned shadow demon strikes a glowing golden god, and the god fades away into drifting golden "
       "sparks; his golden helmet falls and rolls across the cracked earth. Then the gods raise their weapons in victory, rise into the "
       "sky and disappear into the clouds without looking back at the earth.",
       prem=("[0-3s] Medium shot on the battleground: a glowing golden god on the LEFT raises his shield; a giant horned shadow demon on "
             "the RIGHT, three times his size, swings a huge arm of black smoke. [3-6s] Slow motion: the blow lands, and the god dissolves "
             "into thousands of drifting golden sparks that float up into the air; his golden helmet falls, hits the cracked earth and "
             "rolls toward the camera. [6-10s] Wide shot: the gods raise their glowing weapons in victory, the demons scatter into smoke, "
             "and the whole golden army rises into the clouds and disappears, never looking back at the earth. The helmet lies alone "
             "in the dust.")),
    Sh("The lie", "MEDIUM", "Low angle on the king on the palace steps, Tara chained below.",
       "Soldiers drag Tara into the square, her wrists locked in **dull iron chains that silence Shakti**. The king holds up the "
       "fallen god's golden helmet.",
       [("1–4 s", "King Dhurjaya", "Shakti in our village! A god has fallen... SHE did it!", "shouting to the crowd"),
        ("5–7 s", "Tara", "I used no Shakti! Ask the god who threw the lightning!", "desperate, strong"),
        ("8–9 s", "King Dhurjaya", "Silence her.", "cold")],
       "The crowd gasps, chains clinking.", ["KING", "TARA"], "CITY",
       "King Dhurjaya stands on the palace steps holding up a golden god's helmet and shouting to a crowd, pointing his ringed finger "
       "down at Tara, who stands below between two soldiers with her wrists locked in dull grey iron chains."),
    Sh("The crowd turns", "WIDE", "Slow pan across faces.",
       "The crowd raises torches. Soldiers and ministers **laugh cruelly**: remember these faces. Only the old flower woman fights for her.",
       [("1–3 s", "A fat minister", "The witch queen's heir... at last.", "laughing cruelly"),
        ("6–9 s", "The old flower woman", "No! She saved me at the river!", "crying, pushing forward")],
       "An angry crowd, torches crackling.", ["AMMA"], "CITY",
       "Slow pan across an angry crowd in the main square at dusk, raising torches and shouting. A fat minister in rich robes laughs "
       "cruelly with two soldiers. At the end of the pan, the old flower woman pushes forward through the crowd, crying."),
    Sh("I broke no promise", "CLOSE-UP", "Close on Tara.",
       "Chained, Tara lifts her head. Calm, one tear. She looks straight at the king.",
       [("1–3 s", "Tara", "I broke no promise.", "quiet, unbroken"),
        ("5–9 s", "Tara", "Tell Devansh... I kept the lamp lit.", "softer, one tear falling")],
       "The crowd goes silent, wind.", ["TARA"], "CITY",
       "Close-up of Tara standing in the square, wrists locked in dull grey iron chains, hair loose in the wind, torchlight on her face. "
       "She lifts her head, calm and dignified, one tear on her cheek, and speaks."),
    Sh("The house of flames", "WIDE", "Static wide shot, from far away.",
       "Night. Soldiers bar the door from outside. Torches hit the thatched roof; flames climb into the night. "
       "(We never see her inside.)", [],
       "Fire roaring, wood cracking.", [], "HOME",
       "Night. Wide static shot from far away of the small mud house: soldiers bar the door with a wooden beam from outside and walk "
       "away. Torches are thrown onto the empty thatched roof and huge flames climb into the night sky. The neem tree glows orange. "
       "No person is visible near the fire.",
       prem=("[0-3s] Night. Wide static shot from far away of the small mud house with the neem tree and the swing: two soldiers bar "
             "the door with a heavy wooden beam from outside and walk away without looking back. [3-6s] Torches spin through the air "
             "in slow motion and land on the empty thatched roof. [6-10s] Huge flames climb into the night sky, sparks swirl upward like "
             "fireflies, the neem tree and the empty swing glow orange; smoke rolls across a full moon. No person is visible near the "
             "fire.")),
    Sh("The back door", "INSERT", "Low, at the back step.",
       "At the back, in the smoke: **two small pairs of sandals** on the step, the back door swinging shut. **Ishaan and Diya ran "
       "inside to find Amma.** Nobody saw them. The toy horses lie on the ground.",
       [("1–2 s", "Two small voices (off screen)", "Amma! Amma!", "calling, far away")],
       "Fire, a door creaking shut.", [], "HOME",
       "Low close shot at the back door of the house at night, orange firelight and smoke: two small pairs of sandals lie on the back "
       "step, and the wooden back door slowly swings shut by itself. Two painted wooden toy horses lie on the ground. Nobody is visible."),
    Sh("Her last song", "CLOSE-UP", "Close on Tara's face only.",
       "Inside, orange glow and smoke. Tara kneels, holding two small shapes hidden in the folds of her saree (only her face is seen). "
       "She whispers, then **hums the lullaby**. Silver-blue light rises from her heart and sinks into the floor: **she pours all her "
       "Shakti into what will remain.**",
       [("1–4 s", "Tara", "Sleep, my little lights... Amma is here.", "whispering, tears falling"),
        ("5–10 s", "Tara", "(hums a soft lullaby)", "humming, eyes closed")],
       "Her humming; the fire muffled and far away.", ["TARA"], "HOME",
       "Close-up of Tara's face inside a dim smoky room lit by an orange glow from outside the walls. She kneels with her eyes closed, "
       "holding two small shapes wrapped in the folds of her blue saree against her chest, only her face visible, whispering and then "
       "humming softly, tears falling. A soft silver-blue light rises from her heart and slowly sinks down into the floor like glowing dust."),
    Sh("Too late", "WIDE", "Handheld, following him.",
       "Dawn. Devansh rides back smiling, sees the smoke, runs. At the black frame of his home: **glowing silver ash**, the red thread "
       "on top, two blackened toy horses. He falls to his knees.",
       [("3–4 s", "Devansh", "Tara?", "a sudden fear"),
        ("5–6 s", "Devansh", "TARA!", "screaming, running")],
       "Hooves, running, then only a high ringing.", ["DEV"], "HOME",
       "Dawn, grey smoke in the air. Devansh rides toward his home smiling, then sees the smoke and his face falls. He jumps off the "
       "horse and runs, shouting. He stops at the collapsed black frame of the house. On the ground lies a mound of softly glowing "
       "silver ash with a red thread lying on top, beside two blackened wooden toy horses. He falls to his knees."),
    Sh("No longer my commander", "MEDIUM", "The king on horseback, Devansh kneeling below.",
       "Soldiers rip the blue sash from Devansh's shoulder and throw his badge in the mud. He doesn't move.",
       [("1–3 s", "Devansh", "Where... is my family?", "a broken whisper"),
        ("4–5 s", "King Dhurjaya", "Ask the ashes.", "cold"),
        ("6–9 s", "King Dhurjaya", "You are no longer my commander.", "satisfied")],
       "Horses snorting, wind.", ["KING", "DEV"], "HOME",
       "King Dhurjaya on a white horse looks down coldly. Below him, soldiers tear the blue sash from the shoulder of Devansh, who "
       "kneels motionless in grey ash, and throw a silver badge into the mud."),
    Sh("The truth", "CLOSE TWO-SHOT", "Close on the old woman kneeling beside him.",
       "When everyone has gone, the old flower woman kneels beside him and holds his hand.",
       [("1–4 s", "The old flower woman", "It was not her Shakti. It was a god's lightning...", "whispering, shaking"),
        ("5–6 s", "The old flower woman", "...and the king knew.", "barely a whisper"),
        ("8–9 s", "Devansh", "He knew?", "quiet, his eyes hardening")],
       "Wind, ash drifting.", ["AMMA", "DEV"], "HOME",
       "Close two-shot of the old flower woman kneeling in grey ash beside Devansh, holding his hand, whispering urgently with tears in "
       "her eyes; he slowly turns his head toward her, his face going hard."),
    Sh("Her gift", "CLOSE-UP", "From his hand up to his eyes.",
       "He touches the glowing silver ash. It **rushes into his hands**; silver and red light climbs his arms like veins. His eyes turn "
       "**gold** and blaze. The ground cracks. Tara's voice echoes. (Mitra ends the episode on your `gB` transformation clip, then "
       "**PART 3: RAKTAASUR**.)",
       [("1–4 s", "Tara's voice (off screen, echoing)", "Then I will always wait...", "soft, echoing, like a memory")],
       "A deep rumble, a heartbeat, then a roar of wind.", ["DEV"], "HOME",
       "Close-up of Devansh's trembling hand touching a mound of softly glowing silver ash. The ash rises and rushes into his hand; "
       "glowing silver and red light climbs up his arms like veins. The camera rises to his face: his warm brown eyes slowly turn "
       "golden and begin to glow. The ground cracks around him and a dark red aura bursts upward.",
       prem=("[0-3s] Extreme close-up: Devansh's trembling hand touches a mound of softly glowing silver ash in the ruins at dawn; the red "
             "thread lies on top. [3-6s] The ash lifts into the air like a slow silver storm and rushes into his palm; glowing silver and "
             "crimson light climbs up his arm like veins, along his shoulder and neck. [6-8s] The camera rises in one smooth move to his "
             "face: his warm brown eyes turn golden and blaze with light; his tied hair comes loose and lifts in a sudden wind. "
             "[8-10s] The ground cracks outward in a ring around him, stones lift into the air, and a dark red and silver aura bursts "
             "upward into the grey sky. Camera pulls back fast to a wide shot.")),
]


def prompt(s, premium=False):
    out = [PSTYLE if premium else STYLE, P[s["place"]]] + [C[c] for c in s["chars"]]
    lk = lock(s["chars"])
    if lk:
        out.append(lk)
    out.append(s["prem"] if premium else s["pact"] + " Camera: " + s["cam"])
    if s["dlg"]:
        if all("off screen" in w for _, w, _, _ in s["dlg"]):
            out.append(OFF)
        else:
            out.append(MULTI)
        out += [f"[{t}] {w}, {h}: \"{l}\"" for t, w, l, h in s["dlg"]]
    else:
        out.append("No dialogue. Nobody speaks.")
    out += [f"Audio: {s['snd']}", "No background music.", AVOID]
    return "\n".join(out)


def main():
    prem = [i for i, s in enumerate(SHOTS, 1) if s["prem"]]
    o = ["# THE HIDDEN PRINCE: ORIGIN PART 2, THE NIGHT OF ASHES", "",
         "*A god breaks the law, a king lies, and Devansh comes home too late.*", "",
         "**Upload: Wednesday 30 Dec, 6:30 PM IST.** Send the clips by **Sunday 27 Dec**. 19 clips, vertical 9:16. "
         "Save them as `o2_01.mp4 … o2_19.mp4`.", "",
         "## How to make it",
         f"- **Premium AI (⭐) for shots {', '.join(map(str, prem))}** ({len(prem)} × 10 s = {len(prem) * 10} s). Use the **PREMIUM** prompt. "
         "The Gemini prompt under it is the backup.",
         "- **Gemini for everything else** (dialogue and emotion).",
         "- **Attach the same character images every time:** Devansh (commander), Tara, King Dhurjaya, Vajraketu, the old flower woman. "
         "They already exist from Parts 1A and 1B.",
         "- Every prompt has a **CHARACTER LOCK** (same face, height and voice), and 2–3 timed lines where people talk.",
         "- **The twins' faces are never shown.** They are only voices off screen, sandals and toy horses. That is more painful, and "
         "it passes the filter.",
         "- If a shot is blocked, make it again once. If it is blocked again, tell Mitra the shot number.", "",
         "## Mitra's cards in the edit (not in the prompts)",
         "- Start: **\"SEVEN YEARS LATER...\"**",
         "- End: your `gB` transformation clip, then **\"PART 3: RAKTAASUR · NEXT WEDNESDAY\"**.", "",
         "## The story", "| # | Shot | Lines |", "|---|---|---|"]
    for i, s in enumerate(SHOTS, 1):
        star = " ⭐" if s["prem"] else ""
        lines = "<br>".join(f"{w}: *\"{l}\"*" for _, w, l, _ in s["dlg"]) or "—"
        o.append(f"| {i} | **{s['title']}**{star} | {lines} |")
    o += ["", "## Character images (already made; attach them)"]
    for name, k in [("Devansh (commander)", "DEV"), ("Tara", "TARA"), ("King Dhurjaya", "KING"), ("Vajraketu", "VAJ"),
                    ("The old flower woman", "AMMA")]:
        o += [f"**{name}:**", "```", "Semi-realistic 2D anime film style, like a high-budget Korean manhwa adaptation, full body "
              "character design, plain light background. " + C[k].split(": ", 1)[1], "```"]
    o.append("")
    bad = []
    for i, s in enumerate(SHOTS, 1):
        att = ", ".join({"DEV": "Devansh", "TARA": "Tara", "KING": "King Dhurjaya", "VAJ": "Vajraketu",
                         "AMMA": "the old flower woman"}[c] for c in s["chars"]) or "none"
        o += ["---", "", f"## PART 2 · SHOT {i}: {s['title']}{' ⭐ PREMIUM' if s['prem'] else ''} (`o2_{i:02d}.mp4`)",
              f"* **Type:** {s['typ']} · **Camera:** {s['cam']}", f"* **Action:** {s['act']}"]
        if s["dlg"]:
            o.append("* **Dialogue:**")
            o += [f"  - {t}: {w}: *\"{l}\"* ({h})" for t, w, l, h in s["dlg"]]
        o += [f"* **Sound:** {s['snd']}", f"* **Attach:** {att}", ""]
        if s["prem"]:
            p = prompt(s, True)
            bad += [(i, "premium", w) for w in re.findall(BANNED, p, re.I)]
            o += ["**⭐ PREMIUM AI prompt:**", "```", p, "```", "", "**Gemini backup:**"]
        p = prompt(s)
        bad += [(i, w) for w in re.findall(BANNED, p, re.I)]
        o += ["```", p, "```", ""]
    assert not bad, bad
    open(os.path.join(HERE, "part2_script.md"), "w").write("\n".join(o) + "\n")
    print("ok", len(SHOTS), "shots,", len(prem), "premium")


if __name__ == "__main__":
    main()
