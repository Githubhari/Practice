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
           "over a white kurta, a deep blue commander's sash across his chest; when he uses his Shakti, blue-white lightning crackles along his sword and around his hands.",
    "DEVR": "Devansh after the change: the same handsome face, long straight black hair now loose and flowing, glowing golden eyes, "
            "cracked silver-steel armour dusted with grey ash, the torn blue sash hanging from one shoulder, a faded red thread on his "
            "right wrist, a dark red and silver aura rising around him like smoke.",
    "TARA": "Tara: breathtakingly beautiful Indian princess, age 26, fair skin, heir of the old king and the witch queen, the most powerful magician alive, long wavy black hair with tiny silver "
            "stars woven in, bright silver-grey eyes, a small silver crescent mark on her forehead, flowing deep blue and silver saree, "
            "silver bangles, a calm gentle face; when she uses her Shakti, glowing ribbons of water and soft blue-white light flow from her palms.",
    "TARAW": "Tara in her riding clothes: breathtakingly beautiful Indian princess, age 26, fair skin, long wavy black hair braided back with tiny "
             "silver stars woven in, bright silver-grey eyes, a small silver crescent mark on her forehead, a calm confident face; she wears a "
             "warrior queen's riding saree in deep blue and silver, draped tightly in the traditional nine-yard style tucked between the legs for "
             "riding, a polished silver chest guard and silver arm guards over the saree, a silver belt with a small silver water flask at her "
             "waist, leather riding boots; when she uses her Shakti, glowing ribbons of water and soft blue-white light flow from her palms.",
    "KING": "King Dhurjaya: heavy-set Indian king, about 50, thick black moustache, small cold eyes, a heavy gold crown, many gold rings, "
            "maroon and gold royal robes, a thin cruel smile.",
    "VAJ": "Vajraketu: an arrogant storm god, towering and glowing, golden armour with lightning patterns, long white-gold hair floating "
           "in the air, eyes crackling with blue-white lightning, a golden lightning spear, a proud cold face.",
    "GOOD": "King Suryavardhan: a kind noble Indian king, about 55, warm smile, grey-streaked beard, white and gold royal robes, a simple gold crown.",
    "QUEEN": "Queen Mayavati: a radiant Indian queen, about 45, the greatest and kindest witch of her age, long silver-streaked black hair with tiny silver stars, "
             "a silver crescent mark on her forehead, deep blue and silver royal saree; soft blue light and glowing petals swirl from her palms.",
    "CAPTAIN": "The enemy captain: a tall invader in black iron armour with a red sash, an open iron helmet with a red plume, a hard "
               "bearded face with cold grey eyes, a curved black sword; dark purple flames rise from his palm.",
    "MASK": "The raider leader: a tall lean man in tight black cloth armour, a black iron half-mask over the lower face, sharp cold eyes, "
            "a black hood, a long curved black sword; dark purple flames rise along the blade and from his palm.",
    "HERALD": "The royal herald: an older Indian man with a white turban, a neat grey moustache, white and saffron palace clothes, "
              "holding a long curved brass horn.",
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
            "the symbol of an open glowing hand crossed out (Shakti is forbidden here).",
    "BORDER": "Place: the eastern border of Rudrapura at dawn: a wide dusty plain below rocky hills, the army of Rudrapura in silver "
              "armour under saffron flags facing an invading army in black iron armour with iron face masks.",
    "COURT": "Place: King Suryavardhan's golden throne hall in ancient Hindu temple style: tall carved stone pillars, hundreds of brass "
             "oil lamps, warm golden light, white marble steps up to a golden throne, saffron and white silk drapes.",
    "MANDAP": "Place: a palace temple courtyard decorated for a wedding: a wedding mandap of marigold garlands and banana leaves, a sacred "
              "fire bowl, brass lamps, carved stone pillars, crowds of happy people.",
    "FOREST": "Place: a forest path near Rudrapura in early morning: tall trees covered in pink and white blossoms and a few golden "
              "champa flowers, golden sunbeams through soft mist, petals drifting, a small clear stream, green grass.",
    "GHAT": "Place: the stone steps of a riverside ghat at night under a bright full moon, the moon reflected in the calm river, small "
            "oil lamps on the steps.",
    "DUSK": "Place: the stone steps of the riverside ghat of Rudrapura at dusk: an orange and violet sky, the wide calm river glowing "
            "with the last light, small brass oil lamps on the steps, carved stone pillars and a small riverside shrine, nobody else around.",
    "BALCONY": "Place: a high carved stone balcony of the palace at dusk, looking down over the river ghat, maroon curtains moving in the wind.",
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
 ("PART 1A: THE COMMANDER AND THE PRINCESS", "Thirty soldiers, one smile, and the first morning of their love.", [
  # ---- THE FIGHT: SHAKTI (magic) battle, ~30 s in the edit. In Rudrapura everyone is born with a Shakti (an element power).
  # Devansh = WIND + LIGHTNING (blue-white). The invaders = dark purple flame. Big visual magic is what Gemini does best:
  # waves, domes, tornadoes, bolts. He never takes a life: his power knocks enemies down and breaks their magic.
  # Tara's blue silk ribbon is tied to his sword hilt.
  ("Alone", "WIDE, action", "Crane down from high above.",
   "Dawn, a dusty valley between rocks on the eastern border. 0–3 s: Devansh stands alone; his white horse gallops away. 3–8 s: **Thirty masked soldiers** walk out from behind the rocks and form a full circle around him, **dark purple flames flickering in their palms**. He does not move. Only **Tara's blue ribbon** on his sword hilt flutters.",
   None, "Wind, boots on gravel, the crackle of thirty flames.", "One low drone, a slow heartbeat drum.", "Devansh", ["DEV"], "BORDER",
   "Dawn in a dusty rocky valley. Devansh stands alone in the middle while his white horse gallops away. From behind the rocks thirty soldiers in black iron armour with iron face masks walk out and form a full circle around him, dark purple flames flickering in their open palms. He stays perfectly still and calm. A blue silk ribbon tied to his sword hilt flutters in the wind."),
  ("You are alone", "CLOSE-UP, dialogue", "Close on the enemy captain.",
   "0–3 s: The enemy captain steps out of the circle, a purple flame rising from his palm, sneering. 3–8 s:",
   ("THE ENEMY CAPTAIN", "Surrender, Commander. You are alone.", "mocking, confident"),
   "Wind, flames crackling, the soldiers laughing behind their masks.", "The drone holds.", "the enemy captain", ["CAPTAIN"], "BORDER",
   "Close-up of the enemy captain stepping forward from a circle of masked soldiers in a dusty valley at dawn, a dark purple flame rising from his open palm, sneering as he speaks."),
  ("Bring more", "CLOSE-UP, dialogue", "Slow push-in on Devansh.",
   "0–3 s: Devansh slowly draws his sword; **blue-white lightning crackles along the blade**. A small calm smile. 3–8 s:",
   ("DEVANSH", "Then you should have brought more.", "calm, a quiet smile"),
   "A sword drawn, then the hum and crackle of lightning.", "Silence, then the first taiko hit right after the line.", "Devansh", ["DEV"], "BORDER",
   "Close-up of Devansh in a dusty valley at dawn, slowly drawing his gleaming sword; blue-white lightning crackles along the blade and a blue silk ribbon flutters on the hilt. A small calm confident smile on his face as he speaks."),
  ("The lightning dome", "WIDE, action", "Low angle, still camera.",
   "0–3 s: The circle attacks at once: **dozens of purple fireballs and arrows** fly at him from every side. 3–8 s: Devansh raises one palm: **a glowing dome of blue-white lightning** forms around him. Every fireball and arrow **bursts into sparks** against it. Inside, he doesn't even blink.",
   None, "Fireballs whooshing, a deep electric hum, dozens of crackling bursts.", "Taiko drums at full speed.", "Devansh", ["DEV"], "BORDER",
   "Low angle wide shot, still camera. Dozens of dark purple fireballs and arrows fly toward Devansh from every direction. He calmly raises one open palm and a glowing transparent dome of blue-white lightning forms around him; every fireball and arrow bursts harmlessly into bright sparks against the dome. Inside it he stands calm and unmoved."),
  ("The wind slash", "WIDE, action (slow motion)", "Side view, then the wave sweeps across the frame.",
   "0–3 s: The dome fades. Devansh lowers into a stance. 3–8 s: **Slow motion:** one horizontal slash releases a giant **crescent wave of wind and blue light** that sweeps across the valley. **Ten soldiers are blown off their feet** and tumble away through the dust.",
   None, "A huge rushing WHOOSH, armour clattering, dust roaring.", "Braam on the slash.", "Devansh", ["DEV"], "BORDER",
   "Devansh swings his sword in one powerful horizontal slash in slow motion; a giant glowing crescent wave of wind and blue light flies out from the blade and sweeps across the dusty valley, blowing ten masked soldiers off their feet; they tumble away through clouds of dust. Wide shot."),
  ("The storm spin", "OVERHEAD, action", "Top-down, slowly rotating.",
   "0–8 s: Soldiers rush in from every side. Devansh spins once: **a tornado of wind and lightning** rises around him, **lifts the soldiers into the air**, whirls them around and drops them far away into the dust. The tornado fades; he stands in a clean circle.",
   None, "A roaring tornado, lightning cracks, distant thuds.", "Choir hit.", "Devansh", ["DEV"], "BORDER",
   "Overhead top-down view: masked soldiers rush toward Devansh from every side. He spins once with his sword raised and a tornado of swirling wind and blue lightning rises around him, lifting the soldiers into the air, whirling them around and dropping them far away into the dust. The tornado fades and he stands alone in a clean circle. The camera slowly rotates above."),
  ("Lightning step", "MEDIUM, action", "Still camera on a group of soldiers.",
   "0–3 s: Five soldiers stand ready, looking for him. 3–4 s: **A flash of lightning:** Devansh appears right behind them, a trail of blue sparks where he was. 4–8 s: They turn, shocked. He taps his sword point on the ground: **a ring-shaped shockwave** knocks all five down.",
   None, "A lightning crack, a gasp, a deep boom.", "A stab of brass.", "Devansh", ["DEV"], "BORDER",
   "Medium shot, still camera. Five masked soldiers stand ready, looking around. With a bright flash of lightning Devansh suddenly appears right behind them, a trail of blue sparks fading where he came from. They turn around in shock. He taps the point of his sword on the ground and a glowing ring-shaped shockwave of blue light spreads out and knocks all five soldiers to the ground."),
  ("The golem", "LOW WIDE, action", "Low angle, looking up.",
   "0–3 s: The enemy general, a giant in black armour, slams his fists into the ground. 3–8 s: The earth cracks and **a huge golem of rocks and purple fire** rises behind him, three times taller than Devansh. It roars.",
   None, "The ground cracking, rocks grinding, a deep roar.", "Low brass, the drums stop.", "the enemy general", [], "BORDER",
   "Low angle wide shot. A giant enemy general in black iron armour and an iron mask slams both fists into the ground; the earth cracks open and a huge golem made of boulders held together by dark purple fire rises up behind him, three times taller than a man, and roars. Dust and rocks fall around it."),
  ("Sky lightning", "WIDE, action", "Low angle, then a crash zoom on the strike.",
   "0–3 s: Devansh raises his sword to the sky. Dark clouds swirl above him. 3–5 s: **A giant bolt of lightning** strikes his blade; his whole body glows blue-white. 5–8 s: He slashes down: the lightning **splits the golem in half** and it crumbles into a mountain of harmless rocks.",
   None, "Thunder building, a deafening lightning crack, rocks crashing down.", "Full choir + taiko: the peak.", "Devansh", ["DEV"], "BORDER",
   "Low angle: Devansh raises his sword high toward the sky and dark clouds swirl above him. A giant bolt of blue-white lightning strikes down into his blade and his whole body glows with crackling light. He slashes downward and a massive arc of lightning splits a huge rock golem in half; it crumbles into a pile of rocks with a burst of dust and fading purple sparks."),
  ("All down", "WIDE, action", "Slow crane up and back.",
   "0–8 s: Silence. Devansh stands calm in the centre of the valley, the last blue sparks fading from his blade, sunrise behind him. **All the soldiers lie around him in the dust**, groaning, their flames gone out. Dust settles; the blue ribbon slowly comes to rest.",
   None, "Wind, soft groans, the last crackle of lightning.", "The drums cut to silence.", "Devansh", ["DEV"], "BORDER",
   "Wide shot, slow crane up and back. Devansh stands calm in the centre of a dusty valley at sunrise, sword lowered, the last blue sparks of lightning fading from the blade. All around him masked soldiers in black iron armour lie on the ground in the dust, groaning, their weapons scattered, a pile of broken rocks behind him. Dust slowly settles. A blue silk ribbon on his sword hilt comes to rest."),
  ("Go home", "CLOSE-UP, dialogue", "Close on Devansh, sword lowered.",
   "0–3 s: The giant general lies in the rubble of his golem, his mask fallen. Devansh's sword points at him... then he **lowers it**. Mercy: this is who he is. 3–8 s:",
   ("DEVANSH", "Go home. This war is over.", "calm, kind, strong"),
   "Wind, the battle going quiet.", "The drums stop; one warm horn note.", "Devansh", ["DEV"], "BORDER",
   "Close-up of Devansh standing over a fallen enemy in the dust, breathing hard, dust on his face. He slowly lowers his sword and looks down with calm, kind eyes, then speaks."),
  # ---- the return
  ("The hero returns", "WIDE, action", "Tracking with the horse through the gopuram.",
   "Rudrapura. 0–8 s: Devansh rides through the giant gopuram gateway at the head of his soldiers. Marigold petals rain down from the walls; people cheer, children of the city wave saffron cloth from the rooftops.",
   None, "Cheering, conch shells, temple bells.", "The heroic theme turns warm and festive.", "Devansh", ["DEV"], "CITY",
   "Devansh rides a white horse through a towering carved gopuram gateway at the head of his soldiers. Marigold petals rain down from the walls; crowds on both sides cheer and wave saffron cloth. Golden afternoon light."),
  ("His name", "CLOSE-UP, dialogue", "Low angle on the herald at the palace steps.",
   "0–3 s: On the palace steps, the royal herald lifts his brass horn and blows. 3–8 s: He announces. **This is the name reveal:** Mitra adds the title *\"DEVANSH\"* in the edit.",
   ("THE HERALD", "Commander Devansh has returned!", "loud and proud"),
   "A long brass horn, the crowd going wild.", "Hit + choir on the name.", "the royal herald", ["HERALD"], "CITY",
   "Low angle close-up of the royal herald on the palace steps lowering his long brass horn and announcing loudly to the crowd below."),
  ("Her smile", "WIDE + CLOSE-UPS, action (ALREADY MADE: gA.mp4)", "Throne wide, then her close-up, then his.",
   "0–3 s: The golden throne hall. **KING SURYAVARDHAN** on the throne; **TARA** behind him. Devansh kneels, hand on his heart. 3–6 s: Tara looks at him and **smiles shyly**. 6–8 s: He looks up and smiles back. *Nani already made this clip (gA.mp4); generate it again only if you want a new take.*",
   None, "Soft hall echo.", "The love theme begins (piano + bansuri).", "King Suryavardhan, Tara, Devansh", ["GOOD", "TARA", "DEV"], "COURT",
   "In the golden throne hall, King Suryavardhan sits on the throne, Tara stands behind him. Devansh kneels before the throne with his hand on his heart. Tara looks at Devansh and smiles shyly, lowering her eyes. Devansh looks up at her and smiles back warmly."),
  # ---- the morning ride (the love story begins; the king lives on in Part 1A)
  ("The morning ride", "WIDE, action", "Tracking beside the two horses.",
   "Days later, early morning. 0–8 s: **Two horses side by side** on a forest path of flowering trees: Devansh on his white horse, **Tara on her own dark brown horse**, riding like a warrior queen in her blue riding saree and silver armour. Golden sunbeams through the mist, petals drifting. She glances at him and laughs at something he says.",
   None, "Two horses' slow hooves, birdsong, her soft laugh.", "The love theme (bansuri + piano), gentle.", "Devansh, Tara (riding clothes)", ["DEV", "TARAW"], "FOREST",
   "Early morning on a forest path of tall flowering trees. Two horses walk slowly side by side: Devansh rides a white horse, and Tara rides her own dark brown horse beside him, sitting tall and confident in the saddle like a warrior queen. Golden sunbeams shine through soft mist and pink petals drift down. Tara glances at Devansh and laughs softly, the wind in her hair. Each rides alone on their own horse."),
  ("One flower", "CLOSE-UP, action", "Close on Tara on her horse, then her point of view up into the tree.",
   "0–4 s: Riding, Tara looks up at the trees. Thousands of blossoms... but her eyes stop on **one single golden champa flower** high on a branch, glowing in a sunbeam. 4–8 s: On his horse beside her, Devansh notices where she is looking. He smiles and pulls the reins; **both horses stop**.",
   None, "Birdsong, the horses stopping, a soft snort.", "The music holds one note.", "Tara (riding clothes), Devansh", ["TARAW", "DEV"], "FOREST",
   "Close-up of Tara riding her dark brown horse, looking up at the blossoming trees with soft wonder; her gaze settles on one single golden champa flower high up on a branch, lit by a sunbeam. Beside her on his white horse, Devansh follows her gaze, smiles, and pulls the reins; both horses stop."),
  ("He climbs", "WIDE, action", "Wide, then low angle up the tree trunk.",
   "0–3 s: **Both jump down from their horses**, Tara as lightly as a warrior. 3–8 s: Devansh leans his sword belt against the trunk and starts to **climb the tree** while she watches from below, surprised.",
   None, "Two soft landings, leaves rustling, bark creaking.", "Playful pizzicato strings.", "Devansh, Tara (riding clothes)", ["DEV", "TARAW"], "FOREST",
   "Devansh and Tara both swing down from their own horses and land lightly on the grass. Devansh walks to a tall flowering tree, unbuckles his sword belt and leans it against the trunk, then begins climbing the tree with strong easy movements. Tara stands below beside the two horses, watching, surprised."),
  ("Use your Shakti", "CLOSE-UP, dialogue", "Close on Tara standing under the tree, looking up.",
   "0–3 s: Tara watches him climb, half worried, half teasing. 3–8 s:",
   ("TARA", "Commander... you could just use your Shakti.", "teasing, a playful smile"),
   "Leaves rustling above.", "—", "Tara (riding clothes)", ["TARAW"], "FOREST",
   "Close-up of Tara standing under a flowering tree, looking up toward the treetop with a playful teasing smile as she speaks, petals drifting around her."),
  ("For you, I climb", "CLOSE-UP, dialogue", "Close on Devansh among the branches, looking down at her.",
   "0–3 s: Halfway up, among the blossoms, Devansh looks down at her and smiles. 3–8 s:",
   ("DEVANSH", "Shakti is for war. For you... I climb.", "warm, smiling down at her"),
   "Leaves, a bird flying off.", "The love theme returns.", "Devansh", ["DEV"], "FOREST",
   "Close-up of Devansh holding onto a branch high in a flowering tree, pink blossoms all around him, smiling warmly down at someone below as he speaks."),
  ("The flower", "MEDIUM, action", "From below, then following his jump.",
   "0–4 s: He reaches the top and **gently picks the golden flower**, careful not to bruise it. 4–8 s: He jumps down lightly in front of her, hiding the flower behind his back.",
   None, "A branch swaying, a soft landing.", "Harp.", "Devansh", ["DEV"], "FOREST",
   "High in a flowering tree Devansh reaches out and gently picks a single golden champa flower. Then he jumps down lightly onto the grass in front of Tara, smiling, hiding the flower behind his back."),
  ("Behind her ear", "CLOSE TWO-SHOT, action", "Very close, slow.",
   "0–4 s: Standing face to face under the tree, he gently **moves her hair aside** with his fingers. 4–8 s: He tucks the golden flower behind her ear. Tara **blushes** and lowers her eyes, smiling.",
   None, "Wind, birds, her soft breath.", "Love theme, tender.", "Devansh, Tara (riding clothes)", ["DEV", "TARAW"], "FOREST",
   "Very close two-shot under a flowering tree: Devansh and Tara stand face to face. He gently moves a lock of her hair aside with his fingers, then tucks a golden champa flower behind her ear. Tara blushes, cheeks pink, lowers her eyes and smiles shyly. Petals drift between them."),
  ("When you blush", "CLOSE-UP, dialogue", "Close on Devansh, face to face with her.",
   "0–3 s: He looks up at her, completely lost. 3–8 s:",
   ("DEVANSH", "You look even more beautiful when you blush.", "soft, honest, smiling"),
   "Birdsong.", "—", "Devansh", ["DEV"], "FOREST",
   "Close-up of Devansh standing under a flowering tree, looking down into someone's eyes just in front of him, his eyes full of love and wonder, smiling softly as he speaks."),
  ("Water magic", "MEDIUM, action", "Medium two-shot standing, then follow the water ribbon to him.",
   "0–2 s: Still blushing, Tara steps back with a mischievous smile and takes the small silver water flask from her waist. 2–5 s: She opens it and draws a circle with one finger: **the water rises out and flows through the air like a glowing ribbon**, sparkling in the sunbeams, curling around Devansh. 5–8 s: She flicks her finger and the ribbon **splashes on his face**. He freezes, dripping, stunned.",
   None, "A magical shimmer, a splash, her burst of laughter.", "A playful magic sparkle.", "Tara (riding clothes), Devansh", ["TARAW", "DEV"], "FOREST",
   "Under a flowering tree, Tara steps back from Devansh with a mischievous smile, takes a small silver water flask from her waist and opens it. She draws a circle in the air with one finger and the water rises out of the flask, flowing through the air like a glowing sparkling ribbon in the sunbeams, curling around Devansh. She flicks her finger and the water splashes gently onto his face. He freezes, dripping and surprised, then starts to laugh. Tara laughs out loud."),
  ("Catch me", "WIDE, action", "Crane up as they run.",
   "0–8 s: Tara turns and runs laughing through the trees; floating ribbons of water follow her fingers and she flicks them at him. Devansh chases her, laughing, blocking the water with his hands. Petals rain down. The camera rises above the blossoming forest. **END OF PART 1A.**",
   None, "Laughter, splashing, the wind in the trees.", "The love theme at full, then a soft ending.", "Devansh, Tara (riding clothes)", ["DEV", "TARAW"], "FOREST",
   "Tara turns and runs laughing between the flowering trees past the two grazing horses, glowing ribbons of water floating from her fingertips which she playfully flicks at Devansh. He chases after her, laughing and blocking the splashes with his hands. Pink petals rain down around them. The camera slowly rises above the blossoming forest."),
 ]),
 ("PART 1B: THE KING'S PROMISE", "A king keeps his promise, a kingdom loses its king, and the days of love before the darkness.", [
  # ---- the promise and the sudden end
  ("As I promised", "CLOSE-UP, dialogue", "Slow push-in on the king.",
   "0–3 s: The king rises from his throne, laughing warmly; he has seen how they look at each other. 3–8 s: To the whole court:",
   ("KING SURYAVARDHAN", "As I promised... my Tara's hand is yours.", "warm, proud, a father's smile"),
   "The court gasps, then applause.", "Love theme swells.", "King Suryavardhan", ["GOOD"], "COURT",
   "Close-up of King Suryavardhan standing in front of his golden throne, laughing warmly with kind eyes, raising one open hand to the court as he speaks."),
  ("The king falls", "MEDIUM, action", "Handheld, sudden.",
   "0–3 s: The applause still ringing... the king's smile freezes. He presses his hand to his heart. 3–6 s: He staggers and falls on the throne steps. 6–8 s: Tara runs to him, crying out; Devansh rushes up the steps.",
   None, "The applause cuts off; a gasp; Tara's cry \"Appa!\"", "SILENCE. Only a high ringing.", "King Suryavardhan, Tara, Devansh", ["GOOD", "TARA", "DEV"], "COURT",
   "Medium shot in the throne hall: King Suryavardhan's smile suddenly freezes, he presses a hand to his heart, staggers and slowly sinks down onto the throne steps. Tara runs to him with a cry and kneels, holding him; Devansh rushes up the steps behind her. The court stands frozen."),
  ("Keep her smiling", "CLOSE-UP, dialogue", "Close on the king in Tara's arms.",
   "0–3 s: The king lies in Tara's arms, breathing slowly, looking past her at Devansh. 3–8 s: Weak, gentle:",
   ("KING SURYAVARDHAN", "Devansh... keep her smiling. Promise me.", "weak, gentle, smiling"),
   "Tara's soft sobbing.", "One solo cello line.", "King Suryavardhan", ["GOOD"], "COURT",
   "Close-up of King Suryavardhan lying in someone's arms on the throne steps, very weak, breathing slowly, with a peaceful gentle smile, looking up at someone off screen as he speaks."),
  ("I promise", "CLOSE-UP, dialogue", "Close on Devansh, kneeling.",
   "0–3 s: Devansh kneels beside them, tears in his eyes, and takes the king's hand. 3–8 s:",
   ("DEVANSH", "I promise.", "a whisper, tears"),
   "Silence.", "The cello holds.", "Devansh", ["DEV"], "COURT",
   "Close-up of Devansh kneeling on the throne steps, tears in his eyes, holding an old man's hand in both of his hands as he speaks."),
  ("The hand goes still", "INSERT, action", "Close on the hands, then Tara's face.",
   "0–4 s: The king's hand slowly slips out of Devansh's hands and rests still; his eyes close peacefully. 4–8 s: Tara presses her forehead to her father's, eyes closed, tears falling. A temple bell rings once, far away. **Nothing is shown or said: the audience understands.**",
   None, "One distant temple bell, then silence.", "Silence.", "Tara, King Suryavardhan", ["TARA", "GOOD"], "COURT",
   "Close shot of an old king's hand slowly slipping out of Devansh's hands and resting still on the white marble step; then the camera rises to Tara pressing her forehead gently against the old king's forehead, his eyes peacefully closed, tears falling down her cheeks. Calm and quiet."),
  ("The crown changes hands", "MEDIUM, action", "Slow push-in on the crown.",
   "Days later. 0–4 s: The court in mourning white. The good king's simple gold crown rests on a white silk cushion. 4–8 s: **DHURJAYA**, the king's younger brother, lifts it with ringed fingers and places it on his own head. A thin smile. In the back, **TARA** stands alone in white, tears in her eyes.",
   None, "Silence, a single temple bell.", "One low cello note.", "King Dhurjaya, Tara", ["KING", "TARA"], "HALL",
   "The white marble throne hall, everyone dressed in plain mourning white, heads bowed. A simple gold crown rests on a white silk cushion. Dhurjaya, in white robes with many gold rings, slowly lifts the crown and places it on his own head, a thin cold smile on his face. In the background Tara stands alone in a white saree, tears in her eyes."),
  # ---- the wedding and the love days
  ("The wedding", "WIDE, action", "Crane shot rising above the mandap.",
   "A year later. 0–4 s: Marigold petals rain down as Devansh and Tara **exchange garlands** under the wedding mandap; the people cheer. 4–6 s: Tara lifts her palm: glowing blue petals swirl up into the sky (her mother's magic, still free). 6–8 s: At the back, a royal messenger places **the new king's gift**, a cold gold box, and walks away without a smile.",
   None, "Drums, nadaswaram, laughter, clapping, a soft magical shimmer.", "A festive folk burst.", "Devansh, Tara", ["DEV", "TARA"], "MANDAP",
   "A joyful wedding under a mandap of marigolds in a temple courtyard. Devansh, in a cream silk wedding kurta, and Tara, in a red and gold bridal saree, exchange flower garlands while people cheer and throw petals. Tara lifts one palm and glowing blue petals swirl up into the sky; everyone gasps with delight. The camera rises; at the back, a royal messenger silently places a cold golden box on a table and walks away without smiling."),
  ("The red thread", "CLOSE TWO-SHOT, dialogue", "Close on their hands, then up to his face.",
   "Love days. 0–4 s: On the moonlit ghat, Devansh ties a **red thread** around Tara's wrist, slowly, carefully, three knots. 4–8 s: He looks into her eyes.",
   ("DEVANSH", "My promise. I will always come back to you.", "a whisper"),
   "Crickets, the river.", "Love theme, full.", "Devansh, Tara", ["DEV", "TARA"], "GHAT",
   "Close-up of Devansh's hands tying a thin red thread around Tara's wrist with three careful knots, then the camera rises to his face as he looks into her eyes, the moon and the oil lamps glowing behind them."),
  ("I will always wait", "CLOSE-UP, dialogue", "Close on Tara.",
   "0–3 s: Tara looks at the thread, then at him, tears shining, laughing at the same time. 3–8 s: She speaks.",
   ("TARA", "Then I will always wait.", "laughing through tears"),
   "River, crickets.", "—", "Tara", ["TARA"], "GHAT",
   "Close-up of Tara on the moonlit ghat, looking at the red thread on her wrist and then up at Devansh, tears shining in her silver-grey eyes while she laughs softly."),
  ("The swing", "MEDIUM, action", "Slow dolly around the swing.",
   "0–8 s: Evening at their small home. On the wooden swing under the neem tree, Tara rests her head on Devansh's shoulder. He tucks a white jasmine flower into her hair; she laughs and pushes him gently; the swing sways. Simple, happy.",
   None, "The swing creaking, birds, her soft laugh.", "Love theme, light and playful.", "Devansh, Tara", ["DEV", "TARA"], "HOME",
   "Golden evening at the small home. Devansh and Tara sit together on a wooden swing under a neem tree. Tara rests her head on his shoulder. He gently tucks a white jasmine flower into her hair; she laughs and playfully pushes his arm, and the swing sways. Warm, simple, happy."),
  ("The lullaby", "MEDIUM, action", "Static, lamp-lit.",
   "Night. 0–8 s: Tara sits by the oil lamp; Devansh sleeps peacefully with his head in her lap. She strokes his hair and **hums a soft tune**. **This tune is the music box and Nila's lullaby.**",
   None, "Tara humming, crickets.", "Her humming is the music.", "Tara, Devansh", ["TARA", "DEV"], "HOME",
   "Night inside the small home, lit by one oil lamp. Tara sits beside the lamp; Devansh sleeps peacefully with his head resting in her lap. She gently strokes his hair and hums a soft tune with her eyes half closed, smiling."),
  # ---- TARA'S FIGHT: the princess alone against six masked raiders. She protects the old flower woman with WATER and LIGHT.
  # Edit card before it: "WHILE THE COMMANDER WAS AWAY..."  It is the reason Dhurjaya fears her, and the old flower woman
  # she saves here is the woman who later tells Devansh the truth (Part 2).
  ("The river feels them", "WIDE, action", "Slow push-in from the river.",
   "While Devansh is away at the border. Dusk at the ghat. 0–4 s: Tara fills a brass pot from the river; **the old flower woman** sits on the steps with her marigold basket. 4–8 s: The water around Tara's ankles suddenly **ripples in rings**. She stops, eyes narrowing: someone is coming.",
   None, "River, a temple bell far away, then the water ripples and everything goes quiet.", "A low string drone begins.", "Tara, the old flower woman", ["TARA", "AMMA"], "DUSK",
   "Dusk on the river ghat. Tara stands ankle-deep at the bottom step filling a brass pot with water; the old flower woman sits on the steps behind her with a basket of marigolds. Suddenly the calm water around Tara's ankles ripples outward in perfect rings. Tara slowly straightens up, her eyes narrowing, sensing danger."),
  ("No commander tonight", "MEDIUM, dialogue", "Low angle on the raiders landing.",
   "0–3 s: Six **masked raiders** in black leap down onto the steps and surround them; purple flames rise from their palms. 3–8 s: Their leader, smiling behind his mask:",
   ("THE RAIDER LEADER", "No commander to save you tonight, princess.", "mocking, cold"),
   "Feet landing on stone, flames crackling.", "Low drums.", "The raider leader", ["MASK"], "DUSK",
   "Low angle on the ghat steps at dusk: six raiders in black cloth armour and iron half-masks leap down from the stone pillars and land in a circle, dark purple flames rising from their palms. Their leader steps forward with his curved black sword glowing purple and speaks."),
  ("I don't need saving", "CLOSE-UP, dialogue", "Close on Tara, push-in.",
   "0–3 s: Tara calmly sets the brass pot down and steps in front of the old woman. Behind her, **the whole river begins to glow blue**. 3–8 s:",
   ("TARA", "I don't need saving.", "calm, quiet, unafraid"),
   "A deep rising hum from the river.", "The music stops for her line.", "Tara", ["TARA"], "DUSK",
   "Close-up of Tara on the ghat steps at dusk, calm and unafraid, standing protectively in front of someone behind her; behind her the whole river begins to glow soft blue and small drops of water rise into the air around her. She speaks quietly."),
  ("The river rises", "WIDE, action", "Low angle, then tilt up.",
   "0–8 s: Tara raises both hands. The **river rises behind her as a huge glowing wave**, taller than the shrine. She sweeps her arms forward and the wave crashes over the steps, **washing three raiders into the river**.",
   None, "A massive roar of water, a crash.", "Big orchestral hit, war drums.", "Tara", ["TARA"], "DUSK",
   "Low angle: Tara raises both hands and the river rises up behind her as an enormous glowing blue wave, taller than the riverside shrine. She sweeps her arms forward and the wave crashes over the ghat steps, sweeping three raiders off their feet and back into the river. Spray and blue light everywhere."),
  ("The water shield", "MEDIUM, action", "Slow motion, frontal.",
   "0–3 s: Three raiders hurl purple fireballs at her. 3–8 s: In slow motion she draws a circle in the air: **a curved wall of glowing water** rises; every fireball hits it and **vanishes in a puff of white steam**.",
   None, "Fireballs whooshing, a hiss of steam.", "A braam.", "Tara", ["TARA"], "DUSK",
   "Medium shot in slow motion: purple fireballs fly at Tara. She draws a circle in the air with one hand and a curved shield of glowing blue water rises in front of her; every fireball hits the water and disappears into a soft puff of white steam. She stands calm behind the shield."),
  ("Ribbons of water", "MEDIUM, action", "Camera circles her.",
   "0–8 s: She spins; **two long ribbons of glowing water** whip out from her palms like silk, wrap around two raiders' swords and pull them away; the swords fly into the river.",
   None, "Water whipping, swords splashing.", "Fast strings and tabla.", "Tara", ["TARA"], "DUSK",
   "Tara spins gracefully like a dancer; two long ribbons of glowing water flow from her palms like silk, wrap around the curved swords of two raiders and pull them out of their hands; the swords fly through the air and splash into the river. Her saree and hair swirl with the spin."),
  ("Light", "CLOSE-UP, action", "Close on her face, then wide.",
   "0–4 s: The leader charges with his flaming sword. Tara opens her palm: **a ball of pure white light** grows in it, her silver-grey eyes glowing. 4–8 s: The light **bursts in a ring**: the leader's purple flames go out and he is thrown back onto the steps.",
   None, "A rising chime, then a soft explosion of light.", "Choir hit.", "Tara, the raider leader", ["TARA", "MASK"], "DUSK",
   "Close on Tara as the raider leader charges at her with his purple flaming sword: she opens her palm and a glowing ball of pure white light grows in it, her silver-grey eyes glowing softly. The light bursts outward in a bright ring; the purple flames on his sword go out and he is thrown backward onto the stone steps."),
  ("They run", "WIDE, action", "Static, wide.",
   "0–4 s: The raiders climb out of the river, look at her, and **run into the dark**. 4–8 s: Tara lowers her hands; the river glow fades; the water falls back still. She turns to the old woman and helps her up.",
   None, "Running feet, then only the calm river.", "The music falls away.", "Tara, the old flower woman", ["TARA", "AMMA"], "DUSK",
   "Wide shot of the ghat at dusk: the soaked raiders climb out of the river and run away into the dark streets. Tara lowers her hands; the blue glow on the river fades and the water becomes calm again. She turns and gently helps the old flower woman to her feet."),
  ("Your mother's light", "CLOSE-UP, dialogue", "Close on the old woman.",
   "0–3 s: The old flower woman holds Tara's hands, tears of wonder in her eyes. 3–8 s:",
   ("THE OLD FLOWER WOMAN", "You carry your mother's light.", "amazed, with love"),
   "The river, a temple bell.", "The love theme on a soft flute.", "The old flower woman", ["AMMA"], "DUSK",
   "Close-up of the old flower woman on the ghat steps at dusk, holding someone's hands in hers, tears of wonder in her kind old eyes, smiling as she speaks."),
  ("Someone was watching", "MEDIUM, action", "Slow push-in from behind the curtain.",
   "0–4 s: High on a palace balcony above the ghat, **KING DHURJAYA** watched everything. 4–8 s: The masked leader kneels behind him, soaking wet. **The king sent them.** He turns his gold ring slowly, not smiling anymore.",
   None, "Wind, a dripping sound, a ring tapping on stone.", "A cold low drone.", "King Dhurjaya, the raider leader", ["KING", "MASK"], "BALCONY",
   "On a high carved palace balcony at dusk, King Dhurjaya stands behind a moving maroon curtain looking down toward the river, his face cold and afraid. Behind him the masked raider leader kneels, soaking wet, head bowed. The king slowly turns a gold ring on his finger."),
  # ---- the shadow (ending hook into Part 2)
  ("The first decree", "WIDE, dialogue", "Low angle on the new king at the iron pillar.",
   "The next morning. 0–3 s: Soldiers raise a tall black iron pillar in the square, carved with a crossed-out glowing hand. 3–8 s: The new king, to the crowd:",
   ("KING DHURJAYA", "From today... Shakti is forbidden in Rudrapura.", "loud, looking straight at Tara"),
   "Hammers on iron, the crowd murmuring.", "Low drums.", "King Dhurjaya", ["KING"], "CITY",
   "Low angle in the main square: soldiers raise a tall black iron pillar carved with a crossed-out glowing hand. King Dhurjaya stands in front of it in his heavy gold crown, raising one ringed hand to the crowd, and speaks, staring coldly at someone in the crowd."),
  ("The promise to the law", "MEDIUM, action", "Slow push-in.",
   "0–3 s: **THE OLD FLOWER WOMAN** cries over a basket of wilted marigolds. 3–5 s: Tara kneels; her right hand lifts and **blue light begins to glow in her palm**... 5–8 s: She sees the iron pillar behind her, and slowly **closes her fist**. The light goes out. Instead, she takes the fresh flowers from her own hair and puts them in the old woman's basket.",
   None, "A soft magical hum that stops suddenly.", "Strings, tender.", "Tara, the old flower woman", ["TARA", "AMMA"], "CITY",
   "The old flower woman sits crying softly over a basket of wilted marigolds. Tara kneels in front of her and lifts her right hand; soft blue light begins to glow in her palm. She glances at the black iron pillar behind her, and slowly closes her fist; the blue light fades away. Instead, she takes the fresh white jasmine flowers from her own hair and gently places them in the old woman's basket. The old woman smiles through her tears."),
  ("He saw everything", "CLOSE-UP, dialogue", "Close on Devansh, then she turns.",
   "0–3 s: Devansh saw it all. He comes beside his wife, soft, amazed. 3–8 s: He speaks.",
   ("DEVANSH", "You stopped yourself. Why?", "gentle, amazed"),
   "Market sounds, softer.", "—", "Devansh, Tara", ["DEV", "TARA"], "CITY",
   "Close-up of Devansh in the market crowd, warm brown eyes full of wonder, looking at Tara beside him as she stands up from the flower basket."),
  ("A promise is stronger", "CLOSE-UP, dialogue", "Close on Tara.",
   "0–3 s: She looks at him for the first time. Nobody has ever looked at her without fear. 3–8 s: She smiles.",
   ("TARA", "Because a promise is stronger than Shakti.", "softly, with a small smile"),
   "A breeze, a temple bell.", "The love theme begins (piano).", "Tara", ["TARA"], "CITY",
   "Close-up of Tara looking up at Devansh, surprised that he is not afraid of her. A soft breeze moves the stars in her hair. She smiles gently."),
  ("Together they could take my throne", "CLOSE-UP, dialogue", "Slow push-in on the king.",
   "0–3 s: In the throne hall, the king turns the wedding gift box in his fingers. He fears them: the true king's daughter with her mother's magic, and the commander the army loves. 3–8 s: To his minister:",
   ("KING DHURJAYA", "Her Shakti... his storm... together they could take my throne.", "slow, poisonous"),
   "Silence, a ring tapping on gold.", "A low cello note.", "King Dhurjaya", ["KING"], "HALL",
   "Close-up of King Dhurjaya on his golden throne, slowly turning a small golden box in his ringed fingers, eyes narrow and greedy, speaking to someone off screen."),
 ]),
 ("PART 2: THE NIGHT OF ASHES", "A god breaks the law, a king lies, and Devansh comes home too late.", [
  ("Two pairs of sandals", "INSERT, action", "Slow tilt across the doorway.",
   "Years later. 0–4 s: At the door of their home: two big pairs of sandals... and **two small pairs** beside them. Two wooden toy horses on the step. 4–8 s: On the wall, **two big turmeric handprints and two small ones**. Off screen, two happy laughs echo.",
   None, "Laughter echoing, the swing creaking.", "The music box plays the lullaby for the first time.", "none", [], "HOME",
   "Slow tilt across the doorway of the home in warm morning sun: two big pairs of leather sandals and two small pairs of sandals side by side, two painted wooden toy horses on the step. Then on the mud wall beside the door: two big yellow turmeric handprints and two small handprints. Nobody is visible. Warm, happy, peaceful."),
  ("Appa is home", "MEDIUM, action", "From behind two running figures (faces never shown).",
   "0–3 s: Devansh walks in through the gate, still in armour. He drops to one knee and **opens his arms**. 3–8 s: **ISHAAN and DIYA** (his twins, 6) run into his arms. We only see them from behind, out of focus. He lifts both and spins, laughing. Tara watches from the door, smiling.",
   None, "Two happy voices: \"Appa!\"", "Music box + warm strings.", "Devansh, Tara",
   ["DEV", "TARA"], "HOME",
   "Devansh walks in through the courtyard gate in his armour, drops to one knee and opens his arms wide. Two small figures in simple cotton clothes, seen only from behind and out of focus, run into his arms. He lifts them both and spins around laughing. Tara watches from the doorway, smiling with love. Faces of the two small figures are never shown."),
  ("The sky breaks", "WIDE, action", "Low angle from the village, looking up.",
   "0–4 s: The sky over the far battleground splits: on one side a golden army of glowing gods, on the other a storm of horned shadow demons. 4–8 s: A war horn shakes the earth. Villagers run inside. Tara grips the red thread on her wrist.",
   None, "A giant war horn, thunder.", "Choir + taiko: the war begins.", "Tara", ["TARA"], "HOME",
   "Low angle from the village looking up: the evening sky far away splits open. On the left, a golden army of glowing armoured gods appears in the clouds; on the right, a storm of horned shadow demons pours out of black smoke. Thunder. Villagers run inside their houses. Tara stands at her door and grips the red thread on her wrist, worried."),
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
           "**Length:** 4 parts (1A, 1B, 2, 3), about **2–2.5 minutes each** (Mitra uses the best 4–6 s of every 8-second shot). Vertical 9:16.",
           "**Release:** Part 1A on Wed 16 Dec (his name is revealed), Part 1B on Wed 23 Dec, Part 2 on Wed 30 Dec, Part 3 on Wed 6 Jan, 6:30 PM IST. 2 Shorts from each part (Fri + Sun).",
           "**Part 1A is already partly made:** shot 14 (Her smile) = Nani's `gA.mp4`; the doom transformation (`gB.mp4`) belongs to the end of Part 2.", "",
           "## The story in one breath",
           "**The world rule: SHAKTI.** In Rudrapura everyone is born with a Shakti, an element power. Devansh: **wind and lightning** (blue-white). "
           "Tara: **water and light**, the most powerful Shakti ever born. **Dhurjaya was born with NO Shakti**: that is why he envies everyone, and why his "
           "first decree as king forbids Shakti (only soldiers who serve the crown may use it in war). Enemy invaders: dark purple flame. "
           "Raktaasur: Tara's ash fused with his storm into **crimson lightning**, which is why his power is red.",
           "",
           "Long ago, the good **KING SURYAVARDHAN** and **QUEEN MAYAVATI**, the greatest and kindest witch of her age, ruled **RUDRAPURA** "
           "in a golden age. **DEVANSH**, the strongest and kindest commander of the army, won the war on the eastern border and came home a hero. "
           "**PRINCESS TARA** smiled at him from behind her father's throne, and the king kept his promise: her hand was his. In that same moment "
           "the old king's heart gave way; his last words were *\"keep her smiling\"*. The king's younger brother **DHURJAYA** took the crown. "
           "Devansh and Tara married and lived their days of love in a small home with a swing under a neem tree. Then came the new king's first "
           "While Devansh was away, six masked raiders attacked Tara and the old flower woman at the ghat; Tara alone turned the river against them. "
           "Dhurjaya, who had sent them, watched from his balcony and was afraid. His first decree: *Shakti is forbidden*. Tara obeyed and never used hers again. Dhurjaya saw the true king's heir "
           "and the commander the army loved, together, and feared for his throne. Years later they had twins, **ISHAAN and DIYA**.",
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
           "1. **He only took the adharmic.** Everyone he destroys was shown being cruel first: the laughing soldiers and ministers (Part 2, shot 11), "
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
    imgs = [("Devansh (commander)", "DEV"), ("Devansh (changed)", "DEVR"), ("Tara", "TARA"), ("Tara (riding clothes, Part 1A forest)", "TARAW"), ("King Suryavardhan", "GOOD"),
            ("The royal herald", "HERALD"), ("The enemy captain", "CAPTAIN"), ("The raider leader (Part 1B)", "MASK"), ("King Dhurjaya", "KING"),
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
            "- If Part 2 shot 2 (the twins running to Appa) is blocked, use the backup prompt under it.",
            "- Save as `o1a_01.mp4 … o1a_24.mp4`, `o1b_01 … o1b_26`, `o2_01 … o2_19`, `o3_01 … o3_16`.", ""]
    bad = []
    for pi, (ptitle, logline, shots) in enumerate(PARTS, 1):
        code = ptitle.split(":")[0].split()[1].lower()
        out += ["---", "", f"# {ptitle}", f"*{logline}*", "", "| # | Shot | Line |", "|---|---|---|"]
        for si, s in enumerate(shots, 1):
            out.append(f"| {si} | {s[0]} | {'*\"' + s[4][1] + '\"*' if s[4] else '—'} |")
        out.append("")
        for si, s in enumerate(shots, 1):
            title, typ, cam, act, dlg, snd, mus, att = s[:8]
            out += [f"## PART {code.upper()} · SHOT {si}: {title}  (`o{code}_{si:02d}.mp4`)", f"- **Type:** {typ}", f"- **Camera:** {cam}",
                    f"- **Action:** {act}"]
            out.append(f"- **Dialogue:** **{dlg[0]}** *({dlg[2]})*: \"{dlg[1]}\"" if dlg else "- **Dialogue:** none")
            out += [f"- **Sound:** {snd}", f"- **Music cue:** {mus}", f"- **Attach:** {att}", "", "```"]
            p = prompt(s)
            out += [p, "```", ""]
            for w in re.findall(BANNED, p, re.I):
                bad.append((pi, si, w if isinstance(w, str) else w[0]))
            if code == "2" and s[0] == "Appa is home":
                backup = prompt(s[:10] + ("Devansh walks in through the courtyard gate in his armour, drops to one knee and opens his arms wide, "
                                          "laughing. Two painted wooden toy horses roll toward him across the courtyard and the wooden swing "
                                          "sways as if someone just jumped off it. Tara watches from the doorway, smiling with love.",))
                out += ["**Backup prompt (if the one above is blocked):**", "```", backup, "```", ""]
                bad += [(2, si, w) for w in re.findall(BANNED, backup, re.I)]
    out += ["---", "", "## Ending of each part (Mitra adds in the edit)",
            "- **Part 1A** opens cold on the Shakti fight (Devansh alone against 30 soldiers, ~30 s, cut on the drums), the name *\"DEVANSH\"* lands on the herald's line, "
            "and it ends on the crane shot over the blossoming forest, their laughter, then *\"PART 1B: THE KING'S PROMISE\"*.",
            "- **Part 1B (to be finalised by Nani):** add a short action sequence where TARA shows she is a strong warrior and the most powerful magician. Story first, then shots.",
            "- **Part 1B** ends on Dhurjaya's line, then black and the text *\"PART 2: THE NIGHT OF ASHES\"*.",
            "- **Part 2** ends on his golden eyes opening: text *\"PART 3: RAKTAASUR\"*.",
            "- **Part 3** ends on the Maharshi's tear, then the crimson moon and the title *\"RAKTAASUR\"*, then *\"THE HIDDEN PRINCE\"*.",
            "", "## Music (Mitra composes)",
            "- Part 1A: the Shakti fight (taiko, brass, braam, electric hums and thunder, silence when all 30 are down), the heroic return, then the love theme (bansuri, piano, strings, harp) "
            "for the ride, playful pizzicato for the climb, a magic sparkle for the water.",
            "- Part 1B: silence for the king, warm folk for the wedding, Tara's humming, then a cold low drone for Dhurjaya.",
            "- Part 2: war choir, then the lullaby breaking apart, then SILENCE when he finds the ash, then the birth (choir + braam + taiko).",
            "- Part 3: the Episode 3 swagger groove and orchestra at full power, silence for \"Mercy\", the music box for the three names, "
            "and the cosmic choir for the stars.",
            "", "## Teaser Shorts", "- Part 1A: Short A = the Shakti fight (lightning dome, wind slash, tornado, sky lightning) + \"Commander Devansh has returned!\" (shots 1–13). Short B = the flower: \"Shakti is for war. For you... I climb.\" + the blush + the water magic (shots 15–24)."
            , "- Part 1B: Short A = Tara's fight: \"I don't need saving.\" → the river rises → the light burst (shots 12–18). Short B = the promise + the king falls (shots 1–5).",
            "- Part 2: \"I broke no promise\" → the ash → golden eyes (shots 12, 16, 19).",
            "- Part 3: \"You broke your own law. My family paid.\" → the spear breaks (shots 6–9)."]
    assert not bad, bad
    open(os.path.join(HERE, "special_raktaasur_origin.md"), "w").write("\n".join(out) + "\n")
    print("ok", sum(len(p[2]) for p in PARTS), "shots")


if __name__ == "__main__":
    main()
