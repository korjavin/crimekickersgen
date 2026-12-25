"""Sounds and music of the storyboard of film two, same form as audio.py. tune_*: made by ../tune.py, their lengths are given here."""
from audio import END
from audio import FX as OLD

FX = {k: OLD[k] for k in ("phone", "pour", "wind", "clang", "lid", "steam", "phase", "lock", "army", "tap", "crash", "spark", "off", "doors", "bubble", "shrink")}
FX |= {
    "sea": (5, "heavy metal footsteps marching into sea waves, water splashing"), "belt": (4, "old conveyor belt squeaking slowly"), "hatch": (2, "heavy metal hatch falls shut, echo in a huge empty hall"),
    "torch": (1.5, "torch flickers and dies, small electric click"), "fansnap": (2, "hand fan snaps open, followed by a soft wide whoosh that travels far into a huge hall"),
    "roll": (3, "old warehouse robot rolls up on squeaky wheels and stops"), "inhale": (1.5, "three people quickly take a deep breath and hold it"),
    "onebreath": (4, "one quiet nervous breath inside a cardboard box, very close, silence around"), "thread": (4, "very thin gentle breeze whispering through a small crack"),
    "squeak": (4, "squeaky trolley wheels rolling away slowly in a huge empty hall"), "burst": (2, "big cardboard box bursts open with a blast of wind"), "gate": (3, "huge steel gate hit by heavy blows from outside, echo"), "gatefall": (3, "huge steel gate falls to the ground with a crash"),
    "melt": (4, "thick ice cracks and melts under hot steam, water dripping"), "gulls": (4, "seagulls and quiet waves on a beach in the morning"), "powerdown": (6, "thousands of machines power down one row after another, falling hum"),
}
MADE = {"tune_cut": 1.95, "tune_full": 3.65, "tune_hum": 2.14, "tune_shaky": 4.56, "tune_note": 1.42, "tune_organ": 6.93, "tune_ninth": 5.85}
AT = {
    "201c": [("bubble", 0)], "201d": [("phone", 0)], "202a": [("sea", 0)], "202aa": [("sea", 0)], "202b": [("sea", 0)], "203a": [("tune_full", 2.2)], "203b": [("tune_cut", .3)], "203c": [("tune_hum", 0)],
    "204b": [("pour", 0)], "204d": [("belt", 0)], "205a": [("belt", 0), ("hatch", 2.6)], "205b": [("torch", 3.2)], "205c": [("fansnap", 0)], "205d": [("wind", 0), ("shrink", 0)],
    "206b": [("roll", 0), ("lid", 3.4)], "207a": [("wind", 0)], "207b": [("crash", .3)], "207d": [("inhale", 0)], "207e": [("onebreath", .8)], "208a": [("doors", 0)], "208b": [("tap", .4)],
    "208d": [("roll", 0)], "208da": [("tap", .4)], "208f": [("squeak", 0), ("clang", 3.2)], "208e": [("lid", 2.2)], "209c": [("clang", .2)], "210a": [("wind", 0)], "210b": [("thread", 1.2)], "210c": [("thread", 0)], "210d": [("phase", 0)],
    "210g": [("burst", 0)], "211a": [("sea", 0)], "210h": [("tap", .3)], "211d": [("tune_shaky", 1.2)], "211e": [("gate", 0)], "212a": [("tune_note", 2.6)], "212c": [("wind", 0)], "212e": [("steam", 0), ("melt", 1)],
    "212fb": [("tune_organ", .4)], "212fa": [("spark", 1)], "212g": [("gatefall", 0), ("army", 1)], "212h": [("powerdown", .5)], "213a": [("roll", 0)], "213b": [("tap", 1.6)], "213c": [("lid", 2.6)],
    "214a": [("gulls", 0)], "215a": [("tune_ninth", 2.6)],
}
MUSIC = [                                                                # none where the tune must be heard: 203a-203c, 211d, 212e-212h, 215a
    ("two_title", "200a", "200a", "Short bold comic-book superhero title sting, brass and accordion, ends on one hit"),
    ("two_home", "201a", "201c", "Warm playful evening, solo accordion and plucked double bass, light brushes, a little funny"),
    ("two_news", "201d", "202c", "Quiet growing dread, low strings and a slow heavy march pulse far away"),
    ("two_road", "203d", "204d", "Sneaky night walk in the snow, upright bass, brushes, muted trumpet, dry humor"),
    ("two_dark", "205a", "205e", "Huge dark space opens, mysterious low strings, then proud wondering theme with airy flute and accordion"),
    ("two_ladle", "206a", "206c", "Cheeky comic pizzicato and tuba"),
    ("two_harder", "207a", "207b", "Impatient driving strings, too fast, ends in a crash"),
    ("two_boss", "208a", "208f", "Oily cheerful little corporate march with a menacing undertone, turns into a trap"),
    ("two_walls", "209a", "210c", "Lonely very quiet solo flute and sparse piano in a small space, fear, then one thin line of hope"),
    ("two_hand", "210d", "210h", "Tender strings and accordion, trust, blooms into a joyful burst"),
    ("two_beach", "211a", "211c", "Threatening slow march of machines, then it falls back to one soft human chord"),
    ("two_choice", "212a", "212d", "Heroic tension builds step by step, drums and brass, stops on one held breath"),
    ("two_box", "213a", "213c", "Cheeky comic tiptoe pizzicato, the machine gets what it deserves"),
    ("two_morning", "214a", "214d", "Gentle sunrise, accordion and guitar, friendship, warm and a little funny"),
]
