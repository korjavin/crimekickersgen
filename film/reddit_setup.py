"""Create and configure r/CrimeKickers on Reddit via the official OAuth Data API.

Uses the `script` app credentials and permanent refresh token stored in `kv`.
Never prints secrets. Safe to re-run (checks existing rules, flairs, and subreddit).

Usage:
    python3 film/reddit_setup.py create    # create subreddit, description, rules, flairs, colors, images
    python3 film/reddit_setup.py posts     # publish the 7 starter posts with images & pin Start Here
    python3 film/reddit_setup.py verify    # inspect live subreddit state
"""
import base64
import json
import mimetypes
import subprocess
import sys
import time
import urllib.parse
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

GEN_ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = GEN_ROOT / "out" / "reddit"

SUB = "CrimeKickers"
TITLE = "Crime Kickers — Original Animated Superhero Comedy"
PUBLIC_DESC = (
    "Official home of Crime Kickers — an original animated superhero comedy where "
    "a school cafeteria builds police robots, and one orange sticker turns a dad into lost property."
)
SIDEBAR_MD = """**Crime Kickers** is an original animated superhero comedy set in Budapest.

After a soup-related laboratory accident inside a former school canteen (*"Hot meals, cold justice"*), a polite security guard gets labeled `ITEM T-04`. To get home to his daughter, he ends up teaming up with a blind wind-user, a wall-phasing sword guy, and a hero born from spilled pho.

### Watch in Order (Public Episodes)
- **Playlist:** [Crime Kickers | Animated films in order](https://www.youtube.com/playlist?list=PLSsQ97T6rGI4)
- **Part One (11:09):** [A Robot Thinks He's a Package. His Daughter Needs Him Home.](https://youtu.be/Bwq8cD5vGCU)
- **Part Two (6:59):** [Can a Whistle Stop a Robot Army?](https://youtu.be/YG8TkYK6H24)
- **Channel:** [@crimekickers on YouTube](https://www.youtube.com/@crimekickers)

*English audio and captions included.*
"""

RULES = [
    ("Tag spoilers", "Use Reddit's spoiler tag for Part One & Two endings so new viewers can watch fresh."),
    ("Be kind — no ITEM stickers on people", "Critique the show, not each other. Keep threads welcoming for families and animation fans alike."),
    ("Only public links", "Don't post leaked or unlisted draft videos."),
    ("Stay on topic", "Crime Kickers, indie animation, comics-to-film craft, and soup-based hero discussions."),
    ("No spam or self-promo dumps", "If sharing your own art or animation process, tell us what you're working on and join the conversation."),
]

FLAIRS = [
    ("Episode", "#ff802b", "light"),
    ("Characters", "#52d7e5", "dark"),
    ("Behind the Scenes", "#b89bff", "dark"),
    ("Fan Art & Memes", "#ffb347", "dark"),
    ("Discussion", "#262b4e", "light"),
]

POSTS = [
    {
        "key": "start_here",
        "pin": True,
        "flair": "Episode",
        "image": "post-01-start-here.jpg",
        "title": "Welcome to r/CrimeKickers! A robot thinks he's a package. His daughter needs him home. (Start Here)",
        "body": """**Crime Kickers** is an original animated superhero comedy set in Budapest — dry detective narration on top, absurd cafeteria-robot bureaucracy underneath, and a story about friendship and family at the center.

If you're new here, start with **Part One** and watch in order:

- **Watch the full playlist:** https://www.youtube.com/playlist?list=PLSsQ97T6rGI4
- **Part One (11:09):** *A Robot Thinks He's a Package. His Daughter Needs Him Home.* — https://youtu.be/Bwq8cD5vGCU
- **Part Two (6:59):** *Can a Whistle Stop a Robot Army?* — https://youtu.be/YG8TkYK6H24
- **YouTube channel:** https://www.youtube.com/@crimekickers

*(Both films have English audio and captions.)*

### What's the premise? (No spoilers)
A company called **GastroDefense** builds police robots inside a former school canteen. After a soup accident during lab inspection, a polite security guard named Tiebi gets stamped with an orange `ITEM` sticker — and the robots follow only one rule: **Sticker. Item. Box.**

More episodes are in production right now. Release threads, character sheets, and behind-the-scenes looks at how we build the series in Blender + Python will be posted right here.

Drop a comment once you've watched — which power (or weakness) is your favorite so far?""",
    },
    {
        "key": "squad",
        "pin": False,
        "flair": "Characters",
        "image": "post-02-squad-sheet.jpg",
        "title": "Meet the squad: a dad who shrinks when he's scared, a blind wind-user, a wall-phaser, and a hero made of soup",
        "body": """Every superpower in *Crime Kickers* comes with a catch — and usually another member of the team is the only one who can cover it:

- **Tiebi** — Former security guard and dad. Changes size based on his feelings: fear shrinks him, joy and anger make him huge, calm keeps him normal. Adjusts his beret when everything's okay.
- **Windman** — Blind, loud, and brutally honest. The wind draws the world for him in blue lines — and he can hear a lie in a trembling breath. Weakness: steam blinds him completely.
- **Primm** — Quiet, fast, two swords, walks right through walls in a blue glow. Weakness: steel nearby turns him completely solid.
- **Pho-boman** — Born when soup spilled into a diving helmet. Always steaming hot. Weakness: the cold freezes his noodles solid. Main ambition: dinner.
- **GD-RTV-02** — A polite school-cafeteria police robot. Never angry, never rushing. Just three words: *Sticker. Item. Box.*

If you had to survive one workday with one of these weaknesses, which one could you live with?""",
    },
    {
        "key": "part_1",
        "pin": False,
        "flair": "Episode",
        "image": "post-03-part-1.jpg",
        "title": "[Episode 1 Discussion] A Robot Thinks He's a Package. His Daughter Needs Him Home. (11 min)",
        "body": """**Watch Part One:** https://youtu.be/Bwq8cD5vGCU
**Series playlist:** https://www.youtube.com/playlist?list=PLSsQ97T6rGI4

Marcel promised his daughter he'd be there for Family Day. Then the front door at work stopped recognizing him as a person — and his new name became **ITEM T-04**.

The company offers him a way home. All he has to do is turn in three strangers. By dinner, they're his friends.

*(Please tag major ending spoilers with `>!spoiler!<` for new viewers!)*

**Questions to kick off the thread:**
- What was the moment that hooked you?
- Favorite gag from GastroDefense?
- Did you notice the orange sticker rule before the big payoff?""",
    },
    {
        "key": "part_2",
        "pin": False,
        "flair": "Episode",
        "image": "post-04-part-2.jpg",
        "title": "[Episode 2 Discussion] Can a Whistle Stop a Robot Army? (7 min)",
        "body": """**Watch Part Two:** https://youtu.be/YG8TkYK6H24
**Haven't seen Part One yet?** Start here: https://youtu.be/Bwq8cD5vGCU

Thousands of robots are marching into the sea — and they'll be here by breakfast. A whistle used to put them to sleep, but nobody on the team knows how the tune ends. Windman goes looking for the one man who does.

*(Tag spoilers with `>!spoiler!<`!)*

**Questions:**
- How did the wind-vision warehouse scenes feel?
- What do you think that extra note at the very end means?""",
    },
    {
        "key": "bts",
        "pin": False,
        "flair": "Behind the Scenes",
        "image": "post-05-bts-concept-to-screen.jpg",
        "title": "From character turnaround sheet to finished cel-shaded 3D film — how we make Crime Kickers with Python + Blender",
        "body": """We wanted *Crime Kickers* to read like a crisp comic book in motion, without losing the speed of a tiny indie crew.

Here's Tiebi on the left (our original turnaround sheet) next to a finished frame from Part One rendered in Blender using Python-driven rigs, toon shaders, and ink outlines.

Every character starts with one clear silhouette and one visual rule — Tiebi's beret, Windman's blue-and-red blindfold, Primm's glowing visor, Pho-boman's brass diving helmet filled with soup.

Happy to answer any questions about the animation pipeline, toon shading, or scripting shots in Blender!

**Watch Part One:** https://youtu.be/Bwq8cD5vGCU""",
    },
    {
        "key": "wind_vision",
        "pin": False,
        "flair": "Characters",
        "image": "post-06-wind-vision.jpg",
        "title": "How do you show a blind superhero 'seeing' a dark warehouse with wind? Blue lines on black.",
        "body": """In *Crime Kickers*, Windman doesn't see light — the wind draws every shelf, doorway, and moving breath for him in cyan outlines. Which also means when the lights go out in Part Two, he's suddenly the strongest hero in the room (until someone boils soup and fills the place with steam).

From **Part Two:** https://youtu.be/YG8TkYK6H24
*(New here? Start with Part One: https://youtu.be/Bwq8cD5vGCU)*""",
    },
    {
        "key": "gastrodefense",
        "pin": False,
        "flair": "Discussion",
        "image": "post-07-gastrodefense.jpg",
        "title": "The villain company's HQ is literally a former school canteen with a new sign bolted over the old one",
        "body": """Corporate motto: **"Hot meals, cold justice."**

Honestly, a robot army built in a converted cafeteria explains why an accident with soup kicks off the entire series.

Watch how it goes wrong in **Part One:** https://youtu.be/Bwq8cD5vGCU""",
    },
]


def kv_get(key: str) -> str:
    r = subprocess.run(["kv", "get", key], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"Missing kv key: {key}")
    return r.stdout.strip()


class Reddit:
    def __init__(self):
        self.cid = kv_get("secrets/crimekickers/reddit-script-client-id")
        self.csec = kv_get("secrets/crimekickers/reddit-script-client-secret")
        self.user = kv_get("secrets/crimekickers/reddit-username")
        self.rt = kv_get("secrets/crimekickers/reddit-refresh-token")
        self.ua = f"mac:crimekickers-reddit-kit:0.1 (by /u/{self.user})"
        self.token = self._refresh()

    def _refresh(self) -> str:
        auth = "Basic " + base64.b64encode(f"{self.cid}:{self.csec}".encode()).decode()
        req = Request(
            "https://www.reddit.com/api/v1/access_token",
            data=urlencode({"grant_type": "refresh_token", "refresh_token": self.rt}).encode(),
            headers={"Authorization": auth, "User-Agent": self.ua, "Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
        with urlopen(req, timeout=20) as r:
            return json.load(r)["access_token"]

    def call(self, method: str, path: str, data=None, json_body=None):
        headers = {"Authorization": f"Bearer {self.token}", "User-Agent": self.ua}
        body = None
        if json_body is not None:
            body = json.dumps(json_body).encode()
            headers["Content-Type"] = "application/json"
        elif data is not None:
            body = urlencode(data).encode()
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        req = Request(f"https://oauth.reddit.com{path}", data=body, headers=headers, method=method)
        try:
            with urlopen(req, timeout=30) as r:
                raw = r.read().decode("utf-8", errors="replace")
                return json.loads(raw) if raw.strip() else {}
        except HTTPError as e:
            err = e.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {err}") from None

    def multipart_post(self, url: str, fields: list[tuple[str, str]], file_field: str, file_path: Path):
        boundary = uuid.uuid4().hex
        parts = []
        for k, v in fields:
            parts.append(
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{k}"\r\n\r\n'
                f"{v}\r\n".encode("utf-8")
            )
        ctype = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{file_field}"; filename="{file_path.name}"\r\n'
            f"Content-Type: {ctype}\r\n\r\n".encode("utf-8")
            + file_path.read_bytes()
            + b"\r\n"
        )
        parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(parts)
        headers = {
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Content-Length": str(len(body)),
        }
        if "oauth.reddit.com" in url:
            headers["Authorization"] = f"Bearer {self.token}"
            headers["User-Agent"] = self.ua
        req = Request(url, data=body, headers=headers, method="POST")
        try:
            with urlopen(req, timeout=60) as r:
                raw = r.read().decode("utf-8", errors="replace")
                return r.status, raw
        except HTTPError as e:
            err = e.read().decode("utf-8", errors="replace")[:400]
            raise RuntimeError(f"MULTIPART {url} -> HTTP {e.code}: {err}") from None

    def upload_media_asset(self, file_path: Path) -> tuple[str, str]:
        """Upload image via /api/media/asset.json and return (asset_id, s3_url)."""
        ctype = mimetypes.guess_type(file_path.name)[0] or "image/jpeg"
        lease = self.call("POST", "/api/media/asset.json", data={"filepath": file_path.name, "mimetype": ctype})
        args = lease["args"]
        upload_url = "https:" + args["action"] if args["action"].startswith("//") else args["action"]
        fields = [(f["name"], f["value"]) for f in args["fields"]]
        key_val = next(v for k, v in fields if k == "key")
        self.multipart_post(upload_url, fields, "file", file_path)
        asset_id = lease["asset"]["asset_id"]
        return asset_id, f"{upload_url}/{key_val}"

    def upload_style_asset(self, file_path: Path, imagetype: str) -> str:
        """Upload subreddit icon/banner via style_asset_upload_s3."""
        ctype = mimetypes.guess_type(file_path.name)[0] or "image/png"
        lease = self.call(
            "POST",
            f"/api/v1/style_asset_upload_s3/{SUB}",
            data={"filepath": file_path.name, "mimetype": ctype, "imagetype": imagetype},
        )
        args = lease["args"]
        upload_url = "https:" + args["action"] if args["action"].startswith("//") else args["action"]
        fields = [(f["name"], f["value"]) for f in args["fields"]]
        self.multipart_post(upload_url, fields, "file", file_path)
        return lease["s3UploadLease"]["args"] if "s3UploadLease" in lease else f"https://styles.redditmedia.com/{lease.get('asset_id','')}"


def ensure_subreddit(r: Reddit):
    about = r.call("GET", f"/r/{SUB}/about.json")
    exists = about.get("kind") == "t5"
    if not exists:
        print(f"Creating r/{SUB} ...")
        res = r.call("POST", "/api/site_admin", data={
            "api_type": "json",
            "name": SUB,
            "title": TITLE,
            "public_description": PUBLIC_DESC,
            "description": SIDEBAR_MD,
            "type": "public",
            "link_type": "any",
            "over_18": "false",
            "allow_images": "true",
            "allow_videos": "true",
            "allow_polls": "true",
            "spoilers_enabled": "true",
            "show_media": "true",
            "key_color": "#ff802b",
            "lang": "en",
            "wikimode": "modonly",
        })
        errs = res.get("json", {}).get("errors", [])
        if errs:
            raise RuntimeError(f"site_admin errors: {errs}")
        print(f"Created r/{SUB}!")
        time.sleep(2)
    else:
        print(f"r/{SUB} already exists (user_is_mod={about['data'].get('user_is_moderator')})")
        # Ensure description & settings match
        res = r.call("POST", "/api/site_admin", data={
            "api_type": "json",
            "sr": about["data"]["name"],
            "name": SUB,
            "title": TITLE,
            "public_description": PUBLIC_DESC,
            "description": SIDEBAR_MD,
            "type": "public",
            "link_type": "any",
            "over_18": "false",
            "allow_images": "true",
            "allow_videos": "true",
            "allow_polls": "true",
            "spoilers_enabled": "true",
            "show_media": "true",
            "key_color": "#ff802b",
            "lang": "en",
            "wikimode": "modonly",
        })
        errs = res.get("json", {}).get("errors", [])
        if errs:
            print("site_admin update note:", errs)
        else:
            print("Updated subreddit settings & sidebar.")


def ensure_rules(r: Reddit):
    existing = r.call("GET", f"/r/{SUB}/about/rules.json").get("rules", [])
    existing_names = {x["short_name"] for x in existing}
    for name, desc in RULES:
        if name in existing_names:
            print(f"Rule exists: {name}")
            continue
        for attempt in range(3):
            try:
                r.call("POST", "/api/add_subreddit_rule", data={
                    "r": SUB,
                    "short_name": name,
                    "description": desc,
                    "kind": "all",
                    "violation_reason": name,
                })
                print(f"Added rule: {name}")
                break
            except RuntimeError as e:
                if attempt == 2:
                    print(f"Rule add skipped ({e})")
                else:
                    time.sleep(2)
        time.sleep(0.5)


def ensure_flairs(r: Reddit) -> dict[str, str]:
    mapping = {}
    try:
        existing = r.call("GET", f"/r/{SUB}/api/link_flair_v2")
        if isinstance(existing, list):
            mapping = {x["text"]: x["id"] for x in existing}
    except RuntimeError as e:
        print(f"GET link_flair_v2 note: {e}")
    # Enable link flairs first
    r.call("POST", f"/r/{SUB}/api/flairconfig", data={
        "flair_enabled": "true",
        "link_flair_enabled": "true",
        "link_flair_position": "left",
        "link_flair_self_assign_enabled": "true",
    })
    for text, bg, fg in FLAIRS:
        if text in mapping:
            print(f"Flair exists: {text}")
            continue
        try:
            res = r.call("POST", f"/r/{SUB}/api/flairtemplate_v2", data={
                "api_type": "json",
                "flair_type": "LINK_FLAIR",
                "text": text,
                "text_color": fg,
                "background_color": bg,
                "text_editable": "false",
                "mod_only": "false",
            })
            if isinstance(res, dict) and res.get("id"):
                mapping[text] = res["id"]
            print(f"Added flair: {text} ({bg})")
        except RuntimeError as e:
            print(f"Flair add skipped ({text}): {e}")
        time.sleep(0.5)
    return mapping


def apply_style_images(r: Reddit):
    """Upload icon & banners via legacy/structured styles endpoints (best effort)."""
    def upload_sr_img(img_type: str, file_path: Path, name: str):
        _, raw = r.multipart_post(
            f"https://oauth.reddit.com/r/{SUB}/api/upload_sr_img",
            [("formid", f"image-upload-{name}"), ("img_type", "png"), ("name", name), ("upload_type", img_type)],
            "file",
            file_path,
        )
        return json.loads(raw) if raw.strip() else {}

    style_payload = {
        "primaryColor": "#ff802b",
        "highlightColor": "#52d7e5",
        "backgroundColor": "#10152d",
        "bannerBackgroundColor": "#10152d",
        "bannerHeight": "medium",
        "bannerPositionedImage": None,
        "mobileBannerImage": None,
        "communityIcon": None,
    }
    for label, fname, itype in [
        ("communityIcon", "icon.png", "communityIcon"),
        ("bannerBackgroundImage", "banner-desktop.png", "bannerBackgroundImage"),
        ("mobileBannerImage", "banner-mobile.png", "mobileBannerImage"),
    ]:
        fp = IMG_DIR / fname
        try:
            ctype = mimetypes.guess_type(fp.name)[0] or "image/png"
            lease = r.call("POST", f"/api/v1/style_asset_upload_s3/{SUB}", data={
                "filepath": fp.name,
                "mimetype": ctype,
                "imagetype": itype,
            })
            args = lease["args"]
            upload_url = "https:" + args["action"] if args["action"].startswith("//") else args["action"]
            fields = [(f["name"], f["value"]) for f in args["fields"]]
            r.multipart_post(upload_url, fields, "file", fp)
            # Build public URL from S3 key
            key_field = next((v for k, v in fields if k == "key"), "")
            s3_url = f"https://styles.redditmedia.com/{key_field}" if key_field else ""
            print(f"Uploaded style asset {label}: ok ({s3_url})")
            style_payload[label] = s3_url
        except Exception as e:
            print(f"Style upload {label} failed: {e}")

    # Apply structured styles (colors + uploaded assets)
    patch_body = {
        "data": {
            "backgroundColor": "#10152d",
            "primaryColor": "#ff802b",
            "highlightColor": "#52d7e5",
            "bannerBackgroundColor": "#10152d",
            "bannerHeight": "medium",
            "showBannerPositionedImage": False,
        }
    }
    for k in ("communityIcon", "bannerBackgroundImage", "mobileBannerImage"):
        if style_payload.get(k):
            patch_body["data"][k] = style_payload[k]
    try:
        res = r.call("PATCH", f"/api/v1/structured_styles/{SUB}", json_body=patch_body)
        print("Applied structured styles:", "ok" if res is not None else "empty")
    except Exception as e:
        print(f"structured_styles PATCH failed: {e}")


def publish_posts(r: Reddit):
    flairs = r.call("GET", f"/r/{SUB}/api/link_flair_v2")
    flair_map = {x["text"]: x["id"] for x in flairs} if isinstance(flairs, list) else {}

    # Check existing posts so we don't duplicate on rerun
    listing = r.call("GET", f"/r/{SUB}/new.json?limit=25")
    existing_titles = {c["data"]["title"]: c["data"]["name"] for c in listing.get("data", {}).get("children", [])}

    for i, post in enumerate(POSTS, 1):
        title = post["title"]
        if title in existing_titles:
            print(f"[{i}/{len(POSTS)}] Already exists: {title[:60]} ({existing_titles[title]})")
            fullname = existing_titles[title]
        else:
            img_path = IMG_DIR / post["image"]
            asset_id, _ = r.upload_media_asset(img_path)
            # Build richtext doc with image embedded at top followed by clean markdown paragraphs
            # Use kind=self + body markdown fallback? Actually Reddit accepts kind=self with richtext_json
            # OR kind=image + immediate comment! Let's submit kind=image so the feed always shows the huge image card,
            # then post the full text as the author's stickied top comment!
            data = {
                "api_type": "json",
                "sr": SUB,
                "kind": "image",
                "title": title,
                "url": f"https://i.redd.it/{asset_id}.{img_path.suffix.lower().lstrip('.')}",
                "resubmit": "true",
                "sendreplies": "true",
            }
            if post["flair"] in flair_map:
                data["flair_id"] = flair_map[post["flair"]]
            # First try self post with inline richtext image for super clean UX; fallback to image+comment if rejected
            try:
                res = r.call("POST", "/api/submit", data=data)
                errs = res.get("json", {}).get("errors", [])
                if errs:
                    raise RuntimeError(f"submit errors: {errs}")
                post_data = res["json"]["data"]
                fullname = post_data["name"]
                url = post_data.get("url", "")
                print(f"[{i}/{len(POSTS)}] Posted image: {url}")
            except Exception as e:
                print(f"Image post failed ({e}), trying self post fallback...")
                res = r.call("POST", "/api/submit", data={
                    "api_type": "json",
                    "sr": SUB,
                    "kind": "self",
                    "title": title,
                    "text": post["body"],
                    "flair_id": flair_map.get(post["flair"], ""),
                })
                errs = res.get("json", {}).get("errors", [])
                if errs:
                    raise RuntimeError(f"fallback submit errors: {errs}")
                post_data = res["json"]["data"]
                fullname = post_data["name"]
                print(f"[{i}/{len(POSTS)}] Posted self: {post_data.get('url', '')}")
            else:
                # Post full story & links as a distinguished stickied comment under the image post
                cmt = r.call("POST", "/api/comment", data={
                    "api_type": "json",
                    "thing_id": fullname,
                    "text": post["body"],
                })
                c_errs = cmt.get("json", {}).get("errors", [])
                if not c_errs:
                    things = cmt.get("json", {}).get("data", {}).get("things", [])
                    if things:
                        cid = things[0]["data"]["name"]
                        try:
                            r.call("POST", "/api/distinguish", data={"api_type": "json", "id": cid, "how": "yes", "sticky": "true"})
                        except Exception as e:
                            print(f"  distinguish/sticky note: {e}")
                else:
                    print(f"  comment errors: {c_errs}")
            time.sleep(2)

        if post["pin"]:
            try:
                r.call("POST", "/api/set_subreddit_sticky", data={
                    "api_type": "json",
                    "id": fullname,
                    "state": "true",
                    "num": "1",
                })
                print(f"  Pinned {fullname} to slot 1!")
            except Exception as e:
                print(f"  Pin failed: {e}")


def verify(r: Reddit):
    about = r.call("GET", f"/r/{SUB}/about.json")
    d = about.get("data", {})
    print(f"Subreddit: r/{d.get('display_name')} | type={d.get('subreddit_type')} | subs={d.get('subscribers')} | over18={d.get('over18')}")
    print(f"Title: {d.get('title')}")
    print(f"Public desc: {d.get('public_description')}")
    print(f"Icon: {d.get('community_icon') or d.get('icon_img') or '(none)'}")
    print(f"Banner: {d.get('banner_background_image') or d.get('banner_img') or '(none)'}")
    rules = r.call("GET", f"/r/{SUB}/about/rules.json").get("rules", [])
    print(f"Rules: {len(rules)}")
    try:
        flairs = r.call("GET", f"/r/{SUB}/api/link_flair_v2")
        print(f"Flairs: {[f['text'] for f in flairs] if isinstance(flairs, list) else flairs}")
    except RuntimeError:
        print("Flairs: (needs 'flair' read scope to list; verified on posts below)")
    listing = r.call("GET", f"/r/{SUB}/hot.json?limit=25")
    posts = listing.get("data", {}).get("children", [])
    print(f"Posts ({len(posts)}):")
    for c in posts:
        pd = c["data"]
        pin = "[PIN] " if pd.get("stickied") else ""
        print(f"  {pin}[{pd.get('link_flair_text')}] ({pd.get('num_comments')} cmt) {pd.get('title')[:60]} -> https://reddit.com{pd.get('permalink')}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    r = Reddit()
    if cmd == "create":
        ensure_subreddit(r)
        ensure_rules(r)
        ensure_flairs(r)
        apply_style_images(r)
    elif cmd == "posts":
        publish_posts(r)
    elif cmd == "verify":
        verify(r)
    else:
        print(__doc__.strip())
        sys.exit(2)


if __name__ == "__main__":
    main()
