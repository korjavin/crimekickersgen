"""Write the original captions, then check all three local tracks using NumPy."""

import hashlib
import json
import re
import subprocess as sp

import numpy as np

from captions import write
from check import millis
from record import OUT, source
from seven_audio import BOARD, FRAMES, OPENING, RECAP_START, ROOT, effects, plan
from timeline import delivery


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def samples(path):
    raw = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            path,
            "-vn",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def corr(x, y):
    return float((x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum()))


def stats(path):
    args = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        path,
        "-vn",
        "-af",
        "ebur128=peak=true:framelog=verbose",
        "-f",
        "null",
        "-",
    ]
    log = sp.run(args, stderr=sp.PIPE, text=True, check=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[0-9.]+) LUFS", log)[-1])
    peak = float(re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", log)[-1])
    assert peak < 0
    return {"lufs": lufs, "peak": peak}


def english():
    blocks = [(2 / 24, 35 / 24, "It disobeyed."), (74 / 24, 98 / 24, "Show me.")]
    for a, take, _, text, letters in plan()[1]:
        t = round((a / 24 + 0.32) * 1000) / 1000
        cuts = {
            "seven_invite": "Pho-boman",
            "seven_chip": "that had learned",
            "seven_father": "He owned",
            "seven_frost": "Even for",
            "seven_more": "Make more",
        }
        if take in cuts:
            i = text.index(cuts[take])
            split = t + letters[i][1]
            blocks.append((t, split, text[:i].strip()))
            text = text[i:]
            start = split
        else:
            start = t
        blocks.append((start, t + letters[-1][2], text))
    blocks.extend(effects("en"))
    path = ROOT / "render/Part-Seven.en.srt"
    path.parent.mkdir(parents=True, exist_ok=True)
    write(7, blocks, path)
    return path


def verify(card_only=False):
    captions = english()
    card = BOARD / "seven-card.mp4"
    final = ROOT / "render/Part-Seven.mp4"
    movie = final if not card_only and final.exists() else card
    streams = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", movie]
        )
    )["streams"]
    video, audio = streams[:2]
    assert video["r_frame_rate"] == "24/1" and int(video["nb_frames"]) == FRAMES
    assert abs(float(audio["duration"]) - FRAMES / 24) < 0.002
    mix = samples(movie)
    if movie != card:
        base = samples(card)
        assert corr(mix[: FRAMES * 2000], base[: FRAMES * 2000]) > 0.985
    results = {
        "frames": FRAMES,
        "fps": 24,
        "seconds": float(audio["duration"]),
        "files": {},
        "sound": {},
        "opening": {},
    }
    takes = plan()[1]
    matches = {}
    for frame, take, *_ in takes:
        start = round((frame / 24 + 0.32) * 1000) * 48
        orig = samples(source(take))
        matches[take] = corr(orig, mix[start : start + len(orig)])
    results["takes"] = matches
    assert min(matches.values()) > 0.4, sorted(matches.items(), key=lambda x: x[1])[:3]
    for lang in ("en", "de", "ru"):
        if lang == "en":
            path = movie
            srt = captions
            rec = next((OUT.parent / "film6/scout-film").glob("Crime*.mp4"))
            current = mix
        else:
            path = delivery(7).with_name(
                delivery(7).name.rsplit("-", 1)[0] + "-" + lang + ".m4a"
            )
            srt = path.with_suffix(".srt")
            rec = OUT.parent / lang / "6.wav"
            current = samples(path)
        results["files"][path.name] = sha(path)
        results["files"][srt.name] = sha(srt)
        opening = samples(rec)[RECAP_START * 2000 : (RECAP_START + OPENING) * 2000]
        results["opening"][lang] = corr(opening, current[: len(opening)])
        assert results["opening"][lang] > 0.97
        results["sound"][lang] = stats(path)
        assert abs(results["sound"][lang]["lufs"] - results["sound"]["en"]["lufs"]) < 2
        starts = []
        prev = 0
        for i, b in enumerate(srt.read_text().strip().split("\n\n"), 1):
            idx, interval, *body = b.splitlines()
            a, z = map(millis, interval.split(" --> "))
            assert int(idx) == i and prev <= a < z <= round(FRAMES * 1000 / 24)
            assert 1 <= len(body) <= 2 and all(0 < len(line) <= 42 for line in body)
            starts.append(a)
            prev = z
        for t in [
            2 / 24,
            74 / 24,
            *[f / 24 + 0.32 for f, *_ in takes],
            *[a for a, *_ in effects(lang)],
        ]:
            assert min(abs(t * 1000 - a) for a in starts) < 15, (lang, t)
        print(lang, len(starts), results["sound"][lang], results["opening"][lang])
    print("Weakest English match", min(matches.values()))
    (ROOT / "dub-audit.json").write_text(json.dumps(results, indent=2))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--card", action="store_true")
    verify(parser.parse_args().card)
