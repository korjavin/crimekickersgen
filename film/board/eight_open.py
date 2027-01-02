"""Part Eight opening sound board. Run python3 board/eight_open.py assets then mix."""

import subprocess as sp
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

root = Path(__file__).resolve().parents[1]
out = root.parent / "out/film8/board"
out.mkdir(parents=True, exist_ok=True)
style = """An original children's detective cartoon, cinematic 3D toon cel shading, clean dark outlines, midnight blue shadows and warm brass lights. Widescreen storyboard sheet of FOUR EQUAL rectangular 16:9 panels in a precise 2 by 2 grid. Panels meet exactly at canvas center without gutters, no text, no numbers, no lettering. """
shop = """Night, small Budapest watch shop, dark teal floor. The two adult burglars wear black sweaters, black sunglasses. Big is very broad, orange beanie. Slim wears purple beanie and holds a retro turquoise raygun with two inward gold arrows. """
lab = """Roti, a devilishly clever middle-aged inventor with angular face, black swept hair curled up at both temples like horns, pointed black goatee, plum high collar suit, brass goggles on forehead. Teal vaulted workshop full of brass coils, desk monitor, warm lamps, small round chess table set with two plates and two empty red chairs. """
sheets = [
    shop
    + """Top left: Big embraces a huge brass safe with both arms, Slim left aims raygun at safe. Top right: brilliant cyan shrinking beam strikes safe as Big pulls hands away. Bottom left: Big crouches hugging empty air with a ludicrously tiny brass safe between his boots. Bottom right: close up Big lifts his sunglasses in embarrassment.""",
    lab
    + """Top left: Roti watches CCTV feed of the two burglars on desktop monitor, a half-assembled copy of their ray gun sits on his desk. Top right: Roti checking pocket watch impatiently by chess table, second chair prominent. Bottom left: close on his irritated face speaking into microphone. Bottom right: silent wide view from behind Roti looking at empty red chair and chessboard, lonely.""",
    shop
    + """Top left: elderly watchmaker in striped pajamas and bathrobe opens lit back door, startling the two thieves. Top right: floor level extreme closeup, brown slipper pins matchbox sized brass safe. Bottom left: Slim aims raygun from left towards old watchmaker bending down, Big stands immediately behind watchmaker on right. Bottom right: watchmaker has ducked, brilliant cyan beam hits Big's sweater, comically surprised expression on Big.""",
    shop
    + """Big has now shrunk to mouse size. Top left: ground level beside a matchbox sized brass safe, tiny Big in orange hat looks delighted, giant brown slipper behind. Top right: huge open hand of Slim scoops up tiny Big and tiny safe together. Bottom left: tiny Big poking out of Slim's chest pocket next to tiny safe. Bottom right: long shot Slim running through door into snowy Budapest street as elderly watchmaker in striped robe watches.""",
]
# sheet, quadrant, hold, key, speaker, text
beats = [
    (0, 0, 1.65, "hands", "Charlie", "Hands off!"),
    (0, 1, 0.65, "flash", "", ""),
    (0, 2, 2.7, "find", "Brian", "How am I supposed to find it now?"),
    (0, 3, 2.5, "glasses", "Charlie", "Take your sunglasses off."),
    (
        1,
        0,
        2.65,
        "who",
        "EOJFUKycSxq73dLDpesB",
        "Roti was still waiting for his guests.",
    ),
    (
        1,
        1,
        4.6,
        "eight",
        "Daniel",
        "You promised you'd be back by eight. I've set up the chessboard.",
    ),
    (2, 0, 2.3, "door", "", ""),
    (2, 1, 2.1, "boss", "Charlie", "Boss, what about him?"),
    (1, 2, 2.5, "shrink", "Daniel", "Shrink him too."),
    (2, 2, 1.6, "duck", "", ""),
    (2, 3, 0.75, "hit", "", ""),
    (3, 0, 2.6, "tiny", "Brian", "I can see the safe now!"),
    (3, 1, 1.5, "scoop", "", ""),
    (3, 2, 1.2, "pocket", "", ""),
    (3, 3, 1.45, "run", "", ""),
    (
        1,
        3,
        6,
        "years",
        "Daniel",
        "Twelve years learning how to shrink matter. They stole a watch.",
    ),
]


def tool(name, *args):
    sp.run([sys.executable, root / (name + ".py"), *args], check=True)


def sheet(i):
    path = out / f"sheet{i}.txt"
    img = path.with_suffix(".png")
    if img.exists():
        return
    path.write_text(style + sheets[i])
    tool("picture", img, "16:9", path, *([out / "sheet0.png"] if i else []))


def art():
    sheet(0)
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(sheet, [1, 2, 3]))


def speech():
    for _, _, _, key, v, line in beats:
        if v:
            tool("voice", v, line, out / f"{key}.mp3")


def fx():
    tool(
        "music",
        out / "heist.mp3",
        "44",
        "Original instrumental comic caper for children. Sneaky plucked double bass, playful muted brass and bassoon over a steady dry tick, turns tender and lonely on solo felt piano after 32 seconds. No vocals.",
    )
    tool(
        "sfx",
        out / "zap.mp3",
        "0.7",
        "Short single cartoon shrinking ray, bright electric zap with rapid descending pitch, dry.",
    )
    tool(
        "sfx",
        out / "bell.mp3",
        "1.6",
        "Door opens with a tiny brass shop bell jingle, dry.",
    )


if __name__ == "__main__" and sys.argv[1] == "assets":
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(fn) for fn in (art, speech, fx)]
        for job in jobs:
            job.result()


def duration(src):
    return float(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                src,
            ]
        )
    )


def mix(lab_sheet=None, art_dir=out):
    import math

    args = ["ffmpeg", "-v", "error", "-y"]
    filters = []
    video = []
    audio = []
    at = {}
    total = 0
    idx = 0
    for i, (sheet_id, q, hold, key, voice, line) in enumerate(beats):
        at[key] = total / 24
        clip = out / f"{key}.mp3"
        if key == "who" and lab_sheet:
            clip = out / "birthday.mp3"
        n = math.ceil(24 * max(hold, duration(clip) + 0.42 if voice else 0))
        args += [
            "-i",
            lab_sheet
            if sheet_id == 1 and lab_sheet
            else art_dir / f"sheet{sheet_id}.png",
        ]
        crop = f"crop=iw/2:ih/2:{q % 2}*iw/2:{q // 2}*ih/2"
        if key == "door":
            # Stay with the shopkeeper until the cut to the little safe.
            crop += ",crop=iw*0.52:ih*0.52:iw*0.48:ih*0.06"
        filters.append(
            f"[{idx}:v]{crop},scale=960:540:force_original_aspect_ratio=increase,crop=960:540,setsar=1,format=yuv420p,fps=24,tpad=stop_mode=clone:stop={n},trim=end_frame={n},setpts=PTS-STARTPTS[v{i}]"
        )
        video.append(f"[v{i}]")
        idx += 1
        fx = {"door": "bell", "flash": "zap", "hit": "zap"}.get(key)
        if voice or fx:
            args += ["-i", clip if voice else out / f"{fx}.mp3"]
            delay = round(total * 1000 / 24) + (120 if voice else 0)
            pitch = "asetrate=55000," if key == "tiny" else ""
            filters.append(
                f"[{idx}:a]{pitch}aresample=48000,volume={0.65 if key == 'who' else 1 if voice else 0.38},adelay={delay}:all=1[a{i}]"
            )
            audio.append(f"[a{i}]")
            idx += 1
        total += n
    length = total / 24
    print(at, length)
    args += ["-i", out / "heist.mp3"]
    filters.append(
        f"[{idx}:a]aresample=48000,volume=0.135,afade=t=out:st={at['years'] - 0.7}:d=1.2[bed]"
    )
    filters.append(
        "".join(audio)
        + f"[bed]amix=inputs={len(audio) + 1}:normalize=0,apad,atrim=duration={length},alimiter=limit=0.89:level=0[a]"
    )
    filters.append("".join(video) + f"concat=n={len(video)}:v=1:a=0[v]")
    sp.run(
        args
        + [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "17",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            art_dir / ("cold.mp4" if lab_sheet else "opening.mp4"),
        ],
        check=True,
    )
    if lab_sheet:
        return
    page = (root / "board/seven_review.html").read_text()
    buttons = "".join(
        f'<button data-at="{at[k]}">{title}</button>'
        for k, title in [
            ("hands", "Сейф"),
            ("who", "Ротти"),
            ("door", "Мастер"),
            ("tiny", "Напарник"),
        ]
    )
    page = (
        page.replace("07", "08")
        .replace("На двоих", "Настоящий друг")
        .replace("Звуковая раскадровка", "Начало · звуковая проба 1")
        .replace("seven.mp4", "opening.mp4")
        .replace("CHAPTER_BUTTONS", buttons)
        .replace(
            "Что изменить?",
            "Что изменить в начале? Если подходит, напишите «Одобрено».",
        )
    )
    (out / "opening.html").write_text(page)


if __name__ == "__main__" and sys.argv[1] == "mix":
    mix()
