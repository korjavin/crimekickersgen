"""Build the Part Seven animatic and self-contained agterm review page."""

from pathlib import Path

from seven import ThreadPoolExecutor, joke, out, root, rows, sp, sys

master = next((root.parent / "out/film6/scout-film").glob("Crime*.mp4"))


def ff(*args):
    sp.run(["ffmpeg", "-loglevel", "error", "-y", *map(str, args)], check=True)


def duration(p):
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
                p,
            ]
        )
    )


def speech(k):
    return root / "sound/board/scout_report.mp3" if k == "no" else out / (k + ".mp3")


def picture(item):
    (k, _, desc, _, _, _), n = item
    dest = out / f"{k}-{n}.mp4"
    still = out / f"{k}.png"
    if k == "more":
        still = out / "line.png"
    if k == "portrait":
        still = out / "son.png"
    if k == "go":
        still = out / "lamp.png"
    src = master if desc.startswith("@") and k != "go" else still
    if dest.exists() and dest.stat().st_mtime > max(
        src.stat().st_mtime, Path(__file__).stat().st_mtime
    ):
        return dest
    if desc == "@title":
        sp.run(
            [
                "magick",
                "-size",
                "960x540",
                "xc:#111927",
                "-fill",
                "#ffd384",
                "-font",
                "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                "-pointsize",
                "58",
                "-gravity",
                "center",
                "-annotate",
                "+0-30",
                "CRIME KICKERS",
                "-fill",
                "white",
                "-pointsize",
                "22",
                "-annotate",
                "+0+40",
                "PART SEVEN     /     STORYBOARD",
                still,
            ],
            check=True,
        )
        src = still
    if src == master:
        args = ["-ss", desc[1:], "-i", master]
        vf = "scale=960:540,setsar=1" + (
            ",hue=s=0" if k in ("orders", "chance", "two") else ""
        )
    else:
        args = ["-i", src]
        push = 0 if k in ("credits", "bowls") else 0.055
        vf = f"scale=2880:1620:force_original_aspect_ratio=increase,crop=2880:1620,zoompan=z=1+{push}*on/{n}:x=iw/2-iw/zoom/2:y=ih/2-ih/zoom/2:d={n}:s=960x540:fps=24,setsar=1"
    if k == "exit":
        vf += ",hflip"
    if k == "dad":
        vf += ",trim=duration=1.25,tpad=stop_mode=clone:stop_duration=4"
    if k in ("go", "occupied", "no", "lid", "boot", "new"):
        x, y, z = {
            "go": (0.54, 0.31, 1.58),
            "occupied": (0.50, 0.29, 1.65),
            "no": (0.48, 0.46, 1.45),
            "lid": (0.53, 0.235, 2.1),
            "boot": (0.54, 0.65, 1.4),
            "new": (0.5, 0.2, 2.7),
        }[k]
        vf = f"scale=2880:1620:force_original_aspect_ratio=increase,crop=2880:1620,zoompan=z={z}+0.025*on/{n}:x=iw*{x}-iw/zoom/2:y=ih*{y}-ih/zoom/2:d={n}:s=960x540:fps=24,setsar=1"
    tmp = dest.with_suffix(".part.mp4")
    ff(
        *args,
        "-an",
        "-vf",
        vf,
        "-frames:v",
        n,
        "-r",
        24,
        "-c:v",
        "libx264",
        "-threads",
        3,
        "-preset",
        "veryfast",
        "-crf",
        22,
        "-pix_fmt",
        "yuv420p",
        tmp,
    )
    tmp.replace(dest)
    return dest


def build(seq, name):
    t = 0
    cuts = {}
    items = []
    inputs = []
    filters = []
    lines = []
    dialogue = []

    def add(path, at, gain=1, start=0, length=None, fade=0):
        i = len(filters)
        inputs.extend(["-ss", start, "-i", path])
        chain = "aresample=48000,aformat=channel_layouts=stereo"
        if length:
            chain += f",atrim=duration={length},asetpts=PTS-STARTPTS"
        if fade:
            for a, b in dialogue:
                if a < at + length and b > at:
                    chain += f",volume=0.56:enable='between(t,{a - at},{b - at})'"
            chain += f",afade=t=out:st={length - fade}:d={fade}"
        filters.append(
            f"[{i}:a]{chain},volume={gain},adelay={round(at * 1000)}:all=1[a{i}]"
        )

    for row in seq:
        k, _, _, d, v, line = row
        cuts[k] = t / 24
        n = round(d * 24)
        if k == "last":
            add(master, t / 24, 1, 336.25, d)
        if v:
            p = speech(k)
            n = max(n, round((duration(p) + 0.68) * 24))
            add(p, t / 24 + 0.32)
            dialogue.append((t / 24 + 0.2, t / 24 + 0.55 + duration(p)))
            lines.append(f"{t // 1440}:{t // 24 % 60:02}  {line}")
        items.append((row, n))
        t += n
    with ThreadPoolExecutor(3) as pool:
        parts = list(pool.map(picture, items))
    playlist = out / (name + ".list")
    playlist.write_text("".join(f"file '{p.name}'\n" for p in parts))
    for music, a, b, g in [
        ("order", "orders", "invite", 0.16),
        ("friends", "invite", "occupied", 0.2),
        ("chase", "snow", "wave", 0.17),
        ("empty", "chip", "return", 0.21),
        ("order", "return", "more", 0.2),
    ]:
        if a in cuts:
            end = cuts.get(b, t / 24)
            add(out / (music + ".mp3"), cuts[a], g, 0, end - cuts[a], 1)
    for k, s, offset, g in [
        ("go", "pigeon", -0.45, 0.58),
        ("dust", "skitter", 0, 0.6),
        ("snow", "wind", 0, 0.48),
        ("swarm", "skitter", 0, 0.6),
        ("gaps", "tram", 0, 0.55),
        ("wave", "wind", 0, 0.5),
        ("closed", "shut", 0, 0.7),
        ("legs", "skitter", 0, 0.42),
        ("one", "bowl", 0.35, 0.8),
        ("bowls", "bowl", 0.45, 0.8),
    ]:
        if k in cuts:
            add(out / (s + ".mp3"), cuts[k] + offset, g)
    if "plane" in cuts:
        add(out / "wind.mp3", cuts["cross"], 0.22)
    if "safe" in cuts:
        add(out / "wind.mp3", cuts["safe"], 0.19)
    if "new" in cuts:
        add(root / "sound/fx/blip.mp3", cuts["on"], 0.32)
        add(out / "skitter.mp3", cuts["return"], 0.32)
        add(out / "wind.mp3", cuts["away"], 0.18, 0, 4, 0.9)
    for k in ("tap", "again"):
        if k in cuts:
            for dt in (0.3, 1, 1.7):
                add(out / "knock.mp3", cuts[k] + dt, 0.8, 0, 0.62)
    mix = (
        "".join(f"[a{i}]" for i in range(len(filters)))
        + f"amix=inputs={len(filters)}:normalize=0,alimiter=limit=0.93:latency=1,apad[m]"
    )
    movie = out / (name + ".mp4")
    ff(
        *inputs,
        "-f",
        "concat",
        "-safe",
        0,
        "-i",
        playlist,
        "-filter_complex",
        ";".join(filters + [mix]),
        "-map",
        f"{len(filters)}:v",
        "-map",
        "[m]",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "144k",
        "-t",
        t / 24,
        "-movflags",
        "+faststart",
        movie,
    )
    print(movie, duration(movie), cuts, flush=True)
    if name.startswith("seven"):
        chapters = {
            "last": "Приказ",
            "plane": "Перелёт",
            "invite": "Ужин",
            "lamp": "Голубь",
            "snow": "Охота",
            "board": "Трамвай",
            "wave": "Выбор",
            "tap": "Стекло",
            "one": "Кафе",
            "return": "После титров",
        }
        buttons = "".join(
            f'<button data-at="{cuts[k]}">{title}</button>'
            for k, title in chapters.items()
        )
        page = Path(__file__).with_name("seven_review.html").read_text()
        (out / (name + ".html")).write_text(
            page.replace("CHAPTER_BUTTONS", buttons).replace("seven.mp4", movie.name)
        )
        (out / ("timing.txt" if name == "seven" else name + ".txt")).write_text(
            "".join(f"{v:.3f} {k}\n" for k, v in cuts.items())
        )
        return
    buttons = (
        '<button data-at="0">Приглашение</button><button data-at="16">Голубь</button>'
    )
    page = Path(__file__).with_name("seven_review.html").read_text()
    (out / (name + ".html")).write_text(
        page.replace("CHAPTER_BUTTONS", buttons).replace("seven.mp4", movie.name)
    )


if __name__ == "__main__":
    build(joke, "invitation") if "preview" in sys.argv else build(rows, "seven")
