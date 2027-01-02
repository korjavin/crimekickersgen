"""Part Seven sound board. Run from film with python3 board/seven.py art|speech."""

import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from shots import STYLE, WHO, F, N, W, X

root = Path(__file__).resolve().parents[1]
out = root.parent / "out/film7/board"
out.mkdir(parents=True, exist_ok=True)
street = "Snowy Budapest blue hour, warm school windows. "
stop = "Snowy Budapest tram stop, dusk, glass shelter. "
tram = stop + "Warm yellow vintage tram, red double doors. "
lab = "Vast dark teal robot factory, red rim lighting. "
searcher = "Searcher is a low black six-legged autonomous machine with one vertical white luminous slit, scarlet round hatch on back. "
rows = []


def beat(key, cast, action, seconds, voice=None, line=""):
    rows.append((key, cast, action, seconds, voice, line))


beat(
    "invite",
    "FR",
    street
    + "Short Pho-boman has turned back at school gate. He looks up at the towering lonely silver robot still on the steps. No accessories.",
    5,
    N,
    "After the school play, Pho-boman noticed somebody was missing from the dinner party.",
)
beat(
    "dinner",
    "FR",
    street
    + "Close side two-shot. Pho-boman points at the robot with a tentative hopeful smile. Robot bends to listen.",
    3,
    F,
    "Do you eat dinner?",
)
beat(
    "no",
    "R",
    street + "Close-up of the blank silver robot tilting its head down towards us.",
    2,
    X,
    "Negative.",
)
beat(
    "teach",
    "F",
    street
    + "Close on Pho-boman, slow happy smile, tiny plume of steam curling out of helmet.",
    3,
    F,
    "We'll teach you.",
)
beat(
    "blend",
    "WR",
    street
    + "Windman walking casually beside much taller silver robot. Pedestrian approaching in distance.",
    3,
    W,
    "Just act natural.",
)
beat(
    "lamp",
    "R",
    street
    + "Full body. Robot standing rigid beside an old single arm streetlight, imitating it with one raised arm bent down, passerby walks past ignoring him. Grey pigeon landing on pot lid.",
    4,
)
beat("go", "", "@lamp", 3, W, "You can move now.")
beat(
    "occupied",
    "R",
    street
    + "Close-up. A fat grey pigeon nestles down to sleep on the robot lid. Robot completely still. Deadpan.",
    3,
    X,
    "Occupied.",
)


def draw(row):
    k, cast, desc, *_ = row
    if desc.startswith("@") or (out / f"{k}.png").exists():
        return
    p = out / f"{k}.txt"
    p.write_text(STYLE + " ".join(WHO[c][1] for c in cast) + ". " + desc)
    sp.run(
        [
            sys.executable,
            root / "picture.py",
            out / f"{k}.png",
            "16:9",
            p,
            *[root / WHO[c][0] for c in cast],
        ],
        check=True,
    )


def speak(row):
    k, _, _, _, v, line = row
    if k == "replay":
        k = "lift"
    if v and k != "no":
        sp.run(
            [
                sys.executable,
                root / "voice.py",
                v,
                line,
                out / f"{k}.mp3",
                *(["--command"] if k == "more" else []),
            ],
            check=True,
        )


def run():
    with ThreadPoolExecutor(3) as pool:
        list(pool.map({"art": draw, "speech": speak}[sys.argv[1]], rows))


joke = rows
rows = []
boss = "George"
beat("last", "", "@336.25", 5.75)
beat("replay", "", "@279.75", 4.5, boss, "Again.")
beat("two", "", "@297.25", 2.25)
beat(
    "son",
    "B",
    lab
    + "Close on framed family snapshot on executive desk. The grey haired director alone in sharp focus smiling in front of his Budapest branch. Rest of photo hidden by foreground chair back.",
    5,
    N,
    "The director of the Budapest branch had an excellent reference.",
)
beat("father", "", "@329.75", 4, N, "His father. He owned all of GastroDefense.")
beat("send", "", "@339.25", 2.5, boss, "Send Searcher.")
beat(
    "plane",
    "",
    lab
    + searcher
    + "Wide US hangar. Machine ascending ramp into rear of white cargo jet. Hatch closed.",
    4,
    N,
    "Back in America, they had a machine for this.",
)
beat(
    "cross",
    "",
    "Long white cargo plane flying east over the moonlit Atlantic. Dawn on horizon.",
    4,
    N,
    "Searcher tracked down robots that disobeyed.",
)
beat(
    "land",
    "",
    searcher
    + "Machine with hatch shut descending ramp from cargo plane onto snow covered airstrip at sunrise. Budapest chain bridge and Parliament in valley below.",
    4,
    N,
    "By morning, Searcher was in Budapest.",
)
beat(
    "dust",
    "",
    searcher
    + "On snowy tarmac at dawn, hatch wide open, a thick river of tiny black grains pours out onto snow.",
    3,
)
beat(
    "tyre",
    "",
    "Extreme macro, one tiny black mechanical spider with eight needle legs among black dust on tread of van tyre, snow.",
    3,
)
rows.extend(joke)
beat(
    "flight",
    "FR",
    street
    + "Steam puff from Pho-boman makes the pigeon fly away from the silver lid. Pair heading towards tram shelter.",
    3,
    N,
    "They made it as far as the tram stop.",
)
beat(
    "snow",
    "WV",
    stop
    + "Windman holding fan, head turned sharply, catching a few flakes on his free palm.",
    3,
    W,
    "Wait.",
)
beat(
    "upwind",
    "",
    "Wind perception. Pure black field with thin cyan outlines of a tram shelter. Long blue streaks of snow streaming right, hundreds of tiny orange dots streaming left along pavement.",
    4,
    W,
    "Dust. Going against the wind.",
)
beat(
    "boot",
    "M",
    stop
    + "Macro view of black clockwork spider with eight legs crossing toe of brown shoe. Behind, hundreds of specks.",
    3,
    N,
    "They walked right over Tiebi.",
)
beat(
    "lid",
    "R",
    stop
    + "Macro tiny eight-legged black mechanical spider prying up the lid of silver pot head above amber stripe.",
    3,
    N,
    "They were looking for a way into the scout’s head.",
)
beat(
    "gust",
    "WVR",
    stop
    + "Windman snaps fan towards silver robot. Single small black spider blown off lid in gust of snow.",
    3,
    W,
    "They're after him!",
)
beat(
    "swarm",
    "",
    stop
    + searcher
    + "Machine approaching shelter through a crowd. Thousands of black specks part around pedestrians.",
    3,
)
beat(
    "defend",
    "WV",
    stop
    + "Wide stance Windman sweeps open fan, blowing snow and black specks back along pavement.",
    3,
    W,
    "Behind me! Primm, the gaps!",
)
beat(
    "gaps",
    "PR",
    stop
    + "Primm sweeps his sword across the armour to knock spiders away from the seam beneath the scout’s head. Wind carries them away.",
    3,
)
beat(
    "board",
    "MR",
    tram
    + "Tiebi in beret on tram step urging towering silver robot inside through wide open doors.",
    3,
    N,
    "Tiebi got the scout aboard.",
)
beat(
    "cover",
    "FW",
    tram
    + "Pho-boman outside pours out billowing white steam from helmet as Windman steps inside. No scarf.",
    4,
    N,
    "Pho-boman covered their retreat with steam.",
)
beat(
    "blind",
    "W",
    "Inside warm wooden tram. Tight on Windman reaching into dense white fog through open doorway.",
    4,
    N,
    "And in steam, Windman couldn’t see a thing.",
)
beat(
    "frost",
    "F",
    tram
    + "Extreme close on helmet, ice crystals on tips of stiff noodles, last thin wisp of steam. No scarf.",
    4,
    N,
    "It was getting cold. Even for soup.",
)
beat(
    "wave",
    "F",
    tram
    + "From inside looking down through open door at Pho-boman alone on snow, stiff arm raised halfway in farewell, ice on noodles.",
    4,
)
beat(
    "safe",
    "R",
    tram
    + "Inside tram. Silver robot looks down through still open doors at platform, warm light on metal. Behind it empty aisle.",
    3,
    N,
    "The scout was safe.",
)
beat(
    "exit",
    "RF",
    tram
    + "Side view robot stepping OUT onto snowy pavement, reaching down to tiny frozen Pho-boman outside. Open tram doors behind.",
    3,
    N,
    "He got off.",
)
beat(
    "carry",
    "RF",
    tram
    + "On snowy pavement robot lifts small frozen Pho-boman with both hands, turns towards open doors.",
    3,
)
beat(
    "inside",
    "RF",
    tram
    + "View from inside. Huge silver robot outside on snow gently sets tiny Pho-boman upright on wooden floor INSIDE, framed by open tram doors.",
    4,
)
beat(
    "closed",
    "RF",
    tram
    + "From inside over shoulder of small Pho-boman in foreground looking through CLOSED glass doors at tall silver robot alone on snowy platform.",
    4,
)
beat(
    "legs",
    "R",
    stop
    + "Low angle hundreds of tiny black mechanical spiders crawling up silver robot boots in snow.",
    2,
)
beat(
    "tap",
    "F",
    "Warm tram interior. Close side view thawing Pho-boman taps three fingertips against glass, worry in eyes.",
    3,
)
beat(
    "chip",
    "R",
    stop
    + "Macro above open pot head. Eye stripe entirely dark. Black mechanical spiders lift a square amber microchip out of round socket.",
    5,
    N,
    "That little chip was the part of him that had learned to make friends.",
)
beat(
    "new",
    "R",
    stop
    + "Above open pot head. Tiny black spiders fitting a plain grey chip into socket. Eye stripe dark.",
    3,
)
beat(
    "on",
    "R",
    stop
    + "Lid shut, robot stands perfectly straight, amber stripe lights up. Cold blue light.",
    2,
)
beat(
    "again",
    "F",
    "Tram interior side close-up. Pho-boman presses hand against fogged window looking desperately outside.",
    3,
)
beat(
    "away",
    "R",
    stop
    + searcher
    + "Rear view. Silver pot robot walking away following black machine into snow, backs to tram.",
    5,
)
cafe = (
    "Quiet Budapest cafe, amber pendant light, dark wood table, snowy night outside. "
)
beat(
    "one",
    "FL",
    cafe + "Cook puts ONE steaming bowl before seated Pho-boman. Empty space on right.",
    4,
)
beat(
    "chair",
    "F",
    cafe
    + "Pho-boman pulls an empty second wooden chair up to table beside him. ONE bowl.",
    4,
    F,
    "One more for my friend, please.",
)
beat(
    "bowls",
    "FL",
    cafe
    + "Cook sets down second full bowl in front of EMPTY chair right. Pho-boman seated left with first full bowl, untouched. Silent.",
    6,
)
beat("credits", "", "@title", 3)
beat(
    "return",
    "",
    stop
    + searcher
    + "Macro tiny spiders deposit amber square microchip in open red hatch on black machine.",
    3,
)
beat("home", "", "White cargo plane over dark ocean flying west at night.", 2)
beat(
    "bin",
    "",
    lab + "Chrome claw holds amber square chip over red hot incinerator slot.",
    3,
    boss,
    "Stop.",
)
beat(
    "defect",
    "R",
    lab + "Robot operator turns toward camera. A claw holds amber chip.",
    3,
    X,
    "Defective chip, sir.",
)
beat(
    "know",
    "",
    lab + "Extreme closeup amber chip suspended above red incinerator.",
    2,
    boss,
    "I know.",
)
beat(
    "glass",
    "",
    lab
    + "Claw placing single amber square chip in clear glass capsule at heart of vast production line.",
    4,
)
beat(
    "more",
    "",
    lab
    + "One glowing amber chip in clear capsule in foreground. Rows of thousands of blank grey chips on conveyors recede to infinity.",
    5,
    boss,
    "Run a trial. Make more like this one.",
)
if __name__ == "__main__":
    run()
