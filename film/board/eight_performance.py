"""Revised performances and cue lengths for the audience-test edit of Part Eight."""

import base64
import json
import subprocess as sp
import sys
import time
import urllib.error
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "dub"))
from record import request, source

base = root.parent / "out/film8"
out = base / "v4"
plan = json.loads((base / "cut2/plan.json").read_text())
# Keep the existing animation frame numbers. Prepend the break-in at assembly.
changes = {
    "door": ("Help! Robbery!", "Помогите! Грабят!", "Hilfe! Einbruch!"),
    "line17": (
        "GastroDefense sold Roti’s inventions.",
        "Гастродефенс продавал изобретения Ротти.",
        "Gastro Defense verkaufte Rotis Erfindungen.",
    ),
    "line19": (
        "Hey! That’s my shrink ray!",
        "Эй! Это же мой уменьшитель!",
        "He! Das ist mein Schrumpfstrahler!",
    ),
    "line20": (
        "It could shrink even a safe.",
        "Он даже сейф мог уменьшить.",
        "Der schrumpfte sogar Tresore.",
    ),
    "line21": (
        "They covered his name with their own.",
        "А его имя прятали под своей наклейкой.",
        "Seinen Namen überklebten sie mit ihrem.",
    ),
    "line47": (
        "Guess what I got for my birthday.",
        "Знаешь, что мне подарили на день рождения?",
        "Rate, was ich zum Geburtstag bekam.",
    ),
    "line48": ("What?", "Что?", "Was?"),
    "line49": (
        "A watch! And they were late!",
        "Часы! А сами опоздали!",
        "Eine Uhr! Und sie kamen zu spät!",
    ),
    "line58": (
        "See this button? Hold it down, and every radio signal in the room goes dead.",
        "Видишь эту кнопку? Пока я её держу, в комнате не работает никакая радиосвязь.",
        "Siehst du den Knopf? Solange ich ihn drücke, geht hier kein Funk mehr.",
    ),
    "explain": (
        "The man controlled the robot by radio. Roti blocked his signal.",
        "Роботом управляли по радио. Ротти заглушил сигнал.",
        "Der Mann steuerte den Roboter per Funk. Roti störte das Signal.",
    ),
    "restore": (
        "Roti let go. The signal came back.",
        "Ротти отпустил кнопку. Связь вернулась.",
        "Roti ließ los. Der Funk ging wieder.",
    ),
    "mic": (
        "Hello? Oh! You’re back! Can you hear me?",
        "Алло? О! Я снова вас вижу! Слышите меня?",
        "Hallo? Ah, da sind Sie ja! Hören Sie mich?",
    ),
    "line68": (
        "Did you really think my joke was funny?",
        "Тебе правда понравилась моя шутка?",
        "War mein Witz wirklich lustig?",
    ),
    "line77": (
        "Robot! Hold him in that chair!",
        "Робот! Держи его в кресле!",
        "Roboter! Halt ihn im Sessel fest!",
    ),
    "line82": (
        "Roti! Tell it to let me go!",
        "Ротти! Скажи ему, пусть отпустит!",
        "Roti! Er soll mich loslassen!",
    ),
    "line83": (
        "Tell me the truth. Who laughed?",
        "Сначала правду. Кто смеялся?",
        "Sag die Wahrheit. Wer hat gelacht?",
    ),
    "line85": ("My employee!", "Мой сотрудник!", "Mein Mitarbeiter!"),
    "line86": ("And my friend?", "А мой друг?", "Und mein Freund?"),
    "line87": ("I lied!", "Я соврал!", "Gelogen!"),
    "line88": (
        "Then send me the scout.",
        "Тогда пришли мне разведчика.",
        "Dann schick mir den Späher.",
    ),
    "line89": (
        "Wait! The scout’s gone! I only have his old chip!",
        "Стой! Разведчика у меня нет! Только его старый чип!",
        "Halt! Ich hab nur noch den alten Chip des Spähers!",
    ),
}
tags = {
    "hands": "urgent",
    "find": "frustrated",
    "glasses": "sarcastic",
    "eight": "impatient",
    "door": "shouts",
    "boss": "nervous",
    "shrink": "coldly",
    "tiny": "excited",
    "years": "exasperated",
    "radio": "dryly",
    "watch": "confident",
    "explain": "serious",
    "restore": "relieved",
    "mic": "surprised",
    "why8": "curious",
}
tags.update(
    {
        "line" + str(i): t
        for i, t in {
            2: "cheerful",
            5: "incredulous",
            6: "nervous",
            8: "eager",
            9: "delighted",
            10: "excited",
            17: "storytelling",
            19: "angry",
            20: "impressed",
            21: "wryly",
            22: "urgent",
            23: "disappointed",
            24: "confused",
            25: "impatient",
            27: "frustrated",
            28: "annoyed",
            29: "serious",
            31: "surprised",
            32: "serious",
            34: "determined",
            35: "hopeful",
            36: "sarcastic",
            37: "worried",
            38: "mischievously",
            40: "curious",
            41: "friendly",
            47: "playful",
            48: "curious",
            49: "amused",
            53: "excited",
            54: "forced enthusiasm",
            55: "resigned",
            56: "hopeful",
            57: "softly",
            58: "proud",
            68: "hurt",
            69: "embarrassed",
            76: "smug",
            77: "commanding",
            78: "dramatic",
            82: "panicked",
            83: "stern",
            85: "frightened",
            86: "coldly",
            87: "shouts",
            88: "angry",
            89: "panicked",
            93: "quietly",
            98: "determined",
            99: "surprised",
            101: "curious",
            102: "stern",
            103: "hesitant",
            105: "serious",
        }.items()
    }
)


def cues():
    for k, f, n, s in plan:
        if k == "door":
            s = "door"
        if k == "233":
            s = "restore"
        if s:
            if s == "tapcam":
                n = 62
            if s == "restore":
                yield 5008, 73, s
            elif s == "explain":
                yield f, 112, s
            else:
                yield f, n, s


def text_for(stem, lang):
    if stem == "line25":
        return {
            "ru": "Что сломалось?",
            "de": "Was ist kaputt?",
            "en": "Show me what's broken.",
        }[lang]
    if lang == "de" and stem == "line6":
        return "Das kratz ich ab."
    if stem in changes:
        return changes[stem][("en", "ru", "de").index(lang)]
    if lang == "en":
        return json.loads(source("eight_" + stem).with_suffix(".json").read_text())[
            "said"
        ][1]
    return dict(
        row.split("\t")
        for row in (root / "dub" / ("ru" if lang == "ru" else "") / "8.tsv")
        .read_text()
        .splitlines()
    )["eight_" + stem]


def voice_for(stem):
    if stem == "door":
        return "Bill"
    return json.loads(
        source("eight_" + ("explain" if stem == "restore" else stem))
        .with_suffix(".json")
        .read_text()
    )["said"][0]


def perform(item):
    _f, n, s, lang = item
    tag = "sighs" if s == "line25" and lang == "en" else tags[s]
    voice = voice_for(s)
    text = text_for(s, lang)
    message = f"[{tag}] {text}"
    path = out / lang
    path.mkdir(exist_ok=True, parents=True)
    dest = path / (s + ".json")
    if dest.exists() and json.loads(dest.read_text()).get("direction") == message:
        return
    raw = path / (s + ".mp3")
    vid = voices.get(voice, voice)
    for i in range(5):
        try:
            if s == "door" and lang == "en" and (out / "pilot.json").exists():
                data = json.loads((out / "pilot.json").read_text())
            else:
                data = request(
                    f"v1/text-to-speech/{vid}/with-timestamps",
                    {"model_id": "eleven_v3", "language_code": lang, "text": message},
                )
            break
        except urllib.error.HTTPError as error:
            if error.code in (429, 500, 502, 503) and i < 4:
                time.sleep(2**i)
                continue
            raise RuntimeError((s, lang, error.code)) from None
    a = data["alignment"]
    chars = "".join(a["characters"])
    first = chars.index("]") + 1 if "]" in chars else 0
    while first < len(chars) and chars[first].isspace():
        first += 1
    raw.write_bytes(base64.b64decode(data["audio_base64"]))
    letters = list(
        zip(
            a["characters"],
            a["character_start_times_seconds"],
            a["character_end_times_seconds"],
        )
    )[first:]
    assert "".join(x[0] for x in letters).strip() == text, (s, lang, chars)
    length = float(
        sp.check_output(
            [
                "ffprobe",
                "-loglevel",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                raw,
            ]
        )
    )
    tempo = max(1, (length - 0.06) / (n / 24 - 0.18))
    if s in {"line24", "line29", "line86", "line87"} and lang == "en":
        tempo = 1
    dest.write_text(
        json.dumps(
            {
                "said": [voice, text],
                "direction": message,
                "tempo": tempo,
                "duration": length,
                "letters": [[c, a / tempo, b / tempo] for c, a, b in letters],
            }
        )
    )
    print(lang, s, round(length, 3), round(tempo, 3), flush=True)


def foley():
    from eight_open import tool

    for name, length, description in (
        (
            "breach",
            1.8,
            "One sharp metal crowbar impact against an old wooden shop door, quick crack and rattle of the lock, door swings open, no voices",
        ),
        (
            "grip",
            1.4,
            "Large cartoon robot grabs both arms of a wooden chair, two quick clanking metal grips, a brief wood creak, no voices",
        ),
        (
            "servo",
            1.1,
            "Single mechanical robot arm extends with a short electric servo whir then stops, no voice",
        ),
        (
            "release",
            0.65,
            "Quick sharp double servo click and hydraulic air release, no voices",
        ),
    ):
        target = out / (name + ".mp3")
        if not target.is_file():
            tool("sfx", target, str(length), description)


if __name__ == "__main__":
    if "foley" in sys.argv:
        foley()
        sys.argv.remove("foley")
    if len(sys.argv) == 1:
        sys.exit(0)
    voices = {
        v["name"].split(" - ")[0]: v["voice_id"]
        for v in request("v2/voices?page_size=100")["voices"]
    }
    with ThreadPoolExecutor(3) as pool:
        jobs = [
            pool.submit(perform, (f, n, s, lang))
            for lang in sys.argv[1:]
            for f, n, s in cues()
            if s in tags
        ]
        for j in jobs:
            if j.exception():
                print("failed", str(j.exception())[:100], flush=True)
