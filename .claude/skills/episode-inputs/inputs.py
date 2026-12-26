#!/usr/bin/env python3
"""Paste sheets and (for existing comics) verbatim prompt extraction.

  python3 inputs.py sheet episodes/<slug>     # PASTE.md from whatever panels/*.prompt.txt exist
  python3 inputs.py episode S01E04            # existing vault comic -> panels/ + segments.json + sheet

New stories have no vault panel prompts: compose panels/N.prompt.txt by hand
(see SKILL.md), then run `sheet`.
"""
import json, pathlib, re, sys

VAULT = pathlib.Path.home() / "Projects" / "crimekickerslor"


def sheet(d):
    """Write PASTE.md listing every panel prompt and the clip it starts."""
    d = pathlib.Path(d)
    n = len(list((d / "panels").glob("*.prompt.txt")))
    if not n:
        sys.exit(f"no panels/*.prompt.txt in {d}")
    tf = d / "titles.json"
    titles = json.loads(tf.read_text()) if tf.exists() else []
    row = lambda i: f"| {i} | {titles[i-1] if i <= len(titles) else ''} | `panels/{i}.prompt.txt` | `panels/{i}.png` |"
    clip = lambda i: (f"| {i} | `panels/{i}.png` | "
                      + (f"`panels/{i+1}.png`" if i < n else "— (none, animate in place)")
                      + f" | `clips/{i}.txt` | `console/clip{i}.mp4` |")
    (d / "clips").mkdir(exist_ok=True)
    (d / "PASTE.md").write_text(f"""# {d.name} — console paste sheet

## 1. Images ({n}) — any image model, 16:9
Prompt = `*.prompt.txt`, negative prompt = `*.negative.txt`. Save each result at the
exact path in the last column.

| # | Keyframe | Prompt | Save as |
|---|---|---|---|
{chr(10).join(row(i) for i in range(1, n + 1))}

## 2. Clips ({n}) — ElevenLabs, Veo 3.1 (standard), 8s, 16:9, 720p, audio OFF

| # | Start frame | End frame | Prompt | Save as |
|---|---|---|---|---|
{chr(10).join(clip(i) for i in range(1, n + 1))}

## 3. Assemble
Put the produced narration at `narration.mp3` and one narration text per keyframe in
`segments.json`, then: `python3 spike/assemble.py {d}`
""")
    print(f"{d}/PASTE.md: {n} images, {n} clips")


def quote_after(lines, i):
    """Body of the first blockquote after line i, '>' stripped."""
    j = i + 1
    while j < len(lines) and not lines[j].startswith(">"):
        j += 1
    body = []
    while j < len(lines) and lines[j].startswith(">"):
        body.append(lines[j][1:].strip())
        j += 1
    return "\n".join(body).strip()


def panels(md):
    """One entry per GENAI PROMPT block, in document order (a 2-beat panel = 2 entries)."""
    lines, out, cur = md.splitlines(), [], None
    for i, l in enumerate(lines):
        s = l.strip()
        if l.startswith("### Panel"):
            cur = {"heading": s.lstrip("# ")}
            out.append(cur)
        elif cur and s == "**GENAI PROMPT**":
            cur["prompt"] = quote_after(lines, i)
        elif cur and s == "**NEGATIVE PROMPT**":
            cur["negative"] = quote_after(lines, i)
    return [p for p in out if p.get("prompt")]


def narration(md):
    """Texts under '## Panel-synced breakdown', in document order."""
    lines, out, inside = md.splitlines(), [], False
    for i, l in enumerate(lines):
        if l.startswith("## "):
            inside = "Panel-synced" in l
        elif inside and re.fullmatch(r"\*\*Panel .*\*\*", l.strip()):
            out.append(quote_after(lines, i))
    return out


def episode(ep, vault=VAULT):
    story = pathlib.Path(vault) / "Stories" / ep
    ps = panels(next(story.glob("* Panel Prompts.md")).read_text())
    segs = narration(next(story.glob("* Narration.md")).read_text())
    d = pathlib.Path("episodes") / ep.lower()
    (d / "panels").mkdir(parents=True, exist_ok=True)
    for i, p in enumerate(ps, 1):
        (d / "panels" / f"{i}.prompt.txt").write_text(p["prompt"] + "\n")
        (d / "panels" / f"{i}.negative.txt").write_text(p.get("negative", "") + "\n")
    if len(segs) != len(ps):
        print(f"WARN: {len(ps)} images vs {len(segs)} narration segments — fix segments.json by hand")
    (d / "segments.json").write_text(json.dumps(segs, indent=1, ensure_ascii=False))
    (d / "titles.json").write_text(json.dumps([p["heading"] for p in ps], indent=1, ensure_ascii=False))
    sheet(d)


def selfcheck():
    md = ("### Panel 1 — A\n**GENAI PROMPT**\n\n> style\n>\n> scene\n\n"
          "**NEGATIVE PROMPT**\n\n> no chibi\n\n### Per-panel timeline\n> ignored\n")
    p = panels(md)
    assert len(p) == 1 and p[0]["prompt"] == "style\n\nscene" and p[0]["negative"] == "no chibi", p
    n = narration("## Panel-synced breakdown\n\n**Panel 1 — A**\n> line one\n\n## Runtime\n**Panel 9 — X**\n> nope\n")
    assert n == ["line one"], n
    print("ok")


if __name__ == "__main__":
    cmd, *rest = sys.argv[1:] or ["--selfcheck"]
    {"sheet": sheet, "episode": episode, "--selfcheck": selfcheck}[cmd](*rest)
