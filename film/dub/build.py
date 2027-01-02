"""Audio only. Run with numpy and ffmpeg. Export M4A to languages/ and keep work files under out/."""

import json
import subprocess as sp
import sys
from functools import lru_cache

import eight_audio
import numpy as np
import scout_audio
import seven_audio
from record import CODE, FILM, OUT, lines
from timeline import TOTAL, delivery, early, schedule

R = 48000
U = 2000
FF = ["ffmpeg", "-v", "error", "-y", "-threads", "1"]
RAW = ["-ar", "48000", "-ac", "2", "-f", "f32le"]


@lru_cache(20)
def audio(path, fx="anull"):
    raw = sp.check_output(FF + ["-i", str(path), "-af", fx, *RAW, "-"])
    return np.frombuffer(raw, "<f4").reshape(-1, 2)


def bed(n):
    if n == 8:
        return audio(eight_audio.backing()).copy()
    if n == 7:
        return audio(seven_audio.backing()).copy()
    if n == 6:
        backing = audio(scout_audio.backing())
        size = TOTAL[n] * U
        assert abs(len(backing) - size) < U
        track = np.zeros((size, 2), dtype=np.float32)
        track[: min(size, len(backing))] = backing[:size]
        assert not np.any(track[: scout_audio.OPENING * U])
        return track
    if n <= 3:
        track = np.zeros((TOTAL[n] * U, 2), "f")
        spoken = lines(n)
        for a, name, g, end, fade in early(n):
            if name.split("/")[-1] in spoken:
                continue
            path = FILM / "sound" / (name + ".mp3")
            assert not path.with_suffix(".json").exists(), path
            start = a * U
            length = (end - a) * U
            clip = audio(path)[:length].copy()
            if fade:
                t = max(0, length - R // 2)
                if len(clip) > t:
                    clip[t:] *= np.linspace(1, 0.5, len(clip) - t)[:, None]
            track[start : start + len(clip)] += clip * g
        return track
    if n == 4:
        import dinner as d

        old = d.out
        read = d.read

        def silent(key):
            wave, text = read(key)
            return np.zeros_like(wave), text

        d.out = OUT
        d.name = "bed4"
        d.read = silent
        try:
            plan = d.mix()
        finally:
            d.read = read
            d.out = old
        assert list(map(list, plan)) == json.loads(
            (old / "Dinner-pilot-edit.json").read_text()
        )
        bed4 = audio(OUT / "bed4-mix.m4a")[: 5907 * U]
        start = 3378 * U
        insert = audio(old / "Dinner-choice-mix.m4a")[start : start + 144 * U]
        return np.concatenate([bed4[:start], insert, bed4[start:]])
    import encore_finish as e

    e.OUT = OUT
    e.captions = list
    # The opening is also the ending of Four. Its dubbed version includes the original FX.
    opening = audio(OUT / "4.wav")[-332 * U :]
    sp.run(
        FF + RAW + ["-i", "-", OUT / "invitation.wav"],
        input=opening.tobytes(),
        check=True,
    )
    e.mix()
    return audio(OUT / "mix.wav").copy()


def voice(k, limit, lo, hi):
    path = OUT / "takes" / (k.rstrip("<>") + ".mp3")
    fx = "lowpass=f=1800" if k == "506c_1" else "anull"
    if k == "eight_tiny":
        fx = "asetrate=55000,aresample=48000"
    if k in scout_audio.LOW:
        fx = "apad=pad_dur=0.12,aresample=48000,asetrate=40320,aresample=48000,atempo=1.190476"
    x = audio(path, fx)[round(lo * R) : round(hi * R)].copy()
    active = np.where(abs(x[:, 0]) > max(0.0003, np.max(abs(x)) * 0.004))[0]
    assert len(active) > 0, k
    x = x[: active[-1] + 1 + round(0.065 * R)]
    if len(x) > limit * R:
        x = x[max(0, min(active[0] - 960, len(x) - int(limit * R))) :]
    tempo = max(1, len(x) / (limit * R))
    if tempo > 1:
        assert tempo < 1.17, (k, tempo)
        raw = sp.check_output(
            FF + RAW + ["-i", "-", "-af", f"atempo={tempo:.6f}", *RAW, "-"],
            input=x.tobytes(),
        )
        x = np.frombuffer(raw, "<f4").reshape(-1, 2).copy()
    assert len(x) < (limit + 0.05) * R, k
    ramp = np.linspace(0, 1, 240)[:, None]
    x[:240] *= ramp
    x[-240:] *= ramp[::-1]
    chunks = x[: len(x) // 960 * 960].reshape(-1, 1920)
    power = np.mean(chunks**2, axis=1)
    rms = np.sqrt(power[power > power.max() * 0.01].mean())
    x *= 0.114 / rms
    return x, tempo


def build(n):
    rows = list(schedule(n))
    seq = bed(n)
    assert len(seq) == TOTAL[n] * U
    # Smooth reduction only where the effects or score would mask dialogue.
    block = R // 10
    size = len(seq) // block
    power = np.sqrt(np.mean(seq[: size * block].reshape(size, -1) ** 2, axis=1))
    cap = np.full(size, 0.095)
    for a, k, t, lo, hi in rows:
        cap[max(0, a * U // block - 1) : int((a * U + (hi - lo) * R) / block) + 2] = (
            0.032
        )
    gain = np.minimum(1, cap / np.maximum(power, 0.00001))
    for j in range(1, len(gain)):
        gain[j] = min(gain[j], gain[j - 1] * 1.18)
    for j in range(len(gain) - 2, -1, -1):
        gain[j] = min(gain[j], gain[j + 1] * 1.5)
    for j in range(size):
        seq[j * block : (j + 1) * block] *= np.linspace(
            gain[j], gain[min(j + 1, size - 1)], block
        )[:, None]
    if n == 6:
        length = scout_audio.OPENING * U
        tag = audio(OUT / "5.wav")
        assert len(tag) == TOTAL[5] * U
        seq[:length] = tag[-length:]
    if n == 7:
        first = seven_audio.RECAP_START * U
        length = seven_audio.OPENING * U
        seq[:length] = audio(OUT / "6.wav")[first : first + length]
    report = []
    for a, k, t, lo, hi in rows:
        x, speed = voice(k, t, lo, hi)
        seq[a * U : a * U + len(x)] += x
        report.append([a, k, len(x), speed])
    (OUT / f"{n}-timing.json").write_text(json.dumps(report))
    # Limit peaks without moving the first sample.
    sp.run(
        FF
        + RAW
        + [
            "-i",
            "-",
            "-af",
            "alimiter=limit=0.82:level=0:latency=1",
            "-c:a",
            "pcm_s24le",
            OUT / f"{n}.wav",
        ],
        input=seq.tobytes(),
        check=True,
    )
    path = delivery(n)
    path.parent.mkdir(exist_ok=True)
    sp.run(
        FF
        + [
            "-i",
            OUT / f"{n}.wav",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-metadata:s:a:0",
            f"language={CODE}",
            path,
        ],
        check=True,
    )
    y = audio(path)
    assert abs(len(y) - len(seq)) < 1025
    corr = []
    for a, k, t, lo, hi in rows:
        x, _ = voice(k, t, lo, hi)
        v = x[:, 0]
        w = y[a * U : a * U + len(v), 0]
        corr.append((float(v @ w / np.sqrt((v @ v) * (w @ w))), k))
    print(
        n,
        len(rows),
        len(seq) / R,
        "peak",
        abs(y).max(),
        "max speed",
        max(r[-1] for r in report),
        "weakest",
        sorted(corr)[:4],
        flush=True,
    )
    assert min(corr)[0] > 0.40


if __name__ == "__main__":
    for n in list(map(int, sys.argv[1:])):
        build(n)
