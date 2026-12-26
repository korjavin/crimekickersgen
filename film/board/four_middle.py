"""Part four. The chase, the cold, the catch and the thaw."""
from shots import F, M, N, P, W

GALLERY = " Snowy open gallery around a cream Budapest courtyard, red railing, afternoon."
KITCHEN = " Pale mint kitchen, white tiles, snow blowing through the open window."
NEIGHBOUR = "the elderly neighbour with a silver braid and maroon cardigan"
FLAT = 'a white swivel plate marked "12" above a yellow floor pedal'
ICE = " Fine frost crusts the rigid straight noodles in his helmet."

SHOTS = [
    ("404a", "P M W F", "The three friends wait at a locked wooden door. Only the back half of PRIMM is visible, glowing cyan as he walks straight through the plaster wall beside it." + GALLERY, [(P, "Clear.")], 3),
    ("404b", "M F W", "Same three friends still waiting. MARCEL tries to walk through the plaster. His nose is flat against it. PHO-BOMAN holds a long silver ladle." + GALLERY, [(M, "Primm?")], 3),
    ("404c", "P M", "A sheepish PRIMM opens the door from the inside for MARCEL. His black gloved hand turns the brass knob." + GALLERY, [(P, "Sorry.")], 2.5),
    ("404d", "F R M W", "Down the gallery, a row of open wooden doors hiding the friends from a patrolling robot. Crouching MARCEL and WINDMAN follow PHO-BOMAN as he grabs the last door handle." + GALLERY, [(W, "Where does that go?")], 3.5),
    ("404e", "M P W F", "Inside a tiny tiled toilet, all four friends squeezed shoulder to shoulder above one toilet bowl. MARCEL delicately slides the bolt. An amber stripe glows under the door.", [(M, "Occupied.")], 4),

    ("405a", "R P F M", "Through the open toilet door into a kitchen. THE ROBOT has its entire head inside the oven. PRIMM holds the oven door. MARCEL tiptoes past. Behind him slushy snow melts off PHO-BOMAN's hot helmet, leaving wet footprints.", [(P, "Go. Go.")], 4),
    ("405b", "R F", "THE ROBOT peers down at the wet trail. A woman in a yellow dress opens a kitchen window. The snowy gust makes PHO-BOMAN sneeze. He yanks open a white freezer door by accident. A frosted green bag of peas tumbles out." + KITCHEN, [], 4),
    ("405c", "F R", "Slapstick side view. PHO-BOMAN's two hands high in the air in shock. A falling green bag of frozen peas with white speed lines from ABOVE hits his face, green peas shower his helmet. His hands are empty, palms open." + ICE + " Behind him THE ROBOT watches from the open oven." + KITCHEN, [(N, "A bag of peas fell on him. He froze.")], 4),
    ("405d", "P M F R", "MARCEL pulls the green pea bag away from PHO-BOMAN's chin. PRIMM carries their stiff friend out. THE ROBOT looks from the open window to the open freezer. An amber spark shoots out of its lid." + KITCHEN, [(M, "Get him warm!"), (P, "Where?")], 4.5),
    ("405e", "R", "Across the courtyard an amber spark arcs into another robot's lid. A whole row of identical kitchen windows swings open. Inside, robots pull out full freezer drawers. Snow streams across kitchen floors." + GALLERY, [(N, "Every window opened. Then every fridge.")], 5),
    ("405f", "R", "Side close-up. THE ROBOT has opened the tiny door on a wooden cuckoo clock with one fingertip. A painted red cuckoo pecks its amber stripe." + KITCHEN, [], 3),

    ("406a", "P M W F", "PHO-BOMAN can run again but trails the other three by several steps, picking his way through trays of frozen vegetables. His right hand grips his ladle." + GALLERY, [(F, "Wait.")], 3),
    ("406b", "P M F", "MARCEL and PRIMM carry PHO-BOMAN by the armpits between them. His little legs still run furiously a foot off the ground. His silver ladle points ahead." + GALLERY, [(M, "We have you."), (F, "I'm running.")], 4),
    ("406c", "M", "Macro at floor height. A single tiny terrified MARCEL just the size of a mitten stands NEXT TO a massive black robot boot towering over him, trying to keep his beret on. A fallen metal teaspoon is longer than his entire body." + GALLERY, [(N, "Fear made Tiebi very small.")], 4),
    ("406d", "W V F", "Inside flat twelve. WINDMAN sweeps his three-bladed hand fan toward the window. A miniature man the size of a walnut in navy beret, mustard shirt and black trousers is blown JUST ABOVE the bowl of PHO-BOMAN's outstretched silver ladle. He fits into the spoon." + KITCHEN, [(W, "Tiebi!")], 3.5),
    ("406e", "F M", "Extreme close on a silver soup ladle in front of PHO-BOMAN's red dragon shirt. MARCEL shrunk to mouse size sitting in the spoon clutching his beret. Only one miniature man. PHO-BOMAN cups a giant hand around the ladle and presses it to his chest." + ICE + KITCHEN, [(M, "Merci.")], 4),
    ("406f", "F", "Hidden behind a tall old white fridge on black casters, PHO-BOMAN rests his frozen cheek against the warm back grille. A single thawing yellow noodle curls around a black coil. Both hands hug a fold of his shirt." + KITCHEN, [(N, "There was one warm spot left.")], 4),
    ("406g", "R W P F", "Profile. THE ROBOT bends deep over a loose clear vegetable drawer, lifting a carrot to look underneath. Behind it PRIMM and WINDMAN silently roll the tall white fridge away on its casters. PHO-BOMAN clings to the rear grille." + KITCHEN, [(P, "Slowly.")], 4),
    ("406h", "R", "The kitchen wall is absolutely bare except for a dangling unplugged cord. THE ROBOT pushes the clear drawer of carrots into thin air at knee height. Behind it, the open door and " + FLAT + "." + KITCHEN, [], 3),

    ("406i", "R", "Outside the two adjacent doors. A second robot steps away from the neighbour's freshly turned green number plate. Three paces away is " + FLAT + ", still white. More metal boots approach from the far end of the gallery." + GALLERY, [(W, "Both ways. They're coming.")], 3.5),

    ("407a", "P F", "Behind the fridge. PRIMM gently rubs PHO-BOMAN's frozen hands, which are clamped over a fold of navy shirt. Two pale blue oven mitts peek out. " + KITCHEN, [(P, "Where's Tiebi?")], 3),
    ("407b", "F M", "Extreme close on the bundle at PHO-BOMAN's chest. A tiny navy beret, then MARCEL's smiling face between two baked brown potatoes nestled in pale blue oven mitts. Frost on the hands around him." + KITCHEN, [(M, "I'm warm.")], 5),
    ("407c", "P", "In the neighbouring kitchen, " + NEIGHBOUR + " taps a spoon on a baking tray full of hot brown potatoes. PRIMM's cyan glowing head pokes straight through the plaster beside her. His body remains on the other side.", [(P, "Potatoes. Please.")], 4),
    ("407d", "P R", "Exterior looking along a sloping rain gutter linking two adjacent kitchen windows. At the high end " + NEIGHBOUR + " sets a hot baked potato rolling. It passes behind THE ROBOT on the gallery towards PRIMM's gloved hands at the low end." + GALLERY, [], 4.5),
    ("407e", "F P 407b", "The tiny beret man from the last image, the size of one potato, is perched on the shoulder of PHO-BOMAN pushing a baked potato into his shirt collar. PRIMM catches a potato that fell out of the hem. Frost starts melting." + KITCHEN, [(M, "Another!"), (P, "Same one.")], 4),
    ("407f", "M F", "Close and quiet. The soft curled noodles of PHO-BOMAN's face lift into a smile. He turns to tiny MARCEL sitting on his shoulder with both arms wrapped around a hot potato. They meet each other's eyes." + KITCHEN, [(F, "Hot?"), (M, "Very.")], 5),
]
