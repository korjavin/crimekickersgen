---
name: youtube-release
description: Prepare and verify the YouTube package for each new or revised Crime Kickers film, including EN, DE and RU metadata, chapters, tags and thumbnails. Use at final export, authorized upload or localization of an existing review copy.
---

# YouTube handoff

The agent finishing the film owns this step. Follow section 9 of the lore repository's make-film skill for uploads and captions. Work from the generator root. Keep the master, IDs, manifests, tokens and review URLs out of public Git. Never change films 1 or 2, delete videos, schedule or make public.

## Prepare on every final export

1. Watch the final cut and read its matching SRT, including credits and any extra scene. Verify names against the lore and earlier localized episodes. Rebuild timings and crops for every revision. Use a private working directory outside Git.
2. Write a concrete English hook followed by ` | Crime Kickers – Part Six` with the correct number. Keep an accurate author title. Adapt naturally in German (`Teil 6`) and Russian (`серия 6`). Limit each full title to 100 characters. Open descriptions with the dilemma, leave the resolution open, mention a post-credit scene when present. Link only to verified public episodes and the series playlist. Add localized chapters starting at 00:00 with at least three sections of at least ten seconds each. Describe only confirmed audio and caption tracks. Use one compact tag list for series, episode, characters, genre and relevant story terms.
3. Import `film/covers.py` via `PYTHONPATH=film`. Call `covers.cover(number, movie, shots, caption, color)` for each language. Movie is relative to out, shots are two (seconds, square size, x, y) tuples. Set covers.DEST to the private directory and move each part-N.jpg immediately to en.jpg, de.jpg or ru.jpg. Use expressive frames, the same composition and a short localized hook. Inspect all three at phone size for legibility, accents, faces, crop and duration badge. Use 1920×1080 JPEG under 2 MB. Never run the historical batch.
4. Save job.json beside those files. Fields are `id`, `expected_title` (current exact title), `duration` (YouTube ISO duration), `tags` (string array), `texts` (en, de, ru objects each containing title and description). Leave target fields blank until matched.
5. The agent generating the film must copy the three finished JPEGs directly into the generator root's `Covers/` directory, even for offline delivery. Use the two-digit episode number as in `06-EN.jpg`, `06-DE.jpg`, `06-RU.jpg`. Verify all three against the current cut's files and report the path and filenames. Never create archives or nested delivery folders. Stop here for offline work.

## Complete each authorized review upload or metadata request

- Verify the channel with `python3 film/youtube.py who`. Match the exact ID, cut, duration, current title, audience, language, processing and caption status. If the author already uploaded it, use that copy. Resolve any ambiguity before writing.
- Run `python3 film/package_video.py /path/to/job.json` then repeat with `--apply` for the confirmed authorized item. This replaces titles, descriptions, tags and the default English cover on one nonpublic video. It preserves other translations and never writes status. Keep author-managed subtitles and audio intact.
- Check readback for all three languages, tags, visibility, audience and captions. Inspect the returned thumbnail image after propagation. If interrupted, check current state before retrying. Never submit translated artwork to the default thumbnail endpoint. The author uploads DE and RU manually in Studio.
- When the private sibling SEO project exists, follow its AGENTS.md. Refresh inventory, record the ID and exact master, save localized texts, artwork, checksums and journal entry there. After saving the approved covers, run `python3 ../SEO/tools/export_covers.py` and verify the delivered files still match. Report the review link, verified changes and remaining manual steps in Russian.
