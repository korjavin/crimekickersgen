#!/usr/bin/env python3
"""Everything that is said in a finished film, with the speaker, as a page for the vault: lines.py <film.srt> "<page.md>" "<title>" [two]
Only lines that the .srt has: what was cut from the film is not part of the story."""
import json, re, sys
from pathlib import Path

from film import FILM, SCENES, TWO

WHO = {"EOJFUKycSxq73dLDpesB": "Рассказчик", "1YYTlNs7nGf3sEaTb78E": "Тайби", "Jessica": "Дочка", "Eric": "Начальник", "Petra": "Повариха", "Bill": "Фо-бомен",
       "Will": "Виндман", "Liam": "Примм", "Callum": "Робот", "Alice": "Учительница", "Daniel": "Диктор"}
plain = lambda t: " " + " ".join(re.sub(r"[^a-z]+", " ", re.sub(r"\[.*?\]|'", "", t).lower().replace("tybee", "tiebi")).split()) + " "

srt, page, title = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
heard = plain(re.sub(r"(?m)^\d+$|^.*-->.*$", "", srt.read_text()))
rows, start = [], 0                                                         # start: where the scene begins in the words of the film
for n, parts in (TWO if "two" in sys.argv else SCENES).items():
    ends = [start]
    code = "".join((FILM / "scenes" / f"{p}.py").read_text() for p in sorted({p.split()[0] for p in parts}))
    for meta in [*(FILM / "sound").glob("*.json"), *(FILM / "sound/board").glob("*.json")]:
        d = json.loads(meta.read_text())
        text = "".join(a for a, *_ in d["letters"]).strip()
        if meta.stem.lstrip("s").startswith(n) and re.search(rf'["/]{meta.stem}"', code):
            at = heard.find(plain(text), max(start - 1, 0))
            if at >= 0:
                ends.append(at + len(plain(text)))
                rows.append((n, at, meta.stem, WHO.get(d.get("said", ["?"])[0], "?"), text.replace("Tybee", "Tiebi")))
            else:
                print("not in the film:", meta.stem, text)
    start = max(ends)
rows.sort()
out, last = [f"---\ntags: [film, series, dialogue]\ncanon: film\n---\n\n# {title}\n\nВсё, что звучит в готовом фильме. Страница сделана программой `film/lines.py`: не правь руками. В начале строки номер кадра. Порядок совсем коротких реплик внутри сцены может быть неточным.\n"], None
for n, _, stem, who, text in rows:
    if n != last:
        out.append(f"\n## Сцена {int(n[-2:])}\n")
        last = n
    out.append(f"- `{stem.split('_')[0]}` **{who}:** {text}")
page.write_text("\n".join(out) + "\n")
print(len(rows), "lines", page)
