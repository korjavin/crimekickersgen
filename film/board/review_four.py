"""Run after make.py four. Write a portable illustrated reading copy and timed subtitles."""
import base64
import html
import json
import subprocess
from pathlib import Path
from shots_four import SHOTS, N, M, F, P, W, X, G

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out/film4"
voices = {N: "Narrator", M: "Tiebi", F: "Pho-boman", P: "Primm", W: "Windman", X: "Robot", G: "Neighbour"}


def stamp(t):
    sec, ms = divmod(round(t * 1000), 1000)
    minute, sec = divmod(sec, 60)
    return f"00:{minute:02}:{sec:02},{ms:03}"


def main():
    plan = json.loads((OUT / 'board/timeline.json').read_text())
    starts = {Path(path).stem: at / 24 for name in ('Narrator', 'Voices')
              for path, at, _ in plan['sound'][name]['clips']}
    items, panels, lines = [], [], []
    for (path, start, frames), (key, _, _, words, _) in zip(plan['picture'], SHOTS, strict=True):
        assert Path(path).stem == key
        thumb = subprocess.check_output(['magick', HERE / f'pics/{key}.png', '-thumbnail', '720x405',
                                         '-quality', '83', 'jpg:-'])
        caption = []
        for i, (who, text) in enumerate(words):
            token = f'{key}_{i}'
            data = json.loads((HERE.parent / f'sound/board/{token}.json').read_text())
            assert data['said'] == [who, text]
            at = starts[token]
            end = min((start+frames)/24, at+max(data['letters'][-1][-1]+.25, 1.15, len(text)/18))
            items.append((at, end, text))
            caption.append(f'<b>{voices[who]}</b> {html.escape(text)}')
        lines.append(key + ' ' + ' '.join(f'{voices[who]}: {line}' for who, line in words))
        panels.append(f'<article><img src="data:image/jpeg;base64,{base64.b64encode(thumb).decode()}">'
                      f'<header>{key} · {stamp(start/24)[3:8]} · {frames/24:.1f}s</header>'
                      f'{"<br>".join(caption)}</article>')
    assert len(items) == len(starts)
    cues = []
    for i, (at, end, text) in enumerate(items):
        if i+1 < len(items):
            end = min(end, items[i+1][0]-.06)
        assert end > at
        cues.append(f'{i+1}\n{stamp(at)} --> {stamp(end)}\n{text}\n')
    (OUT / 'board.srt').write_text('\n'.join(cues))
    (OUT / 'lines.txt').write_text('\n'.join(lines))
    (OUT / 'panels.html').write_text("""<!doctype html><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Crime Kickers · Part Four</title>
<style>body{background:#151226;color:#fff4de;font:17px/1.5 system-ui;margin:3vw}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,365px),1fr));gap:2em 1em}
img{width:100%;display:block}header{font:600 15px monospace;color:#ffba51;margin:.7em 0}
b{color:#97dbef}article{break-inside:avoid}
@media print{body,b,header{background:white;color:black}main{display:block}article{margin-bottom:1em}}</style>
<h1>Crime Kickers · Part Four</h1><main>""" + ''.join(panels) + '</main>')


if __name__ == '__main__':
    main()
