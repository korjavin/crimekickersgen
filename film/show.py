#!/usr/bin/env python3
"""agterm-ask page with pictures and clips: [[img:/abs/path]] [[vid:/abs/path.mp4]] (silent loop), [[film:/abs/path.mp4]] (with sound, started by hand) or [[aud:/abs/path.mp3]] in any spec text becomes the picture or clip. Same args and output as ask.py."""
import base64, fcntl, re, subprocess, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/agterm-ask"))
import ask


def embed(m):
    if m[1] == "aud":
        return f'<audio controls src="data:audio/mpeg;base64,{base64.b64encode(Path(m[2]).read_bytes()).decode()}" style="display:block;width:100%;margin:8px 0"></audio>'
    if m[1] == "film":
        return f'<video controls preload="auto" src="data:video/mp4;base64,{base64.b64encode(Path(m[2]).read_bytes()).decode()}" style="display:block;width:100%;margin:8px 0;border-radius:6px"></video>'
    if m[1] == "vid":
        return f'<video controls loop autoplay muted src="data:video/mp4;base64,{base64.b64encode(Path(m[2]).read_bytes()).decode()}" style="display:block;width:100%;margin:8px 0;border-radius:6px"></video>'
    jpg = subprocess.run(["magick", m[2], "-resize", "1600x1600>", "-quality", "88", "jpg:-"], check=True, capture_output=True).stdout
    return f'<img src="data:image/jpeg;base64,{base64.b64encode(jpg).decode()}" style="display:block;width:100%;margin:8px 0;border-radius:6px">'


render = ask.render
ask.render = lambda spec: re.sub(r"\[\[(img|vid|film|aud):(.+?)\]\]", embed, render(spec))
lock = open(Path(tempfile.gettempdir()) / "film-show.lock", "w")
fcntl.flock(lock, fcntl.LOCK_EX)                     # one page at a time: the next one waits for the answer
ask.main()
