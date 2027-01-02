# A Real Friend · local review

Run from the film directory on the production machine. This edit uses local takes, fonts, motion files, the Part Seven sets and the existing 24 fps footage. Preserve earlier cuts. Never use the historical cover batch.

## Birthday reaction · v5

The author-facing folder is `out/film8/00 Готово`. Keep just the three language cuts and Просмотр.html there. Put diagnostics, audio, release checks and render files under v5. Previous shots and storyboards are under Архив or their original version folder. Keep v4/master.list and the referenced source clips in place.

Only birthday 662–729 changes. The replacement aligns with two existing keyframes. The line at 01:23 is narration. The extra recording time comes from the existing gap before Roti speaks. The edit stays at 7,599 frames. Use a Python interpreter with NumPy for the mix.

```sh
blender -b --python-exit-code 1 --python scenes/eight_birthday.py -- ../out/film8/v5/reaction 662-729
python3 batch/eight_v5.py voice mix all
```

Check video packet hashes against v4. Only presentation frames 1636–1703 may differ. Check the three subtitle files against their mixes, retain the previous language pairs in the archive and keep one current pair per dub in languages.

## Audience revision · v4

Keep the existing cut2 plan and packed inserts. The new opening adds 72 frames. Scene-local frames stay unchanged. The new master has 7,599 frames. The original logo comes from things/logo.png. Use a Python interpreter with NumPy for the mix. Reuse the local recordings where the direction and text match.

```sh
python3 board/eight_performance.py foley en ru de
python3 board/eight_soundcut.py bed en ru de
bash batch/eight_render.sh heist:breakin heist:hands heist:flash heist:find heist:glasses heist:door heist:boss heist:duck heist:hit heist:tiny heist:scoop heist:pocket heist:run
bash batch/eight_render.sh birthday monitor:who monitor:eight monitor:shrink monitor:years call
bash batch/eight_render.sh business:deal business:revenge game:rug
blender -b --python-exit-code 1 --python scenes/eight_silence.py -- ../out/film8/v4/render/silence
bash batch/eight_render.sh operator game:arrival game:resign send:return send:trip
python3 batch/eight_v4.py open radio all review
```

The operator depends on rug frame 152 and silence frames 595–630. The office portrait needs film7/render/son/f_0023.png. Preserve these files when archiving. Keep the current button pickup in render/button if a separate take exists. The filenames rug and rise are historical strip keys for the watch joke and the chair scene. The new release token is local-v4. Check the master, review sheets and three mixes before delivery.

A frames-rgba.mkv archive preserves the decoded RGBA pixels. The packer can read it directly. To restore individual pictures in an empty directory run `ffmpeg -n -i ../frames-rgba.mkv -pix_fmt rgba -start_number 1 f_%04d.png`. Part Seven archives include the reference SHA-256 for the decoded stream in restore-png.txt.

## Earlier edit (use its original scripts)

The authoritative ordering for this cut is the 16 opening beats in board/eight_open.py followed by revision(rows) in board/eight_changes.py. The final revision replaces three source lines about the tram and the window. Keep the approved opening and the source scripts for earlier storyboards. Run the following after the takes exist.

```sh
python3 batch/eight_plan.py
python3 board/eight_mix.py audio
python3 dub/eight_audio.py
```

The plan starts at frame 1. The source indexes for dialogue are zero based. The 3D assembly uses every frame at 24 fps, including the 72-frame end card before the tag. Treat changed timings as an edit. Check the strip offsets in batch/eight_cut.py, scene animation, stage changes and alternate-language cue boundaries before rebuilding.

## Pictures

In the local out/film8 directory, heist and monitor contain the opening, chess/pilot4 the knight move, silence/v2 the interleaved robot shots, and feeds the two in-world recordings. The opening and chess pilot have lossless FFV1 frame archives. The packer can read these directly. Keep the Part Seven legs shot, the son portrait and end8 in their original locations.

The render queue takes job names. It skips directories with a done stamp. When revising, preserve the old render separately before scheduling its replacement. Render game:rug and the four ranges of silence before the operator so his monitor can use the two matching views. The uncut rug take includes sixteen spare frames. The operator, call, chip, deal and revenge strips are interleaved by source offset. The local button pickup replaces the first 190 birthday frames. A new complete birthday render from the corrected script can stand on its own when the pickup is absent.

```sh
bash batch/eight_render.sh birthday business:deal call chip game:arrival game:rug game:resign
blender -b --python-exit-code 1 --python scenes/eight_silence.py -- ../out/film8/silence/v2
bash batch/eight_render.sh operator send:return business:revenge send:trip tag
python3 batch/eight_cut.py all
python3 batch/eight_review.py
```

Review packed/joined.json against the numbered contact and edit sheets. The source reports describe uninterrupted Blender strips. The joined sheet numbers map to the actual movie. The simplified clerk rig and earlier video inserts require visual inspection.

## Languages

Use the dubbing procedure with episode 8. Regenerate changed takes with record.py only when necessary. Use Python with NumPy for build.py. The local ID token is local-3d. Check both M4A and SRT pairs before running batch/eight_local.py, which creates viewing copies with alternate audio. Preserve the English original. The private release folder beside the movie contains the metadata, cover recipe and checksums. No publication is performed here.
