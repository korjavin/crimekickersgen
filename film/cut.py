#!/usr/bin/env python3
"""Editing in FilmCraft: cut.py <timeline.json> <out.mp4>. Also leaves out.fcproj, which opens in FilmCraft for changes by hand.
timeline.json: {"name", "size": [w, h], "picture": [[clip, first frame, frames], ...], "sound": {"Voices": {"type": "dialogue|music|sfx|ambience",
"db": track volume, "clips": [[file, first frame, frames or null], ...]}, ...}}; 24 frames a second; paths are absolute.
For a cuts-only board, use a .wav output for the mix and keep the same editable project.
Dialogue is brought to one loudness, and music goes down under dialogue. A new cut replaces the project: save changes made by hand under another name."""
import json, subprocess, sys, tempfile
from pathlib import Path


def run(project, commands, new=False):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl") as f:
        f.write("".join(json.dumps({"id": i, "params": p}) + "\n" for i, p in commands))
        f.flush()
        where = ["--save-as", project] if new else ["--project", project, "--save"]
        r = subprocess.run(["filmcraft-cli", "--compact", *map(str, where), "run", f.name], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout[-600:] + r.stderr[-600:])
    return [json.loads(x)["result"] for x in r.stdout.splitlines()]


def main():
    plan, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
    project = out.with_suffix(".fcproj")
    files = list(dict.fromkeys([c[0] for c in plan["picture"]] + [c[0] for t in plan["sound"].values() for c in t["clips"]]))
    lost = [f for f in files if not Path(f).exists()]
    if lost:
        sys.exit(f"missing: {lost[:5]}")
    project.unlink(missing_ok=True)
    w, h = plan["size"]
    made = run(project, [("file.newSequence", dict(name=plan["name"], width=w, height=h, fps=24, video=1, audio=len(plan["sound"]))), ("file.import", dict(paths=files))], new=True)
    if made[1]["errors"] or len(made[1]["items"]) != len(files):
        sys.exit(str(made[1])[:600])
    item = dict(zip(files, made[1]["items"]))
    todo = [("timeline.place", dict(item=item[f], track="V1", frame=a, duration=dict(frame=n), audio=False)) for f, a, n in plan["picture"]]
    owner = [None] * len(todo)
    for i, (name, t) in enumerate(plan["sound"].items(), 1):
        for f, a, n in t["clips"]:
            todo.append(("timeline.place", dict(item=item[f], audioTrack=f"A{i}", frame=a, video=False, **({"duration": dict(frame=n)} if n else {}))))
            owner.append(name)
    placed = run(project, todo)
    clips = lambda r: r.get("clips") or [r["clip"]]
    todo, music = [], []
    for i, (name, t) in enumerate(plan["sound"].items(), 1):
        ids = [c for r, o in zip(placed, owner) if o == name for c in clips(r)]
        todo.append(("timeline.setTrack", dict(track=f"A{i}", name=name, volumeDb=t.get("db", 0))))
        if ids:
            todo.append(("essentialSound.setType", dict(clips=ids, type=t["type"])))
            if t["type"] in ("dialogue", "music"):
                todo.append(("essentialSound.autoMatch", dict(clips=ids)))
            if t["type"] == "music":
                music += ids
    if music:
        todo.append(("essentialSound.generateDucking", dict(clips=music)))
    run(project, todo)
    r = subprocess.run(["filmcraft-cli", "--compact", "--project", str(project), "export", str(out), "--format", "wav" if out.suffix.lower()==".wav" else "h264"], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout[-600:] + r.stderr[-600:])
    print(out)


main()
