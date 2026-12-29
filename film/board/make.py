#!/usr/bin/env python3
"""Storyboard film: make.py [two | three | four | five | six] [shot id ...]. Draws missing pictures, records missing lines, writes out/film[N]/board.mp4. The film name selects the matching audio and shots modules. No ids: everything.
A changed description redraws only its own picture; pictures that use it as a reference stay."""
import importlib, json, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

FOLDER = {"two": "film2", "three": "film3", "four": "film4", "five": "film5", "six": "film6"}.get("".join(sys.argv[1:2]), "film")
WORD = "" if FOLDER == "film" else "_" + sys.argv.pop(1)
audio, shots = importlib.import_module("audio" + WORD), importlib.import_module("shots" + WORD)
AT, END, FX, MUSIC, MADE = audio.AT, audio.END, audio.FX, audio.MUSIC, getattr(audio, "MADE", {})        # MADE: sounds that a script made, name -> seconds
SHOTS, STYLE, WHO, NARRATOR = shots.SHOTS, shots.STYLE, shots.WHO, shots.N

HERE = Path(__file__).resolve().parent
FILM, PICS, OUT = HERE.parent, HERE / "pics", HERE.parent.parent / "out" / FOLDER / "board"
PICS.mkdir(exist_ok=True), OUT.mkdir(parents=True, exist_ok=True)
IDS = [s[0] for s in SHOTS]
assert len(set(IDS)) == len(IDS)
GAP, TAIL = .35, .6                      # seconds of silence between two lines and after the last


def run(*cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(map(str, cmd))[:200]}\n{r.stdout[-300:]}{r.stderr[-600:]}")
    return r.stdout


def draw(shot):
    name, refs, text = shot[0], shot[1].split(), shot[2]
    for r in refs:
        assert r in WHO or (IDS.index(r) < IDS.index(name) if r in IDS else (PICS / (r + ".png")).exists()), (name, r)
    if not text and not refs:                                # a card: a moving picture made by a script
        run("ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", PICS / (name + ".mp4"), "-frames:v", 1, PICS / (name + ".png"))
        return
    if not text:                                             # the reference itself, full screen
        shutil.copy(FILM / WHO[refs[0]][0], PICS / (name + ".png"))
        return
    pic, note = PICS / (name + ".png"), PICS / (name + ".txt")
    who = [r for r in refs if r in WHO]
    prompt = STYLE + text + "".join(f" {WHO[r][1]}." for r in who)
    if len(who) < len(refs):
        prompt += " The last reference picture shows the same place: keep its walls, furniture and light."
    if pic.exists() and note.exists() and note.read_text() == prompt:
        return
    note.write_text(prompt)
    try:
        run(sys.executable, FILM / "picture.py", pic, "16:9", note, *[FILM / WHO[r][0] if r in WHO else PICS / (r + ".png") for r in refs])
    except RuntimeError as e:
        note.unlink()
        return f"{name}: {str(e)[-300:]}"


def seconds(f):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f))


def sound(shot):
    """Records the lines of a shot. Returns its length in frames and [(voice, file, frame)]."""
    name, lines, least = shot[0], shot[3], shot[4]
    said, t = [], getattr(shots, "SPEECH_DELAY", {}).get(name, .4)
    for n, (voice, text) in enumerate(lines):
        f = FILM / f"sound/board/{name}_{n}.mp3"
        run(sys.executable, FILM / "voice.py", voice, text, f)
        said.append((voice, str(f), round(t * 24)))
        t += seconds(f) + GAP
    return round(max(least, t - GAP + TAIL if lines else 0) * 24), said


def clip(i, name, frames):
    """The picture of a shot with a slow push in or out."""
    pic, out = PICS / (name + ".png"), OUT / (name + ".mp4")
    if not out.exists() or out.stat().st_mtime < pic.stat().st_mtime or round(seconds(out) * 24) != frames:
        zoom = f"1+.06*on/{frames}" if i % 2 else f"1.06-.06*on/{frames}"
        if (card := pic.with_suffix(".mp4")).exists():
            run("ffmpeg", "-v", "error", "-y", "-i", card, "-vf", "scale=1280:720,tpad=stop=-1:stop_mode=clone,format=yuv420p", "-frames:v", frames, "-c:v", "libx264", "-crf", "18", out)
            return str(out)
        run("ffmpeg", "-v", "error", "-y", "-i", pic, "-vf", f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,zoompan=z='{zoom}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s=1280x720:fps=24,format=yuv420p",
            "-frames:v", frames, "-c:v", "libx264", "-crf", "18", out)
    return str(out)


want = [s for s in SHOTS if not sys.argv[1:] or s[0] in sys.argv[1:]]
level = {}
for s in SHOTS:
    level[s[0]] = 1 + max([level.get(r, -1) for r in s[1].split() if r not in WHO], default=-1)
bad = []
for n in range(max(level.values()) + 1):                       # a place first, then the shots that refer to it
    with ThreadPoolExecutor(8) as pool:
        bad += [e for e in pool.map(draw, [s for s in want if level[s[0]] == n]) if e]
if bad:
    sys.exit("\n".join(bad))
if len(want) == len(SHOTS):
    with ThreadPoolExecutor(4) as pool:                         # ElevenLabs allows only a few requests at once
        list(pool.map(lambda x: run(sys.executable, FILM / "sfx.py", FILM / f"sound/board/fx/{x[0]}.mp3", *x[1]), FX.items()))
        heard = dict(zip(IDS, pool.map(sound, SHOTS)))
    start, t = {}, 0
    for i in IDS:
        start[i] = t
        t += heard[i][0]
    after = lambda i: start[i] + heard[i][0]
    tune = lambda m: (FILM / f"sound/board/music/{m[0]}.mp3", after(m[2]) - start[m[1]])
    with ThreadPoolExecutor(2) as pool:                         # the plan allows two pieces of music at once
        list(pool.map(lambda m: run(sys.executable, FILM / "music.py", tune(m)[0], max(10, tune(m)[1] / 24 + 1), m[3] + END), MUSIC))
    with ThreadPoolExecutor(3) as pool:
        clips = list(pool.map(clip, range(len(IDS)), IDS, [heard[i][0] for i in IDS]))
    lines = [(v, f, start[i] + at, None) for i in IDS for v, f, at in heard[i][1]]
    plan = {"name": "Storyboard", "size": [1280, 720], "picture": [[c, start[i], heard[i][0]] for c, i in zip(clips, IDS)], "sound": {
        "Narrator": {"type": "dialogue", "clips": [x[1:] for x in lines if x[0] == NARRATOR]},
        "Voices": {"type": "dialogue", "clips": [x[1:] for x in lines if x[0] != NARRATOR]},
        "Effects 1": {"type": "sfx", "db": -8, "clips": []}, "Effects 2": {"type": "sfx", "db": -8, "clips": []},
        "Music": {"type": "music", "db": 0, "clips": [[str(tune(m)[0]), start[m[1]], tune(m)[1]] for m in MUSIC]}}}
    if hasattr(audio, "INTRO"):
        plan["sound"]["Invitation"] = {"type": "sfx", "clips": [[str(OUT.parent / audio.INTRO), 0, heard[IDS[0]][0]]]}
    free = {"Effects 1": 0, "Effects 2": 0}
    for i in IDS:
        for name, at in AT.get(i, []):
            track = min(free, key=free.get)
            a = max(start[i] + round(at * 24), free[track])        # sounds on one track must not cut each other
            plan["sound"][track]["clips"].append([str(FILM / f"sound/board/fx/{name}.mp3"), a, None])
            free[track] = a + round((MADE.get(name) or FX[name][0]) * 24) + 2
    (OUT / "timeline.json").write_text(json.dumps(plan))
    run(sys.executable, FILM / "cut.py", OUT / "timeline.json", OUT.with_suffix(".mp4"))
    print(f"{len(SHOTS)} shots, {t / 24 / 60:.1f} min")
