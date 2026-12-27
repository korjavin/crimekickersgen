"""Private channel reporting. Run with 'connect' on the Mac, then 'collect' daily."""
import base64
import hashlib
import json
import os
import secrets
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from youtube import API, key

CHANNEL = 'UC0VYbOjQxoHuBpKAMs7n3iA'
TOKEN = 'secrets/crimekickers/youtube-analytics-readonly'
SCOPES = {API + 'auth/' + s for s in ('youtube.readonly', 'yt-analytics.readonly')}
REPORTS = 'https://youtubeanalytics.googleapis.com/v2/reports'
OUT = Path.home() / 'Library/Application Support/CrimeKickers/Analytics'


def request(url, token=None, form=None, **params):
    headers = {'Authorization': 'Bearer ' + token} if token else {}
    body = urlencode(form).encode() if form else None
    try:
        with urlopen(Request(url + ('?' + urlencode(params) if params else ''), body, headers), timeout=45) as r:
            return json.load(r)
    except HTTPError as e:
        try:
            error = json.load(e)['error']
            reason = error.get('status', '') if isinstance(error, dict) else error
            if isinstance(error, dict) and error.get('details'):
                reason = error['details'][0].get('reason', reason)
        except (ValueError, KeyError, TypeError):
            reason = 'request failed'
        raise RuntimeError(f'HTTP {e.code} {reason}') from None


def authorize(app, **fields):
    result = request(app['token_uri'], form=dict(client_id=app['client_id'],
                     client_secret=app['client_secret'], **fields))
    if set(result.get('scope', '').split()) != SCOPES:
        raise RuntimeError('Expected only the two read-only grants')
    info = request(API+'youtube/v3/channels', result['access_token'], part='statistics,contentDetails', mine='true')
    if [c['id'] for c in info['items']] != [CHANNEL]:
        raise RuntimeError('Select @crimekickers. Nothing saved.')
    return result, info['items'][0]


def connect(app):
    state, verifier = secrets.token_urlsafe(32), secrets.token_urlsafe(48)
    proof = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
    class Callback(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            q = parse_qs(urlsplit(self.path).query)
            if q.get('state') != [state]:
                self.send_error(404)
                return
            self.server.code = q.get('code', [''])[0]
            self.send_response(200)
            self.send_header('Content-Type','text/plain; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write('Ответ Google получен. Вернитесь в Codex для проверки.'.encode())

    with HTTPServer(('127.0.0.1', 0), Callback) as server:
        server.timeout = 3
        redirect = f'http://127.0.0.1:{server.server_port}/'
        url = app['auth_uri'] + '?' + urlencode(dict(client_id=app['client_id'], redirect_uri=redirect,
              response_type='code', scope=' '.join(sorted(SCOPES)), access_type='offline',
              prompt='consent select_account', state=state, code_challenge=proof, code_challenge_method='S256'))
        subprocess.run(['open',url], check=True)
        print('Waiting for Google consent', flush=True)
        deadline = time.monotonic()+900
        while not hasattr(server, 'code') and time.monotonic()<deadline:
            server.handle_request()
        if not getattr(server, 'code', None):
            raise RuntimeError('No consent received')
        grant, _ = authorize(app, code=server.code, code_verifier=verifier, redirect_uri=redirect,
                             grant_type='authorization_code')
    subprocess.run(['kv','set',TOKEN], input=grant['refresh_token'], text=True, check=True, capture_output=True)
    if key(TOKEN) != grant['refresh_token']:
        raise RuntimeError('Stash verification failed')
    print('Read-only grant saved for @crimekickers')


def collect(app):
    try:
        refresh = key(TOKEN)
    except subprocess.CalledProcessError:
        sys.exit("Read-only grant unavailable. Run channel_stats.py connect.")
    grant, channel = authorize(app, refresh_token=refresh, grant_type='refresh_token')
    token = grant['access_token']
    now = datetime.now(timezone.utc)
    end = now.astimezone(ZoneInfo('America/Los_Angeles')).date() - timedelta(days=1)
    start = end - timedelta(days=27)
    result = dict(at=now.isoformat(), channel=channel['statistics'], public={}, reports={}, errors={},
                  excludeFromBaseline=['2026-12-25','2026-12-26','2026-12-27'])
    page = {}
    while True:
        items = request(API+'youtube/v3/playlistItems', token, part='contentDetails', maxResults=50,
                        playlistId=channel['contentDetails']['relatedPlaylists']['uploads'], **page)
        ids = ','.join(i['contentDetails']['videoId'] for i in items['items'])
        if ids:
            videos = request(API+'youtube/v3/videos', token, part='snippet,status,statistics', id=ids)
            for video in videos['items']:
                if video['status']['privacyStatus']=='public':
                    result['public'][video['id']] = dict(title=video['snippet']['title'],
                        published=video['snippet']['publishedAt'], counters=video['statistics'])
        if not items.get('nextPageToken'):
            break
        page = {'pageToken':items['nextPageToken']}

    def report(name, dimension, metrics, **extra):
        try:
            data = request(REPORTS, token, ids='channel==MINE', startDate=str(start), endDate=str(end),
                           dimensions=dimension, metrics=metrics, **extra)
            result['reports'][name] = dict(columns=[c['name'] for c in data['columnHeaders']],
                                           rows=data.get('rows', []))
        except RuntimeError as err:
            result['errors'][name] = str(err)

    metrics = 'views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,subscribersLost'
    result.update(start=str(start), end=str(end))
    report('daily', 'day', metrics)
    if not result['errors']:
        report('videos', 'video', metrics, sort='-views', maxResults=200)
        report('countries', 'country', 'views,estimatedMinutesWatched')
        report('traffic', 'insightTrafficSourceType', 'views,estimatedMinutesWatched')
        for vid in result['public']:
            if vid in ('Bwq8cD5vGCU','YG8TkYK6H24','YxtPYmvsg3Y'):
                report('retention-'+vid,'elapsedVideoTimeRatio','audienceWatchRatio',filters='video=='+vid)
                report('traffic-'+vid,'insightTrafficSourceType','views,estimatedMinutesWatched',filters='video=='+vid)
    OUT.mkdir(parents=True, exist_ok=True, mode=0o700)
    path = OUT / now.strftime('%Y-%m-%d.json')
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(result, indent=2))
    temp.replace(path)
    print(now.isoformat(), 'public videos',len(result['public']),
          'rows', {k:len(v['rows']) for k,v in result['reports'].items()}, result['errors'])
    if result['errors']:
        sys.exit(1)


if __name__ == '__main__':
    os.umask(0o077)
    app = json.loads(key('youtube/client_secret'))['installed']
    if sys.argv[1:] == ['connect']:
        connect(app)
        collect(app)
    elif sys.argv[1:] == ['collect']:
        collect(app)
    else:
        sys.exit(__doc__)
