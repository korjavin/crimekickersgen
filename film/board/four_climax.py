"""One little pedal and one very big one. The city pedal stays screen right."""
from shots import F, M, N, P, W

TINY = " MARCEL is only as tall as a potato, with a tiny navy beret."
DOOR = " Mint kitchen opening straight onto a cream courtyard gallery with red rails."
WINDOW = " In the neighbour's mint kitchen at the open street window, warm winter daylight."
NEIGHBOUR = "an elderly woman with a long silver braid, maroon cardigan and pale blue oven mitts"
TRAY = "a dark rectangular metal baking tray with a shallow rim"
QUAY = " Snowy Danube quay in amber daylight, Chain Bridge beyond. Screen right, a huge white swivel sign reading BUDAPEST in bold black capitals with one suitcase-sized yellow pedal on the ground directly in front of it."
LOAD = " THE ROBOT hugs an armful of potatoes to its chest with both hands."

SHOTS = [
    ("408a", "F M R", "From behind the fridge. PHO-BOMAN hooks a hot baked potato into his long steel soup ladle, eyes on the open doorway. Tiny MARCEL sits on his shoulder. In the background THE ROBOT faces away, pushing a vegetable drawer into thin air." + TINY + DOOR,
     [(F, "I need a potato.")], 4),
    ("408b", "F M", "Floor level looking back through the doorway. One baked potato has landed on a raised yellow floor pedal below a white swivel plate marked 12. PHO-BOMAN finishes his throw with an empty ladle. Tiny MARCEL is already running across the tiles toward the pedal." + TINY + DOOR,
     [(P, "Too light."), (M, "Wait!")], 3),
    ("408c", "M", "Extreme close on tiny MARCEL landing hard with both boots beside the potato on the same yellow pedal, now pressed flat. Above him the swivel plate has flipped to bright GREEN with black number 12." + TINY + DOOR,
     [(M, "There!")], 3),
    ("408d", "R P M", "At green door 12, PRIMM crouches to scoop tiny MARCEL off the pedal into his black glove. THE ROBOT walks away down the gallery carrying the vegetable drawer. A carrot sticks up." + TINY + DOOR,
     [(N, "It took the drawer.")], 3),
    ("408e", "P F W", "Only three standing people. Across a short red-railed gallery, PHO-BOMAN peers through open door 11 with green sign. WINDMAN follows him. PRIMM walks carefully protecting a tiny mustard-yellow bundle with a navy beret the size of a walnut in his cupped gloved hands." + DOOR,
     [(P, "Three steps."), (W, "Then we're safe.")], 4),
    ("408f", "F", "PHO-BOMAN looks out of a window across a narrow street. His brass helmet edge visible in foreground at left. The central subject is a FAMILY wrapped in blankets, shivering together inside a wide open window directly opposite as a huge silver kettle robot with an amber eye stripe opens the refrigerator. Snow blows IN on them." + WINDOW,
     [(F, "What about them?")], 4),
    ("408g", "F M P", "PRIMM lowers tiny MARCEL onto the windowsill. At the table PHO-BOMAN holds his own ladle under the serving spoon of " + NEIGHBOUR + ". She was about to serve a potato onto his plate. Instead he wants the entire batch on " + TRAY + "." + TINY + WINDOW,
     [(F, "One more, please."), (F, "All of them.")], 5),
]

SHOTS += [
    ("409a", "F W V P", "Side view. PHO-BOMAN flicks a single potato up with his ladle from a full baking tray. WINDMAN snaps his three-bladed fan, sending a blue gust past the potato out to the RIGHT. PRIMM leans out to spot the landing." + WINDOW,
     [(P, "Aim for the pedal."), (W, "Tell me where.")], 4),
    ("409b", "R", "High view from the window. First potato hits snow well short of the yellow pedal, leaving a little crater. THE ROBOT stands guard off to the left, its back turned." + QUAY,
     [(P, "Short.")], 2),
    ("409c", "R", "One airborne potato sailing far above the top edge of the white sign toward the river. THE ROBOT still faces left." + QUAY,
     [(P, "Long."), (W, "Pick one.")], 2.5),
    ("409d", "409b", "Macro insert. One single baked brown potato resting on a raised yellow pedal. Snow. No people, no faces or bystanders, just one potato and a metal yellow pedal." + QUAY,
     [(P, "There!"), (W, "Again.")], 3),
    ("409e", "M F W V", "Window ledge close-up. Tiny MARCEL stamps both feet down in encouragement as PHO-BOMAN launches another potato into WINDMAN's gust. Only two baked potatoes left on " + TRAY + "." + TINY + WINDOW,
     [(P, "Five. Six. Seven."), (M, "Down! Down!")], 4),
    ("409f", "R", "THE ROBOT crouches, lifting potatoes one at a time off the yellow pedal into its other arm. Three potatoes remain on the pedal as the spring beneath it rises." + QUAY,
     [(P, "Six."), (W, "Six?"), (P, "Five.")], 4),
    ("409g", "F M", "At sill height. A completely empty dark baking tray with a few crumbs. Tiny MARCEL quietly steps from the sill into the bowl of PHO-BOMAN's ladle. PHO-BOMAN is still looking downriver." + TINY + WINDOW,
     [], 3),
    ("409h", "F M", "Intimate close-up. PHO-BOMAN holds the raised ladle absolutely still, just level with his eyes. In the bowl tiny MARCEL pulls his beret tight with both hands. They look at each other. A long drop to the snowy street beyond." + TINY + WINDOW,
     [], 4),
    ("409i", "F M", "The ladle rests empty on the sill. PHO-BOMAN gently folds a pale blue oven mitt around tiny MARCEL on the ledge. The little man looks up in surprise." + TINY + WINDOW,
     [(M, "I weigh enough.")], 3),
    ("409j", "F M", "Close on PHO-BOMAN tucking the bundle into his shirt against his heart. Only tiny MARCEL's head and navy beret peek out of the pale blue mitt. PHO-BOMAN rests his palm protectively across it." + TINY + WINDOW,
     [(F, "Still warm.")], 4),
]

SHOTS += [
    ("410a", "R", "Profile. THE ROBOT faces LEFT, back to the now empty yellow pedal to its right. It nudges one loose potato with a steel toe trying to pick it up. It is far too heavy for the tiny movement." + LOAD + QUAY,
     [(W, "Anything heavier?"), (F, "Him.")], 4),
    ("410b", "F P W V", "PRIMM sights along the rim of " + TRAY + " held edge up on the sill. PHO-BOMAN, tiny navy beret peeking from his collar, turns the tray a few degrees. WINDMAN draws back his fan. All three aim out the window to the RIGHT." + WINDOW,
     [(P, "At him?"), (F, "Between him and the pedal.")], 4),
    ("410c", "", "Tight low tracking shot of a single EMPTY black rectangular metal baking tray, sliding rapidly to the RIGHT over the snowy Danube quay. Thin curved blue wind trails behind the tray on the left. The rim throws up snow. Low sunset, Chain Bridge out of focus. No people, no robots, no signs.",
     [(P, "Stop.")], 3),
    ("410d", "R", "Boot height. A thin blue gust rolls the last loose potato from LEFT to RIGHT between the wide-set steel boots. It passes beside the flat dark baking tray toward the pedal." + LOAD + QUAY,
     [(F, "A little wind.")], 3),
    ("410e", "R", "Low close side view. THE ROBOT has turned RIGHT after the rolling potato. Its leading steel boot plants squarely inside the dark baking tray. The other boot is just leaving the snow. The yellow pedal ahead is still up." + LOAD + QUAY,
     [], 2.5),
    ("410f", "R", "Side view. THE ROBOT glides bolt upright to the RIGHT on the dark baking tray like a skater, one leg trailing. The tray nose is riding onto the yellow pedal. Snow sprays behind it. The white sign towers over it." + LOAD + QUAY,
     [(N, "He didn't drop a single one.")], 4),
    ("410g", "R", "Hero wide shot on the snowy Danube quay, Chain Bridge beyond. THE ROBOT still upright on the dark tray, full weight pressing the yellow pedal FLAT. The enormous swivel sign has flipped to bright GREEN with BUDAPEST in bold black capitals. A single amber spark with a long luminous tail shoots from its top into the winter sky." + LOAD,
     [], 4),
]
