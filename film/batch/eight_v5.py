"""Part Eight. Replace the silent reaction and one voice-over in the reviewed edit."""

from pathlib import Path
import shutil
import sys

import eight_v4 as prior
import eight_cut as cut

sys.path.insert(0, str(cut.root / "board"))
import eight_performance as performance

old = prior.base
work = old.parent / "v5"
audio = work / "audio"
langs = {"en": "eng", "ru": "rus", "de": "deu"}
performance.out = audio
performance.changes["line17"] = (
    "Without Roti, GastroDefense robots couldn't take a single step.",
    "Без изобретений Ротти их роботы и шагу бы не сделали.",
    "Ohne Roti könnten die Roboter von Gastro Defense keinen Schritt machen.",
)
original_cues = performance.cues


def cues():
    for f, n, s in original_cues():
        yield f, 118 if s == "line17" else n, s


performance.cues = cues


def voice():
    performance.voices = {}
    for lang in langs:
        dest = audio / lang
        dest.mkdir(parents=True, exist_ok=True)
        for key in performance.tags:
            if key != "line17":
                for suffix in [".json", ".mp3"]:
                    src = old / lang / (key + suffix)
                    if not (dest / src.name).exists():
                        shutil.copyfile(src, dest / src.name)
        performance.perform((1918, 118, "line17", lang))


def mix():
    import eight_soundcut as sound

    # Keep the music and effect positions from the reviewed cut.
    bed = audio / "bed.wav"
    if not bed.exists():
        bed.symlink_to("../../v4/bed.wav")
    for lang in langs:
        sound.mix(lang)


check = work / "check"
ready = old.parent / "00 Готово"


def picture():
    check.mkdir(parents=True, exist_ok=True)
    cut.cache = check
    paths = []
    for row in (old / "master.list").read_text().splitlines():
        p = Path(row.split("'")[1])
        if p.name != "birthday-191.mp4":
            paths.append(p)
            continue
        # Both ends of the old cleanup shot were independent keyframes.
        cut.ff(
            "-i",
            p,
            "-map",
            "0:v",
            "-c",
            "copy",
            "-f",
            "segment",
            "-segment_times",
            "19.625,22.458333",
            "-reset_timestamps",
            "1",
            "-avoid_negative_ts",
            "disabled",
            check / "part%d.mp4",
        )
        parts = [check / f"part{i}.mp4" for i in range(3)]
        assert [cut.count(part) for part in parts] == [471, 68, 209]
        parts[1] = cut.pack("reaction", work / "reaction", 68, 662)
        paths.extend(parts)
    listing = check / "edit.list"
    listing.write_text("".join(f"file '{p}'\n" for p in paths))
    return listing


def assemble():
    listing = picture()
    ready.mkdir(exist_ok=True)
    for lang in ("ru", "en", "de"):
        track = audio / lang / "mix.m4a"
        movie = ready / f"eight-{lang}.mp4"
        cut.ff(
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            listing,
            "-i",
            track,
            "-i",
            track.with_suffix(".srt"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map",
            "2:s",
            "-c",
            "copy",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            "language=" + langs[lang],
            "-disposition:s:0",
            "0",
            "-movflags",
            "+faststart",
            movie,
        )
        assert cut.count(movie) == 7599
        cut.ff("-xerror", "-i", movie, "-f", "null", "-")
        print(lang, "verified", flush=True)


if __name__ == "__main__":
    if "voice" in sys.argv:
        voice()
    if "mix" in sys.argv:
        mix()
    if "all" in sys.argv:
        assemble()
