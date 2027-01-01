---
name: episode-inputs
description: Turn a CrimeKickers story into paste-ready generation inputs — keyframe image prompts composed from the crimekickerslor story bible (art-style anchor + verbatim character appearance blocks) so the heroes stay exactly on-model, plus begin→end-frame Veo prompts for each clip. Use for a NEW/side story with no drawn panels, or to extract an existing comic episode's prompts. Triggers: "инпут для 11 labs", "промпты для новой истории", "сделай кадры по Библии", "prepare inputs for S01ENN".
---

# Episode inputs — keyframes + clips

Produces `episodes/<slug>/` that the owner pastes into an image model and then into
the ElevenLabs console by hand. Two prompt kinds: **image prompts** (keyframes) and
**video prompts** (clips between keyframes).

Bible = the vault at `~/Projects/crimekickerslor`. Read from it; never write to it.

## A. New story (the usual case — no existing panels)

### 1. Get the beats
Ask the owner for the story text or beat list if it isn't already given, and for the
narration (text now, produced `narration.mp3` later). Break it into **5–6 keyframes** —
that matches the established rhythm (~8s clip + hold per beat, ~90s episode). Each
keyframe is a single frozen image; the motion between them is the clip's job.

### 2. Compose each image prompt
`panels/N.prompt.txt` (prompt) + `panels/N.negative.txt` (negative prompt).
Copy the following blocks **verbatim, word for word** — identical wording across
keyframes is the single strongest lever for visual consistency, and rewording is how
heroes drift off-model:

| What | Where in the vault |
|---|---|
| Art-style anchor (lead block of EVERY prompt, unreworded) | `Meta/Visual Style Guide.md` → "Art-Style Anchor — v1" |
| Each character on screen | `Characters/<Name>.md` → "Appearance (detailed)" |
| Powers rendered on screen | `Meta/Visual Style Guide.md` → "Reusable power visualizations" |
| Recurring settings, props, logo, signage | same file → "Recurring settings & props" |
| Composition devices (ghost-image / scale register) | same file → "Reusable composition techniques" |
| Negative-prompt staples | same file → "Prompt-craft notes" |

Structure each prompt like the ratified examples in
`Stories/S01E01/S01E01 — Panel Prompts.md`: style anchor → shot type + setting +
palette → focal point → each character with their verbatim descriptor → signage/props
→ one line on how the composition reads. Per-beat mood, lighting and palette go
**after** the anchor, never inside it. Negative = the staples plus scene-specific
guards (whatever must NOT appear yet in this beat).

Before writing, check `Meta/Visual Style Guide.md` for **continuity gates** on the
characters involved (e.g. Pho-boman's belly-dragon and full silhouette are suppressed
before S01E04 Panel 4) and honour where the side story sits on that timeline.

If a needed look has no spec in the bible, invent it, mark it **PROPOSED** inline, and
surface it to the owner for ratification — that is the vault's canon policy. Do not
silently resolve a contradiction; flag it.

### 3. Paste sheet
`python3 .claude/skills/episode-inputs/inputs.py sheet episodes/<slug>`
Optional `titles.json` (one keyframe name per entry) fills the sheet's name column.
Also write `segments.json` — one narration text per keyframe, in order; it drives
pacing in `spike/assemble.py`.

### 4. Owner renders the images
Owner pastes each prompt/negative pair into an image model (16:9) and saves the result
at `panels/N.png`. Nothing more to do until those files exist. Then → section C.

If the story later gets ratified into the vault, the prompts belong there as a
`<EP> — Panel Prompts.md` note — that is the vault's `panel-prompt-smith` job, not this
skill's.

## B. Existing comic episode (prompts already authored in the vault)

`python3 .claude/skills/episode-inputs/inputs.py episode S01E04`

Extracts `panels/N.prompt.txt` / `N.negative.txt` verbatim from
`Stories/S01E04/S01E04 — Panel Prompts.md`, narration from the `— Narration.md`
"Panel-synced breakdown", and writes the sheet. Image count = number of GENAI PROMPT
blocks, so a two-beat panel correctly yields two images. **Never rewrite extracted
prompts** — if one is wrong, fix it in the vault. Then → section C.

## C. Clip prompts (both paths)

Clip `i`: **start frame = `panels/i.png`, end frame = `panels/i+1.png`**. The last clip
has a start frame only (animate the final keyframe in place). This chaining is what
makes transitions seamless — clip `i` ends on the exact image clip `i+1` starts from.

One `clips/N.txt` each. Rules validated on S01E1 / S01E02:

- Open with: `Animated motion comic in a detailed ink-and-wash comic book illustration style, matching the start frame exactly.`
- Then the motion beats **in narrative order** — the physical journey from the
  start-frame scene to the end-frame scene. Source them from the two keyframe prompts
  and that beat's narration text.
- Repeat one fixed identity phrase per character on screen, copied from the keyframe
  prompt (e.g. "the blindfolded man in the blue W t-shirt"). Identity drift is the
  main failure mode.
- Camera: name **one** simple move (slow push-in, aerial pull-back, drift up). Veo
  handles one well and several badly.
- Close with: `consistent line art, no new text or captions appear.`
- One paragraph, ~60–120 words. Tone reference: `spike/prompts/s01e1/`.

Known weakness: baked-in SFX lettering and speech bubbles warp during the morph — for
a new story, prefer keyframes with no lettering at all.

## D. Hand off

Point the owner at `episodes/<slug>/PASTE.md` — every prompt, where to save each
output, and the console settings (Veo 3.1 standard, 8s, 16:9, 720p, audio OFF). Once
`console/clip*.mp4` and `narration.mp3` are in place:
`python3 spike/assemble.py episodes/<slug>`.

The ElevenLabs `/v1/flows` API is Pro-gated (402 on creator), so console-by-hand is the
current path; `spike/api_video_test.py` is the API version, ready for the upgrade.

## Finished films

If this task continues through final film export or YouTube delivery, run [youtube-release](../youtube-release/SKILL.md) for the final cut and each replacement. Prompt generation alone grants no upload permission.
