"""Part Eight retakes. Run assets once before building the second cut."""

from concurrent.futures import ThreadPoolExecutor

from eight import out, tool, voices

new = out.parent / "revisions"
new.mkdir(exist_ok=True)
panels = ["sheet0", "sheet2", "sheet3", "p11", "p12", "p13", "p30"]


def repair(k):
    path = new / f"{k}.png"
    if path.exists():
        return
    prompt = path.with_suffix(".txt")
    extra = {
        "p30": "In bottom left remove the large orange-hatted man entirely. He is tiny inside the pocket of the purple-hatted thief. Bottom right show him tiny on the palm as in reference.",
        "p11": "Top and bottom right panels feature the inventor as before. In bottom left just the thief carries a cake with the tiny orange hat partner in HIS pocket. The inventor does not have anybody in his pocket.",
        "p13": "In top right show just the inventor smiling across the board at an empty chair. Bottom left show the purple-hatted burglar carrying a red chair to a cake in a side room.",
    }.get(k, "")
    prompt.write_text(
        """Revise this original 2x2 storyboard sheet. Keep exactly four equal panels in the same positions and edges. Keep the staging, props, lighting, dark outlines and 3D cartoon style. Change ONLY the design of the adult burglar in purple beanie and sunglasses in every panel where he appears. Make him unmistakable: round smooth clean-shaven cheeks, VERY SHORT ROUND BUTTON NOSE, broad wide flat jaw, two large front teeth, black wraparound sunglasses, no beard at all, no moustache, no pointed chin. Give him a black and grey horizontally striped pullover. Keep purple knit hat. Do not change the angular inventor with goatee and brass goggles, the orange hat man or the watchmaker if present. No captions. """
        + extra
    )
    tool(
        "picture",
        path,
        "16:9",
        prompt,
        out / f"{k}.png",
        *([new / "sheet0.png"] if k != "sheet0" else []),
    )


def lines():
    for k, speaker, words in [
        (
            "explain",
            "N",
            "The man in America gave the robot orders by radio. Roti blocked the signal. Now the robot couldn't hear him.",
        ),
        (
            "rescue8",
            "N",
            "The scout was safe on the tram. But Pho-boman was freezing outside. The scout went back for him. He lifted his friend aboard, and the doors shut between them.",
        ),
        ("why8", "D", "Why you, Pho-boman?"),
        ("radio", "C", "Or you could just turn the little knob on the side."),
        ("watch", "D", "Watch."),
        ("mic", "C", "Hello? I've lost the picture. Can you still hear me?"),
        ("tapcam", "N", "A spider caught Pho-boman on camera."),
    ]:
        tool("voice", voices[speaker], words, new / f"{k}.mp3")


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        speech = pool.submit(lines)
        repair("sheet0")
        list(pool.map(repair, panels[1:]))
        speech.result()


def revision(rows):
    """Use original voice keys after insertions. Let the audience hear radio loss first."""
    for k, d, v, t, path in rows:

        def line(key, speaker, seconds, k=k):
            return (k, seconds, speaker, "", new / f"{key}.mp3")

        if k == "rescue":
            yield line("rescue8", "N", 12)
        elif k == "293":
            yield line("why8", "D", 3)
        elif k == "201":
            yield (k, 1.35, "!", t, path)
        elif k == "202":
            yield (k, 0.92, "", "", path)
        elif k == "221":
            yield line("radio", "C", 2.2)
        elif k == "222":
            yield line("watch", "D", 0.9)
        elif k == "230":
            yield (k, 1.6, "", "", path)
            yield ("operator", 3.65, "N", "", new / "explain.mp3")
        elif k in ("231", "232"):
            continue
        elif k == "233":
            yield (k, 3.55, "", "", path)
        elif k == "240" and v == "C" and t.startswith("Hello"):
            yield line("mic", "C", 3.4)
        elif k == "taps":
            yield ("climb", 1.8, "N", "", new / "tapcam.mp3")
            yield (k, 3, "", "", path)
        else:
            yield k, d, v, t, path
