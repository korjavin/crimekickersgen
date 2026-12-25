#!/usr/bin/env python3
"""The film on the Crime Kickers channel: youtube.py who | upload <film.mp4> "<title>" [unlisted | private] | status <video id>
Keys come from stash, nothing is printed or stored. It cannot publish: only the author makes a film public, in YouTube Studio.
The key may upload and read, not delete or add subtitles (YouTube wants the wider scope youtube.force-ssl for that): the author adds the .srt in Studio."""
import json, subprocess, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API = "https://www.googleapis.com/"


def key(name):
    return subprocess.run(["kv", "get", name], capture_output=True, text=True, check=True).stdout.strip()


def call(url, body=None, head={}, method=None):
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, body, head, method=method), timeout=600)
        return r.headers, r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:600]}")


def main():
    what, *rest = sys.argv[1:] or ["help"]
    if what not in ("who", "upload", "status"):
        sys.exit(__doc__)
    app = json.loads(key("youtube/client_secret"))["installed"]
    ask = dict(client_id=app["client_id"], client_secret=app["client_secret"], refresh_token=key("secrets/crimekickers/youtube-refresh-token"), grant_type="refresh_token")
    me = {"Authorization": "Bearer " + json.loads(call(app["token_uri"], urllib.parse.urlencode(ask).encode())[1])["access_token"]}
    if what == "who":
        for c in json.loads(call(API + "youtube/v3/channels?part=snippet,status&mine=true", head=me)[1])["items"]:
            print(c["snippet"]["title"], c["snippet"].get("customUrl"), "long films:", c["status"].get("longUploadsStatus"))
    elif what == "status":
        for v in json.loads(call(API + "youtube/v3/videos?part=status,processingDetails,contentDetails&id=" + urllib.parse.quote(rest[0]), head=me)[1])["items"]:
            print(v["status"]["privacyStatus"], v["status"]["uploadStatus"], v["processingDetails"]["processingStatus"], v["contentDetails"]["duration"], "subtitles:", v["contentDetails"]["caption"])
    else:
        film, title, privacy = Path(rest[0]), rest[1], (rest[2:] or ["unlisted"])[0]
        if privacy not in ("unlisted", "private"):
            sys.exit("only unlisted or private: the author publishes")
        size = str(film.stat().st_size)
        about = {"snippet": {"title": title, "categoryId": "1"}, "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}
        to, _ = call(API + "upload/youtube/v3/videos?uploadType=resumable&part=snippet,status&notifySubscribers=false", json.dumps(about).encode(),
                     {**me, "Content-Type": "application/json", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": size})
        with open(film, "rb") as f:
            print("https://youtu.be/" + json.loads(call(to["Location"], f, {"Content-Type": "video/mp4", "Content-Length": size}, "PUT")[1])["id"], privacy)


if __name__ == "__main__":
    main()
