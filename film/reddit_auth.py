"""OAuth helper for Reddit Data API and Reddit Ads API.

Reads app credentials from local `kv` stash and saves permanent refresh tokens
back into `kv` without printing secrets.

Usage:
    python3 film/reddit_auth.py community   # scopes for subreddit setup & posting
    python3 film/reddit_auth.py ads         # scopes for Reddit Ads API (adsread adsedit)
    python3 film/reddit_auth.py check       # verify saved tokens without changing anything

Add `--no-open` to print the authorization URL instead of launching the default browser.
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
OAUTH_API = "https://oauth.reddit.com"
ADS_API = "https://ads-api.reddit.com"

KEY_PREFIX = "secrets/crimekickers/reddit"
PROFILES = {
    "community": {
        "scopes": "identity mysubreddits modconfig modflair modposts submit read wikiedit",
        "token_key": f"{KEY_PREFIX}-refresh-token",
    },
    "ads": {
        "scopes": "adsread adsedit",
        "token_key": f"{KEY_PREFIX}-ads-refresh-token",
    },
}


def kv_get(name: str, optional: bool = False) -> str:
    res = subprocess.run(["kv", "get", name], capture_output=True, text=True)
    if res.returncode != 0:
        if optional:
            return ""
        raise RuntimeError(f"Missing kv key: {name}")
    val = res.stdout.strip()
    if not val and not optional:
        raise RuntimeError(f"Empty kv key: {name}")
    return val


def kv_set(name: str, value: str) -> None:
    res = subprocess.run(["kv", "set", name, value], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Failed to save kv key: {name}")


def user_agent(username: str) -> str:
    clean = username.lstrip("u/").lstrip("/") or "unknown"
    return f"mac:crimekickers-reddit-kit:0.1 (by /u/{clean})"


def load_app() -> dict:
    # Allow separate ads app keys if configured, otherwise reuse the shared web app.
    return {
        "client_id": kv_get(f"{KEY_PREFIX}-client-id"),
        "client_secret": kv_get(f"{KEY_PREFIX}-client-secret"),
        "redirect_uri": kv_get(f"{KEY_PREFIX}-redirect-uri"),
        "username": kv_get(f"{KEY_PREFIX}-username"),
    }


def post_token(app: dict, form: dict) -> dict:
    creds = f"{app['client_id']}:{app['client_secret']}".encode()
    headers = {
        "Authorization": "Basic " + base64.b64encode(creds).decode(),
        "User-Agent": user_agent(app["username"]),
        "Content-Type": "application/x-www-form-urlencoded",
    }
    req = Request(TOKEN_URL, data=urlencode(form).encode(), headers=headers, method="POST")
    try:
        with urlopen(req, timeout=30) as r:
            return json.load(r)
    except HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:200]
        raise RuntimeError(f"Token request failed (HTTP {e.code}): {body}") from None


def api_get(url: str, access_token: str, username: str) -> dict:
    headers = {
        "Authorization": f"Bearer {access_token}",
        "User-Agent": user_agent(username),
    }
    req = Request(url, headers=headers)
    try:
        with urlopen(req, timeout=30) as r:
            return json.load(r)
    except HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:200]
        raise RuntimeError(f"GET {urlsplit(url).path} failed (HTTP {e.code}): {body}") from None


def refresh_access_token(app: dict, token_key: str) -> str:
    rt = kv_get(token_key)
    data = post_token(app, {"grant_type": "refresh_token", "refresh_token": rt})
    if "access_token" not in data:
        raise RuntimeError(f"No access_token in refresh response for {token_key}")
    return data["access_token"]


def wait_for_local_callback(redirect_uri: str, expected_state: str) -> str:
    parsed = urlsplit(redirect_uri)
    host = parsed.hostname or "localhost"
    port = parsed.port or 8080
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
            msg = "Authorization received. You can close this tab." if ok else "Authorization failed or state mismatch."
            body = f"<html><body style='font-family:sans-serif;padding:2rem'><h2>{msg}</h2></body></html>".encode()
            self.send_response(200 if ok else 400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

    server = HTTPServer((host, port), Handler)
    server.timeout = 300
    print(f"Waiting for Reddit callback on {host}:{port}{path} ...")
    while not captured:
        server.handle_request()
    server.server_close()

    if captured.get("error"):
        raise RuntimeError(f"Reddit returned error: {captured['error']}")
    if captured.get("state") != expected_state:
        raise RuntimeError("OAuth state mismatch. Nothing saved.")
    if not captured.get("code"):
        raise RuntimeError("No authorization code received.")
    return captured["code"]


def wait_for_manual_callback(expected_state: str) -> str:
    print("\nAfter approving in the browser, copy the FULL URL from the address bar")
    print("(even if the page fails to load) and paste it below:")
    raw = input("> ").strip()
    if not raw:
        raise RuntimeError("No callback URL pasted.")
    if "code=" in raw:
        qs = parse_qs(urlsplit(raw).query)
        error = qs.get("error", [""])[0]
        if error:
            raise RuntimeError(f"Reddit returned error: {error}")
        state = qs.get("state", [""])[0]
        if state and state != expected_state:
            raise RuntimeError("OAuth state mismatch. Nothing saved.")
        code = qs.get("code", [""])[0]
        if not code:
            raise RuntimeError("Could not find 'code' parameter in pasted URL.")
        return code
    return raw


def authorize(profile_name: str, open_browser: bool = True) -> None:
    profile = PROFILES[profile_name]
    app = load_app()
    state = secrets.token_urlsafe(24)
    params = {
        "client_id": app["client_id"],
        "response_type": "code",
        "state": state,
        "redirect_uri": app["redirect_uri"],
        "duration": "permanent",
        "scope": profile["scopes"],
    }
    url = f"{AUTH_URL}?{urlencode(params)}"
    parsed = urlsplit(app["redirect_uri"])
    is_local = parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1")

    print(f"Profile: {profile_name}")
    print(f"Scopes:  {profile['scopes']}")
    print(f"Redirect:{' local listener' if is_local else ' manual paste'} ({parsed.scheme}://{parsed.hostname}{parsed.path})")
    print(f"\nOpen this URL to authorize:\n{url}\n")

    if open_browser:
        webbrowser.open(url)

    code = (
        wait_for_local_callback(app["redirect_uri"], state)
        if is_local
        else wait_for_manual_callback(state)
    )
    data = post_token(
        app,
        {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": app["redirect_uri"],
        },
    )
    rt = data.get("refresh_token")
    if not rt:
        raise RuntimeError(f"No refresh_token returned. Granted scope: {data.get('scope', '?')}")
    kv_set(profile["token_key"], rt)
    print(f"Saved refresh token to kv key: {profile['token_key']}")
    print(f"Granted scopes: {data.get('scope', '?')}")
    verify_profile(profile_name, app, data["access_token"])


def verify_profile(profile_name: str, app: dict, access_token: str) -> None:
    if profile_name == "community":
        me = api_get(f"{OAUTH_API}/api/v1/me", access_token, app["username"])
        print(f"Verified Data API user: u/{me.get('name')} (karma={me.get('total_karma')})")
    elif profile_name == "ads":
        # Check accessible ad businesses/accounts (v3 endpoint).
        me = api_get(f"{ADS_API}/api/v3/me", access_token, app["username"])
        data = me.get("data", {})
        print(f"Verified Ads API profile: id={data.get('id', '?')}")
        try:
            biz = api_get(f"{ADS_API}/api/v3/me/businesses", access_token, app["username"])
            items = biz.get("data", [])
            print(f"Accessible businesses: {len(items)}")
            for b in items[:5]:
                print(f"  - {b.get('id')} | {b.get('name')}")
        except RuntimeError as e:
            print(f"Note: businesses lookup skipped ({e})")


def check_all() -> None:
    app = load_app()
    print(f"App configured for u/{app['username']}")
    p = urlsplit(app["redirect_uri"])
    print(f"Redirect URI: {p.scheme}://{p.hostname}{':' + str(p.port) if p.port else ''}{p.path}")
    for name, profile in PROFILES.items():
        rt = kv_get(profile["token_key"], optional=True)
        if not rt:
            print(f"[{name}] missing token ({profile['token_key']})")
            continue
        try:
            at = refresh_access_token(app, profile["token_key"])
            print(f"[{name}] token valid")
            verify_profile(name, app, at)
        except RuntimeError as e:
            print(f"[{name}] error: {e}")


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--no-open"]
    open_browser = "--no-open" not in sys.argv[1:]
    if len(args) != 1 or args[0] not in (*PROFILES, "check"):
        print(__doc__.strip())
        sys.exit(2)
    cmd = args[0]
    if cmd == "check":
        check_all()
    else:
        authorize(cmd, open_browser=open_browser)


if __name__ == "__main__":
    main()
