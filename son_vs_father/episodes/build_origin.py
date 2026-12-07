"""Builds special_raktaasur_origin.md: the 3-part origin of Raktaasur (screenplay + copy-paste Gemini prompts),
and checks every prompt for words the video filter blocks. Usage: python build_origin.py
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
STYLE = ("Semi-realistic 2D anime film style, like a high-budget Korean manhwa adaptation, cinematic lighting, "
         "smooth natural motion, vertical 9:16, 8 seconds.")
AVOID = ("Avoid: red liquid, fire touching people, extra characters, changes of clothes or hair, distorted face, extra fingers, "
         "warped hands, morphing, flickering, on-screen text, subtitles, watermark.")
LIPS = "Lip-sync: the character speaks ONLY this one line, slowly and clearly, mouth moving exactly with the words; silent before and after the line."
BANNED = r"\b(kill\w*|blood\w*|death|dead|die[sd]?|dying|murder\w*|wound\w*|gore|burn\w*|boy|girl|child\w*|kid\w*|bab(y|ies)|teen\w*|minor|young\w*|son|daughter|pregnan\w*|infant|toddler|corpse|slaughter\w*)\b"

# ---------------------------------------------------------------- characters (descriptions pasted into prompts)
C = {
    "DEV": "Devansh: very handsome Indian warrior commander, age 28, fair skin, the same face as the future demon king but warm and kind, "
           "warm brown eyes, long straight black hair tied back with a few loose strands, light stubble, polished silver-steel armour "
           "over a white kurta, a deep blue commander's sash across his chest.",
    "DEVR": "Devansh after the change: the same handsome face, long straight black hair now loose and flowing, glowing golden eyes, "
            "cracked silver-steel armour dusted with grey ash, the torn blue sash hanging from one shoulder, a faded red thread on his "
            "right wrist, a dark red and silver aura rising around him like smoke.",
    "TARA": "Tara: breathtakingly beautiful Indian princess, age 26, fair skin, heir of the old king and the witch queen, the most powerful magician alive, long wavy black hair with tiny silver "
            "stars woven in, bright silver-grey eyes, a small silver crescent mark on her forehead, flowing deep blue and silver saree, "
            "silver bangles, a calm gentle face; when she uses magic, soft blue light and glowing petals swirl from her palms.",
    "KING": "King Dhurjaya: heavy-set Indian king, about 50, thick black moustache, small cold eyes, a heavy gold crown, many gold rings, "
            "maroon and gold royal robes, a thin cruel smile.",
    "VAJ": "Vajraketu: an arrogant storm god, towering and glowing, golden armour with lightning patterns, long white-gold hair floating "
           "in the air, eyes crackling with blue-white lightning, a golden lightning spear, a proud cold face.",
    "GOOD": "King Suryavardhan: a kind noble Indian king, about 55, warm smile, grey-streaked beard, white and gold royal robes, a simple gold crown.",
    "QUEEN": "Queen Mayavati: a radiant Indian queen, about 45, the greatest and kindest witch of her age, long silver-streaked black hair with tiny silver stars, "
             "a silver crescent mark on her forehead, deep blue and silver royal saree; soft blue light and glowing petals swirl from her palms.",
    "AMMA": "The old flower woman: a thin elderly Indian village woman, white cotton saree, silver hair in a bun, kind wrinkled face, "
            "a basket of orange marigolds.",
    "GURU": "Maharshi Vishwa: wise old Indian sage, age 75, white hair in a topknot with a wooden hairpin, long white beard, three white "
            "tilak lines with a red dot, white robe with a saffron sash, wooden prayer beads.",
    "NILA": "Queen Nila: beautiful Indian queen, age 25, very long straight black hair with soft see-through bangs, gold maang tikka with "
            "a red stone, small gold nose ring, gold jhumka earrings, red bindi, royal blue blouse with a red silk saree and gold border, "
            "kind sad eyes.",
}
P = {
    "CITY": "Place: the ancient Indian kingdom of Rudrapura long ago: an ancient Hindu stone palace-temple on a hill with tall carved shikhara towers, a towering gopuram gateway, carved stone pillars and saffron flags (classic ancient Indian temple architecture, no domes), a busy market of "
            "mud houses with thatched roofs, a wide river with stone ghats, and in the main square a tall black iron pillar carved with "
            "the symbol of an open glowing hand crossed out (magic is forbidden here).",
    "GHAT": "Place: the stone steps of a riverside ghat at night under a bright full moon, the moon reflected in the calm river, small "
            "oil lamps on the steps.",
    "HOME": "Place: Devansh and Tara's small home at the edge of the village: a mud house with a thatched roof, a neem tree, a courtyard "
            "with a tulsi plant, a wooden swing, white rangoli at the door.",
    "HALL": "Place: King Dhurjaya's throne hall in ancient Hindu temple style: rows of intricately carved stone pillars with gods and dancers, brass oil lamps, maroon curtains, a golden throne, sunlight through tall windows.",
    "FIELD": "Place: the sacred battleground far outside Rudrapura: an endless plain of cracked grey earth between two mountains, "
             "the only place where gods and demons are allowed to use their powers.",
    "SKY": "Place: the night sky above the ruins of Rudrapura, an enormous crimson moon rising for the first time, stars beginning to move.",
    "CAVE": "Place: a Himalayan cave at night, snow outside, a single oil lamp, a giant banyan root hanging over the entrance, fireflies.",
}

# ---------------------------------------------------------------- shots
# (title, type, camera, action_md, dialogue (speaker, line, delivery) or None, sound, music, attach, chars, place, prompt_action)
PARTS = [
 ("PART 1: THE COMMANDER AND THE PRINCESS", "A good king's daughter, a cruel uncle on the throne, and a commander who loves her without fear.", [
  ("The golden days", "ESTABLISHING, action", "Slow crane up from the royal balcony over the city.",
   "Long ago. 0–4 s: The good **KING SURYAVARDHAN** and **QUEEN MAYAVATI**, the greatest and kindest witch of her age, stand on the palace balcony. 4–8 s: The queen lifts her palms: hundreds of glowing blue lanterns float up over Rudrapura. The people below cheer.",
   None, "Cheering, temple bells, a soft magical shimmer.", "Warm bansuri and strings: the golden age.", "King Suryavardhan, Queen Mayavati", ["GOOD", "QUEEN"], "CITY",
   "Night. The good King Suryavardhan and Queen Mayavati stand side by side on a white marble palace balcony, smiling. The queen lifts both palms and hundreds of glowing blue lanterns float up into the sky over the happy city. People in the streets below cheer and wave. The camera slowly cranes up."),
  ("The crown changes hands", "MEDIUM, action", "Slow push-in on the crown.",
   "Years later. 0–4 s: The court in mourning white. The good king's simple gold crown rests on a white silk cushion. 4–8 s: **DHURJAYA**, the king's younger brother, lifts it with ringed fingers and places it on his own head. A thin smile. In the back, **TARA** stands alone in white, tears in her eyes.",
   None, "Silence, a single temple bell.", "One low cello note.", "King Dhurjaya, Tara", ["KING", "TARA"], "HALL",
   "The white marble throne hall, everyone dressed in plain mourning white, heads bowed. A simple gold crown rests on a white silk cushion. Dhurjaya, in white robes with many gold rings, slowly lifts the crown and places it on his own head, a thin cold smile on his face. In the background Tara stands alone in a white saree, tears in her eyes."),
  ("The first decree", "WIDE, dialogue", "Low angle on the new king at the iron pillar.",
   "0–3 s: Soldiers raise a tall black iron pillar in the square, carved with a crossed-out glowing hand. 3–8 s: The new king, to the crowd:",
   ("KING DHURJAYA", "From today... magic is forbidden in Rudrapura.", "loud, looking straight at Tara"),
   "Hammers on iron, the crowd murmuring.", "Low drums.", "King Dhurjaya", ["KING"], "CITY",
   "Low angle in the main square: soldiers raise a tall black iron pillar carved with a crossed-out glowing hand. King Dhurjaya stands in front of it in his heavy gold crown, raising one ringed hand to the crowd, and speaks, staring coldly at someone in the crowd."),
  ("The commander", "WIDE, action", "Circling camera in the training ground.",
   "0–5 s: **DEVANSH** faces five soldiers with wooden staffs. He moves like water: three moves, and all five staffs fly out of their hands. 5–8 s: He laughs, reaches down and **pulls the last soldier up by the hand**. The soldiers cheer and raise their fists.",
   None, "Wood clacking, the crowd shouting \"Commander! Commander!\"", "Taiko drums, heroic.", "Devansh", ["DEV"], "CITY",
   "In a sunny dusty training ground beside the palace, Devansh faces five soldiers holding wooden staffs. He moves fast and graceful like water and in three quick moves all five staffs fly out of their hands. Then he laughs warmly, reaches down and pulls the last soldier up by the hand. The soldiers cheer and raise their fists. The camera circles around him."),
  ("The jealous king", "MEDIUM CLOSE, dialogue", "Low angle on the palace balcony.",
   "0–3 s: On the balcony above, **KING DHURJAYA** watches the cheering. His ringed fingers tighten on the marble railing. 3–8 s: His smile does not reach his eyes.",
   ("KING DHURJAYA", "The people cheer for him... not for their king.", "quietly, through his teeth"),
   "The crowd cheering far below.", "The strings drop to one low note.", "King Dhurjaya", ["KING"], "CITY",
   "Medium close shot of King Dhurjaya on a white marble palace balcony, looking down at a cheering crowd below. His gold-ringed fingers slowly tighten on the marble railing. His thin smile does not reach his cold eyes."),
  ("Every eye on her", "TRACKING, action", "Camera walks backwards in front of her.",
   "0–8 s: The princess, now treated like a servant by her uncle: no jewels, a plain faded saree. **TARA** walks through the market with a brass water pot on her hip. Every man turns to look at her beauty... and then quickly **looks away in fear**. A merchant drops his scale. Two men step back from her path. She walks on, calm, used to it.",
   None, "The market goes quiet around her; whispers.", "A soft bell chime.", "Tara", ["TARA"], "CITY",
   "Tracking shot walking backwards in front of Tara, dressed in a plain faded blue cotton saree with no jewellery, as she walks calmly through the busy market carrying a brass water pot on her hip. Every man turns to stare at her beauty, then quickly looks away, afraid. A merchant drops his weighing scale. Two men step back out of her path. She keeps walking, calm and graceful."),
  ("The promise to the law", "MEDIUM, action", "Slow push-in.",
   "0–3 s: **THE OLD FLOWER WOMAN** cries over a basket of wilted marigolds. 3–5 s: Tara kneels; her right hand lifts and **blue light begins to glow in her palm**... 5–8 s: She sees the iron pillar behind her, and slowly **closes her fist**. The light goes out. Instead, she takes the fresh flowers from her own hair and puts them in the old woman's basket.",
   None, "A soft magical hum that stops suddenly.", "Strings, tender.", "Tara, the old flower woman", ["TARA", "AMMA"], "CITY",
   "The old flower woman sits crying softly over a basket of wilted marigolds. Tara kneels in front of her and lifts her right hand; soft blue light begins to glow in her palm. She glances at the black iron pillar behind her, and slowly closes her fist; the blue light fades away. Instead, she takes the fresh white jasmine flowers from her own hair and gently places them in the old woman's basket. The old woman smiles through her tears."),
  ("He saw everything", "CLOSE-UP, dialogue", "Close on Devansh, then she turns.",
   "0–3 s: Devansh has been watching from the crowd. He walks up beside her, soft, curious. 3–8 s: He speaks.",
   ("DEVANSH", "You stopped yourself. Why?", "gentle, amazed"),
   "Market sounds, softer.", "—", "Devansh, Tara", ["DEV", "TARA"], "CITY",
   "Close-up of Devansh in the market crowd, warm brown eyes full of wonder, looking at Tara beside him as she stands up from the flower basket."),
  ("A promise is stronger", "CLOSE-UP, dialogue", "Close on Tara.",
   "0–3 s: She looks at him for the first time. Nobody has ever looked at her without fear. 3–8 s: She smiles.",
   ("TARA", "Because a promise is stronger than magic.", "softly, with a small smile"),
   "A breeze, a temple bell.", "The love theme begins (piano).", "Tara", ["TARA"], "CITY",
   "Close-up of Tara looking up at Devansh, surprised that he is not afraid of her. A soft breeze moves the stars in her hair. She smiles gently."),
  ("The red thread", "CLOSE TWO-SHOT, dialogue", "Close on their hands, then up to his face.",
   "Months later. 0–4 s: On the moonlit ghat, Devansh ties a **red thread** around Tara's wrist, slowly, carefully, three knots. 4–8 s: He looks into her eyes.",
   ("DEVANSH", "My promise. I will always come back to you.", "a whisper"),
   "Crickets, the river.", "Love theme, full.", "Devansh, Tara", ["DEV", "TARA"], "GHAT",
   "Close-up of Devansh's hands tying a thin red thread around Tara's wrist with three careful knots, then the camera rises to his face as he looks into her eyes, the moon and the oil lamps glowing behind them."),
  ("I will always wait", "CLOSE-UP, dialogue", "Close on Tara.",
   "0–3 s: Tara looks at the thread, then at him, tears shining, laughing at the same time. 3–8 s: She speaks.",
   ("TARA", "Then I will always wait.", "laughing through tears"),
   "River, crickets.", "—", "Tara", ["TARA"], "GHAT",
   "Close-up of Tara on the moonlit ghat, looking at the red thread on her wrist and then up at Devansh, tears shining in her silver-grey eyes while she laughs softly."),
  ("The wedding", "WIDE, action", "Crane shot rising above the courtyard.",
   "0–5 s: Marigold petals rain down. Devansh and Tara **exchange garlands** while the whole village claps and throws flowers. 5–8 s: The camera rises: at the back of the crowd, a royal messenger places the **king's gift**, a cold gold box, and walks away without a smile.",
   None, "Drums, nadaswaram, laughter, clapping.", "A festive folk burst.", "Devansh, Tara", ["DEV", "TARA"], "HOME",
   "A joyful village wedding in the courtyard. Marigold petals rain down as Devansh, in a cream silk wedding kurta, and Tara, in a red and gold bridal saree, exchange flower garlands. Villagers clap and throw petals. The camera rises above the crowd; at the back, a royal messenger silently places a cold golden box on a table and walks away without smiling."),
  ("Two pairs of sandals", "INSERT, action", "Slow tilt across the doorway.",
   "Years later. 0–4 s: At the door of their home: two big pairs of sandals... and **two small pairs** beside them. Two wooden toy horses on the step. 4–8 s: On the wall, **two big turmeric handprints and two small ones**. Off screen, two happy laughs echo.",
   None, "Laughter echoing, the swing creaking.", "The music box plays the lullaby for the first time.", "none", [], "HOME",
   "Slow tilt across the doorway of the home in warm morning sun: two big pairs of leather sandals and two small pairs of sandals side by side, two painted wooden toy horses on the step. Then on the mud wall beside the door: two big yellow turmeric handprints and two small handprints. Nobody is visible. Warm, happy, peaceful."),
  ("Appa is home", "MEDIUM, action", "From behind two running figures (faces never shown).",
   "0–3 s: Devansh walks in through the gate, still in armour. He drops to one knee and **opens his arms**. 3–8 s: **ISHAAN and DIYA** (his twins, 6) run into his arms. We only see them from behind, out of focus. He lifts both and spins, laughing. Tara watches from the door, smiling.",
   None, "Two happy voices: \"Appa!\"", "Music box + warm strings.", "Devansh, Tara",
   ["DEV", "TARA"], "HOME",
   "Devansh walks in through the courtyard gate in his armour, drops to one knee and opens his arms wide. Two small figures in simple cotton clothes, seen only from behind and out of focus, run into his arms. He lifts them both and spins around laughing. Tara watches from the doorway, smiling with love. Faces of the two small figures are never shown."),
  ("The lullaby", "MEDIUM, action", "Static, lamp-lit.",
   "Night. 0–8 s: Tara sits by the oil lamp, softly humming. Behind her, three shapes sleep under one blanket: Devansh and the twins. She looks at them and smiles. **This hum is the same tune as the music box and Nila's lullaby.**",
   None, "Tara humming, crickets.", "Her humming is the music.", "Tara", ["TARA"], "HOME",
   "Night inside the small home, lit by one oil lamp. Tara sits beside the lamp, softly humming a gentle tune with her eyes half closed. Behind her, in soft shadow, three shapes sleep peacefully under one blanket. She looks back at them and smiles."),
  ("Together they could take my throne", "CLOSE-UP, dialogue", "Slow push-in on the king.",
   "0–3 s: In the throne hall, the king turns the wedding gift box in his fingers. He fears them: the true king's daughter with her mother's magic, and the commander the army loves. 3–8 s: To his minister:",
   ("KING DHURJAYA", "Her mother's magic... his sword... together they could take my throne.", "slow, poisonous"),
   "Silence, a ring tapping on gold.", "A low cello note.", "King Dhurjaya", ["KING"], "HALL",
   "Close-up of King Dhurjaya on his golden throne, slowly turning a small golden box in his ringed fingers, eyes narrow and greedy, speaking to someone off screen."),
  ("The sky breaks", "WIDE, action", "Low angle from the village, looking up.",
   "0–4 s: The sky over the far battleground splits: on one side a golden army of glowing gods, on the other a storm of horned shadow demons. 4–8 s: A war horn shakes the earth. Villagers run inside. Tara grips the red thread on her wrist.",
   None, "A giant war horn, thunder.", "Choir + taiko: the war begins.", "Tara", ["TARA"], "HOME",
   "Low angle from the village looking up: the evening sky far away splits open. On the left, a golden army of glowing armoured gods appears in the clouds; on the right, a storm of horned shadow demons pours out of black smoke. Thunder. Villagers run inside their houses. Tara stands at her door and grips the red thread on her wrist, worried."),
 ]),
 ("PART 2: THE NIGHT OF ASHES", "A god breaks the law, a king lies, and Devansh comes home too late.", [
  ("Gods against demons", "WIDE, action", "Epic aerial over the battleground.",
   "0–8 s: On the sacred battleground, golden light and black smoke crash together. Gods swing glowing weapons; shadow demons dissolve into smoke and come back.",
   None, "Thunder, roars, clashing metal.", "Full choir and war drums.", "none", [], "FIELD",
   "Epic aerial shot over the sacred battleground: a golden army of glowing gods charges into a storm of horned shadow demons. Golden light and black smoke crash together, glowing weapons flash, shadow creatures scatter into smoke and reform. Huge, cinematic."),
  ("Sent away", "CLOSE-UP, dialogue", "Close on the king, Devansh kneeling below.",
   "0–3 s: Devansh kneels before the throne. 3–8 s: The king smiles down at him. **He is sending Devansh far away on purpose.**",
   ("KING DHURJAYA", "Only you can guard the eastern border, Commander.", "warm, false"),
   "Silence in the hall.", "A single low note.", "King Dhurjaya, Devansh", ["KING", "DEV"], "HALL",
   "Close-up of King Dhurjaya on his golden throne smiling falsely down at Devansh, who kneels below with his head bowed."),
  ("Come back before the lamp goes out", "CLOSE-UP, dialogue", "Close two-shot at the door.",
   "0–4 s: At the door, Devansh touches the red thread on Tara's wrist. She holds his face. 4–8 s:",
   ("TARA", "Come back before the lamp goes out.", "soft, a little afraid"),
   "Evening wind, the lamp flickering.", "Love theme, one last time, slow.", "Tara, Devansh", ["TARA", "DEV"], "HOME",
   "Close two-shot at the door of the home at dusk: Devansh in armour touches the red thread on Tara's wrist; she holds his face in both hands and looks into his eyes. An oil lamp flickers beside the door."),
  ("The god breaks the law", "WIDE, action", "Fast tracking shot down the village street.",
   "0–4 s: A small shadow imp flees out of the battleground into the village. **VAJRAKETU** flies after it, laughing. 4–8 s: He hurls his lightning spear. The imp dodges; the lightning **strikes the ground right in front of Tara's home**. Golden sparks crackle over the stones. Villagers scream and hide.",
   None, "Lightning crack, screams.", "Brass stab.", "Vajraketu, Tara", ["VAJ", "TARA"], "HOME",
   "A small shadow imp with horns and glowing yellow eyes flees down the village street. Vajraketu flies after it, laughing, and hurls his golden lightning spear. The imp dodges and the lightning strikes the ground right in front of Devansh and Tara's home with a blinding flash; golden sparks crackle over the stones. Villagers hide behind doors. Tara is not hurt; she stares from the doorway in shock."),
  ("Dust under my feet", "CLOSE-UP, dialogue", "Low angle on the god.",
   "0–3 s: Vajraketu hovers, looks at the frightened humans with disgust. 3–8 s:",
   ("VAJRAKETU", "Humans... dust under my feet.", "bored, arrogant"),
   "Wind, sparks fizzling.", "—", "Vajraketu", ["VAJ"], "HOME",
   "Low angle close-up of Vajraketu floating above the village street, lightning crackling in his eyes, looking down at the frightened villagers with disgust. Then he turns and flies away into the clouds."),
  ("The fallen god", "WIDE, action", "From the ground looking up.",
   "0–4 s: On the battleground, a giant demon strikes a golden god; the god fades into **golden sparks**. His golden helmet falls and rolls. 4–8 s: The gods win. They rise into the sky and **leave without looking back** at the earth.",
   None, "A final thunderclap, then wind.", "The choir fades into silence.", "none", [], "FIELD",
   "On the battleground, a giant horned shadow demon strikes a glowing golden god, and the god fades away into drifting golden sparks; his golden helmet falls and rolls across the cracked earth. Then the gods raise their weapons in victory, rise into the sky and disappear into the clouds without looking back at the earth."),
  ("The lie", "CLOSE-UP, dialogue", "Low angle on the king on the palace steps.",
   "0–3 s: In the square, soldiers drag Tara forward. Her wrists are locked in **dull iron chains that silence her magic**. The king holds up the fallen god's golden helmet. 3–8 s:",
   ("KING DHURJAYA", "Magic in our village! A god has fallen... SHE did it!", "shouting to the crowd"),
   "The crowd gasps.", "Low drums, slow.", "King Dhurjaya", ["KING"], "CITY",
   "Low angle close-up of King Dhurjaya on the palace steps holding up a golden god's helmet, shouting to a crowd, pointing his ringed finger down at someone below."),
  ("The crowd turns", "WIDE, action", "Slow pan across faces.",
   "0–5 s: The same men who once stared at her now raise torches and shout. Some soldiers and ministers **laugh cruelly**: **remember these faces.** 5–8 s: Only the old flower woman shakes her head, crying: no, no.",
   None, "Angry crowd, torches crackling.", "Drums grow.", "the old flower woman", ["AMMA"], "CITY",
   "Slow pan across an angry crowd in the main square at dusk, raising torches and shouting. Several soldiers and fat ministers in rich robes laugh cruelly. At the end of the pan, the old flower woman stands still among them, crying and shaking her head."),
  ("I broke no promise", "CLOSE-UP, dialogue", "Close on Tara.",
   "0–3 s: Chained, Tara lifts her head. Calm. One tear. 3–8 s: She looks straight at the king.",
   ("TARA", "I broke no promise.", "quiet, unbroken"),
   "The crowd goes silent.", "Silence.", "Tara", ["TARA"], "CITY",
   "Close-up of Tara standing in the square, wrists locked in dull grey iron chains, hair loose in the wind, torchlight on her face. She lifts her head, calm and dignified, one tear on her cheek, looking up at the king."),
  ("The house of flames", "WIDE, action", "Static wide shot, from far away.",
   "Night. 0–4 s: Soldiers lock the door of Tara's home from outside. 4–8 s: Torches touch the thatched roof. Flames climb into the night. The neem tree glows orange. (We never see her inside.)",
   None, "Fire roaring, wood cracking.", "One deep drone.", "none", [], "HOME",
   "Night. Wide static shot from far away of the small mud house: soldiers bar the door with a wooden beam from outside and walk away. Torches are thrown onto the empty thatched roof and huge flames climb into the night sky. The neem tree glows orange. No person is visible near the fire."),
  ("The back door", "INSERT, action", "Low, at the back step.",
   "0–5 s: At the back of the house, in the smoke: **two small pairs of sandals** are left on the step. The back door swings shut. **Ishaan and Diya ran inside to find Amma.** Nobody saw them. 5–8 s: The two wooden toy horses lie on the ground.",
   None, "Fire, a door creaking shut.", "The music box, slowed and broken.", "none", [], "HOME",
   "Low close shot at the back door of the house at night, orange firelight and smoke: two small pairs of sandals lie on the back step, the wooden back door slowly swings shut by itself. Two painted wooden toy horses lie on the ground. Nobody is visible."),
  ("Her last song", "CLOSE-UP, action", "Close on Tara's face only.",
   "0–8 s: Inside, orange glow and smoke. Tara kneels, holding two small shapes hidden in the folds of her saree (only her face is seen). She **hums the lullaby**, eyes closed, tears falling. Silver-blue light rises from her heart and sinks into the floor: **she is pouring all her magic into what will remain.**",
   None, "Her humming. The fire is muffled, far away.", "Only her humming.", "Tara", ["TARA"], "HOME",
   "Close-up of Tara's face inside a dim smoky room lit by an orange glow from outside the walls. She kneels with her eyes closed, holding two small shapes wrapped in the folds of her blue saree against her chest, only her face visible, humming softly, tears falling. A soft silver-blue light rises from her heart and slowly sinks down into the floor like glowing dust."),
  ("Too late", "WIDE, action", "Handheld, following him.",
   "Dawn. 0–3 s: Devansh rides back smiling... then sees the smoke. 3–8 s: He jumps off the horse and runs. He stops at the black frame of his home. On the ground: a mound of **softly glowing silver ash**, the red thread lying on top, two blackened toy horses. He falls to his knees.",
   None, "Hooves, then only a high ringing.", "Silence.", "Devansh", ["DEV"], "HOME",
   "Dawn, grey smoke in the air. Devansh rides toward his home smiling, then sees the smoke and his face falls. He jumps off the horse and runs. He stops at the collapsed black frame of the house. On the ground lies a mound of softly glowing silver ash with a red thread lying on top, beside two blackened wooden toy horses. He falls to his knees, mouth open, no sound."),
  ("No longer my commander", "CLOSE-UP, dialogue", "The king on horseback, Devansh below.",
   "0–3 s: Soldiers rip the blue commander's sash from Devansh's shoulder and throw his badge in the mud. He doesn't even move. 3–8 s: The king, on his horse:",
   ("KING DHURJAYA", "You are no longer my commander.", "cold, satisfied"),
   "Horses snorting, wind.", "—", "King Dhurjaya, Devansh", ["KING", "DEV"], "HOME",
   "Close-up of King Dhurjaya on a white horse looking down coldly. Below him, soldiers tear the blue sash from the shoulder of Devansh, who kneels motionless in the ash, and throw a silver badge into the mud."),
  ("The truth", "CLOSE-UP, dialogue", "Close on the old woman kneeling beside him.",
   "0–3 s: When everyone has gone, the old flower woman kneels beside him and holds his hand. 3–8 s:",
   ("THE OLD FLOWER WOMAN", "It was not her magic. It was a god's lightning... and the king knew.", "whispering, shaking"),
   "Wind, ash falling.", "A low choir note begins.", "the old flower woman, Devansh", ["AMMA", "DEV"], "HOME",
   "Close-up of the old flower woman kneeling in grey ash beside Devansh, holding his hand, whispering urgently with tears in her eyes."),
  ("Her gift", "CLOSE-UP, action", "From his hand up to his eyes.",
   "0–3 s: Devansh touches the glowing silver ash. 3–6 s: It **rushes into his hands**. Silver and red light climbs his arms like veins. 6–8 s: His warm brown eyes turn **gold**, then blaze. The ground cracks around him. Tara's love + his rage: her power grows a million times.",
   None, "A deep rumble, a heartbeat, then a roar of wind.", "Choir + braam + taiko: the birth.", "Devansh", ["DEV"], "HOME",
   "Close-up of Devansh's trembling hand touching a mound of softly glowing silver ash. The ash rises and rushes into his hand; glowing silver and red light climbs up his arms like veins. The camera rises to his face: his warm brown eyes slowly turn golden and begin to glow. The ground cracks around him and a dark red aura bursts upward."),
 ]),
 ("PART 3: RAKTAASUR", "The kind commander is gone. A storm walks into Rudrapura.", [
  ("He rises", "MEDIUM, action", "Low angle, slow.",
   "0–4 s: Devansh rises from the ash. His hair comes loose and flows in the wind. 4–8 s: He picks up Tara's red thread and **ties it on his own wrist**. (The same old thread he holds in Episode 3.)",
   None, "Wind, distant thunder.", "Low drone + heartbeat.", "Devansh (changed)", ["DEVR"], "HOME",
   "Low angle: Devansh slowly rises from a field of grey ash, his long black hair coming loose and flowing in the wind, golden eyes glowing, a red and silver aura around him. He picks up a faded red thread from the ash and slowly ties it around his own right wrist."),
  ("The walk", "WIDE, action", "Behind him, toward the palace.",
   "0–8 s: He walks toward the palace. Under each step, the green grass turns black. At the gates, a thousand soldiers raise their spears. He does not slow down.",
   None, "Footsteps, armour rattling, war horns.", "The G-funk groove from Episode 3 starts: slow, swaggering.", "Devansh (changed)", ["DEVR"], "CITY",
   "Wide shot from behind Devansh as he walks calmly up the road toward the white palace. Under each step the green grass turns black. At the palace gates a thousand soldiers in armour raise their spears and shields. He does not slow down."),
  ("Their magic is mine", "MEDIUM, action", "Slow push-in.",
   "0–3 s: The king's royal magicians fire beams of fire and lightning at him. 3–8 s: He raises one palm. The beams **bend and flow into his hand**. He closes his fist. The magicians' hands go dark.",
   None, "Magic crackling, then a deep swallow of sound.", "A bass drop.", "Devansh (changed)", ["DEVR"], "CITY",
   "Royal magicians in purple robes on the palace walls fire bright beams of orange and blue energy at Devansh. He calmly raises one open palm; the beams bend in the air and flow into his hand like water. He closes his fist and the glow in the magicians' hands goes dark. They step back, terrified."),
  ("The army falls", "WIDE, action", "Overhead, then ground level.",
   "0–4 s: Thousands of soldiers charge. 4–8 s: As they reach him, glowing streams of light leave their bodies and flow into him. They drop to their knees and **fade into drifting grey dust**. He keeps walking.",
   None, "A roar of charging feet, then a strange silence.", "Choir stabs on the groove.", "Devansh (changed)", ["DEVR"], "CITY",
   "Overhead shot: thousands of soldiers charge at Devansh from every side. As they reach him, glowing streams of light flow out of them and into his body; they fall to their knees and fade into drifting grey dust that blows away. He keeps walking forward without stopping."),
  ("The king begs the heavens", "CLOSE-UP, dialogue", "Close on the king kneeling at a golden altar.",
   "0–3 s: The king throws his crown down and kneels at a golden altar, sweating. 3–8 s:",
   ("KING DHURJAYA", "Lord Vajraketu! Save me!", "screaming, terrified"),
   "Distant screams, the altar bells shaking.", "Riser.", "King Dhurjaya", ["KING"], "HALL",
   "Close-up of King Dhurjaya kneeling at a golden temple altar in his palace, sweating and shaking, his crown on the floor, screaming up at the ceiling with his hands joined."),
  ("The heavens answer", "WIDE, dialogue", "Low angle into the torn sky.",
   "0–3 s: The sky tears open. Vajraketu descends with **lakhs of golden warriors** behind him. 3–8 s:",
   ("VAJRAKETU", "You dare rise against the heavens, human?", "booming, arrogant"),
   "Thunder, a golden choir.", "Brass + choir.", "Vajraketu", ["VAJ"], "FIELD",
   "Low angle: the sky tears open with golden light and Vajraketu descends, lightning spear in hand, with an endless army of golden glowing warriors behind him filling the sky. He points his spear down and speaks."),
  ("You broke your own law", "CLOSE-UP, dialogue", "Extreme close on Devansh's eyes, then face.",
   "0–3 s: Devansh looks up. No fear. 3–8 s:",
   ("DEVANSH", "You broke your own law. My family paid.", "quiet, ice cold"),
   "Wind, his aura humming.", "Silence, then one taiko hit after the line.", "Devansh (changed)", ["DEVR"], "FIELD",
   "Extreme close-up of Devansh's glowing golden eyes, then his whole face as he looks up at the sky without fear, calm and ice cold, red and silver aura flowing around him."),
  ("Storm against heaven", "WIDE, action", "Epic aerial.",
   "0–8 s: Red-silver storm against golden lightning. Devansh cuts through the golden army like a comet; every warrior he passes loses his light to him.",
   None, "Thunder, explosions of light.", "Everything: choir, brass, taiko, groove.", "Devansh (changed), Vajraketu", ["DEVR", "VAJ"], "FIELD",
   "Epic aerial shot of the sacred battleground: Devansh, wrapped in a red and silver storm, flies through an endless golden army like a comet; every golden warrior he passes loses their glow, the light flowing into him. Vajraketu's lightning strikes all around."),
  ("The spear breaks", "CLOSE, action", "Slow motion.",
   "0–3 s: Vajraketu hurls his lightning spear. Devansh **catches it in his bare hand**. 3–6 s: The spear turns red and **snaps**. 6–8 s: The god's golden light pours out of him into Devansh. Vajraketu falls to his knees, his armour cracks, and he scatters into **golden sparks**.",
   None, "A crack like the sky splitting.", "The biggest hit of the series.", "Devansh (changed), Vajraketu", ["DEVR", "VAJ"], "FIELD",
   "Slow motion: Vajraketu hurls his golden lightning spear; Devansh catches it in his bare hand. The spear glows red and snaps in two. Golden light pours out of Vajraketu and flows into Devansh. The god falls to his knees, his golden armour cracks, and he scatters into drifting golden sparks."),
  ("Mercy", "CLOSE-UP, dialogue", "Low, on the floor of the throne hall.",
   "0–3 s: The king crawls backwards across the marble floor. Devansh walks toward him, slowly. 3–8 s:",
   ("KING DHURJAYA", "Mercy! Please... mercy!", "sobbing"),
   "Slow footsteps on marble.", "Only the heartbeat.", "King Dhurjaya, Devansh (changed)", ["KING", "DEVR"], "HALL",
   "Low close-up of King Dhurjaya crawling backwards across the marble throne hall floor, sobbing and begging with his hands raised. In the background, Devansh walks slowly toward him, glowing golden eyes."),
  ("She asked too", "CLOSE-UP, dialogue", "Close on Devansh, then the crown.",
   "0–4 s: Devansh looks down at him. 4–8 s: After the line, he opens his hand. The king fades into grey dust; only the **gold crown** falls onto the empty robes and rolls.",
   ("DEVANSH", "She asked you for mercy too.", "almost a whisper"),
   "Silence, then the crown rolling on marble.", "Silence.", "Devansh (changed)", ["DEVR"], "HALL",
   "Close-up of Devansh looking down, calm, golden eyes glowing. He slowly opens his hand toward the floor. Then a close shot of the floor: a heavy gold crown falls onto empty maroon robes in a swirl of grey dust and rolls across the white marble."),
  ("The red storm", "WIDE, action", "Aerial over the whole kingdom.",
   "0–8 s: A red storm sweeps over all of Rudrapura. In the streets, the silhouettes of villagers are swallowed by red mist and vanish. **(The audience believes he took the whole kingdom.)** Look closely: inside the mist there is a faint **blue shimmer**, Tara's colour.",
   None, "Wind like a scream, then nothing.", "Choir, one long chord.", "none", [], "CITY",
   "Aerial shot at dusk: a huge swirling red storm sweeps over the whole kingdom of Rudrapura. In the streets far below, the dark silhouettes of villagers are wrapped in red mist and vanish from sight. Inside the red mist there is a very faint soft blue shimmer. Ominous and silent."),
  ("Three names", "MEDIUM, dialogue", "Static on the ruins.",
   "Night. 0–4 s: Devansh sits alone on the broken palace steps. Above him, the **crimson moon rises for the first time**. He opens his palm: a little silver ash. 4–8 s:",
   ("DEVANSH", "Tara... Ishaan... Diya...", "broken, a whisper, tears"),
   "Total silence, wind.", "The music box, three notes.", "Devansh (changed)", ["DEVR"], "SKY",
   "Night. Devansh sits alone on the broken steps of the ruined palace, an enormous crimson moon rising behind him for the first time. He opens his palm, holding a little softly glowing silver ash, and tears fall from his golden eyes as he whispers."),
  ("The stars speak", "WIDE, dialogue (voice)", "Rising up into the stars.",
   "0–8 s: The stars begin to move and form a giant turning wheel in the sky. A deep cosmic voice, from everywhere:",
   ("THE COSMIC VOICE", "Three lights were taken. Three can return... in the eighteenth year of a light born from you.", "deep, echoing, from the sky"),
   "A cosmic hum.", "A low choir that sounds like the universe breathing.", "none", [], "SKY",
   "The camera rises from the ruins up into the night sky: the stars begin to move and slowly form a giant glowing turning wheel around the crimson moon. A deep echoing voice speaks from the sky; no face is visible."),
  ("Forgive me", "MEDIUM, dialogue", "Close on Devansh; vision behind him.",
   "0–4 s: Devansh looks up. His tears stop. His face turns to stone. In the sky behind him, a vision: **a beautiful queen with a gold maang tikka, holding a lamp** (Nila). 4–8 s:",
   ("DEVANSH", "Forgive me.", "cold, decided"),
   "Silence.", "The first notes of the Raktaasur theme.", "Devansh (changed), Queen Nila (vision)", ["DEVR", "NILA"], "SKY",
   "Close-up of Devansh looking up at the stars; his tears stop and his face becomes cold and decided. Behind him, in the night sky, a soft glowing vision appears of Queen Nila holding a small oil lamp, her gold maang tikka shining, her face half in moonlight."),
  ("The Maharshi knows", "CLOSE-UP, dialogue", "Slow push-in.",
   "0–3 s: Far away in a Himalayan cave, **MAHARSHI VISHWA** opens his eyes. A tear. 3–8 s:",
   ("MAHARSHI VISHWA", "The stars will return what he lost... but the price will break even him.", "slow, sorrowful"),
   "Wind, the lamp flame.", "The music box, one note. Then the title card.", "Maharshi Vishwa", ["GURU"], "CAVE",
   "Close-up of Maharshi Vishwa meditating in a Himalayan cave by a single oil lamp. He slowly opens his eyes, a tear rolls down into his white beard, and he speaks softly."),
 ]),
]


def prompt(shot):
    title, typ, cam, act, dlg, snd, mus, att, chars, place, pact = shot
    lines = [STYLE, P[place]] + [C[c] for c in chars] + [pact + (" Camera: " + cam if cam else "")]
    if dlg:
        who, line, how = dlg
        lines += [LIPS, f"{who.title()}, {how}: \"{line}\""]
    else:
        lines.append("No dialogue. Nobody speaks.")
    lines += [f"Audio: {snd.replace(chr(34), '')}", "No background music.", AVOID]
    return "\n".join(lines)


def main():
    out = ["# THE HIDDEN PRINCE: \"RAKTAASUR: ORIGIN\" (3-part villain backstory)", "",
           "**Replaces** `special_before_the_darkness.md` (Devansh is now the kingdom's commander, not a healer).",
           "**Length:** 3 parts, about **2 minutes each** (Mitra uses the best 4–6 s of every 8-second shot). Vertical 9:16.",
           "**Release:** right after Episode 3, one part every 2 days, then Episode 4. Cut 2 teaser Shorts from each part.", "",
           "## The story in one breath",
           "Long ago, the good **KING SURYAVARDHAN** and **QUEEN MAYAVATI**, the greatest and kindest witch of her age, ruled **RUDRAPURA** "
           "in a golden age. After they were gone, the king's younger brother **DHURJAYA** took the crown. His first decree: *magic is forbidden*. "
           "He feared his niece, **PRINCESS TARA**, who had her mother's magic and the true king's blood, so he took her jewels and her place "
           "and treated her like a servant in her own palace. She obeyed his law and never used her magic. Every man wanted her and feared her; "
           "only **DEVANSH**, the strongest and kindest commander of the army, loved her without fear. They married and had twins, "
           "**ISHAAN and DIYA**. Dhurjaya saw the true king's daughter and the commander the army loved, together, and feared for his throne.",
           "",
           "Then gods and demons went to war on the **sacred battleground**, the only place where powers are allowed. The arrogant storm god "
           "**VAJRAKETU** broke that law: chasing a small imp, he threw his lightning into the village, right at Tara's door. On the battlefield, "
           "a god fell to a demon. The gods won and left without caring about the earth. The king saw his chance: he sent Devansh far away, then told "
           "the people *\"Tara used magic and struck down a god.\"* Chained in iron that silenced her magic, Tara was locked inside her home and "
           "the house was set on fire. The twins ran in through the back door to find her. Nobody saw them.",
           "",
           "In her last moments, Tara hummed her lullaby and poured all her magic into what would remain of her. Devansh came home to glowing silver "
           "ash, the red thread and two toy horses. The king took his title. The old flower woman told him the truth. He touched the ash, and Tara's "
           "power, multiplied a million times by his grief and rage, became his. He rose as **RAKTAASUR**. He took the magic of the royal magicians, "
           "the light of the king's army, the power of Vajraketu and his golden host, and finally the king himself. A red storm covered the kingdom. "
           "Then the stars spoke: *\"Three lights were taken. Three can return... in the eighteenth year of a light born from you.\"* "
           "He saw a queen with a lamp (NILA) and whispered: *\"Forgive me.\"*",
           "",
           "## Director's secrets (do not reveal on screen)",
           "1. **He only took the adharmic.** Everyone he destroys was shown being cruel first: the laughing soldiers and ministers (Part 2, shot 8), "
           "Vajraketu (\"dust under my feet\"), the king. The **red storm** (Part 3, shot 12) did not take the villagers: it **carried the innocent "
           "families to a hidden valley**. The faint blue shimmer in the mist is Tara's magic protecting them. The old flower woman will appear alive "
           "in the finale. The audience must believe he destroyed everyone until the end of the series.",
           "2. **The cosmic event.** The stars' words mean his family can return only when a light born from him turns eighteen, and only through that light. "
           "Viewers should guess that he tricked Nila to make that child. **He deceived only one person: Nila.** Maharshi Vishwa knows everything "
           "(\"the price will break even him\") and reveals it in Episode 17.",
           "3. **Links to the series:** the red thread (Episode 3, shot 21), Tara's lullaby = the music box = the song Arjun hums in Episode 6, "
           "the crimson moon rises for the first time on the night Raktaasur is born, and Devansh's eyes turn the same gold as the king's.",
           "4. **The twins' faces are never shown.** We feel them through sandals, handprints, toy horses and laughter. It is more painful and passes the filter.",
           "",
           "## Character images (make these first in Gemini, attach them to every shot they appear in)",
           ]
    imgs = [("Devansh (commander)", "DEV"), ("Devansh (changed)", "DEVR"), ("Tara", "TARA"), ("King Dhurjaya", "KING"),
            ("Vajraketu", "VAJ"), ("The old flower woman", "AMMA")]
    for name, k in imgs:
        out += [f"**{name}:**", "```", "Semi-realistic 2D anime film style, like a high-budget Korean manhwa adaptation, full body character design, "
                "plain light background. " + C[k].split(": ", 1)[1], "```"]
    out += ["Use the existing **Guru Vishwa** and **Queen Nila** images from Episodes 1–2.", "",
            "## Rules for Gemini",
            "- Every shot is a **new clip**; attach the images listed under **Attach**. Copy the WHOLE grey box.",
            "- Dialogue shots are close-ups of ONE speaker with ONE line. If lips are off, regenerate only that shot.",
            "- **Never type:** kill, blood, death, dead, die, murder, wound, gore, burn, or any word about children or age. "
            "(Every prompt below was checked automatically.)",
            "- If Part 1 shot 14 (the twins running to Appa) is blocked, use the backup prompt under it.",
            "- Save as `o1_01.mp4 … o1_15.mp4`, `o2_01 … o2_16`, `o3_01 … o3_16`.", ""]
    bad = []
    for pi, (ptitle, logline, shots) in enumerate(PARTS, 1):
        out += ["---", "", f"# {ptitle}", f"*{logline}*", "", "| # | Shot | Line |", "|---|---|---|"]
        for si, s in enumerate(shots, 1):
            out.append(f"| {si} | {s[0]} | {'*\"' + s[4][1] + '\"*' if s[4] else '—'} |")
        out.append("")
        for si, s in enumerate(shots, 1):
            title, typ, cam, act, dlg, snd, mus, att = s[:8]
            out += [f"## PART {pi} · SHOT {si}: {title}  (`o{pi}_{si:02d}.mp4`)", f"- **Type:** {typ}", f"- **Camera:** {cam}",
                    f"- **Action:** {act}"]
            out.append(f"- **Dialogue:** **{dlg[0]}** *({dlg[2]})*: \"{dlg[1]}\"" if dlg else "- **Dialogue:** none")
            out += [f"- **Sound:** {snd}", f"- **Music cue:** {mus}", f"- **Attach:** {att}", "", "```"]
            p = prompt(s)
            out += [p, "```", ""]
            for w in re.findall(BANNED, p, re.I):
                bad.append((pi, si, w if isinstance(w, str) else w[0]))
            if pi == 1 and s[0] == "Appa is home":
                backup = prompt(s[:10] + ("Devansh walks in through the courtyard gate in his armour, drops to one knee and opens his arms wide, "
                                          "laughing. Two painted wooden toy horses roll toward him across the courtyard and the wooden swing "
                                          "sways as if someone just jumped off it. Tara watches from the doorway, smiling with love.",))
                out += ["**Backup prompt (if the one above is blocked):**", "```", backup, "```", ""]
                bad += [(1, si, w) for w in re.findall(BANNED, backup, re.I)]
    out += ["---", "", "## Ending of each part (Mitra adds in the edit)",
            "- **Part 1** ends on the war horn: text *\"PART 2: THE NIGHT OF ASHES\"*.",
            "- **Part 2** ends on his golden eyes opening: text *\"PART 3: RAKTAASUR\"*.",
            "- **Part 3** ends on the Maharshi's tear, then the crimson moon and the title *\"RAKTAASUR\"*, then *\"THE HIDDEN PRINCE\"*.",
            "", "## Music (Mitra composes)",
            "- Part 1: the love theme (piano, bansuri, strings) and the first music box, warm folk for the wedding.",
            "- Part 2: war choir, then the lullaby breaking apart, then SILENCE when he finds the ash, then the birth (choir + braam + taiko).",
            "- Part 3: the Episode 3 swagger groove and orchestra at full power, silence for \"Mercy\", the music box for the three names, "
            "and the cosmic choir for the stars.",
            "", "## Teaser Shorts", "- Part 1: \"Every eye on her\" + \"A promise is stronger than magic\" (shots 4–7).",
            "- Part 2: \"I broke no promise\" → the ash → golden eyes (shots 9, 13, 16).",
            "- Part 3: \"You broke your own law. My family paid.\" → the spear breaks (shots 6–9)."]
    assert not bad, bad
    open(os.path.join(HERE, "special_raktaasur_origin.md"), "w").write("\n".join(out) + "\n")
    print("ok", sum(len(p[2]) for p in PARTS), "shots")


if __name__ == "__main__":
    main()
