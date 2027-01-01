"""Original stems for the animatic via the project's ElevenLabs tools."""

from seven import ThreadPoolExecutor, out, root, sp, sys

stems = [
    (
        "music",
        "order",
        38,
        "Wry family detective drama, dark muted trombone and pizzicato bass in a slow mechanical march, little ticking percussion and bass clarinet, flight across the Atlantic, suspenseful tiny scuttling figures, original instrumental.",
    ),
    (
        "music",
        "friends",
        34,
        "Playful warm and slightly awkward dinner invitation, small acoustic jazz quartet, gentle soft upright bass and pizzicato viola, short answering phrases on clarinet. A tiny comic pause then a sweet close.",
    ),
    (
        "music",
        "chase",
        54,
        "Children’s detective film chase. Dry ticking wood blocks, close pizzicato strings, staccato low reeds, quiet rising suspense. Gradually slow and thin into trembling sustained strings as everything freezes.",
    ),
    (
        "music",
        "empty",
        45,
        "Very intimate quiet elegy for a lost friend. Spare felt piano notes with long spaces, warm solo cello responding, restrained chamber music, no percussion or big climax. Unresolved last chord.",
    ),
    (
        "sfx",
        "pigeon",
        2,
        "Single pigeon coos and rustles wings close up, dry, no music",
    ),
    (
        "sfx",
        "skitter",
        4,
        "Tiny metal spider legs like hundreds of clockwork gears skittering on cold stone, no music",
    ),
    (
        "sfx",
        "tram",
        4,
        "Old European electric streetcar approaching, single bell, brakes squeak, stops, no music",
    ),
    (
        "sfx",
        "shut",
        3,
        "Tram double doors slide shut with a sharp rubber clunk then electric motor whines, no music",
    ),
    (
        "sfx",
        "bowl",
        2,
        "One ceramic soup bowl gently placed on wooden tabletop in quiet cafe, no music",
    ),
    (
        "sfx",
        "wind",
        6,
        "Soft gust of winter wind whistling in empty snowy street, no music",
    ),
    (
        "sfx",
        "knock",
        1,
        "One single sharp fingernail tap on window glass, very close, no other sounds",
    ),
]


def make(item):
    tool, k, d, desc = item
    sp.run(
        [sys.executable, root / (tool + ".py"), out / (k + ".mp3"), str(d), desc],
        check=True,
    )


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(make, stems))
