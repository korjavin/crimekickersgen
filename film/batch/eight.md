# A Real Friend · local review

Run from the film directory on the production machine. This edit uses local takes, fonts, motion files, the Part Seven sets and the existing 24 fps footage. Preserve earlier cuts. Never use the historical cover batch.

## Edit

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
