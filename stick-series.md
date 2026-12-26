# Scratch's Bad Day: stick-man series (the only daily format)

Wordless stick-figure slapstick Shorts. One per day, uploaded by the creator at 6:30 PM IST.
Black stick figures on a clean white room, smooth physical comedy, sound effects and music, **no words anywhere**
(no captions, no dialogue, no signs with text; the symbols `!` and `?` in bubbles are fine). No narration.

## Rules
- Vertical 9:16, 1080×1920, about 22–35 s, and it loops: the last frame flows back into the first.
- Hook in the first second: something already happening (a coin flip, a fall, a chase), not an empty room.
- One simple everyday goal for Scratch (get a snack, catch a bus, take a selfie, open a door), escalating failures in threes,
  a near-miss, someone else succeeding effortlessly, and a final payoff where it goes worst for Scratch.
- Every episode is a new situation and setting; never repeat a gag. Vary the side character (kid, granny, cat, dog, office worker).
- Keep the action in the middle; YouTube's buttons cover the right edge and the bottom ~25%.
- Original characters only. The style is the stick-figure genre; never copy another channel's characters, gags or look.

## Cast
- **Scratch**: black stick man with a red headband whose tails flow behind him (verlet physics). Determined, unlucky, never gives up.
- Side characters are smaller or marked with one colour accessory (the kid has a yellow cap). Add new ones the same way.

## How an episode is made
- Engine and Ep 1: `stick/ep01-vending.html`. A new episode is a copy at `stick/epNN-<slug>.html` with a new props section and story
  (everything after `/* ================= episode:` up to `/* ================= loop, render, controls`).
- Engine features: `mkC` rig with poses `P` (absolute limb angles from straight down, + = toward the facing side), `gait` (walk/run),
  `pose`/`tw`/`set`/`once`/`arc` tweens, `camTo`/`onHead` camera, `bubble('!'|'?')`, `burst`, `dust`, `puff`, `impactT` (inverted
  impact frames), `blur` motion trails, `shk` screen shake, eyes (`dot wide happy squint angry flat x`, `front:true` looks at the camera), `sweat`, `dazed` stars.
- Sound: `sfx('NAME')` cues and `hush(seconds)` (music drops out). Names live in `tools/make-bgm.py` `SFX`
  (HEAVEN DUNDUN WHOOSH SLOWMO THUD SCREECH SQUISH CRICKET WHISTLE DING BOING WAH SPLAT POP TICK CLINK BEEP RATTLE CREAK CRASH JACKPOT TWEET);
  add new synthesized ones there when needed.
- Render: `node tools/render-video.js /abs/stick/epNN-<slug>.html /abs/videos/stick/scratch-<slug>-epNN.mp4` (-14 LUFS, true peak below -1 dBFS).

## Episodes
| # | Title | Story |
|---|-------|-------|
| 1 | The Vending Machine | Scratch's snack gets stuck. Taps, a kick (hops holding his foot), a flying kick (bounces off, somersaults, dazed), a shake (the machine nearly falls on him). A kid taps once and gets a jackpot tower of snacks. Scratch taps gently; the machine falls flat on him and his stuck snack finally drops onto his twitching leg. |
| 2 | The Automatic Door | Scratch walks face-first into a shop's glass door and slides down it. Waving and jumping at the sensor do nothing; a pigeon strolls up and the door opens for it. He runs for the closing door (smack #2), then copies the pigeon's walk and the door opens; he stands up proud and it drops on his head. He crawls in flat and the door chomps his back three times; the pigeon walks out over him carrying a bag of chips and the door slams on him again. |
| 3 | Monday Alarm | (made for a Monday upload) Scratch asleep with a snot bubble; the alarm rings, he whacks snooze. It rings again and hops onto his chest; he launches out of bed, throws it out of the window, and it flies back and bonks his head. He dives at it in slow motion; it hops over him and he face-plants. A cat taps it once and it stops, then takes the foot of his bed. He tiptoes back to bed; the cat stretches and pushes him off, and he lands bottom-first on the alarm, which rings again. |
| 4 | The Ball in the Tree | Scratch kicks his ball straight into a tree. He jumps for it three times and comes up short. He throws a twig, and it gets stuck too. He shakes the tree and an apple bonks his head. He climbs up, hangs from the branch and reaches; the branch cracks and he crashes down. A tiny bird lands on the ball, which drops on his face, then the twig drops on him too. He gets up happy, kicks the ball again, and it goes straight back into the tree. |
| 5 | The Rain Cloud | A tiny smug rain cloud pops up on a sunny street and rains only on Scratch, following him wherever he steps. His umbrella flips inside out and flies away. He hides under a shop awning, which fills with water and dumps it on his head. A kid with a leaf on her head walks by and the cloud makes her a rainbow. Scratch plucks a leaf of his own, the cloud turns dark, and lightning frizzles him; the cloud smiles, makes a rainbow and floats off. |
| 6 | The Last Slice | Scratch floats in on the smell of pizza and opens the box: one slice left. He pulls it and the cheese stretches across the kitchen, snaps, and the slice flies back while the cheese slaps his face. It's too hot; he blows on it and a pepperoni flies into his eye. As he finally bites, the sleeping dog leaps and steals the slice from his mouth in slow motion. The dog burps up the crust for him; he bites it and it's rock hard (CLANG). Then the dog snatches the crust too and goes back to sleep. |
| 7 | The Perfect Selfie | At a seaside promenade at sunset, Scratch takes a selfie: the photo pops up with his eyes shut. Take two: a seagull lands on his head just as the flash goes off. He backs up to fit the sunset in, trips over a bin, and his phone flips through the air before he catches it at the last moment. A grandma walks up, taps once without looking, and gets a perfect sparkly photo. Scratch finally gets a perfect shot, holds his phone up proudly, and the seagull snatches it and drops it into the sea. |
| 8 | The Ketchup Bottle | At a diner counter, Scratch flips the ketchup over his fries: nothing. He shakes it, smacks the bottom three times: nothing. A drop slowly grows at the nozzle... and gets sucked back in. He peeks into the nozzle and it squirts him in the face. The kid next to him taps their bottle once and gets a perfect swirl. Scratch tries the same tap: nothing. He puts the bottle on the floor and stomps it: ketchup explodes over him and the whole diner, the kid hides behind a plate, and his fries stay dry. The flat bottle wheezes out one last drop onto his nose. |
| 9 | Leg Day | At the gym, Scratch chalks up and heaves at a loaded barbell: it doesn't move. He pulls so hard his grip slips, he flies backward into a punching bag, and it swings back and knocks him face-first into the plates. He takes every plate off and, sweating and wobbling, just about gets the empty bar over his head. A grandma walks in, lifts the whole pile of plates with one hand, and on her way out drops one tiny plate onto his bar, which flattens him. |
| 10 | The Bus Stop | Doors close in his face; sleeps through a bus; one whooshes past; a snail gets on but he doesn't; walks off and three come at once, leave, puddle splash |
| 11 | Ice Cream | Three-scoop tower wobbles; the sun melts it; top scoop lands on his head and he slides it back; trips, everything flies, he catches all three; kid gets one scoop and a cherry; his big victory lick tips the tower: head, ground, shoe; the empty cone crumbles |
| 12 | Trash Shot | Office paper-ball shots: off the rim; off the wall clock onto his head; rolls round the rim and out; a coworker drops one in over his shoulder without looking; Scratch dunks it but lands with his foot in the bin, hops, falls and gets buried in spilled paper, then one more ball bonks him |
| 13 | Car Wash | Hose won't spray so he looks in: blast to the face; scrubs the car; kink, unkinks and the hose goes wild; dives to block the open window; grandma next door waters one flower and it blooms; he rinses the car spotless, steps back onto the hose, slips, nozzle lands in the mud puddle and sprays car and him brown |
| 14 | Christmas Lights | Giant tangle snaps back in his face; yanks and wraps himself up; runs round the tree to string the lights; wobbly ladder for the star; grandma plugs in her mini tree and it glows; his won't work, flickers, he taps a bulb, ZAP, blinding flash, the whole house blacks out and the star drops on his head while grandma's mini tree still glows |
| 15 | Gift Wrapping | Tape stuck to his finger, then over his eyes; paper too short; pulls so much paper he becomes a ghost; wraps the box with the very last scrap of tape and adds a bow; grandma wraps hers in one fold; he spots the teddy he forgot to put inside, rips it all open with no tape left, and grandma sticks her spare bow on his head |
| 16 | Snowman | Snowball grows huge and rolls back over him; rolls and lifts the head, staggers and nearly drops it, lands it; a kid pats once and gets a perfect mini snowman; he adds eyes and carrot, leans back proudly and the snowman collapses on him, so the kid adds a hat and twig arms: he is the snowman |
| 17 | Christmas Dinner | Fork in and the turkey launches; drumstick won't come off and the turkey smacks his face; it slides away with every saw stroke and off the table, he dives and catches it; grandma taps it once and it falls into perfect slices; the Christmas cracker bangs, he flies back, grandma gets the paper crown and he gets the plate of turkey on his head |
| 18 | Opening Presents | Rips the paper: a box inside a box inside a box (5 deep); the toy car is in a plastic clamshell he can't open by pulling, biting or stomping, and it bounces up and bonks his head; it bursts open, the car flies, he dives and catches it; the kid pulls one ribbon and gets a giant walking robot; Scratch presses his car's button: no batteries; the robot walks over and crushes the car |
| 19 | Flat-Pack Chair | Rips the box and screws explode everywhere; builds the chair upside down; flips it; test-sits and a leg pops off, wobbles on three legs, kicks the leg back in; grandma pulls one tab and her chair pops up, she sits; his chair finally holds, he leans back, spots a leftover screw, flicks it away, and the chair collapses flat under him |
