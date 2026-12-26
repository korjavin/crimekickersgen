#!/usr/bin/env python3
"""Renders the whole film and joins it: film.py <work dir> <out dir> [two | three] [half] [scene ...]      e.g. film.py /tmp/work ../out/film half 03 05; with "two" film two
Goes on where it stopped: a part with all frames is not rendered again, nor a scene whose clip is newer than its parts' code. Frames of a full-size scene are deleted
once its clip is made (a scene takes gigabytes). When every scene has a clip, they are brought to equal loudness and joined to film.mp4 (film_half.mp4)."""
import json, os, re, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

FILM = Path(__file__).resolve().parent
GATE = threading.Lock()
LOUD, STEP = -18.0, 8.0                                                    # LUFS of every scene; the most a scene is turned up or down
SCENES = {                                                                # scene: its parts in order, each "file under scenes/ + arguments"
    "01": ["s01_tv {advert}", "s01"],
    "02": ["s02_front", "s02_kitchen", "s02_lab", "s02_split", "s02_after"],
    "03": ["s03_windman", "s03_primm", "s03_phoboman", "s03_home"],
    "04": ["s04_hatch", "s04_deal", "signal up", "signal far", "s04_robot"],
    "05": ["s05_street first", "s05_map first", "s05_store", "s05_corridor", "s05_street again", "s05_map again", "s05_robot"],
    "06": ["s06_roll", "s06_four", "s06_cheer"],
    "07": ["s07_dinner table", "signal touch", "s07_dinner door"],
    "08": ["s08_cafe flee", "s08_street", "s08_cafe back"],
    "09": ["s09_cafe", "s09_stairs"],
    "10": ["s10_machine", "s10_two"],
    "11": ["s11_edge"],
    "12": ["s12a_hall", "s12"],
    "13": ["s13_sticker"],
    "14": ["s14a_button", "s14a_wake", "s14a_panic", "s14a_four", "s14b_steam", "s14b_storm", "s14b_switch", "s14b_fall"],
    "15": ["s15_dad"],
    "16": ["s16_front"],
    "17": ["s17_dinner table", "s17_scrap", "s17_ocean", "s17_hall", "s17_dinner phone", "s17_card"],
}
TWO = {                                                                   # film two, in the same way; scenes join the list as they are built
    "200": ["s17_card title"],
    "201": ["s201_kitchen dumpling", "s201_kitchen phone"],
    "202": ["s202_news sea", "s202_news stripe", "s201_kitchen tv"],
    "203": ["s203_memory", "s201_kitchen hum"],
    "204": ["s204_queue", "s204_road road", "s204_road hatch"],
    "205": ["s204_tunnel", "s205_dark torch", "s205_dark sight", "s205_dark proud"],
    "206": ["s206_ladle"],
    "207": ["s207_breathes harder", "s207_breathes still"],
    "208": ["s208_boss box", "s208_boss robot"],
    "209": ["s209_walls box", "s209_walls lost"],
    "210": ["s210_hand ask", "s210_hand wall", "s210_hand out"],
    "211": ["s211_beach", "s211_notes corner", "s211_notes gate"],
    "212": ["s212_organ note", "s212_organ boil", "s212_organ play", "s212_organ spark", "s212_beach beach"],
    "213": ["s213_empty"],
    "214": ["s214_morning gulls", "s214_morning steps"],
    "215": ["s215_last", "s17_card end"],
}
THREE = {
    "300": ["s17_card title3"],
    "301": ["s301_tea"],
    "302": ["s302_tag"],
    "303": ["s303_relay tug", "s303_relay boat", "s303_relay shore"],
    "304": ["s304_merge"],
    "305": ["s305_four"],
    "306": ["s306_beret"],
    "307": ["s307_finger inside", "s307_finger outside"],
    "308": ["s308_soup box", "s308_soup memory", "s308_soup lunch", "s308_soup apart"],
    "309": ["s309_cup"],
    "310": ["s310_tea", "s17_card end3"],
    "311": ["s311_dragon hall", "s311_dragon shore"],
}
FILMS = {"two": TWO, "three": THREE}                                      # the word that names a film in every tool; without a word: film one


def chosen(words):
    """The scenes of the film that is named in the words of a command."""
    return next((FILMS[w] for w in words if w in FILMS), SCENES)


def frames(d):
    """True when the part in this folder is complete."""
    plan = d / "sound.json"
    return plan.exists() and all((d / f"f_{f:04d}.png").exists() for f in range(1, json.loads(plan.read_text())["frames"] + 1))


def gaps(d):
    """["40-61", ...]: the frames that are missing where most of a part is there; [] when all of it must be made."""
    if not (d / "sound.json").exists():
        return []
    stop = json.loads((d / "sound.json").read_text())["frames"]
    lost = [f for f in range(1, stop + 1) if not (d / f"f_{f:04d}.png").exists()]
    first, last = [f for f in lost if f - 1 not in lost], [f for f in lost if f + 1 not in lost]
    return [f"{a}-{b}" for a, b in zip(first, last)] if len(lost) < stop else []


def blender(script, d, args, half, want=()):
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "log.txt", "w") as log:
        with GATE:                                                         # never more than three on this computer, whoever started them
            while len(subprocess.run(["pgrep", "-f", "^/Applications/Blender.app/Contents/MacOS/Blender -b"], capture_output=True, text=True).stdout.split()) >= 3:
                time.sleep(3)
            run = subprocess.Popen(["blender", "-b", "--python-exit-code", "1", "--python", f"scenes/{script}.py", "--", str(d), *args, *(["half"] if half else []), *want],
                                   cwd=FILM, stdout=log, stderr=subprocess.STDOUT)
            time.sleep(3)
        return run.wait()


def part(job):
    scene, i, text, work, half = job
    d = work / scene / str(i)
    if frames(d):
        return None
    script, *args = text.replace("{advert}", str(work / "advert")).split()
    for run in gaps(d) or [None]:                                          # only what is missing: to make bad frames again, delete them
        code = blender(script, d, args, half, [run] if run else [])
    print(scene, text, "done" if code == 0 and frames(d) else f"FAILED ({code}), see {d}/log.txt", flush=True)
    return None if frames(d) else text


def loudness(clip):
    said = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(clip), "-af", "ebur128", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", said)[-1])


def main():
    work, out, *rest = sys.argv[1:]
    work, out, half, scenes = Path(work).resolve(), Path(out).resolve(), "half" in rest, chosen(rest)
    wanted = [a for a in rest if a != "half" and a not in FILMS] or list(scenes)
    name = lambda n: out / f"s{n}_{'half' if half else 'full'}.mp4"
    code = lambda n: max((FILM / "scenes" / (p.split()[0] + ".py")).stat().st_mtime for p in scenes[n])
    todo = [n for n in wanted if not (name(n).exists() and name(n).stat().st_mtime > code(n))]
    if "01" in todo:
        for who in ("cook", "robot"):                                      # the pictures on the television
            if not (work / "advert" / f"{who}.done").exists():
                if blender("s01_advert", work / "advert", [who], False):
                    sys.exit(f"advert {who} failed, see {work}/advert/log.txt")
                (work / "advert" / f"{who}.done").touch()
    out.mkdir(parents=True, exist_ok=True)
    bad = []
    with ThreadPoolExecutor(int(os.environ.get("JOBS", 3))) as pool:
        waiting = {n: [pool.submit(part, (n, i, p, work, half)) for i, p in enumerate(scenes[n], 1)] for n in todo}
        for n, parts in waiting.items():
            failed = [p for p in (x.result() for x in parts) if p]
            if failed:
                bad += failed
                continue
            subprocess.run([sys.executable, str(FILM / "join.py"), str(name(n)), *(str(work / n / str(i)) for i in range(1, len(parts) + 1))], check=True)
            print("scene", n, name(n), flush=True)
            if not half and "KEEP" not in os.environ:                       # KEEP=1: the frames stay, for corrections
                shutil.rmtree(work / n)
    if bad:
        sys.exit("not rendered: " + ", ".join(bad))
    clips = [name(n) for n in scenes]
    if not all(c.exists() for c in clips):
        return
    chain, cmd = [], ["ffmpeg", "-v", "error", "-y"]
    for i, c in enumerate(clips):
        gain = max(-STEP, min(STEP, LOUD - loudness(c)))
        print(c.name, f"{gain:+.1f} dB")
        cmd += ["-i", str(c)]
        chain.append(f"[{i}:a]volume={gain:.2f}dB[a{i}]")
    chain.append("".join(f"[{i}:v][a{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=1[v][m];"
                 "anoisesrc=color=brown:amplitude=.02:sample_rate=48000,lowpass=f=500[air];"      # the still air of a room: total silence sounds like a fault
                 "[m][air]amix=inputs=2:normalize=0:duration=first,alimiter=limit=.9:level=0[a]")
    film = out / ("film_half.mp4" if half else "film.mp4")
    subprocess.run(cmd + ["-filter_complex", ";".join(chain), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(film)], check=True)
    print(film)


if __name__ == "__main__":
    main()
