"""Three Steps. Budapest, one winter afternoon.

From film/: python3 board/make.py four, then python3 board/review_four.py.
The latter writes panels.html and board.srt beside out/film4/board.mp4.
The two hall references preserve the mug and the scan from the preceding episode.
The animated cards are 96 and 120 frames from s17_card.py title4 and end4 at half size.
"""
from shots import STYLE, WHO, N, M, F, W, P, X

NEIGHBOUR = ' An elderly lady with a silver braid, maroon cardigan, pale blue oven mitts.'
QUAY = ' Snowy Danube quay in Budapest, Chain Bridge in warm amber winter daylight, river behind.'
COURT = ' Budapest apartment building, open galleries, cream plaster, red iron rails, snow in warm winter daylight.'
SIGN = ' A huge rectangular white flip sign with black letters "BUDAPEST", on two red posts. A single yellow foot pedal the size of a suitcase directly in front.'
DOG = ' One little ginger dachshund with a red collar.'
G = 'Matilda'

SHOTS = [
    ('400a', '', '', [], 4),
    ('401a', 'R hall_four', 'In a dark overseas hall THE ROBOT studies one white enamel mug bearing a red dragon in the palm of a dripping metal hand.', [(X,'Wrong item.')], 3),
    ('401b', 'F R scan_four', 'An amber scan from the dragon on the mug projects a glowing full portrait of PHO-BOMAN with the matching dragon on his chest. THE ROBOT points.', [(X,'Find him.')], 3),
    ('401c', 'R', 'Long lines of identical copies of THE ROBOT rise shoulder to shoulder from the Danube onto the snowy bank.'+QUAY, [(N,'They came by sea. Then up the Danube.')], 5),
    ('401d', 'R', 'One last ROBOT carries a huge flat rigid green rectangular road sign over its head with both arms. One standing robot with both legs clearly visible. Ranks of identical waiting robots on the bank.'+QUAY, [(N,'Budapest was about to have visitors.')], 4),
    ('401e', 'R', 'Low close view. The sentry boot depresses the yellow foot pedal. The board above is flipping from green to white.'+SIGN+QUAY, [(X,'Budapest.')], 3),
    ('401f', 'R', 'Wide. Amber spark shoots from the white city board over rows of identical marching robots. One sentry stays at the board.'+SIGN+QUAY, [(X,'Search.')], 4),
    ('402a', 'F', 'PHO-BOMAN holds a dark rectangular tray of hot baked jacket potatoes barehanded in a tiny mint kitchen. The elderly woman looks surprised.'+NEIGHBOUR, [(G,'Careful. Hot.'),(F,'Me too.')], 4),
    ('402b', 'F 402a', 'Close. The lady tucks two steaming potatoes wrapped in pale blue mitts into the front hem of PHO-BOMAN’s dragon shirt.'+NEIGHBOUR, [(G,'For the walk home.'),(F,'Thank you.')], 4),
    ('402c', 'F', 'Profile. A SINGLE PHO-BOMAN stands still with closed eyes and his forehead against door 12, beside door 11. Only two people. His neighbour waves from 11.'+COURT+NEIGHBOUR, [(F,'One. Two. Three.')], 4),
    ('402d', 'F 402c', 'PHO-BOMAN politely turns away from door 12, walks the opposite direction around a very long open gallery waving to his neighbour.'+COURT, [(N,'Out of politeness, he took the long way round.')], 5),
    ('402e', 'R', 'Through the courtyard arch a ROBOT projects a small amber portrait of the soup man in a diving helmet to a moustached janitor in overalls. Windows beyond fill with amber stripes.'+COURT, [(X,'Have you seen him?')], 4),
    ('402f', 'M P W F', 'MARCEL pulls PHO-BOMAN down below the rail beside crouching PRIMM and WINDMAN. All four are hiding.'+COURT, [(M,'Pho-Boman. Down!'),(W,'How many?'),(P,'All of them.')], 5),
    ('402g', 'R 402e', 'Janitor looks up at the friends, winks and points THE ROBOT firmly AWAY from the building, towards the river.'+COURT, [(N,'The caretaker gave excellent directions. To Vienna.')], 4),
    ('403a', 'R', 'At flat 8, THE ROBOT steps on a tiny yellow pedal below a white flip plate marked 8. The dachshund watches its boot intently.'+DOG+COURT, [(X,'Clear.')], 3),
    ('403b', '', 'Extreme close-up of a large bright GREEN enamel square sign with a black number 8. Under it a small yellow foot pedal with a ginger paw about to press down. Red iron rail, snowy ground.'+DOG, [], 2),
    ('403c', 'R 403a', 'Plate 8 white again. THE ROBOT does an abrupt U turn straight back into the same flat, to the dismay of a woman in curlers.'+DOG, [(X,'Search.')], 3),
    ('403d', 'R', 'In a cream courtyard a large bright GREEN square number plate 8 beside a wooden door, yellow pedal below. Woman in pink robe and hair curlers scoops her dachshund away as THE ROBOT leaves.'+DOG, [(X,'Clear.')], 3),
    ('403e', '', 'ONE little ginger dachshund running down steps to a large YELLOW PEDAL at the foot of an arch of a cream apartment building. White square sign 24 above the pedal. Woman in pink robe far behind on red iron gallery. Snow on ground. No other animal.', [(N,'He was a very quick learner.')], 4),
    ('403f', '', 'Close-up. ONE small ginger dachshund standing with all paws on a big depressed bright yellow pedal under a huge vivid GREEN plate with black number 24 on cream plaster by an arch. Amber spark shoots out of top of the green plate. Red rails. Snow.', [], 3),
    ('403g', 'R', 'Dozens of identical ROBOTS leave a cream apartment building through a stone arch, a large bright GREEN sign 24 over the arch. One robot tangled in a floral sheet. Man in an upstairs window with his arms up. Red rails, winter afternoon.', [(P,'The whole building?'),(M,'Green clears that building. We’re next.')], 5),
    ('403h', 'F', 'View over the shoulder of PHO-BOMAN on a high red-railed gallery looking DOWN at the Danube through a wide break between two cream buildings. Across a snow-covered street on the riverbank far below, a white BUDAPEST sign beside the river and Chain Bridge. Golden winter sun.', [(F,'What about…'),(M,'Run!')], 4),
]

from four_middle import SHOTS as middle
from four_climax import SHOTS as climax

SHOTS += middle + climax + [
    ('411a', 'R', 'Birds eye Budapest. A golden spark fans out, flying along street after street from the green sign on the Danube to amber eye stripes in faraway apartment windows.'+QUAY, [(X,'Budapest. Clear.')], 4),
    ('411b', 'R', 'Split-level cutaway of a Budapest apartment block. Copies of THE ROBOT simultaneously shut all open windows and fridge doors. Curtains settle.'+COURT, [(N,'They left everything exactly as they found it.')], 4),
    ('411c', 'R 405f', 'THE ROBOT waits patiently for the cuckoo to withdraw its little red head so one metal finger can close the tiny clock door.', [], 3),
    ('411d', 'R', 'Wide winter afternoon. From every street robots converge into one stream marching down the steps into the Danube, backs to us. A single baking tray abandoned on the quay.'+QUAY, [(P,'They’re leaving.'),(W,'How many?'),(P,'All of them.')], 5),
    ('411e', 'R', 'Last robot waist deep in water carries the folded green BUDAPEST sign. From below the water another robot hand places a clear vegetable drawer with a carrot on the bank beside the black baking tray.'+QUAY, [(N,'Almost exactly.')], 4),
    ('412a', 'M P W F', 'At dusk on the empty quay PHO-BOMAN picks up the empty baking tray. Normal sized MARCEL in his beret holds the drawer. PRIMM and WINDMAN walk beside them toward their cream house.'+QUAY, [(M,'Did we forget something?')], 4),
    ('412b', 'F 402a', 'At the mint kitchen door, PHO-BOMAN holds out the empty dark tray like a confession. The woman looks down at it.'+NEIGHBOUR, [(F,'Sorry.')], 4),
    ('412c', 'F 402a', 'The woman smiles and slides a SECOND full tray of hot jacket potatoes from the golden oven. PHO-BOMAN smiles with relief.'+NEIGHBOUR, [(G,'For the walk home.')], 4),
    ('412d', 'M P W F', 'The four friends sit together on the mint kitchen floor in warm oven light. Each has a steaming potato. PHO-BOMAN rests his head on MARCEL’s shoulder. Night through the closed window.', [(F,'Can we stay?'),(G,'Of course.')], 6),
    ('412z', '', '', [], 5),
    ('413a', 'R hall_four', 'Quiet overseas hall. A dripping sentry sets down the folded GREEN Budapest board. A single baked potato rolls out from underneath, reflected in the black stone floor.', [], 4),
    ('413b', 'R 413a', 'Low close. The steel toe of THE ROBOT stops a small brown potato. A long empty black floor and tall columns beyond. No one watching.', [], 3),
    ('413c', 'R 413a', 'Full body. THE ROBOT gives the potato a tiny football kick and leans forward to chase after it alone. Amber stripe reflected in the floor.', [], 5),
]
