"""Audit current Part Seven footage. Keep missing shots visible to the editor."""

import json
import subprocess as sp

from review_cuts import check
from seven_run import dest, ff, shots, work


def audit():
    ready = []
    missing = []
    manifest = []
    bad = []
    start = 0
    for k, n, u in shots:
        d = dest / k
        report = (work / "end7" if k == "credits" else d) / "review.json"
        if (d / "shot.mp4").exists() and (d / "sheet.jpg").exists():
            ready.append(k)
            if report.exists():
                manifest.append([k, start, n, str(report), u])
            elif u != "existing":
                bad.append(k)
        else:
            missing.append(k)
            if (d / "render.log").is_file() and "Traceback" in (
                d / "render.log"
            ).read_text():
                bad.append(k)
        start += n
    issues = check(manifest)
    (dest / "findings.json").write_text(json.dumps(issues, indent=2))
    print(
        sum(n for k, n, u in shots if k in ready),
        "of",
        start,
        "frames;",
        len(ready),
        "finished;",
        len(missing),
        "remaining",
    )
    print("check:", bad, "missing:", missing)
    print(
        "geometry:",
        [
            (i["shot"], i["kind"])
            for i in issues
            if "body/" in i["kind"] or "prop/" in i["kind"] or "surface/" in i["kind"]
        ],
    )
    if not missing:
        full = dest / "Part-Seven.mp4"
        if not full.exists():
            return
        for i in range(0, len(shots), 12):
            times = [
                sum(n for _, n, _ in shots[:j])
                for j in range(i, min(i + 12, len(shots)))
                if j
            ]
            select = "+".join(
                f"eq(n\\,{t + offset})" for t in times for offset in (-12, -1, 0, 12)
            )
            ff(
                "-reinit_filter",
                "0",
                "-i",
                full,
                "-vf",
                f"select={select},scale=256:144,tile=4x{len(times)}:padding=2,format=yuvj420p",
                "-frames:v",
                1,
                dest / f"cuts-{i:02}.jpg",
            )
        sp.run(
            ["ffmpeg", "-v", "error", "-xerror", "-i", full, "-f", "null", "-"],
            check=True,
        )


if __name__ == "__main__":
    audit()
