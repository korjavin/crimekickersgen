# Alternate audio for Parts One to Five

Run from the generator root with Python, NumPy, ffmpeg and ffprobe. Use the existing local production assets. Part Four needs the pilot edit JSON and Choice mix under `out/film4/dinner`. The first two sound plans are snapshots of the approved edit. They let us work without running Blender. Part Three uses the final board timing. Part Five reuses the last 332 frames of the dubbed fourth episode.

Set `DUB_LANG=ru` for Russian or `DUB_LANG=de` for German (default). Russian scripts live in `ru/`. The original German scripts live alongside the programs. The first column identifies the source voice take. Each line in the second column supplies the spoken text and the caption. Keep the last word of the two interrupted dinner lines separate.

```sh
export DUB_LANG=ru
python3 film/dub/record.py 1 2 3 4 5
for n in 1 2 3 4 5; do python3 film/dub/build.py "$n" || break; done
python3 film/dub/captions.py
python3 film/dub/check.py
```

Recording uses ElevenLabs credits for missing or changed takes. Local takes are cached by language, speaker and text. Build checks the presence of speech in the encoded audio by waveform correlation. Check the printed speed factors and review the performance by ear. The final check verifies the audio stream, language tag, running time, caption layout and cue starts. Each delivery folder contains one M4A and one UTF-8 SRT per video ID. No command here contacts YouTube.
