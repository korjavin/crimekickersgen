"""Create the Crime Kickers A/B test campaign draft in Reddit Ads (strictly PAUSED).

Ad Account: Crime Kickers 1/2/2027 (a2_kacc8mnfdqix, EUR, card approved, SFW profile u/CrimeKickersShow)
Safety:
  - Campaign, ad groups, and ads are ALWAYS created with configured_status='PAUSED'
  - Daily budget EUR 5/day per ad group (EUR 10/day total if both active)
  - Targets adults only (Reddit Ads 18+ platform; parents + indie animation/comics/Blender)
  - Points only to public Part One (Bwq8cD5vGCU) and r/CrimeKickers Start Here post.

Usage:
    python3 film/reddit_ads_setup.py create
    python3 film/reddit_ads_setup.py status
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import reddit_auth as ra

BUSINESS_ID = "62e37205-153e-4213-b9e1-c8aa0c08936d"
AD_ACCOUNT_ID = "a2_kacc8mnfdqix"
FUNDING_ID = "2451325"
PROFILE_ID = "t2_2uacwglnqg"  # u/CrimeKickersShow (clean SFW brand profile, shared to this account)

CAMPAIGN_NAME = "Crime Kickers Launch Test — Parents vs Indie Anim (PAUSED)"
DAILY_MICRO = 5_000_000        # EUR 5/day per ad group (EUR 10/day total if both active)

GEOS = ["US", "GB", "CA", "AU"]

AD_GROUPS = [
    {
        "name": "A — Parents & Family Comedy (18+, EUR 5/day)",
        "targeting": {
            "geolocations": GEOS,
            "interests": ["parenthood_v3", "family_v3", "animation_v3", "comedy_v3"],
            "communities": ["Parenting", "daddit", "Mommit", "cartoons"],
            "expand_targeting": False,
            "locations": ["FEED", "COMMENTS_PAGE"],
            "platforms": ["ALL"],
            "view_modes": ["ALL"],
        },
        "ads": [
            {
                "name": "Parents — Start Here (Subreddit)",
                "post_id": "t3_1yza8dq",
                "click_url": "https://www.reddit.com/r/CrimeKickers/comments/1yz9p0x/welcome_to_rcrimekickers_a_robot_thinks_hes_a/",
            },
            {
                "name": "Parents — Part One (YouTube UTM)",
                "post_id": "t3_1yza8so",
                "click_url": "https://youtu.be/Bwq8cD5vGCU?utm_source=reddit&utm_medium=paid&utm_campaign=ck_launch&utm_content=parents_yt",
            },
        ],
    },
    {
        "name": "B — Indie Animation, Comics & Blender (18+, EUR 5/day)",
        "targeting": {
            "geolocations": GEOS,
            "interests": ["animation_v3", "comics_v3", "superhero_v3", "filmmaking_v3", "digital_art_v3"],
            "communities": ["animation", "IndieAnimation", "comics", "blender", "cartoons"],
            "expand_targeting": False,
            "locations": ["FEED", "COMMENTS_PAGE"],
            "platforms": ["ALL"],
            "view_modes": ["ALL"],
        },
        "ads": [
            {
                "name": "Indie Anim — BTS Concept to 3D",
                "post_id": "t3_1yza8ua",
                "click_url": "https://youtu.be/Bwq8cD5vGCU?utm_source=reddit&utm_medium=paid&utm_campaign=ck_launch&utm_content=indie_bts",
            },
            {
                "name": "Indie Anim — Wind Vision Hook",
                "post_id": "t3_1yza8vr",
                "click_url": "https://youtu.be/Bwq8cD5vGCU?utm_source=reddit&utm_medium=paid&utm_campaign=ck_launch&utm_content=indie_wind",
            },
        ],
    },
]


class AdsClient:
    def __init__(self):
        self.app = ra.load_app()
        self.token = ra.refresh_access_token(self.app, ra.PROFILES["ads"]["token_key"])
        self.ua = ra.user_agent(self.app["username"])

    def req(self, method: str, path: str, payload=None):
        headers = {
            "Authorization": f"Bearer {self.token}",
            "User-Agent": self.ua,
            "Content-Type": "application/json",
        }
        body = json.dumps({"data": payload}).encode() if payload is not None else None
        req = Request(f"{ra.ADS_API}{path}", data=body, headers=headers, method=method)
        try:
            with urlopen(req, timeout=30) as r:
                return json.load(r)
        except HTTPError as e:
            err = e.read().decode("utf-8", errors="replace")[:600]
            raise RuntimeError(f"{method} {path} -> HTTP {e.code}: {err}") from None


def create_draft(c: AdsClient):
    # Check existing campaigns so script is idempotent
    camps = c.req("GET", f"/api/v3/ad_accounts/{AD_ACCOUNT_ID}/campaigns").get("data", [])
    camp = next((x for x in camps if x.get("name") == CAMPAIGN_NAME), None)
    if camp:
        cid = camp["id"]
        print(f"Campaign already exists: {cid} ({camp.get('configured_status')})")
    else:
        res = c.req("POST", f"/api/v3/ad_accounts/{AD_ACCOUNT_ID}/campaigns", {
            "name": CAMPAIGN_NAME,
            "objective": "CLICKS",
            "funding_instrument_id": FUNDING_ID,
            "configured_status": "PAUSED",
            "is_campaign_budget_optimization": False,
        })
        camp = res["data"]
        cid = camp["id"]
        print(f"Created PAUSED campaign: {cid}")

    existing_groups = c.req("GET", f"/api/v3/ad_accounts/{AD_ACCOUNT_ID}/ad_groups").get("data", [])
    existing_ads = c.req("GET", f"/api/v3/ad_accounts/{AD_ACCOUNT_ID}/ads").get("data", [])
    start_time = (datetime.now(timezone.utc) + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0).isoformat().replace("+00:00", "Z")

    for spec in AD_GROUPS:
        grp = next((g for g in existing_groups if g.get("campaign_id") == cid and g.get("name") == spec["name"]), None)
        if grp:
            gid = grp["id"]
            print(f"  Ad group exists: {gid} ({spec['name']})")
        else:
            res = c.req("POST", f"/api/v3/ad_accounts/{AD_ACCOUNT_ID}/ad_groups", {
                "name": spec["name"],
                "campaign_id": cid,
                "configured_status": "PAUSED",
                "bid_strategy": "BIDLESS",
                "bid_type": "CPC",
                "goal_type": "DAILY_SPEND",
                "goal_value": DAILY_MICRO,
                "start_time": start_time,
                "targeting": spec["targeting"],
            })
            grp = res["data"]
            gid = grp["id"]
            print(f"  Created PAUSED ad group: {gid} | {spec['name']}")

        for ad_spec in spec["ads"]:
            ad = next((a for a in existing_ads if a.get("ad_group_id") == gid and a.get("name") == ad_spec["name"]), None)
            if ad:
                print(f"    Ad exists: {ad['id']} ({ad_spec['name']})")
                continue
            try:
                res = c.req("POST", f"/api/v3/ad_accounts/{AD_ACCOUNT_ID}/ads", {
                    "name": ad_spec["name"],
                    "ad_group_id": gid,
                    "configured_status": "PAUSED",
                    "post_id": ad_spec["post_id"],
                    "click_url": ad_spec["click_url"],
                })
                print(f"    Created PAUSED ad: {res['data']['id']} | {ad_spec['name']}")
            except RuntimeError as e:
                print(f"    Ad create note ({ad_spec['name']}): {e}")


def show_status(c: AdsClient):
    camps = c.req("GET", f"/api/v3/ad_accounts/{AD_ACCOUNT_ID}/campaigns").get("data", [])
    print(f"Campaigns in {AD_ACCOUNT_ID}: {len(camps)}")
    for camp in camps:
        print(f"  - {camp['id']} | {camp['name']} | cfg={camp['configured_status']} | eff={camp['effective_status']} | cap={camp.get('spend_cap')}")
    grps = c.req("GET", f"/api/v3/ad_accounts/{AD_ACCOUNT_ID}/ad_groups").get("data", [])
    print(f"Ad Groups: {len(grps)}")
    for g in grps:
        print(f"  - {g['id']} | {g['name']} | cfg={g['configured_status']} | daily={g.get('goal_value')}")
    ads = c.req("GET", f"/api/v3/ad_accounts/{AD_ACCOUNT_ID}/ads").get("data", [])
    print(f"Ads: {len(ads)}")
    for a in ads:
        print(f"  - {a['id']} | {a['name']} | cfg={a['configured_status']} | post={a.get('post_id')} | url={a.get('click_url')}")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    c = AdsClient()
    if cmd == "create":
        create_draft(c)
    elif cmd == "status":
        show_status(c)
    else:
        print(__doc__.strip())
        sys.exit(2)


if __name__ == "__main__":
    main()
