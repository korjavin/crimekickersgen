"""Generate Part Eight board panels, dialogue and stems using the film tools."""

from eight_open import ThreadPoolExecutor, lab, out, root, style, sys, tool

base = out.parent
R = root / "board/who/R.png"
roti = out / "sheet1.png"
gang = out / "sheet3.png"
home = lab + " Night. All windows have closed teal shutters, no city view. "
office = "American dark teal executive office, family portrait. Owner is an old man with white hair seen only from behind in tall burgundy chair. Clerk is a skinny young man with round glasses and orange tie. Wall mounted gravity spotlight has a large physical dial with a luminous yellow arrow. "
robot = "Use the silver cylindrical pot robot with one amber horizontal slit from reference. "
panels = {}


def page(key, setting, refs, *actions):
    assert len(actions) == 4
    panels[key] = (
        style
        + setting
        + " ".join(
            label + ": " + act + "."
            for label, act in zip(
                ["Top left", "Top right", "Bottom left", "Bottom right"], actions
            )
        ),
        refs,
    )


page(
    10,
    home,
    [roti],
    "same four shots of inventor as reference but replace ALL city skylines with closed dark shutters. Watching robbers on monitor",
    "pocket watch, chess for two",
    "speaks angrily into microphone",
    "alone by two empty chairs",
)
page(
    11,
    home,
    [roti, gang],
    "Roti tries a small black box with a yellow button beside a red transistor radio",
    "finger pressing yellow button, radio indicator off",
    "slim burglar brings a birthday cake, tiny orange hat man peeks out of pocket",
    "cyan beam restores tiny brass safe to large size on bench",
)
page(
    12,
    home,
    [roti, gang],
    "Roti looks doubtful holding gold pocket watch",
    'open gold watch engraved "To Grandpa"',
    "thief offers screwdriver to scratch watch",
    "tiny orange hat man on table spreads arms, Roti closes drawer on ray gun",
)
page(
    13,
    home,
    [roti, gang],
    "Roti offers red chair beside chess set to slim thief",
    "Roti smiles eagerly across chess board",
    "thief carries red chair through door to cake party",
    "Roti returns alone, wipes circular ring of cake frosting from red chair",
)
page(
    14,
    home,
    [roti],
    "alone moves white pawn forward",
    "walks around table to opposite side",
    "moves black knight himself",
    "monitor lights up beside lonely inventor",
)
page(
    15,
    office,
    [],
    "clerk struggles lifting large cargo crate",
    "clerk turns large dial arrow UP on wall",
    "crate in beam floats to ceiling with clerk hanging by handle",
    "owner turns arrow back down, crate lowers",
)
page(
    16,
    office,
    [15],
    "arrow points sideways, clerk pushes floating crate with a finger onto trolley",
    "owner covers name ROTI on wall dial with GASTRODEFENSE sticker",
    "owner at video call with family photo",
    "one small gold microchip under glass bell jar beside rows of blank chips",
)
page(
    17,
    office,
    [15, roti],
    "owner seen from behind on call with Roti on screen",
    "Roti looking wistful at empty red chair in workshop",
    "screen off, bespectacled clerk worried facing owner",
    "close up clerk forcing a silly smile",
)
page(
    18,
    home + robot,
    [roti, R],
    "open delivery crate reveals robot",
    "Roti hides chair behind his back",
    "robot points to chessboard",
    "Roti delighted slides chair out",
)
page(
    19,
    home + robot,
    [roti, R],
    "Roti pushes white chess pawn at round table opposite robot",
    "Roti rises halfway from seat",
    "silver robot hand moves black chess knight",
    "Roti smiles in disbelief and settles back in chair",
)
page(
    20,
    home + robot,
    [roti, R],
    "Roti points up to red oriental rug stuck on ceiling",
    "robot leans back laughing beside chessboard",
    "Roti smiling with surprise",
    "American office young thin clerk orange tie glasses headset laughing into mic manipulating joystick, screen shows Roti",
)
page(
    21,
    office,
    [15, roti],
    "clerk in headset at joystick facing monitor with Roti face, sandwich in hand",
    "sandwich stops at wide open mouth",
    "in workshop Roti lays down white chess king in defeat",
    "Roti touched, half smile",
)
page(
    22,
    home + robot,
    [roti, R, 11],
    "Roti proudly shows black box with yellow button beside red radio to robot",
    "robot points to ordinary radio knob",
    "robot and Roti laughing together robot hand raised",
    "finger presses yellow button",
)
page(
    23,
    home + robot,
    [roti, R],
    "robot frozen raised hand, inventor frowns",
    "robot laughs again",
    "Roti presses yellow button again looking intently into robots visor",
    "young clerk in glasses orange tie headset tapping mic, office monitor filled with grey static",
)
page(
    24,
    home + robot,
    [roti, R],
    "young bespectacled clerk orange tie headset in office covers mouth, Roti on screen",
    "Roti hurt close up",
    "hand turns knob on red radio",
    "wide lonely Roti sitting silently facing motionless robot across chess table",
)
page(
    25,
    home + robot,
    [roti, R],
    "Roti attaches small receiver to robot",
    "Roti turns knob of remote control, robot rotates wrist",
    "Roti studies image of gravity dial on monitor with wicked smile",
    "sealed cargo crate carried out by courier",
)
page(
    26,
    office + robot,
    [15, R],
    "crate delivered to office",
    "robot walks directly at owner",
    "robot walks past startled owner to wall",
    "robot aims wall spotlight at chair and desk",
)
page(
    27,
    office + robot,
    [15, R],
    "robot turns wall dial arrow sideways",
    "pencils floating weightless in spotlight",
    "chair begins to float with old man seated seen from behind",
    "robot turns wall dial arrow straight up",
)
page(
    28,
    office + robot,
    [15, R],
    "low angle, old man in burgundy chair floating high by ceiling in spotlight, pencils rain UP",
    "old man hands catch framed family photo",
    "robot begins peeling GASTRODEFENSE sticker off wall dial",
    "chair returns to floor, one pencil bounces off owners head",
)
page(
    29,
    office + robot,
    [15, R],
    "wall dial now reads ROTI under peeled sticker",
    "owner points to single microchip under transparent glass dome on adjacent lab table",
    "Roti on screen lowering controller",
    "close up Roti watching replay on screen",
)
page(
    30,
    home,
    [roti, gang],
    "Roti studies black chess knight in his hand",
    "puts knight in pocket",
    "he opens door to thieves playing cards",
    "slim thief holds up tiny orange hat partner in palm",
)
page(
    31,
    office + robot,
    [15, R],
    "clerk removes receiver from pot robot, headset on desk",
    "clerk wheels robot to lab on trolley",
    "clerk picks up one of many identical blank grey chips",
    "owner lifts clear glass dome from the unique golden chip",
)
page(
    32,
    office + robot,
    [15, R],
    "owner hand takes golden microchip",
    "close up robot with open top lid on trolley",
    "gold chip held in fingers an inch above open socket inside robot head",
    "extreme macro of golden chip poised above socket, no contact",
)


def draw(i):
    img = out / f"p{i}.png"
    if img.exists():
        return
    desc, refs = panels[i]
    path = img.with_suffix(".txt")
    path.write_text(desc)
    tool(
        "picture",
        img,
        "16:9",
        path,
        *[out / f"p{r}.png" if isinstance(r, int) else r for r in refs],
    )


def art():
    with ThreadPoolExecutor(4) as pool:
        for keys in [
            [15, 11, 10, 19],
            [k for k in panels if k not in (15, 11, 10, 19)],
        ]:
            list(pool.map(draw, keys))


if __name__ == "__main__" and sys.argv[1] == "art":
    art()
voices = {
    "N": "EOJFUKycSxq73dLDpesB",
    "T": "Charlie",
    "D": "Daniel",
    "C": "Harry",
    "O": "George",
}
# panel id, minimum hold, speaker and words, or sound clip
script = """110 3 N Those were the Sun Blockers. By the time they got home, Roti had invented something else.
111 2.2 ! forecast
112 2 T Happy birthday, boss!
113 1.8 ! zap
120 1.5
121 2 D To my darling Grandpa?
122 2 T Give it here. I'll scratch it off.
123 3 N Roti restored the safe. He forgot somebody.
130 2 T Can I, boss?
131 2 D Of course. You play Black.
132 3 T Guys! Found somewhere to put the cake!
133 2.8
140 2 ! move
141 2 N Roti had never lost a game at home.
142 2 ! move
143 2 N He'd never won one either.
150 3 N His biggest customer was calling from America.
151 3 N GastroDefense used his inventions every day.
152 2 ! up
153 3 D I put a middle setting on that thing for a reason.
160 2 N Halfway up, the crate weighed nothing.
161 3 N They usually left his name off.
162 2 O Roti, I need you.
101 3 D Once a year you could call just to wish me a happy birthday.
162 1.5 O Is that today?
102 2 D Show me what's broken.
163 3 N This was the chip they took out of the scout in Budapest.
163 3 O I need another one like this. We haven't made a single one.
170 3 D You still owe me for gravity. And the wind.
162 1 O Watch.
rescue 12 N The scout was safe on the tram. But his friend was freezing outside. So he gave Pho-boman his place.
102 3 D Back up. Who told him to go back?
again 4 O His orders were to catch the fellow he saved.
103 2 N Roti wanted a friend who would do that for him.
103 3 D Send me one like him. Then I'll work on your chip.
162 2 O That clears my debt?
102 2 D That covers the interest.
172 3 C Where am I supposed to find one of those?
173 2 O Can you laugh?
180 3 N A few days later, a crate arrived.
181 2 D What can you do?
182 2 C Can I play Black?
183 1.8
190 2 ! move
191 1.4
192 1.6 ! move
193 3 N For once, Roti could stay in his chair.
200 3 D Know why there's a rug on my ceiling?
182 1 C Why?
200 3 D I missed the middle setting my first time, too.
201 1.5 ! laugh
202 1.5 ! laugh
203 3 N The laugh came all the way from America.
210 2 D Want to hear another one?
211 2.4 C I'd love to.
212 2 D I resign.
182 2 C Another game?
213 3 D You're the first one who ever stayed to the end.
220 5 D Made this today. When I get tired of the radio, I can cut every radio signal in the room.
221 3 C Doesn't the radio have a switch?
222 2 ! laugh
223 0.6 ! click
230 2.1
231 1.3 ! laugh
232 0.7 ! click
233 1.8
223 0.45 ! click
240 3 C Hello? Can you hear me? I've lost the picture again.
241 3 D Did you really think the rug was funny?
240 2.6 C They told me to laugh.
242 1.4 ! click
243 3
250 2.7 N Roti decided to take a turn at the controls.
251 2
252 2
253 3 N In the morning, he sent his friend back.
260 2.5 O How do you like your friend?
261 3 D Very much. I made a small improvement.
262 2 N This time, Roti had the remote.
263 2.1
270 1.2 ! click
271 1.8
272 3 O Roti. That's the middle setting. We get it.
273 2 D Now try the upstairs seating.
280 2 ! up
281 2 O Get that thing out of here!
102 1.6 D Who invented it?
280 1 O You did!
282 3 D Funny. It says GastroDefense.
281 3 O Wait! I don't have the scout. All I have is his old chip.
283 2
290 2
291 2
292 3 D Show me again. When he stepped out.
taps 5
293 3 D What did you give him?
300 2
301 1.2
302 3 D Pack up. We're going to Budapest.
303 2.7 T All of us?
end 3
310 2.5 C Back to storage?
311 2.5 O Wheel him in here.
312 2 C This one?
313 2
320 3 O The one we took out of the scout.
321 1.5
322 2
323 1"""
rows = []
for i, line in enumerate(script.splitlines()):
    k, d, *rest = line.split(" ", 3)
    v, t = rest or ("", "")
    rows.append((k, float(d), v, t, out / f"line{i}.mp3"))


def speak(row):
    _, _, v, t, path = row
    if v in voices:
        tool("voice", voices[v], t, path)


def sounds():
    tool(
        "voice",
        voices["N"],
        "These two were late for their boss Roti's birthday.",
        out / "birthday.mp3",
    )
    for k, d, desc in [
        (
            "laugh",
            3,
            "A single young office clerk laughing heartily, forced theatrical male laughter, clean dry isolated laugh",
        ),
        ("click", 0.5, "One hard plastic radio button click"),
        ("up", 2, "Comical rising gravity reversal whoosh"),
        ("move", 0.7, "Single wooden chess piece placed on board. One solid tap"),
        (
            "forecast",
            2,
            "Crackly radio weather broadcast abruptly interrupted by switch click",
        ),
    ]:
        tool("sfx", out / f"{k}.mp3", str(d), desc)
    for k, d, desc in [
        (
            "party",
            42,
            "Awkward birthday party, wry clarinet and pizzicato chamber strings, playful then wistful, tender soft piano toward end",
        ),
        (
            "deal",
            65,
            "Sly late night detective comedy, pizzicato cello muted brass bass clarinet, sly negotiation, discreet underscore",
        ),
        (
            "play",
            50,
            "Shy first friendship, felt piano and clarinet playful gentle chess, light warm swing",
        ),
        (
            "return",
            65,
            "Mischievous gadget revenge, playful bassoon mechanical percussion dramatic rising brass and a gentle mysterious ending",
        ),
        (
            "hook",
            25,
            "Mysterious glassy bell tones over very quiet deep strings with an unresolved final note",
        ),
    ]:
        tool(
            "music",
            out / f"{k}.mp3",
            str(d),
            "Original instrumental family film score. " + desc,
        )


if __name__ == "__main__" and sys.argv[1] == "sound":
    with ThreadPoolExecutor(3) as pool:
        a = pool.submit(sounds)
        list(pool.map(speak, rows))
        a.result()
