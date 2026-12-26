"""batch/one.py <work folder> <scene | scene_word>: renders all parts of a scene, or only those of one script; joins when the scene is complete."""
import subprocess, sys
from pathlib import Path
FILM = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(FILM))
import film
S = Path(sys.argv[1]).resolve(); (S / "sheets").mkdir(parents=True, exist_ok=True); n, _, word = sys.argv[2].partition("_")
parts = next(f for f in (film.SCENES, *film.FILMS.values()) if n in f)[n]
for i, p in enumerate(parts, 1):
    if word and word not in p: continue
    d = S / "work" / n / str(i)
    if not film.frames(d) and (film.FILM / "scenes" / (p.split()[0] + ".py")).exists():
        film.part((n, i, p, S / "work", False))
        subprocess.run(f"rm -f {S}/sheets/{n}_{i}_*; ffmpeg -v error -y -start_number 1 -i {d}/f_%04d.png -vf 'select=not(mod(n\\,9)),scale=384:-1,tile=6x8' -fps_mode vfr {S}/sheets/{n}_{i}_%d.jpg", shell=True)
if all(film.frames(S / "work" / n / str(i)) for i in range(1, len(parts) + 1)):
    (S / "out").mkdir(exist_ok=True)
    subprocess.run([sys.executable, str(FILM / "join.py"), f"{S}/out/s{n}_full.mp4", *(f"{S}/work/{n}/{i}" for i in range(1, len(parts) + 1))], check=True)
    print("joined", n)
    subprocess.run(["nice", "bash", str(FILM / "batch/pack.sh"), str(S), n], stdout=subprocess.DEVNULL)
