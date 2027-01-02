"""Private offline review copies. Preserve the English video stream and caption timing."""

import hashlib
import json
import subprocess as sp

from eight_cut import base, count, ff


def digest(path):
    with path.open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def verify(path):
    meta = json.loads(
        sp.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
        )
    )
    video, audio = meta["streams"][:2]
    assert video["r_frame_rate"] == "24/1" and count(path) == 7527
    assert (video["width"], video["height"]) == (1920, 1080)
    assert audio["sample_rate"] == "48000" and audio["channels"] == 2
    assert all(abs(float(x["duration"]) - 7527 / 24) < 0.002 for x in (video, audio))
    ff("-xerror", "-i", path, "-f", "null", "-")


def main():
    movie = base / "eight-3d.mp4"
    verify(movie)
    files = [movie, movie.with_suffix(".srt")]
    for lang in ("ru", "de"):
        audio = base.parents[1] / "languages" / f"Crime-Kickers-08-local-3d-{lang}.m4a"
        subs = audio.with_suffix(".srt")
        target = base / f"eight-{lang}.mp4"
        ff(
            "-i",
            movie,
            "-i",
            audio,
            "-i",
            subs,
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-map",
            "2:s",
            "-c:v",
            "copy",
            "-c:a",
            "copy",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            f"language={'rus' if lang == 'ru' else 'deu'}",
            "-disposition:s:0",
            "0",
            "-movflags",
            "+faststart",
            target,
        )
        verify(target)
        files.extend([audio, subs, target])
    ff(
        "-ss",
        189.458333333,
        "-i",
        base / "eight-ru.mp4",
        "-map",
        "0:v",
        "-map",
        "0:a",
        "-t",
        36.083333,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        4,
        "-crf",
        16,
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        base / "radio-restored-ru.mp4",
    )
    assert count(base / "radio-restored-ru.mp4") == 866
    summary = {p.name: digest(p) for p in files}
    (base / "release").mkdir(exist_ok=True)
    (base / "release/files.json").write_text(json.dumps(summary, indent=2))
    print(len(files), "checked files")


if __name__ == "__main__":
    main()
