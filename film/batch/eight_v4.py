"""Private audience revision. Keep the approved source offsets and earlier masters."""

import sys
import eight_cut as old
import eight_review as review

base = old.base / "v4"
previous = old.base / "packed"
cache = old.cache = base / "packed"
cache.mkdir(parents=True, exist_ok=True)
reuse = {"chip", "knight", "tram", "again", "legs", "spider", "end8", "tag"}


def sequence():
    yield 1, "breakin", 72, 1
    for f, k, n, first in old.sequence():
        if k == "birthday" and (base / "render/button/f_0190.png").exists():
            yield f + 72, "button", 190, 1
            f, n, first = f + 190, n - 190, 191
        yield f + 72, k, n, first


def folder(k):
    if k == "knight":
        return old.base / "chess/pilot4"
    key = {"operator": "signal", "trip": "journey", "revenge": "rise"}.get(k, k)
    return (old.base if k in reuse else base) / "render" / key


def assemble(part):
    paths = []
    pos = 1
    for f, k, n, first in sequence():
        assert pos == f
        pos += n
        if k in reuse:
            name = k if k != "chip" else f"chip-{first}"
            p = previous / (name + ".mp4")
        else:
            if part and not (folder(k) / f"f_{first + n - 1:04d}.png").exists():
                continue
            p = old.pack(f"{k}-{first}", folder(k), n, first)
        assert old.count(p) == n, p
        paths.append(p)
    assert pos == 7600
    if part:
        return
    listing = base / "master.list"
    listing.write_text("".join(f"file '{p}'\n" for p in paths))
    for lang, code in (("ru", "rus"), ("en", "eng"), ("de", "deu")):
        dest = base / f"eight-{lang}.mp4"
        old.ff(
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            listing,
            "-i",
            base / lang / "mix.m4a",
            "-i",
            base / lang / "mix.srt",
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
            f"language={code}",
            "-disposition:s:0",
            "0",
            "-movflags",
            "+faststart",
            dest,
        )
        assert old.count(dest) == 7599
        old.ff("-xerror", "-i", dest, "-f", "null", "-")
        print(lang, "verified", flush=True)


def preview(name, start, stop):
    """Use complete scene boundaries and the matching slice of the Russian mix."""
    listing = base / (name + ".list")
    rows = [(f, k, n, i) for f, k, n, i in sequence() if start <= f < stop]
    assert rows[0][0] == start and sum(n for _, _, n, _ in rows) == stop - start
    files = [old.pack(f"{k}-{i}", folder(k), n, i) for _, k, n, i in rows]
    listing.write_text("".join(f"file '{p}'\n" for p in files))
    dest = base / (name + "-ru.mp4")
    old.ff(
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        listing,
        "-ss",
        (start - 1) / 24,
        "-t",
        (stop - start) / 24,
        "-i",
        base / "ru/mix.m4a",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        dest,
    )
    assert old.count(dest) == stop - start


if __name__ == "__main__":
    if "radio" in sys.argv:
        preview("radio", 4651, 5486)
    if "open" in sys.argv:
        preview("open", 1, 975)
    if "pack" in sys.argv:
        assemble(True)
    if "all" in sys.argv:
        assemble(False)
    if "review" in sys.argv:
        review.sheets(base / "eight-en.mp4", cache, list(sequence()), folder)
