"""Pass It On. Winter morning, shore screen left and open water right."""
from shots import STYLE, WHO, N, M, F, W, P, X

PIER = " Winter sunrise, pink sky, icy blue sea. A snow-dusted stone breakwater leads from steps on the left out to open water at right."
CUP = "a white enamel mug with a red dragon and red rim"
BOX = "a small orange cardboard carton with folding flaps, the size of a shoebox"
BLUE = "THE ROBOT with a single luminous cyan eye stripe instead of amber, no other changes"
TAG = 'a white rectangular label marked "ITEM" in black'
SHOTS = [
    ("300a", "", "", [], 4),
    ("301a", "M F W P R 214a", "MARCEL pours tea from a red thermos on the seawall. Four enamel mugs in a row including " + CUP + ". His three friends look out over rows of dormant robots in the surf, stripes dark. A gull perches on one lid." + PIER, [(N, "The school opened at ten. The beach was still closed.")], 6),
    ("301b", "W P", "A gust blows " + CUP + " off the snowy parapet toward the water. PRIMM glances accusingly at WINDMAN, who holds his closed fan behind his back." + PIER, [(W, "Wasn't me.")], 4),
    ("301c", "F R", "Low beside the stone steps. Knee deep in icy waves PHO-BOMAN hooks the handle of " + CUP + " with his long ladle between the enormous metal boots of a dormant robot. Its head is high out of frame." + PIER, [(M, "Careful, Pho-Boman.")], 4),
    ("301d", "R 214a", "Above the ocean a single bright amber spark with a long trail from the distant horizon is about to strike the nearest sleeping robot's pot lid. A gull takes off in alarm. All eye stripes dark." + PIER, [], 3),
    ("301e", "R F", "Low angle. THE ROBOT towers over PHO-BOMAN in shallow water, staring down, its single eye stripe blazing amber. PHO-BOMAN is still looking down at " + CUP + " in his ladle." + PIER, [(X, "Found them.")], 4),
]

SHOTS += [
    ("302a", "F R", "Close on PHO-BOMAN. Ice crusts the noodles of his terrified face and traps his boots in slush. A robot palm bearing " + TAG + " reaches for him. He clutches " + CUP + "." + PIER, [(P, "He's frozen!")], 4),
    ("302b", "M F R", "MARCEL splashes into the shallows and pushes PHO-BOMAN and his mug up onto the stone steps. A huge robot hand descends toward MARCEL's exposed back." + PIER, [(W, "Tiebi!")], 3),
    ("302c", "M P", "Tight behind MARCEL. A steel palm pulls away revealing " + TAG + " stuck between his shoulder blades. PRIMM reaches to peel it off." + PIER, [(M, "Primm, get it off!")], 3),
    ("302d", "M P R", "PRIMM grabs empty air at shoulder height. Far below his hand on the snowy step MARCEL has shrunk to mouse size, terrified. Two giant steel fingers pinch his mustard shirt." + PIER, [], 3),
    ("302e", "M R 302c", "Extreme close from behind of tiny MARCEL in his navy beret, the centre of his back still covered by " + TAG + ". Make the white ITEM label prominent, completely visible and readable on the mustard shirt just like the reference. Two steel fingers lower him into " + BOX + ". Dark water far below.", [(X, "Item. Box.")], 4),
    ("303a", "P R", "PRIMM has tugged " + BOX + " closed, out of the robot's open hands and landed on his back in the snow holding it triumphantly to his chest." + PIER, [(M, "Merci.")], 4),
    ("303b", "P R", "A second robot leans over PRIMM on his back and lifts the closed orange shoebox right out of his hands. Behind it an amber spark arcs from one pot lid to the next along the pier." + PIER, [(P, "Hey!")], 3),
    ("303c", "R", "Overhead wide. Single file of identical robots along the pier, passing one closed orange shoebox toward the far end. One carrier detours inland around a frozen fishing boat with the carton. All others wait with empty hands out." + PIER, [(N, "The boat had been there since November. Nobody had thought to move it.")], 6),
    ("303d", "P R", "Beside the boat PRIMM dashes left hugging a closed orange shoebox. A robot has seized the other end of the carton after just three footprints in the snow." + PIER, [(P, "Three steps.")], 4),
    ("303e", "W R", "Wind vision. Pure black world with fine cyan wind outlines of the icebound boat and row of robots. WINDMAN in full colour points to the robot carrying the box on a long detour around the boat while the others wait.", [(W, "They let HIM walk away.")], 5),
    ("303f", "F W P", "On the steps PHO-BOMAN presses a red thermos to his frosty cheek, one noodle uncurls, his white dragon mug at his side. WINDMAN runs to join PRIMM on the pier." + PIER, [(W, "Keep warm.")], 4),
    ("303g", "R", "Looking along the row of machines passing one closed orange shoebox toward the sea. Final carrier waits ankle deep on a ramp descending under the waves. Beyond him only open sea." + PIER, [(W, "Where does the last one go?"), (P, "Under.")], 5),
    ("304a", "P W", "On the breakwater PRIMM holds out his black gloved hand to WINDMAN. Their fingers meet, a faint cyan glow at the fingertips." + PIER, [(P, "Give me your hand.")], 4),
    ("304b", "W P", "Face to face WINDMAN and PRIMM take BOTH each other's hands, two bright points of cyan light. Windman looks apprehensive." + PIER, [(P, "Both hands."), (W, "You sure?")], 5),
    ("304c", "W P R", "Mid transformation, a SINGLE body assembling from two halves. Left half WINDMAN, right half PRIMM. The blindfold and visor meet in one bright cyan line. Below the neck one metal robot torso and two metal hands, cyan seam closing. No separate robot." + PIER, [(P, "No.")], 4),
    ("304d", "R", "Only one figure. " + BLUE + " stands on the two pairs of human footprints which stop at its boots. It studies both its palms in wonder." + PIER, [(W, "Primm?"), (P, "Here.")], 5),
    ("304e", "R", BLUE + " gently hugs itself with both arms. Behind it an ordinary amber-eyed carrier walks past with a closed orange shoebox." + PIER, [(N, "For a moment, they were home.")], 5),
]

SHOTS += [
    ("305a", "R 301b", BLUE + " lurches toward the icy edge of the pier, heels skidding, both arms flailing for balance. No people." + PIER, [(W, "Left!"), (P, "My left!"), (P, "Same left.")], 5),
    ("305b", "R", "Three identical robots on a narrow pier. The middle one's eye band alone is cyan. The left robot with amber eyes releases " + BOX + " into the middle one's hands. The last robot waits on right, arms out." + PIER, [], 4),
    ("305c", "R", BLUE + " strides LEFT toward shore clutching the closed orange shoebox. Exactly four deep boot prints in snow. Amber-eyed robots behind wait with outstretched empty hands." + PIER, [(W, "One. Two. Three."), (P, "Four.")], 5),
    ("305d", "R", "Medium close. " + BLUE + " holds the orange shoebox against its chest with one arm. Its other palm clamps over its own mouth below the eye band. Row of amber robots still waiting behind." + PIER, [(W, "Ha!"), (P, "Quiet.")], 3),
    ("305e", "F R", "PHO-BOMAN recoils on the snowy seawall next to a red thermos. " + BLUE + " approaches him holding a closed orange shoebox. Its hand raised in a friendly wave." + PIER, [(W, "It's us!"), (P, "Both of us.")], 4),
    ("305f", "F R", "PHO-BOMAN offers TWO mugs, a plain one and " + CUP + ", one in each hand, to " + BLUE + " whose hands are already full with one closed orange shoebox." + PIER, [(F, "Tea?")], 4),
    ("306a", "M R", "From inside an open orange cardboard box. Tiny MARCEL in foreground reaches both arms up smiling at " + BLUE + " leaning over him against pink sky.", [(M, "Ah, my friends!")], 4),
    ("306b", "M 304d 306a", "Extreme close behind mouse-size MARCEL standing on the metal palm. One fingertip delicately lifts a corner of " + TAG + " between his shoulder blades. The entire stripe is bright BLUE, NO amber. Pink sea behind.", [(W, "Take it off.")], 4),
    ("306c", "M R", "Close over MARCEL's shoulder. A broad metal thumb carefully presses the label reading ITEM flat AGAINST his mustard shirt. His smile vanishes. The robot's eye light is half cyan, half amber.", [(P, "I'm trying.")], 4),
    ("306d", "M R", "A huge gentle robot finger adjusts the navy beret on frightened tiny MARCEL already back inside an open orange cardboard box. The robot stripe fades to amber with only a sliver of cyan." + PIER, [(P, "Separate..."), (X, "Box.")], 5),
    ("306e", "R F 306d", "Now amber-eyed, the robot strides RIGHT away from the shore toward the line, carrying the closed orange shoebox. PHO-BOMAN follows along the snowy pier with no flags or signs, with a ladle and " + CUP + "." + PIER, [(F, "Wait!")], 4),
    ("307a", "M", "Inside a cramped dark orange cardboard carton, very small MARCEL in white undershirt and beret holds his removed mustard shirt with " + TAG + " on its back. Single slit of daylight above.", [(N, "There was one thing you could count on. A sticker always worked.")], 6),
    ("307b", "M 307a", "In the same dim cardboard box MARCEL wearing his beret and white undershirt holds the peeled ITEM label by its edge, knocking with his fist at a crack of light above his head.", [(M, "Primm? One finger, please.")], 5),
    ("307c", "307b", "Close inside the dim carton. A single METAL fingertip edged with bright cyan light pokes through a gap under the cardboard lid. One man alone as in the reference looks up at the metal fingertip, holding the loose white ITEM sticker in his hand. No other figures.", [(M, "Merci.")], 4),
    ("307ca", "307a", "Extreme macro INSIDE the cardboard carton. Only two bare human hands visible, wrapping " + TAG + " tightly around ONE enormous steel fingertip like a bandage. A cyan glint shines at its tip. No faces.", [], 3),
    ("307d", "R 306d", "Extreme closeup outside the carton. One huge articulated steel hand connected to a robot wrist. Show " + TAG + " wrapped around the index finger like a ring. That finger has just withdrawn from the orange carton. Pink sky. Crop out head and body.", [(X, "Item.")], 4),
    ("308a", "M R", "At the end of the breakwater THE ROBOT puts mouse-sized MARCEL back in mustard shirt on the snow beside an EMPTY open orange shoebox. White sticker ring around its steel index finger." + PIER, [(X, "Box.")], 4),
    ("308b", "R M F", "Side view comic scale. The massive robot squats trying to fit its huge bottom into a tiny open orange shoebox. Tiny MARCEL looks up. PHO-BOMAN arrives behind with ladle and mug." + PIER, [(M, "Pho-Boman! What happened the first time?")], 5),
    ("308c", "R F", "Face to lid. PHO-BOMAN peers at the top of the crouching machine and taps its pot lid with his ladle. White dragon mug on snow beside him." + PIER, [(F, "Lunch.")], 4),
    ("308d", "R F", "A spiralling cyan gust lifts the squat robot's pot lid straight up. Beside it PHO-BOMAN dips his ladle into his own brass helmet to scoop golden noodle soup." + PIER, [(W, "Now!")], 4),
    ("308e", "R F", "Tight decisive action. PHO-BOMAN pours a ladleful of golden soup straight down into the robot's open pot head. Blue-white flash begins INSIDE the robot. No other people." + PIER, [], 3),
    ("308f", "P W", "Cyan flash clearing on two distinct men, PRIMM and WINDMAN seated apart on the snow on opposite sides of a tiny empty orange shoebox. PRIMM points his own right index finger directly toward the camera. A very visible white sticker reading ITEM is stuck around the pointing finger. Both his hands wear black gloves. No loose gloves. No robot between them." + PIER, [(W, "Primm?"), (P, "Over here.")], 5),
]

SHOTS += [
    ("309a", "P R F", "An amber robot reaches for PRIMM's black glove with the white ITEM ring. PHO-BOMAN beside him offers " + CUP + ". Empty orange shoebox on the snow." + PIER, [(P, "The cup!"), (F, "Again?")], 4),
    ("309b", "F P", "Extreme close. PRIMM's black gloved finger presses " + TAG + " onto " + CUP + " beside the painted dragon. PHO-BOMAN's hand lets go. Clear snowy background.", [], 3),
    ("309c", "R", "Robot hands lower " + CUP + " labelled ITEM into an otherwise empty open orange shoebox. The robot's single amber stripe is reflected on the water." + PIER, [(X, "Item. Box.")], 4),
    ("309d", "R F", "Rear view from behind PHO-BOMAN on the pier, looking at the backs of robots walking AWAY from the viewer into deep open water. The nearest has empty hands, the others are almost entirely submerged, only pot lids visible. No ships, no crates." + PIER, [(F, "My cup.")], 6),
    ("310a", "P W M F", "At the snowy seaside bench PRIMM and WINDMAN sit at the two extreme ends, facing away from each other. Normal size MARCEL pours tea from his red thermos into three plain mugs on the low wall. PHO-BOMAN watches." + PIER, [(P, "Never again."), (W, "Agreed.")], 5),
    ("310b", "P W", "At opposite ends of the snowy bench WINDMAN lifts one finger to suggest an exception. PRIMM turns to him reluctantly." + PIER, [(W, "Unless somebody's drowning."), (P, "Fine."), (W, "Or on fire."), (P, "Fine.")], 6),
    ("310c", "P W", "WINDMAN opens his mouth to add one more condition. PRIMM slides closer along the snowy bench, a small smile, a plain white mug in his black gloves." + PIER, [(W, "Or..."), (P, "Two mouths. Finally.")], 4),
    ("310d", "P W", "Shoulder to shoulder on the seaside bench laughing. PRIMM passes a SINGLE steaming white mug to WINDMAN who takes it without hesitation. Their two separate hands touch on the mug. Golden winter sunlight." + PIER, [(N, "They shared a cup. That was quite enough.")], 6),
    ("310z", "", "", [], 8.75),
    ("311a", "R 215a", "Vast empty cold hall across the ocean with tall pillars. Wet metal footprints lead to the solitary amber-eyed robot. A dripping second robot presents it with a closed orange shoebox.", [], 4),
    ("311b", "R 215a", "In the same columned hall the robot stares into the open orange shoebox. Inside it, ONLY " + CUP + " bearing a white ITEM label. Prominent red dragon. Nothing else in the carton.", [(X, "One of four.")], 5),
]
