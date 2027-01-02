"""Mix the audience revision and write captions from the tagged performances."""

import json
import subprocess as sp
import sys

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dub"))

import captions
import eight_audio
import numpy as np
from build import audio
from eight_performance import base, cues, out, source, tags, text_for

total = 7599
rate = 48000
offset = 72


def take(s, lang):
    if s in tags:
        file = out / lang / (s + ".mp3")
        data = json.loads(file.with_suffix(".json").read_text())
        assert data["said"][1] == text_for(s, lang), s
        starts = [a * data["tempo"] for _, a, b in data["letters"]]
        return file, starts, data["tempo"]
    if lang == "en":
        file = source("eight_" + s)
        return (
            file,
            [
                a
                for c, a, b in json.loads(file.with_suffix(".json").read_text())[
                    "letters"
                ]
            ],
            1,
        )
    file = base.parent / lang / "takes" / ("eight_" + s + ".mp3")
    data = json.loads(file.with_suffix(".json").read_text())
    assert data["said"][1] == text_for(s, lang), s
    return file, data["alignment"]["character_start_times_seconds"], 1


def mix(lang):
    file = out / "bed.wav"
    y = audio(file).copy()
    assert len(y) == total * 2000
    blocks = []
    for start, end, caption in eight_audio.effects(lang):
        if start < 16:
            continue
        blocks.append((start + 3, end + 3, caption))
    blocks.append(
        (
            0.19,
            2.4,
            {
                "ru": "[Взламывают дверь]",
                "de": "[Tür wird aufgebrochen]",
                "en": "[Door bursts open]",
            }[lang],
        )
    )
    summary = []
    placements = []
    rows = list(cues())
    for (f, n, s), (nextf, _, _) in zip(rows, rows[1:] + [(7528, 0, "")]):
        file, times, tempo = take(s, lang)
        start = (f - 1 + offset + 3) * 2000
        limit = min(n / 24 - 0.158, (nextf - f) / 24 - 0.045)
        text = text_for(s, lang)
        raw = audio(file)
        voiced = np.flatnonzero(abs(raw[:, 0]) > 0.003)
        assert len(voiced), s
        end = min(len(raw), voiced[-1] + int(0.06 * rate))
        skip = 0
        if s == "tiny":
            tempo = 55000 / 44100
            x = audio(file, "asetrate=55000,aresample=48000").copy()
        else:
            if (
                lang != "en"
                or s in ("explain", "restore")
                or end > tempo * limit * rate
            ):
                skip = max(0, min(voiced[0] - 2400, end - int(limit * rate)))
                tempo = max(1, (end - skip) / (limit * rate))
            if tempo > 1.17:
                print("check speed", lang, s, round(tempo, 3), flush=True)
            fx = f"atrim=start_sample={skip}:end_sample={end},asetpts=PTS-STARTPTS,atempo={tempo:.6f}"
            # Trim after resampling to make the sample offsets unambiguous.
            x = audio(file, "aresample=48000," + fx).copy()
        if len(x) > int(limit * rate) + 2400:
            extra = x[int(limit * rate) :]
            assert not len(extra) or np.max(abs(extra)) < 0.035, (
                s,
                lang,
                len(extra) / rate,
            )
        x = x[: int(limit * rate)]
        chunks = x[: len(x) // 960 * 960].reshape(-1, 1920)
        energy = np.mean(chunks**2, axis=1)
        x *= 0.114 / np.sqrt(energy[energy > energy.max() * 0.01].mean())
        x[:288] *= np.linspace(0, 1, 288)[:, None]
        x[-576:] *= np.linspace(1, 0, 576)[:, None]
        y[start : start + len(x)] += x
        placements.append((start, s, x[:, 0].copy()))
        t = start / rate
        summary.append((s, t, len(x) / rate, float(tempo), int(skip)))
        for i, j in captions.passages(text, s):
            a = t + max(0, (times[i] - skip / rate) / tempo) if i else t
            b = (
                t + min((times[j] - skip / rate) / tempo, len(x) / rate)
                if j < len(text)
                else t + len(x) / rate
            )
            blocks.append(
                (
                    a,
                    b,
                    text[i:j]
                    .strip()
                    .replace("Fo-Boman", "Pho-boman")
                    .replace("Taibi", "Tiebi"),
                )
            )
    dest = out / lang / "mix.m4a"
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "f32le",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-i",
        "-",
        "-af",
        "alimiter=limit=0.82:level=0:latency=1",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-metadata:s:a:0",
        "language=" + {"en": "eng", "de": "deu", "ru": "rus"}[lang],
        dest,
    ]
    sp.run(cmd, check=True, input=y.tobytes())
    del y
    decoded = audio(dest)
    assert abs(len(decoded) - total * 2000) <= 1024
    scores = {}
    for start, s, v in placements:
        w = decoded[start : start + len(v), 0]
        scores[s] = float(v @ w / np.sqrt((v @ v) * (w @ w)))
    assert min(scores.values()) > 0.4
    captions.TOTAL[8] = total
    captions.write(8, blocks, dest.with_suffix(".srt"))
    (out / lang / "timing.json").write_text(
        json.dumps({"cues": summary, "scores": scores}, indent=2)
    )
    print(lang, len(scores), min(scores.values()), flush=True)
    audio.cache_clear()


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        if arg == "bed":
            eight_audio.backing(revised=True)
        else:
            mix(arg)
