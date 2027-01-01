#!/usr/bin/env python3
"""The film on the Crime Kickers channel: youtube.py who | upload <film.mp4> "<title>" [unlisted | private] [--made-for-kids] | status <video id> | subtitles <video id> <film.srt> [language]
youtube.py allow              prints a link: the author opens it on any computer, picks the channel, says yes, and copies the address of the page that then does not open
youtube.py allow "<address>"  makes a new key from it, checks that it opens the Crime Kickers channel, and puts it into stash
Keys come from stash, nothing is printed or stored. It cannot publish: only the author makes a film public, in YouTube Studio.
Subtitles need the wide key made by allow (scope youtube.force-ssl). That scope could also delete and publish; this tool has no such command, keep it so."""
import base64, hashlib, json, os, secrets, subprocess, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API = "https://www.googleapis.com/"
WIDE, NARROW = "secrets/crimekickers/youtube-refresh-token-wide", "secrets/crimekickers/youtube-refresh-token"
BACK = "http://localhost:8765/"
ASKED = Path.home() / ".cache/crimekickers-youtube-allow.json"             # between the two steps of allow


def key(name):
    return subprocess.run(["kv", "get", name], capture_output=True, text=True, check=True).stdout.strip()


def call(url, body=None, head={}, method=None):
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, body, head, method=method), timeout=600)
        return r.headers, r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read().decode()[:600]}")


def allow(app, address):
    if not address:
        asked = dict(state=secrets.token_urlsafe(16), verifier=secrets.token_urlsafe(48))
        ASKED.parent.mkdir(exist_ok=True)
        ASKED.unlink(missing_ok=True)
        with open(os.open(ASKED, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
            json.dump(asked, f)
        proof = base64.urlsafe_b64encode(hashlib.sha256(asked["verifier"].encode()).digest()).decode().rstrip("=")
        print(app["auth_uri"] + "?" + urllib.parse.urlencode(dict(client_id=app["client_id"], redirect_uri=BACK, response_type="code", scope=API + "auth/youtube.force-ssl", access_type="offline",
              prompt="consent select_account", state=asked["state"], code_challenge=proof, code_challenge_method="S256")))
        return
    asked, got = json.loads(ASKED.read_text()), dict(urllib.parse.parse_qsl(urllib.parse.urlparse(address).query))
    if got.get("state") != asked["state"] or "code" not in got:
        sys.exit("this address does not belong to the last link: " + got.get("error", "no code or another state"))
    new = json.loads(call(app["token_uri"], urllib.parse.urlencode(dict(client_id=app["client_id"], client_secret=app["client_secret"], code=got["code"], code_verifier=asked["verifier"],
                     redirect_uri=BACK, grant_type="authorization_code")).encode())[1])
    items = json.loads(call(API + "youtube/v3/channels?part=snippet&mine=true", head={"Authorization": "Bearer " + new["access_token"]})[1]).get("items", [])
    names = [c["snippet"].get("customUrl", "").lower() for c in items]
    if names != ["@crimekickers"]:
        sys.exit(f"wrong channel {names}: nothing saved, ask for a new link and pick Crime Kickers")
    subprocess.run(["kv", "set", WIDE], input=new["refresh_token"], text=True, check=True, stdout=subprocess.DEVNULL)
    if key(WIDE) != new["refresh_token"]:
        sys.exit("stash did not keep the new key")
    ASKED.unlink()
    print("new key saved for", *names)


def main():
    what, *rest = sys.argv[1:] or ["help"]
    if what not in ("who", "upload", "status", "subtitles", "allow"):
        sys.exit(__doc__)
    app = json.loads(key("youtube/client_secret"))["installed"]
    if what == "allow":
        return allow(app, (rest or [""])[0])
    try:
        token = key(WIDE)
    except subprocess.CalledProcessError:                                  # not allowed yet: enough for all but subtitles
        token = key(NARROW)
    ask = dict(client_id=app["client_id"], client_secret=app["client_secret"], refresh_token=token, grant_type="refresh_token")
    me = {"Authorization": "Bearer " + json.loads(call(app["token_uri"], urllib.parse.urlencode(ask).encode())[1])["access_token"]}
    if what == "who":
        for c in json.loads(call(API + "youtube/v3/channels?part=snippet,status&mine=true", head=me)[1])["items"]:
            print(c["snippet"]["title"], c["snippet"].get("customUrl"), "long films:", c["status"].get("longUploadsStatus"))
    elif what == "status":
        for v in json.loads(call(API + "youtube/v3/videos?part=status,processingDetails,contentDetails&id=" + urllib.parse.quote(rest[0]), head=me)[1])["items"]:
            print(v["status"]["privacyStatus"], v["status"]["uploadStatus"], v["processingDetails"]["processingStatus"], v["contentDetails"]["duration"], "subtitles:", v["contentDetails"]["caption"])
    elif what == "subtitles":
        about = {"snippet": {"videoId": rest[0], "language": (rest[2:] or ["en"])[0], "name": "", "isDraft": False}}
        old = [c["id"] for c in json.loads(call(API + "youtube/v3/captions?part=snippet&videoId=" + urllib.parse.quote(rest[0]), head=me)[1])["items"]
               if c["snippet"]["language"] == about["snippet"]["language"] and c["snippet"]["trackKind"] == "standard"]
        if old:                                                            # the same language again: new text in the old track
            about = {"id": old[0], "snippet": {"isDraft": False}}
        edge = secrets.token_hex(16)
        body = (f"--{edge}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(about)}\r\n--{edge}\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + Path(rest[1]).read_bytes() + f"\r\n--{edge}--\r\n".encode()
        s = json.loads(call(API + "upload/youtube/v3/captions?uploadType=multipart&part=snippet", body, {**me, "Content-Type": f"multipart/related; boundary={edge}"}, "PUT" if old else "POST")[1])["snippet"]
        print("subtitles", s["language"], s["status"])
    else:
        kids = '--made-for-kids' in rest[2:]
        if kids:
            rest.remove('--made-for-kids')
        if len(rest) not in (2, 3):
            sys.exit(__doc__)
        film, title, privacy = Path(rest[0]), rest[1], (rest[2:] or ["unlisted"])[0]
        if privacy not in ("unlisted", "private"):
            sys.exit("only unlisted or private: the author publishes")
        size = str(film.stat().st_size)
        about = {"snippet": {"title": title, "categoryId": "1"}, "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": kids}}
        to, _ = call(API + "upload/youtube/v3/videos?uploadType=resumable&part=snippet,status&notifySubscribers=false", json.dumps(about).encode(),
                     {**me, "Content-Type": "application/json", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": size})
        with open(film, "rb") as f:
            print("https://youtu.be/" + json.loads(call(to["Location"], f, {"Content-Type": "video/mp4", "Content-Length": size}, "PUT")[1])["id"], privacy)


if __name__ == "__main__":
    main()
