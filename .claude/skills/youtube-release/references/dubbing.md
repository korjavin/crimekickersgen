# German and Russian episode delivery

Work from the generator root. Read `film/dub/README.md` and the lore note `Film/Alternate audio.md`. The current episode is the unit of work. Keep other episodes and languages intact.

## Match the cut

1. Identify the approved English master and its final SRT. Record the version, checksums, frame rate, exact frame count and audio duration in the private job folder. For an existing upload match the channel, video ID, edit, duration and English captions, including the last cue. YouTube durations may round up. Resolve conflicting versions before binding a pair to a video.
2. Collect the final sound plan, original voice metadata and takes, music, effects, room tone and any special processing. Include recaps, off-screen dialogue, interrupted words, repeated takes, sound captions and the post-credit scene. Count occurrences separately from unique recordings. The cut and the decoded English mix settle differences with the board or the lore transcript.
3. Reuse an approved language pair only when its input version, script, timings and media still match. If only the picture changed, verify mouths, shot boundaries and visual reveals again. If speech or timing changed, rebuild affected audio, captions and dependent reprises in both languages. Preserve the previous accepted files privately before overwriting a revision.

## Adapt the script and cast

- Write `film/dub/N.tsv` for German and `film/dub/ru/N.tsv` for Russian. N is the unpadded episode number. Use UTF-8, no header, one unique take key, one literal tab and the full line per row. Keep the approved speaker for each key. Use a fresh key for a different performance. A repeated take can have multiple placements.
- Read the preceding localized scripts and watch the action. Write spoken German and Russian that a child can follow. Keep each character's register, short robot commands, forms of address, wordplay, callbacks and the pause before the joke. Adapt units and idioms when the picture allows. Check names against the vault. Ask the author about unresolved canon.
- Preserve the original ElevenLabs voice ID or uniquely resolved voice name. `record.py` uses `eleven_multilingual_v2` with the explicit language code and returns letter timings. Use the existing key helper. Never expose a key. ElevenLabs is authorized. Ask first for any other paid service.
- Keep pronunciation spellings in speech only. For example, German speech uses “Taibi” and “Fo-Boman”, while captions use “Tiebi” and “Pho-boman”. Russian uses “Тайби” and “Фо-бомен”. Apply display substitutions after mapping the spoken letter offsets. Preserve intentional accents, processed voices and anonymity.

## Connect a new cut to the tools

The first six episodes have individual timelines. A new number needs real wiring before recording. Implement it as part of the release. Use `film/dub/scout_audio.py` and the Part Six branches as a worked example.

- In `timeline.py`, register the frame total and filename token, then implement the episode's `cues(n)` branch before the Part Five fallback. Yield ordered zero-based start frame, take key and exclusive end frame from the final edit. Check that the take set matches each TSV. The current programs assume 24 fps and 2,000 samples per frame at 48 kHz. Adapt and test those calculations if the time base changes.
- For local delivery before an ID exists, use a unique local cut token such as `local-v2` in the filename. For a new episode, make its `IDS` entry read a private local override with that token as the fallback. Once the target is verified, use its ID for the same episode in every command. Rename the four verified files together or rebuild them, and rerun checks. Keep private IDs and URLs out of tracked changes. Never borrow another cut's ID.
- Map each take to the correct English MP3 and its adjacent JSON in `record.source()`. Check the recorded speaker and text. Keep the cache in `out/<lang>/takes/`. Use the same key for the same approved take across episodes. If a performance needs a retake with identical text, preserve the old take and invalidate only that language's affected cache entry.
- Add an episode-specific backing mix in `build.bed()` before any fallback. Export music and effects without English speech, including speech embedded in recalled footage. Preserve music cues, fades, levels, room tone and effects. Set the exact master length. Apply special voice processing in `voice()`. For a repeated opening take the matching samples from the previous localized master and shift its caption and check timings with `with_opening()`. Confirm the splice by listening.
- In `captions.py`, include localized sound cues, any carried-over script lines and explicit splits at reveals. In `check.py`, include all carried-over entrances. Verify overlapping speakers, simultaneous lines and interrupted takes individually. Adapt the scheduler if the next start would cut off an intentional overlap.

## Record, fit, mix and check

Use Python with NumPy for the mix, plus ffmpeg and ffprobe. Use FilmCraft CLI when the episode's backing requires it. Set `EPISODE` to the current number and `MIX_PYTHON` to the Python executable with NumPy. The bundled Blender Python works without launching Blender. Run the following in a shell from the generator root.

```sh
(
  set -e
  : "${EPISODE:?Set the current episode number}"
  : "${MIX_PYTHON:?Set the Python executable with NumPy}"
  for DUB_LANG in de ru; do
    export DUB_LANG
    python3 film/dub/record.py "$EPISODE"
    python3 film/dub/timeline.py "$EPISODE"
    "$MIX_PYTHON" film/dub/build.py "$EPISODE"
    python3 film/dub/captions.py "$EPISODE"
    python3 film/dub/check.py "$EPISODE"
  done
)
```

- Inspect timeline warnings and the maximum speed for each language. Shorten or rephrase a crowded line and record it again before resorting to speed changes. Maintain pauses, reactions and the end of each word. The builder rejects tempo factors at or above 1.17. Never stretch the picture to fit speech.
- Mix at 48 kHz stereo. Lower competing music and effects under speech, retain quiet beats and compare loudness and true peaks with the English cut. Review the weakest decoded voice matches and check the first and last lines, every revised join and the end tag. Check speech against the speaker's mouth and action.
- Derive UTF-8 SRT timings from each language's actual takes and speed. Keep each caption within two lines of 42 characters, readable and free of overlap. Hold a punchline until the word is heard. Compare all spoken and sound entrances with the English SRT and final edit. Account for intentional splits or merges. Watch with captions on and off and listen for pronunciation, clipping, English bleed, awkward speed or lost jokes. Report any listening or native-speaker review still open. Signal checks alone cannot judge a performance.
- After any fix rerun the affected steps and verify both languages against the same master. Never substitute silent files, English audio or a translated SRT alone for a finished dub.

## Hand off in Russian

The generator root's `languages/` folder holds only pending files. Deliver four files directly there. Use the two-digit episode number, verified video ID or local cut token, then `-de.m4a`, `-de.srt`, `-ru.m4a` and `-ru.srt`. The common prefix is `Crime-Kickers-NN-ID`. Keep working WAVs, reports, timings and cached takes under `out/`. Preserve them for future recaps. Do not put binaries, private manifests, keys or home paths in Git.

Report the four paths, matching cut, duration, check results and open issues. The author adds each M4A as alternate audio and each timed SRT as manual subtitles for the corresponding language on the same video in Studio. The project's `youtube.py subtitles` command handles captions only. Leave existing audio, visibility and scheduling alone. Keep each pair until the author confirms the upload and requests cleanup. A missing file or blocked step must be named explicitly in the handoff.
