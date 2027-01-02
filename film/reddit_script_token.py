"""Get a permanent Reddit Data API refresh token using a personal `script` app via OAuth.

Avoids password+2FA quirks (`invalid_grant`). Uses `secrets/crimekickers/reddit-script-client-id`,
`secrets/crimekickers/reddit-script-client-secret`, `secrets/crimekickers/reddit-username`, and
`secrets/crimekickers/reddit-script-redirect-uri` (or prompts for the redirect URI if not saved).

Saves the resulting permanent refresh token to `secrets/crimekickers/reddit-refresh-token`.

`reddit_script_token.py mcp` makes the token for the Reddit MCP server instead: fewer scopes, its own
key, and only for u/CrimeKickersShow. Open the printed link in a private window signed in as that
account; the app's owner must have added it as a developer at https://www.reddit.com/prefs/apps.
"""
import base64
import json
import secrets
import subprocess
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen

AUTH_URL = "https://www.reddit.com/api/v1/authorize"
TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
ME_URL = "https://oauth.reddit.com/api/v1/me"
SCOPES = "identity mysubreddits modconfig modflair modposts submit read wikiedit"
OUT_KEY = "secrets/crimekickers/reddit-refresh-token"
RURI_KEY = "secrets/crimekickers/reddit-script-redirect-uri"
MCP = sys.argv[1:] == ["mcp"]
if MCP:
    SCOPES = "identity read submit flair history"
    OUT_KEY = "secrets/crimekickers/reddit-mcp-refresh-token"


def kv_get(key: str, optional: bool = False) -> str:
    r = subprocess.run(["kv", "get", key], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        if optional:
            return ""
        raise RuntimeError(f"Missing or empty kv key: {key}")
    return r.stdout.strip()


def kv_set(key: str, val: str) -> None:
    r = subprocess.run(["kv", "set", key, val], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Failed to save kv key: {key}")


def wait_for_local_callback(redirect_uri: str, expected_state: str) -> str:
    parsed = urlsplit(redirect_uri)
    host = parsed.hostname or "localhost"
    port = parsed.port or 80
    path = parsed.path or "/"
    captured = {}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            req_url = urlsplit(self.path)
            if req_url.path != path:
                self.send_response(404)
                self.end_headers()
                return
            qs = parse_qs(req_url.query)
            captured["state"] = qs.get("state", [""])[0]
            captured["code"] = qs.get("code", [""])[0]
            captured["error"] = qs.get("error", [""])[0]
            ok = bool(captured["code"]) and captured["state"] == expected_state
            msg = "OK! You can close this tab." if ok else "Authorization failed or state mismatch."
            self.send_response(200 if ok else 400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(f"<html><body style='font-family:sans-serif;padding:2rem'><h2>{msg}</h2></body></html>".encode())

    server = HTTPServer((host, port), Handler)
    server.timeout = 300
    print(f"Listening on {host}:{port}{path} ...")
    while not captured:
        server.handle_request()
    server.server_close()
    if captured.get("error"):
        raise RuntimeError(f"Reddit returned error: {captured['error']}")
    if captured.get("state") != expected_state:
        raise RuntimeError("State mismatch. Nothing saved.")
    return captured["code"]


def main() -> None:
    cid = kv_get("secrets/crimekickers/reddit-script-client-id")
    csec = kv_get("secrets/crimekickers/reddit-script-client-secret")
    user = "CrimeKickersShow" if MCP else kv_get("secrets/crimekickers/reddit-username")
    ruri = kv_get(RURI_KEY, optional=True)
    if not ruri:
        ruri = input("Exact redirect_uri of the script app (e.g. http://localhost:8080): ").strip()
        if not ruri:
            raise RuntimeError("redirect_uri is required")
        kv_set(RURI_KEY, ruri)

    state = secrets.token_urlsafe(24)
    url = f"{AUTH_URL}?" + urlencode({
        "client_id": cid,
        "response_type": "code",
        "state": state,
        "redirect_uri": ruri,
        "duration": "permanent",
        "scope": SCOPES,
    })
    parsed = urlsplit(ruri)
    is_local = parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1") and (parsed.port or 80) >= 1024

    print(f"Open this URL to authorize Data API for u/{user}:\n{url}\n")
    if not MCP:  # the default browser is signed in as another account
        webbrowser.open(url)

    code = ""
    if is_local:
        try:
            code = wait_for_local_callback(ruri, state)
        except OSError as e:
            print(f"Local port busy ({e}); falling back to manual paste.")

    if not code:
        raw = input("Paste the FULL redirected URL from your browser address bar: ").strip()
        qs = parse_qs(urlsplit(raw).query)
        if qs.get("error"):
            raise RuntimeError(f"Reddit returned error: {qs['error'][0]}")
        if qs.get("state", [""])[0] != state:
            raise RuntimeError("State mismatch. Nothing saved.")
        code = qs.get("code", [""])[0]
        if not code:
            raise RuntimeError("No code found in pasted URL.")

    ua = f"mac:crimekickers-reddit-kit:0.1 (by /u/{user})"
    auth = "Basic " + base64.b64encode(f"{cid}:{csec}".encode()).decode()
    req = Request(
        TOKEN_URL,
        data=urlencode({"grant_type": "authorization_code", "code": code, "redirect_uri": ruri}).encode(),
        headers={"Authorization": auth, "User-Agent": ua, "Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=20) as r:
            data = json.load(r)
    except HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode('utf-8', errors='replace')[:200]}") from None

    rt = data.get("refresh_token")
    if not rt:
        raise RuntimeError(f"No refresh_token returned. Response keys: {list(data.keys())} error={data.get('error')}")

    with urlopen(Request(ME_URL, headers={"Authorization": f"Bearer {data['access_token']}", "User-Agent": ua}), timeout=20) as mr:
        me = json.load(mr)
    if MCP and me.get("name", "").lower() != user.lower():
        raise RuntimeError(f"Signed in as u/{me.get('name')}, expected u/{user}. Nothing saved.")
    kv_set(OUT_KEY, rt)
    print(f"OK! Verified u/{me.get('name')} (karma={me.get('total_karma')})")
    print(f"Saved permanent refresh token to {OUT_KEY}")
    print(f"Granted scopes: {data.get('scope', '?')}")


if __name__ == "__main__":
    main()
