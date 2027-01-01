"""Mux localized review copies without re-encoding and link the nine retakes."""

import sys

from seven_run import dest, ff, root

sys.path.insert(0, str(root))
import covers

points = [
    (0, "Сначала"),
    (12.5, "Отец и сын"),
    (58, "Виндман"),
    (65, "Фубомен"),
    (81, "Паук"),
    (92, "Створка"),
    (107.7, "Лёд"),
    (132.6, "Лапы"),
    (145.5, "Поиск"),
    (177.6, "Печь"),
]


def prepare():
    page = (root / "board/seven_review.html").read_text()
    page = page.replace("seven.mp4", "Part-Seven.mp4").replace(
        "Звуковая раскадровка",
        """Монтаж 2 · 3 мин 15 с
<select id="lang"><option value="">English</option><option value="-ru">Русский</option><option value="-de">Deutsch</option></select>""",
    )
    page = page.replace(
        "CHAPTER_BUTTONS",
        "".join(f'<button data-at="{at}">{name}</button>' for at, name in points),
    )
    page = page.replace(
        "play.onclick=",
        """document.querySelector('#lang').onchange=e=>{
  const t=film.currentTime, resume=!film.paused
  film.onloadedmetadata=()=>{
    film.onloadedmetadata=null
    film.currentTime=t
    if(resume)film.play()
  }
  film.src='Part-Seven'+e.target.value+'.mp4'
}
play.onclick=""",
    ).replace(
        "Что изменить?",
        "Поставьте отметку времени и напишите правку. Если всё готово, напишите «Одобрено».",
    )
    (dest / "review2.html").write_text(page)
    covers.DEST = root.parent / "Covers"
    for lang, caption in [
        ("EN", "DINNER FOR TWO"),
        ("DE", "FÜR ZWEI"),
        ("RU", "НА ДВОИХ"),
    ]:
        movie = dest / "Part-Seven.mp4"
        if lang != "EN":
            track = (
                root.parent
                / "languages"
                / f"Crime-Kickers-07-local-card-{lang.lower()}.m4a"
            )
            ff(
                "-i",
                movie,
                "-i",
                track,
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                dest / f"Part-Seven-{lang.lower()}.mp4",
            )
        covers.cover(
            7, movie, [(53.6, 1080, 330, 0), (50.7, 1080, 370, 0)], caption, "#ffb52e"
        )
        (covers.DEST / "part-7.jpg").replace(covers.DEST / f"07-{lang}.jpg")


if __name__ == "__main__":
    prepare()
