"""Build Reddit subreddit branding and starter-post images from finished masters.

Uses only public episodes (Part One & Part Two) plus approved character turnarounds.
Outputs to ../out/reddit/ (gitignored). Requires ffmpeg, rsvg-convert.
"""
from pathlib import Path
from shutil import copyfile
from subprocess import run
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape

FILM_DIR = Path(__file__).resolve().parent
GEN_ROOT = FILM_DIR.parent
OUT = GEN_ROOT / "out" / "reddit"
F1 = GEN_ROOT / "out" / "film" / "film.mp4"
F2 = GEN_ROOT / "out" / "film2" / "film.mp4"
TIEBI_SHEET = FILM_DIR / "tiebi" / "a.png"
COVER_1 = GEN_ROOT / "Covers" / "01-EN.jpg"
COVER_2 = GEN_ROOT / "Covers" / "02-EN.jpg"

INK = "#10152d"
NAVY = "#192145"
PAPER = "#fff4d8"
ORANGE = "#ff802b"
CYAN = "#52d7e5"
RED = "#b73425"
DOT = "#262b4e"


def label(x, y, size, words, color=PAPER, angle=0, anchor="middle", weight="normal"):
    return (
        f'<text transform="translate({x} {y}) rotate({angle})" '
        f'text-anchor="{anchor}" font-family="Impact, sans-serif" '
        f'font-weight="{weight}" font-size="{size}" fill="{color}">{escape(words)}</text>'
    )


def body_text(x, y, size, words, color=PAPER, anchor="start", weight="bold"):
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" '
        f'font-family="Helvetica Neue, Helvetica, Arial, sans-serif" '
        f'font-weight="{weight}" font-size="{size}" fill="{color}">{escape(words)}</text>'
    )


def sticker(cx, cy, w, h, angle, text="ITEM", text_size=106):
    rx = 14
    pad = 10
    return f"""
    <g transform="translate({cx} {cy}) rotate({angle})">
      <rect x="{-w/2 + 6}" y="{-h/2 + 8}" width="{w}" height="{h}" rx="{rx}" fill="#080b18" opacity="0.55"/>
      <rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" rx="{rx}" fill="{ORANGE}"/>
      <rect x="{-w/2 + pad}" y="{-h/2 + pad}" width="{w - 2*pad}" height="{h - 2*pad}" rx="{rx/2}"
            fill="none" stroke="{INK}" stroke-dasharray="10 7" stroke-width="4"/>
      {label(0, text_size * 0.36, text_size, text, INK)}
    </g>"""


def render_svg(path: Path, svg: str):
    run(["rsvg-convert", "-o", str(path)], input=svg.encode(), check=True)


def extract(src: Path, t: float, dest: Path, vf: str = "scale=1920:1080"):
    run(
        ["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", str(src),
         "-frames:v", "1", "-vf", vf, "-q:v", "2", str(dest)],
        check=True,
    )


def halftone_defs():
    return f"""
    <defs>
      <pattern id="dot" width="16" height="16" patternUnits="userSpaceOnUse">
        <circle cx="6" cy="6" r="2.7" fill="{DOT}"/>
      </pattern>
    </defs>"""


def make_icon():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512">
      {halftone_defs()}
      <rect width="512" height="512" fill="{INK}"/>
      <rect width="512" height="512" fill="url(#dot)"/>
      <path fill="{CYAN}" d="M0 370 L512 110 L512 165 L0 425 Z" opacity="0.9"/>
      <path fill="{ORANGE}" d="M0 0 H190 L0 165 Z M512 512 H322 L512 347 Z" opacity="0.28"/>
      <circle cx="256" cy="256" r="236" fill="none" stroke="{ORANGE}" stroke-width="12"/>
      {sticker(256, 240, 316, 186, -8, "ITEM", 122)}
      <g transform="translate(256 410) rotate(-3)">
        <rect x="-120" y="-32" width="240" height="52" rx="8" fill="{INK}" stroke="{PAPER}" stroke-width="3"/>
        {label(0, 10, 34, "CRIME KICKERS", PAPER)}
      </g>
    </svg>"""
    render_svg(OUT / "icon.png", svg)


def make_banner_desktop(tmp: Path):
    hero = tmp / "roof_410.jpg"
    extract(F1, 410, hero, "crop=1920:760:0:60,scale=970:384")
    overlay = tmp / "banner_desktop_ov.png"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="384">
      {halftone_defs()}
      <defs>
        <clipPath id="leftSide">
          <polygon points="0,0 1005,0 915,384 0,384"/>
        </clipPath>
      </defs>
      <g clip-path="url(#leftSide)">
        <rect width="1920" height="384" fill="{INK}"/>
        <rect width="1920" height="384" fill="url(#dot)"/>
        <path fill="{ORANGE}" d="M0 0 H245 L105 135 L195 115 L0 245 Z"/>
        <path fill="{CYAN}" d="M0 280 L185 135 L0 325 Z"/>
      </g>
      <polygon points="990,0 1020,0 930,384 900,384" fill="{INK}"/>
      <polygon points="998,0 1012,0 922,384 908,384" fill="{ORANGE}"/>
      <g transform="rotate(-3 460 192)">
        {label(436, 206, 104, "CRIME KICKERS", RED)}
        {label(428, 196, 104, "CRIME KICKERS", PAPER)}
        {label(428, 250, 29, "AN ORIGINAL ANIMATED SUPERHERO COMEDY", CYAN)}
      </g>
      {sticker(826, 168, 152, 94, 10, "ITEM", 58)}
    </svg>"""
    render_svg(overlay, svg)
    run(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-i", str(hero), "-i", str(overlay),
         "-filter_complex", "[0:v]pad=1920:384:950:0[bg];[bg][1:v]overlay=0:0[out]",
         "-map", "[out]", "-frames:v", "1", str(OUT / "banner-desktop.png")],
        check=True,
    )


def make_banner_mobile():
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="480">
      {halftone_defs()}
      <rect width="1600" height="480" fill="{INK}"/>
      <rect width="1600" height="480" fill="url(#dot)"/>
      <path fill="{ORANGE}" d="M0 0 H400 L185 170 L320 140 L0 325 Z"/>
      <path fill="{ORANGE}" d="M1600 480 H1200 L1415 310 L1280 340 L1600 155 Z"/>
      <path fill="{CYAN}" d="M0 360 L300 170 L0 410 Z"/>
      <path fill="{CYAN}" d="M1600 120 L1300 310 L1600 70 Z"/>
      <g transform="rotate(-3 760 240)">
        {label(742, 260, 128, "CRIME KICKERS", RED)}
        {label(734, 250, 128, "CRIME KICKERS", PAPER)}
        {label(734, 314, 36, "WATCH PARTS 1 & 2 ON YOUTUBE", CYAN)}
      </g>
      {sticker(1195, 224, 184, 114, 9, "ITEM", 70)}
    </svg>"""
    render_svg(OUT / "banner-mobile.png", svg)


def make_start_here(tmp: Path):
    base = tmp / "start_bg.jpg"
    extract(F1, 410, base, "crop=1920:980:0:10,scale=1600:900:force_original_aspect_ratio=increase,crop=1600:900")
    overlay = tmp / "start_ov.png"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900">
      <defs>
        <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="{INK}" stop-opacity="0.15"/>
          <stop offset="55%" stop-color="{INK}" stop-opacity="0.10"/>
          <stop offset="100%" stop-color="{INK}" stop-opacity="0.96"/>
        </linearGradient>
      </defs>
      <rect width="1600" height="900" fill="url(#fade)"/>
      <path fill="{INK}" d="M0 0 H520 L488 106 H0 Z"/>
      <path fill="{ORANGE}" d="M0 102 H490 L486 112 H0 Z"/>
      {label(238, 72, 54, "CRIME KICKERS", ORANGE)}
      {sticker(1458, 72, 162, 98, 8, "ITEM", 62)}
      <path fill="{INK}" d="M0 680 L1600 645 V900 H0 Z"/>
      <path fill="{ORANGE}" d="M0 680 L1600 645 V660 L0 695 Z"/>
      {label(800, 770, 76, "A ROBOT THINKS HE'S A PACKAGE.", PAPER, -0.8)}
      {label(800, 845, 62, "HIS DAUGHTER NEEDS HIM HOME.", CYAN, -0.8)}
    </svg>"""
    render_svg(overlay, svg)
    run(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-i", str(base), "-i", str(overlay),
         "-filter_complex", "[0:v][1:v]overlay=0:0[out]",
         "-map", "[out]", "-frames:v", "1", "-q:v", "2", str(OUT / "post-01-start-here.jpg")],
        check=True,
    )


def make_squad_sheet(tmp: Path):
    # 4 clean hero cards + GD-RTV-02 bottom strip on navy comic grid
    panels = [
        ("tiebi", F1, 8, "crop=820:620:320:90,scale=750:430", "TIEBI", "Former guard & dad. Changes size with his feelings.", ORANGE),
        ("windman", F2, 6, "crop=1060:608:200:0,scale=750:430", "WINDMAN", "Blind. Sees the world with wind. Hears every lie.", CYAN),
        ("primm", F1, 72, "crop=920:528:380:160,scale=750:430", "PRIMM", "Walks through walls. Stopped cold by steel.", "#b89bff"),
        ("phoboman", F1, 418, "crop=920:560:640:40,scale=750:430", "PHO-BOMAN", "Born of spilled soup. Always hot. Wants dinner.", "#ffb347"),
    ]
    paths = {}
    for key, src, t, vf, *_ in panels:
        p = tmp / f"{key}.jpg"
        extract(src, t, p, vf)
        paths[key] = p
    bot = tmp / "bot.jpg"
    extract(F2, 138, bot, "crop=1040:520:540:30,scale=520:260")

    overlay = tmp / "squad_ov.png"
    cards = ""
    positions = [(36, 118), (814, 118), (36, 586), (814, 586)]
    for (key, _, _, _, name, desc, accent), (px, py) in zip(panels, positions):
        cards += f"""
        <rect x="{px - 6}" y="{py - 6}" width="762" height="442" fill="{INK}" stroke="{accent}" stroke-width="6"/>
        <rect x="{px}" y="{py + 356}" width="750" height="74" fill="{INK}" opacity="0.90"/>
        {label(px + 22, py + 402, 42, name, accent, anchor="start")}
        {body_text(px + 22, py + 422, 20, desc, PAPER)}
        """
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1360">
      {halftone_defs()}
      <rect width="1600" height="1360" fill="{INK}"/>
      <rect width="1600" height="1360" fill="url(#dot)"/>
      {label(800, 82, 74, "MEET THE CRIME KICKERS", PAPER, -1)}
      <path fill="{ORANGE}" d="M480 94 H1120 V102 H480 Z"/>
      {cards}
      <rect x="30" y="1054" width="1540" height="272" fill="{NAVY}" stroke="{ORANGE}" stroke-width="6"/>
      <rect x="580" y="1076" width="960" height="228" fill="none"/>
      {label(610, 1154, 62, "GD-RTV-02", ORANGE, anchor="start")}
      {body_text(610, 1200, 30, "A school-cafeteria police robot.", PAPER)}
      {body_text(610, 1244, 26, "No anger. No mercy. Just three words: Sticker. Item. Box.", CYAN)}
      {sticker(1395, 1190, 210, 124, 6, "ITEM", 78)}
    </svg>"""
    # Render text-less base? Better: compose background -> images -> frame/text overlay!
    bg = tmp / "squad_bg.png"
    render_svg(bg, f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1360">{halftone_defs()}<rect width="1600" height="1360" fill="{INK}"/><rect width="1600" height="1360" fill="url(#dot)"/></svg>')
    cards_ov = ""
    for (key, _, _, _, name, desc, accent), (px, py) in zip(panels, positions):
        cards_ov += f"""
        <rect x="{px - 4}" y="{py - 4}" width="758" height="438" fill="none" stroke="{accent}" stroke-width="8"/>
        <rect x="{px}" y="{py + 344}" width="750" height="86" fill="{INK}" opacity="0.90"/>
        {label(px + 22, py + 390, 44, name, accent, anchor="start")}
        {body_text(px + 22, py + 418, 21, desc, PAPER)}
        """
    svg_ov = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1360">
      {label(800, 82, 74, "MEET THE CRIME KICKERS", PAPER, -1)}
      <path fill="{ORANGE}" d="M480 94 H1120 V102 H480 Z"/>
      {cards_ov}
      <rect x="32" y="1056" width="1536" height="270" fill="none" stroke="{ORANGE}" stroke-width="8"/>
      <rect x="556" y="1060" width="1008" height="262" fill="{NAVY}"/>
      <rect x="552" y="1060" width="8" height="262" fill="{ORANGE}"/>
      {label(598, 1148, 66, "GD-RTV-02", ORANGE, anchor="start")}
      {body_text(598, 1198, 28, "School-cafeteria police robot. Polite & unstoppable.", PAPER)}
      {body_text(598, 1244, 28, "Only one rule: Sticker. Item. Box.", CYAN)}
      {sticker(1420, 1192, 198, 116, 6, "ITEM", 74)}
    </svg>"""
    render_svg(overlay, svg_ov)
    run(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-i", str(bg),
         "-i", str(paths["tiebi"]),
         "-i", str(paths["windman"]),
         "-i", str(paths["primm"]),
         "-i", str(paths["phoboman"]),
         "-i", str(bot),
         "-i", str(overlay),
         "-filter_complex",
         "[0:v][1:v]overlay=36:118[v1];"
         "[v1][2:v]overlay=814:118[v2];"
         "[v2][3:v]overlay=36:586[v3];"
         "[v3][4:v]overlay=814:586[v4];"
         "[v4][5:v]overlay=36:1061[v5];"
         "[v5][6:v]overlay=0:0[out]",
         "-map", "[out]", "-frames:v", "1", "-q:v", "2", str(OUT / "post-02-squad-sheet.jpg")],
        check=True,
    )


def make_bts(tmp: Path):
    right = tmp / "tiebi_final.jpg"
    extract(F1, 250, right, "crop=960:860:470:60,scale=940:840")
    left = tmp / "tiebi_sheet.png"
    run(
        ["ffmpeg", "-loglevel", "error", "-y", "-i", str(TIEBI_SHEET),
         "-vf", "crop=840:1152:0:0,scale=940:840:force_original_aspect_ratio=decrease,pad=940:840:(ow-iw)/2:(oh-ih)/2:#c0c0c0",
         str(left)],
        check=True,
    )
    overlay = tmp / "bts_ov.png"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080">
      <rect width="1920" height="130" fill="{INK}"/>
      <rect y="970" width="1920" height="110" fill="{INK}"/>
      <rect y="122" width="1920" height="10" fill="{ORANGE}"/>
      <rect y="968" width="1920" height="10" fill="{CYAN}"/>
      <rect x="952" y="130" width="16" height="840" fill="{INK}"/>
      <rect x="957" y="130" width="6" height="840" fill="{ORANGE}"/>
      {label(960, 88, 66, "FROM CHARACTER SHEET TO 3D TOON FILM", PAPER)}
      {label(480, 1038, 44, "1. CHARACTER TURNAROUND", ORANGE)}
      {label(1440, 1038, 44, "2. BLENDER + PYTHON RENDER", CYAN)}
    </svg>"""
    render_svg(overlay, svg)
    run(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-i", str(left), "-i", str(right), "-i", str(overlay),
         "-filter_complex",
         "[0:v]pad=1920:1080:12:130:#10152d[l];"
         "[l][1:v]overlay=968:130[lr];"
         "[lr][2:v]overlay=0:0[out]",
         "-map", "[out]", "-frames:v", "1", "-q:v", "2", str(OUT / "post-05-bts-concept-to-screen.jpg")],
        check=True,
    )


def make_wind_vision(tmp: Path):
    base = tmp / "wv.jpg"
    extract(F2, 122, base, "scale=1600:900")
    ov = tmp / "wv_ov.png"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900">
      <path fill="{INK}" d="M0 0 H430 L402 88 H0 Z"/>
      <path fill="{CYAN}" d="M0 84 H404 L400 92 H0 Z"/>
      {label(198, 60, 44, "CRIME KICKERS", CYAN)}
    </svg>"""
    render_svg(ov, svg)
    run(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-i", str(base), "-i", str(ov),
         "-filter_complex", "[0:v][1:v]overlay=0:0[out]",
         "-map", "[out]", "-frames:v", "1", "-q:v", "2", str(OUT / "post-06-wind-vision.jpg")],
        check=True,
    )


def make_gastrodefense(tmp: Path):
    l = tmp / "gd_l.jpg"
    r = tmp / "gd_r.jpg"
    extract(F1, 26, l, "scale=790:444")
    extract(F1, 30, r, "scale=790:444")
    ov = tmp / "gd_ov.png"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="720">
      <rect width="1600" height="138" fill="{INK}"/>
      <rect y="582" width="1600" height="138" fill="{INK}"/>
      <rect y="130" width="1600" height="8" fill="{ORANGE}"/>
      <rect y="582" width="1600" height="8" fill="{ORANGE}"/>
      <rect x="790" y="138" width="20" height="444" fill="{INK}"/>
      <rect x="797" y="138" width="6" height="444" fill="{ORANGE}"/>
      {label(800, 90, 66, "HOT MEALS. COLD JUSTICE.", ORANGE)}
      {body_text(800, 660, 31, "Yes, the police robots are built inside a former school canteen.", PAPER, anchor="middle")}
    </svg>"""
    render_svg(ov, svg)
    run(
        ["ffmpeg", "-loglevel", "error", "-y",
         "-i", str(l), "-i", str(r), "-i", str(ov),
         "-filter_complex",
         "[0:v]pad=1600:720:0:138:#10152d[p];"
         "[p][1:v]overlay=810:138[lr];"
         "[lr][2:v]overlay=0:0[out]",
         "-map", "[out]", "-frames:v", "1", "-q:v", "2", str(OUT / "post-07-gastrodefense.jpg")],
        check=True,
    )


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as td:
        tmp = Path(td)
        make_icon()
        make_banner_desktop(tmp)
        make_banner_mobile()
        make_start_here(tmp)
        make_squad_sheet(tmp)
        copyfile(COVER_1, OUT / "post-03-part-1.jpg")
        copyfile(COVER_2, OUT / "post-04-part-2.jpg")
        make_bts(tmp)
        make_wind_vision(tmp)
        make_gastrodefense(tmp)
    for p in sorted(OUT.glob("*")):
        if p.is_file():
            print(f"{p.name:40s} {p.stat().st_size:>9,} bytes")


if __name__ == "__main__":
    main()
