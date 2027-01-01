"""Apply localized metadata and the English cover to one existing review upload."""
import argparse
import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

from channel_stats import CHANNEL, TOKEN, authorize, request
from youtube import API, WIDE, key


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    job = json.loads(args.manifest.read_text())
    vid, texts = job['id'], job['texts']
    require(set(texts) == {'en', 'de', 'ru'}, 'Expected en/de/ru')
    for lang, entry in texts.items():
        require(set(entry) == {'title', 'description'} and 0 < len(entry['title']) <= 100
                and 0 < len(entry['description'].encode()) <= 5000, 'Invalid text ' + lang)
        blob = (args.manifest.parent / (lang + '.jpg')).read_bytes()
        require(blob.startswith(b'\xff\xd8') and len(blob) < 2000000, 'Check JPEG ' + lang)
    app = json.loads(key('youtube/client_secret'))['installed']
    reader, _ = authorize(app, refresh_token=key(TOKEN), grant_type='refresh_token')

    def read(lang):
        items = request(API+'youtube/v3/videos', reader['access_token'], id=vid, hl=lang,
                        part='snippet,status,localizations,contentDetails')['items']
        require(len(items) == 1 and items[0]['id'] == vid, 'Check target ID')
        return items[0]

    old = read('en')
    s = old['snippet']
    require(s['channelId'] == CHANNEL and s['title'] == job['expected_title']
            and old['contentDetails']['duration'] == job['duration']
            and old['status']['privacyStatus'] in ('private', 'unlisted')
            and old['status']['uploadStatus'] == 'processed'
            and s.get('defaultLanguage', 'en') == 'en', 'Target mismatch')
    snippet = {k: s[k] for k in ('categoryId', 'defaultAudioLanguage') if k in s}
    snippet.update(texts['en'], defaultLanguage='en', tags=job['tags'])
    translations = {**old.get('localizations', {}), **texts}
    print('Checked', vid, job['duration'], old['status']['privacyStatus'], s['title'])
    if not args.apply:
        return
    token = request(app['token_uri'], form=dict(client_id=app['client_id'],
                    client_secret=app['client_secret'], refresh_token=key(WIDE),
                    grant_type='refresh_token'))['access_token']

    def send(path, method, mime, body):
        headers = {'Authorization': 'Bearer '+token, 'Content-Type': mime}
        with urlopen(Request(API+path, body, headers, method=method), timeout=60) as response:
            return json.load(response)

    payload = dict(id=vid, snippet=snippet, localizations=translations)
    result = send('youtube/v3/videos?part=snippet,localizations', 'PUT',
                  'application/json', json.dumps(payload).encode())
    require(result['id'] == vid, 'Check metadata response')
    send('upload/youtube/v3/thumbnails/set?uploadType=media&videoId='+vid,
         'POST', 'image/jpeg', (args.manifest.parent / 'en.jpg').read_bytes())
    for delay in (2, 5, 12):
        time.sleep(delay)
        versions = {lang: read(lang) for lang in texts}
        current = versions['en']
        require(current['status'] == old['status'] and
                current['contentDetails']['caption'] == old['contentDetails']['caption'],
                'Review status or captions changed')
        if (all(v['snippet']['localized'] == texts[k] for k, v in versions.items())
                and set(current['snippet'].get('tags', [])) == set(job['tags'])
                and current['contentDetails'].get('hasCustomThumbnail')
                and current['localizations'] == translations):
            print('Verified languages, tags, custom thumbnail, status and captions')
            return
    raise SystemExit('Readback incomplete. Inspect the video before retrying.')


if __name__ == '__main__':
    main()
