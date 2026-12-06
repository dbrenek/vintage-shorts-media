# Vintage shorts pipeline

This repo hosts the Reels for two Facebook Pages and holds everything needed to make more.

## HARD RULE: which Pages may be posted to

Post ONLY to these two Facebook Pages (Windsor.ai connector `facebook_organic`, account = Page ID):

| Folder   | Page                       | Page ID            |
|----------|----------------------------|--------------------|
| soccer/  | When Football Was Football | 1472888545911917   |
| hockey/  | The Barn Tapes             | 1476127178919043   |

The Windsor.ai login can also reach other Pages (e.g. LCM Publishing, Stickrealestate).
NEVER post, edit or delete anything on any Page other than the two IDs above. Never use the
`facebook` (Meta Ads) connector. If a Page ID ever looks different, stop and do nothing.

## Layout

- `<page>/queue.json`: posting queue. Items in order; `posted: false` = waiting.
  Each item: `file` (path in this repo), `caption` (Facebook text), plus `post_id`/`posted_at` once posted.
- `<page>/videos/`: finished MP4s waiting to be posted (720x1280, 25 fps, 3–90 s).
- `<page>/specs/`: one JSON spec per short (see below).
- `<page>/candidates.json`: openly licensed source reels; `status` unused / used / rejected.
- `<page>/badge.png`: the Page's circular logo, used as the watermark. Hockey: only build once
  `hockey/badge.png` exists (The Barn Tapes logo, supplied by Drew).
- `tools/render.py`, `tools/transcribe.py`, `tools/fonts/`.

Raw video link for Facebook: `https://raw.githubusercontent.com/dbrenek/vintage-shorts-media/main/<file>`

## Posting run

For each page folder (soccer, then hockey):
1. Take the first item in `<page>/queue.json` with `posted: false`. None? Skip that page.
2. `curl -sI` the raw link; it must return 200.
3. Windsor `execute_action`: connector `facebook_organic`, action `create_reel`, account = that
   page's Page ID from the table, params `{video_url, description: caption}`.
4. On success set `posted: true`, `post_id`, `posted_at` (UTC). Then `git rm` the video file.
   On failure leave `posted: false`, add `last_error`, and do not retry more than once.
5. Commit and `git push` (normal push; never force-push, never rewrite history).

## Build run (making new shorts)

Setup: `pip install --break-system-packages -q faster-whisper`; copy `tools/fonts/*.ttf` to
`~/.fonts/` and run `fc-cache -f`. Work in `work/` (git-ignored).

Keep at least 15 unposted items per page; make at most 8 shorts per run. For each short:

1. Pick the next `unused` candidate, newest first. Mark `rejected` (with a reason) and move on if:
   it is not the right sport (field hockey is not ice hockey); it is 1940–45 occupation-era
   material with Nazi, NSB, Jeugdstorm or Wehrmacht content; the footage is unusable; or it
   would make a short under ~20 s. If candidates run low, search Europeana
   (`https://api.europeana.eu/record/v2/search.json`, `wskey=api2demo`, `qf=TYPE:VIDEO`,
   `reusability=open`, Dutch/English/German/Czech keywords) and append new ones. Only use
   Public Domain Mark, CC0, CC BY or CC BY-SA material.
   Hockey also: Internet Archive advancedsearch (`archive.org/advancedsearch.php`) for US public-domain
   films only: Library of Congress items marked public domain, U.S. National Archives / FedFlix
   (federal works, Ford Film Collection). Skip uploads where the uploader may not own the rights,
   cartoons, feature films, TV broadcasts, VHS rips and anything NHL. Never YouTube.
2. Download with curl. Make a timestamped contact sheet (ffmpeg `fps=1/2,tile`) and look at it.
3. `python3 tools/transcribe.py <video> work/<name>.json nl`. Silent film: no transcript; write
   short factual captions describing what is on screen.
4. Write the spec `<page>/specs/<name>.json`:
   - `name`: `NNN_YEAR_Short_Description` (NNN = next number for that page).
   - `page`: `soccer` or `hockey`.
   - `hook`: [start, end] of the single most exciting moment of THIS clip's own footage
     (a goal, a save, a crash, a big hit), 3–6 s. It plays first, then the clip from the start.
     The hook is footage, never a text card.
   - `pieces`: the parts of the reel to keep, cut at sentence boundaries; total with hook 30–85 s.
   - `lines`: [start, end, English text] following the narration timing. Translate faithfully:
     keep the narrator's wit and period tone, add no facts, leave out any name you can't verify.
   - `title`: short, curiosity-driven and TRUE, ALL CAPS, ≤ 45 characters
     (e.g. "THIS 1955 NEWSREEL ROASTED WOMEN'S FOOTBALL").
   - `kicker`: `YEAR · WHAT/WHERE`, e.g. `1953 · NETHERLANDS 1–2 SWITZERLAND`.
   - `credit`: CC BY-SA → `Footage: Polygoon-Profilti / Beeld en Geluid · CC BY-SA 4.0`;
     Public Domain Mark → `Footage: Polygoon / Beeld en Geluid · Public Domain`
     (use the real archive name for other providers).
   - `crop` (optional): `w:h:x:y` to trim pillarbox/black edges from the source (Romanian ANF 1280x720
     files: `944:704:168:8`; Polygoon 720x576: `696:576:12:0`).
5. `python3 tools/render.py <spec> <source> <page>/videos/<name>.mp4`; check one frame.
   House look (set by Drew): clip centred full-width over a blurred copy of itself, thin black bars,
   Page badge top-left, the spec `title` in white above the clip, white English subtitles under
   the clip. No on-video credit (it goes in the Facebook caption).
6. Append a queue item with a Facebook caption in house style: a hook line with 1–3 emoji,
   1–2 sentences of story, a question for older viewers, 5–6 hashtags (soccer always
   `#WhenFootballWasFootball`, hockey always `#TheBarnTapes`), then the credit line:
   - CC BY-SA: `Footage: Polygoon-Profilti / Netherlands Institute for Sound & Vision (openbeelden.nl), CC BY-SA 4.0. Translated and edited; this edit is shared under CC BY-SA 4.0.`
   - Public Domain: `Footage: Polygoon / Netherlands Institute for Sound & Vision (openbeelden.nl), public domain.`
   Interleave subjects so the same match or topic isn't posted twice in a row.
7. Mark the candidate `used`. Commit and push after every 2–3 shorts (normal push only).
