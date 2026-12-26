#!/usr/bin/env python3
"""Parts of a scene into one clip with one sound track: join.py <out.mp4> <frames dir> <frames dir> ...
Each dir holds f_0001.png... and sound.json (see mix.py). A sound may run on over the next part; the same music at the start of neighbouring parts plays on, it does not start again."""
import json, os, subprocess, sys, tempfile
from pathlib import Path

out, *parts = sys.argv[1:]
with tempfile.TemporaryDirectory() as tmp:
    done, sounds, music = 0, [], None
    for part in map(Path, parts):
        plan = json.loads((part / "sound.json").read_text())
        for f in range(1, plan["frames"] + 1):
            src = (part / f"f_{f:04d}.png").resolve()
            if not src.exists():
                sys.exit(f"missing {src}")
            os.symlink(src, f"{tmp}/f_{done + f:04d}.png")
        here = next((n for n, *_ in plan["sounds"] if "/music/" in n), None)
        for n, f, *loud in plan["sounds"]:
            if n == here and here != music:
                for old in sounds:                          # the music before ends where the new one begins
                    if "/music/" in old[0] and len(old) == 3:
                        old.append(done + f)
            if n != here or here != music:
                # Both endpoints in sound.json are local to the part.
                if len(loud) == 2:
                    loud[1] += done
                sounds.append([n, done + f, *loud])
        music, done = here or music, done + plan["frames"]
    Path(tmp, "sound.json").write_text(json.dumps({"frames": done, "sounds": sounds}))
    subprocess.run([sys.executable, str(Path(__file__).parent / "mix.py"), tmp, out], check=True)
