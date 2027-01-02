"""Review the actual joined edit. Reports keep local frame numbers and map to the master."""

import json

from eight_cut import base, cache, count, ff, sequence, shots
from review_cuts import check


def audit(order, cache, locate=None):
    units = {}
    for f, k, n, first in order:
        folder = base / "render" / {"operator": "signal", "trip": "journey"}.get(k, k)
        if f < 903:
            folder = (
                base
                / ("monitor" if k in ("who", "eight", "shrink", "years") else "heist")
                / k
            )
        if k == "revenge":
            folder = base / "render/rise"
        if k == "knight":
            folder = base / "chess/pilot4"
        if k == "silence":
            folder = base / "silence/v2"
        if locate:
            folder = locate(k)
        elif k == "birthday" and any(
            (base / "render/button" / f).is_file()
            for f in ("f_0190.png", "frames-rgba.mkv")
        ):
            units[base / "render/button"] = [(903, 190, 1)]
            f, n, first = 1093, 748, 191
        if k in ("end8", "legs", "tram", "again", "spider"):
            continue
        units.setdefault(folder, []).append((f, n, first))
    plan = []
    cuts = []
    flags = []
    for folder, ranges in units.items():
        path = folder / "review.json"
        report = json.loads(path.read_text())
        name = report["shot"]
        if name == "birthday" and folder.name == "button":
            name = "button"
            report["shot"] = name
            path = cache / "button.json"
            path.write_text(json.dumps(report))
        assert report["frames"] >= max(first + n - 1 for _, n, first in ranges)
        place = (
            "office"
            if name in ("deal", "revenge")
            else "lab"
            if name
            in ("arrival", "chess", "rug", "resign", "silence", "return", "trip")
            else "monitor"
            if name in ("who", "eight", "shrink", "years")
            else "heist"
            if name in {"breakin", *(k for k, _, _, _ in shots[:16])}
            else folder.parent.name
            if folder.parent.name in ("monitor", "heist")
            else name
        )
        plan.append([name, ranges[0][0], report["frames"], str(path), place])
        for kind, hit in report["hits"].items():
            peak = hit["peak"]
            match = next(
                (
                    f + peak - first
                    for f, n, first in ranges
                    if first <= peak < first + n
                ),
                None,
            )
            if match is not None:
                flags.append([match, name, kind, hit])
    for issue in check(plan):
        if "global_peak" not in issue:
            cuts.append(issue)
    (cache / "audits.json").write_text(json.dumps(plan))
    (cache / "joined.json").write_text(
        json.dumps({"crossings": cuts, "contacts": sorted(flags)}, indent=2)
    )
    print(len(plan), "reports", len(cuts), "boundaries", len(flags), "contacts")
    return [f - 1 for f, *_ in flags]


def sheets(movie=base / "eight-3d.mp4", cache=cache, order=None, locate=None):
    order = order or list(sequence())
    total = sum(row[2] for row in order)
    assert count(movie) == total
    peaks = audit(order, cache, locate)
    boundaries = {f for f, *_ in order} | {f + total - 7527 for _, f, *_ in shots}
    names = [
        ("screen", range(0, total, 36)),
        ("contacts", peaks),
        ("edits", [x for f in boundaries if f > 1 for x in (f - 2, f - 1)]),
    ]
    for name, ids in names:
        ids = sorted(set(ids))
        (cache / (name + ".json")).write_text(json.dumps([i + 1 for i in ids]))
        terms = [f"eq(n,{i})" for i in ids]
        # Bound ffmpeg expression recursion for large sets of cuts.
        select = (
            "not(mod(n,36))"
            if name == "screen"
            else "+".join(
                "(" + "+".join(terms[i : i + 16]) + ")" for i in range(0, len(ids), 16)
            )
        )
        ff(
            "-i",
            movie,
            "-vf",
            f"select='{select}',scale=288:162,tile=4x6",
            "-fps_mode",
            "passthrough",
            "-q:v",
            3,
            cache / (name + "-%02d.jpg"),
        )


if __name__ == "__main__":
    sheets()
