#!/usr/bin/env python3
"""agterm-ask page with pictures and clips: [[img:/abs/path]] [[vid:/abs/path.mp4]] (silent loop), [[film:/abs/path.mp4]] (with sound, started by hand) or [[aud:/abs/path.mp3]] in any spec text becomes the picture or clip. Same args and output as ask.py."""
import base64, fcntl, re, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path.home() / ".claude/skills/agterm-ask"))
import ask


CLIPS = []                                           # only these files are served, and only to this computer


class Clip(BaseHTTPRequestHandler):
    """Videos in pieces, as players ask for them: long clips inside the page itself went black or stopped."""
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        n = self.path.strip("/").removesuffix(".mp4")
        if not n.isdigit() or int(n) >= len(CLIPS):
            return self.send_error(404)
        data = CLIPS[int(n)].read_bytes()
        m = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        a, b = (int(m[1]), min(int(m[2] or len(data) - 1), len(data) - 1)) if m else (0, len(data) - 1)
        if a > b:
            return self.send_error(416)
        self.send_response(206 if m else 200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(b - a + 1))
        if m:
            self.send_header("Content-Range", f"bytes {a}-{b}/{len(data)}")
        self.end_headers()
        try:
            self.wfile.write(data[a:b + 1])
        except (BrokenPipeError, ConnectionResetError):       # the player jumped elsewhere
            pass

    def log_message(self, *a):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Clip)
threading.Thread(target=server.serve_forever, daemon=True).start()


def clip(path):
    CLIPS.append(Path(path).resolve(strict=True))
    return f"http://127.0.0.1:{server.server_port}/{len(CLIPS) - 1}.mp4"


def embed(m):
    if m[1] == "aud":
        return f'<audio controls src="data:audio/mpeg;base64,{base64.b64encode(Path(m[2]).read_bytes()).decode()}" style="display:block;width:100%;margin:8px 0"></audio>'
    if m[1] == "film":
        return f'<video controls preload="auto" src="{clip(m[2])}" style="display:block;width:100%;margin:8px 0;border-radius:6px"></video>'
    if m[1] == "vid":
        return f'<video controls loop autoplay muted src="{clip(m[2])}" style="display:block;width:100%;margin:8px 0;border-radius:6px"></video>'
    jpg = subprocess.run(["magick", m[2], "-resize", "1600x1600>", "-quality", "88", "jpg:-"], check=True, capture_output=True).stdout
    return f'<img src="data:image/jpeg;base64,{base64.b64encode(jpg).decode()}" style="display:block;width:100%;margin:8px 0;border-radius:6px">'


render = ask.render
ask.render = lambda spec: re.sub(r"\[\[(img|vid|film|aud):(.+?)\]\]", embed, render(spec))
lock = open(Path(tempfile.gettempdir()) / "film-show.lock", "w")
fcntl.flock(lock, fcntl.LOCK_EX)                     # one page at a time: the next one waits for the answer
if __name__ == "__main__":
    ask.main()
