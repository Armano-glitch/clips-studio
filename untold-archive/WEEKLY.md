# Weekly batch: make and schedule next week's 7 Shorts

This is the job the Friday scheduled task runs. Follow it top to bottom.

Channel facts (name, handles, bios, time zone) are in `CHANNEL.md`. Every story
already made is listed in `SCHEDULE.md`. Never repeat one.

## 0. Setup check

The environment's setup script installs the free Kokoro voice. Check it:

    ~/.kokoro-venv/bin/python -c "import kokoro_onnx, soundfile, PIL" && ls ~/.kokoro-models

If that fails, run the setup commands in the docstring of `pipeline/tts_kokoro.py`.
ffmpeg (with libass), ImageMagick `montage` and the Inter font are also needed.

## 1. Pick 7 stories

Next week runs Monday to Sunday. Pick 7 dark-history or unsolved-mystery stories that:
- are not in `SCHEDULE.md`
- are well documented, with facts you can state accurately
- have public-domain images on Wikimedia Commons (paintings, engravings, period photos)

Mix the eras and places. Good sources of ideas: famous disappearances, lost
expeditions, unexplained events, undeciphered texts, historical cold cases.
Avoid stories about living people and recent crimes.

## 2. Write the scripts

Copy `pipeline/stories_week1.py` to `pipeline/stories_weekN.py` and replace STORIES.
Rules for every script:
- 7 to 9 short paragraphs; each paragraph is one shot. About 110 to 130 words in total (45-55 s).
- Line 1 is the hook: a striking fact in one sentence, with "..." before the twist.
- Last line is a question to the viewer ("What do you think happened?").
- Every fact must be correct. Hedge contested claims ("some accounts say").
  If unsure of a number, leave it out.
- Write numbers as they should appear in captions ("1908"); Kokoro reads them fine.
- `post`: a YouTube title under 70 characters ending in " 🕯️ #shorts", a TikTok
  caption with a question and hashtags, a YouTube description with 2-3 real sources
  and "Images: public domain, via Wikimedia Commons.", and topic tags.

Number the files after the last one in `SCHEDULE.md` (e.g. 009 to 015). Run the
script to write each `videos/NNN-slug/story.json`.

## 3. Get images

    cd pipeline
    python3 commons.py cat "Category name"          # browse a Commons category
    python3 commons.py search "query" --limit 12    # or search
    python3 commons.py fetch ../videos/NNN-slug/assets "File:A.jpg" "File:B.jpg" ...

`fetch` only saves public-domain or CC0 files and writes CREDITS.txt. Wikimedia
rate-limits hard (HTTP 429): run all fetches in one background script, one story
after another, and expect about 5 minutes per story. Re-running `fetch` with the same
list skips files already saved, so retry failures by running it again later.

Aim for 5 to 8 images per story. Make a contact sheet and look at it before mapping shots:

    montage -label '%f' -geometry 260x300+4+4 -tile 4x img*.* /tmp/sheet.png

Then set each paragraph's `image` (with the right extension), `mode`
(`cover` fills the frame, `fit` shows the whole image over a blurred copy),
`zoom` (`in`/`out`) and `focus` [x, y] for cover crops. Keep text columns and
captions out of cover crops. Reusing an image with a different crop is fine.

## 4. Build and check

    ~/.kokoro-venv/bin/python build.py ../videos/NNN-slug/story.json

Voice is `bm_george` at speed 1.0. Each video takes about 3 minutes. Then grab 6
frames per video into a sheet and look at it: no unreadable captions, no stray text
in crops, nothing blank. Fix and rebuild any that fail. Videos must be under 60 s.

## 5. Upload and schedule (WoopSocial connector)

Project `199956789578432512`. Accounts: TikTok `199957817937887232`,
YouTube `199957658218790912`.

For each video:
1. `media_uploads_create_session` with the exact file size.
2. `pipeline/upload_parts.sh VIDEO.mp4 URL1 URL2 ...` with the part URLs in order.
3. `media_uploads_complete_session` to get the `mediaId`.
4. `posts_create`, scheduled for 08:00 Europe/London on its day (convert to UTC:
   08:00Z in winter, 07:00Z during British Summer Time), with
   `retryPolicy {maxRetries: 3, delaySeconds: 3600}` and both accounts:
   - TikTok: `postType VIDEO`, `postMode DIRECT_POST`, `privacyLevel PUBLIC_TO_EVERYONE`,
     comments/duet/stitch true, `isAiGeneratedContent true`, branded false, autoAddMusic false.
   - YouTube: the title, `privacy public`, `category "27"`, `madeForKids false`, tags,
     and a `contentOverride` with the description plus "Narration: AI voice."

Check `posts_get` shows both targets `NOT_STARTED` with the right time.

**If the WoopSocial connector tools (`mcp__WoopSocial__*`) are not available**, use
the REST client in this repo instead. It needs a WoopSocial API key saved as a
network secret for `api.woopsocial.com` on the environment (the proxy adds it to
each request, so pass a dummy key):

    cd /path/to/clips-studio && python3 -c "
    import sys; sys.path.insert(0, '.')
    from pathlib import Path
    from publish.woopsocial import WoopSocialClient
    c = WoopSocialClient('dummy')
    mid = c.upload_media(Path('untold-archive/videos/NNN-slug/slug.mp4'), '199956789578432512')
    print(c.create_post({...same body as posts_create, with this mediaId...}))"

If there is no connector and no key, build the videos anyway, commit them, and say
in the report that scheduling was blocked and why.

## 6. Record and report

- Add the 7 rows (file, date, story, post ID) to `SCHEDULE.md`.
- Commit the scripts, story.json files, images and CREDITS.txt (rendered mp4 and
  voice.wav are git-ignored), and push.
- Finish with a short report: the 7 titles with their dates, anything that failed,
  and how to cancel one (delete its WoopSocial post before 08:00).
