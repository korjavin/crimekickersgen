# Alternate audio for Parts One to Six

Run from the generator root with Python, NumPy, ffmpeg and ffprobe. Use the existing local production assets. Part Four needs the pilot edit JSON and Choice mix under `out/film4/dinner`. The first two sound plans are snapshots of the approved edit. They let us work without running Blender. Part Three uses the final board timing. Part Five reuses the last 332 frames of the dubbed fourth episode.

Set `DUB_LANG=ru` for Russian or `DUB_LANG=de` for German (default). Russian scripts live in `ru/`. The original German scripts live alongside the programs. The first column identifies the source voice take. Each line in the second column supplies the spoken text and the caption. Keep the last word of the two interrupted dinner lines separate.

```sh
export DUB_LANG=ru
python3 film/dub/record.py 1 2 3 4 5 6
for n in 1 2 3 4 5 6; do python3 film/dub/build.py "$n" || break; done
python3 film/dub/captions.py
python3 film/dub/check.py
```

Recording uses ElevenLabs credits for missing or changed takes. Local takes are cached by language, speaker and text. Build checks the presence of speech in the encoded audio by waveform correlation. Check the printed speed factors and review the performance by ear. The final check verifies the audio stream, language tag, running time, caption layout and cue starts. Ready files go directly into the generator’s local `languages/` folder. Each pair shares an episode number, video ID and language suffix. After upload, remove the pair from this folder. With no episode arguments, captions and check only process episodes present there for the selected language. Keep voice takes, timing files and reusable masters in `out/`. No command here contacts YouTube.

## The Scout

To build just Part Six, run the four commands above with the episode argument `6` on each script. Keep the matching language's `5.wav`, `5-timing.json` and voice metadata for the last two lines of Part Five. The first 432 frames carry over exactly those lines and the claps. FilmCraft CLI exports the backing track from a separate edit using the local `out/film6/scout/scout-final.json`, `times.json` and referenced media. The anonymous listener uses the original pitch treatment. Check all 92 spoken entrances including the opening and all five sound captions against the approved English SRT.
