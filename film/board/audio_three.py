"""Film three. Time effects from the start of each panel."""
from audio import END, FX as first
from audio_two import FX as second

AT = {
    "301a": [("gulls", 0)], "301b": [("wind", 0)], "301d": [("spark", .5)], "301e": [("lock", 0)],
}
AT.update({
    "302a": [("freeze", 0)], "302b": [("sea", 0)], "302ba": [("slap", .1)],
    "302d": [("shrink", 0)], "302e": [("lid", 2.4)], "303a": [("skid", 0)],
    "303b": [("spark", .5)], "303c": [("army", 0)], "303e": [("thread", 0)],
    "303f": [("melt", 0)], "303g": [("sea", 0)], "304a": [("phase", 1)],
    "304c": [("split", .5)], "304d": [("lid", 0)], "304e": [("thread", .5)],
    "305a": [("skid", 0)], "305b": [("tap", .2)], "305c": [("army", 0)],
    "305f": [("bubble", 0)], "306c": [("slap", 1.1)], "306ca": [("lock", .1)], "306da": [("lid", 0)],
    "306e": [("army", .2)], "306f": [("onebreath", 0)],
    "306g": [("reply", 1.4), ("reply", 2.1)], "307b": [("tap", 0)],
    "307c": [("phase", 0)], "307ca": [("slap", .6)], "308aa": [("grow", 0)], "308b": [("clang", 1)],
    "308ba": [("pour", 0)], "308bb": [("split", 0)], "308ca": [("thread", 0)],
    "308c": [("tap", 0)], "308d": [("wind", .1)], "308e": [("pour", 0), ("flash", 1.5)],
    "308ea": [("split", 0)], "308eb": [("phase", 0)], "308h": [("sea", 0)], "309b": [("slap", .3)], "309c": [("lid", 2.3)],
    "309d": [("sea", 0)], "310a": [("gulls", 0)], "310d": [("gulls", .8)],
    "311a": [("tap", 1)], "311c": [("lock", 0)], "311e": [("spark", .5)],
})
new = {"reply": (1.6, "Exactly two distinct hollow knuckle knocks on a cardboard lid, separated by half a second of silence, close dry sound")}
FX = {name: (first | second | new)[name] for cues in AT.values() for name, _ in cues}
MUSIC = [
    ("three_title", "300a", "300a", "Original comic detective title sting, bass clarinet, accordion, one brass hit"),
    ("three_cold", "301d", "302e", "Original winter seaside suspense, ticking woodblocks and muted low brass, suddenly urgent"),
    ("three_relay", "303a", "303g", "Original mechanical relay, pizzicato double bass passing an unfinished phrase to bassoon, rising worry"),
    ("three_home", "304a", "304e", "Original warm intimate duet, cello and accordion gently converge on one sustained note"),
    ("three_left", "305a", "305f", "Original lopsided brisk tiptoe march for two clarinets and brushed snare, dry wit"),
    ("three_finger", "307a", "307d", "Original tense pulse, low bowed strings, one high glassy note emerges from near silence"),
    ("three_lunch", "308c", "309c", "Original comic rescue, clumsy tuba, running plucked strings, quick accordion flourish"),
    ("three_tea", "310a", "310d", "Original gentle acoustic guitar and accordion trading short phrases, restful winter sunrise"),
    ("three_end", "310z", "310z", "Original closing fanfare, bass clarinet, accordion and brass with decisive final hit"),
]
