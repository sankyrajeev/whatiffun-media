# Story videos — playbook (read fully before making one)

**ONE WHAT-IF A DAY (owner, 2026-12-28: "What ifs can be bought to one"). Only STORY A runs: Instagram 11:30, YouTube 13:40. STORY B is paused; ignore every STORY B line and "two a day" below. Pick a different kind of what-if from yesterday's.**

**INSTAGRAM = TRIAL REEL (owner said yes, 2026-12-29). The 9:16 cut goes out as `TRIAL_REEL`, so followers mostly see puzzles. Overrides every "normal Reel" line below. If Metricool rejects it, do not post a normal Reel; tell the owner.**

**YouTube time change (2026-12-24, overrides the times below): STORY A goes to YouTube at 13:40 IST, not 11:00 (Metricool's shared YouTube quota resets at 13:30). Its Instagram Reel stays at 11:30. STORY B is unchanged.**

Owner, 2026-11-21, after approving "What if the Eiffel Tower was made of human bones?" (16:9 + 9:16 in our look):
**"post 2 videos like this everyday on youtube. and 1 video 9:16 on instagram everyday. you can choose which one goes on instagram."**
Earlier the same day: "for youtube its better if its horizontal videos, for these videos prioritise youtube",
"the voice modulation when explaining is not right" (fixed by voicing the whole script in ONE take) and
"dont forget to follow our UI guidelines" (the whatiffun look, below). Topics he wants: murder mysteries, rescue
missions, abnormal human beings, fun facts nobody knows, weird "what if" ideas ("what if the Eiffel Tower was
made of human bones"), weird stuff. He chose **vidIQ only** for drawings and voice (not OpenArt).

## Slots (IST)
| Run | Makes | Posts |
|---|---|---|
| STORY A (task fires ~08:20) | one story, both formats | YouTube 16:9 regular video at **11:00** + its 9:16 as an Instagram Reel at **11:30** |
| STORY B (task fires ~12:20) | one story, both formats | YouTube 16:9 at **16:00** + its 9:16 as an Instagram Reel at **20:30** |

Owner, 2026-12-24: "Post the what ifs as videos on Instagram too" — every what-if goes to Instagram (as a trial reel
since 2026-12-29), A's at 11:30 and B's at 20:30.
YouTube best-time data (Metricool, 2026-11-21): 16:00 is the daily peak, 10:00–15:00 next; 20:00+ is weak.
A and B on the same day use DIFFERENT kinds of weird what-if (see Topics). Never repeat a topic in `story/HISTORY.md`.

## Credits (vidIQ only — check first)
- Costs: voice 28 per 1,000 characters (rounded up, so keep the script ≤ 1,000 characters); drawings 22 each; titles 5.
- Per story budget: voice 28 + at most **3 new drawings** (66) + title 5 ≈ 100. Reuse art from `story/library/` and
  earlier stories' `art/` wherever it fits; when you draw a generic stick figure (pointing, shocked, thinking,
  running…), also copy it to `story/library/` for later stories.
- The four daily puzzles need ~20 credits/day for titles. Before spending anything: `vidiq_balance`; reserve =
  20 × days until `renewableResetsAt`. If `totalCredits − reserve < 110`, make nothing, send the owner ONE line
  ("Story <A/B> skipped today: vidIQ credits at X, they renew on <date>.") and stop.

## Topics: WEIRD WHAT-IFS ONLY (owner, 2026-12-24: "The same story format. But with weird what ifs maybe?")
From 2026-12-24 every story, A and B, is a weird, absurd "What if…?" told with real maths and real science, like
the approved Eiffel Tower of bones and the Santa-in-one-night story. Mysteries, rescues, abnormal humans and weird
history are retired: on YouTube they got about 2 views each. A good one is strange enough to make someone click
("wait, what?"), simple enough to picture from the title alone, and has a surprising, true answer at the end.
Rotate these five kinds (A and B on the same day use different kinds; never repeat a topic in story/HISTORY.md):
1. **Your body** — what if you swallowed a spoonful of a neutron star, sneezed at the speed of sound, never slept again.
2. **Earth and space** — what if the Earth stopped spinning for one second, the Moon were twice as close, it rained for a year.
3. **Wrong size** — what if an ant were the size of a car, a blue whale shrank to a mouse, your house were made of sugar.
4. **Famous things remade** — what if the Pyramids were made of ice, the Eiffel Tower of glass, Mount Everest of popcorn.
5. **Everyone at once** — what if everyone on Earth jumped together, flushed at the same time, stopped using phones for a day.
Do the maths in Python and keep it, with sources for every input number, in notes.md. Never retell an existing
famous video's exact what-if and answer: if a quick search shows a well-known video with the same question, pick
another or a stranger twist. Title: start with "What If", ≤ 70 characters, the strange image in the first 6 words.

## Steps
1. `git pull`. Check Metricool (`getScheduledPosts`, blogId 7560268, Asia/Calcutta): if a NON-DRAFT YouTube post is
   already scheduled within 45 min of your slot today, do nothing and finish. Credit check (above).
2. **Research** with WebSearch/WebFetch: ≥ 2 reputable sources for every number and key claim. Write
   `story/<slug>/notes.md` (sources as links, the maths). Slug = short kebab-case.
3. **Script**: 130–170 words, ≤ 1,000 characters (~55–70 s). **The first words George says are always "What if…"** (owner, 2026-12-24: "Always start with 'what if blah
   blah!'"): the opening sentence is the title's what-if question, spoken word for word, ≤ 12 words, e.g. "What if
   the Pyramids were made of ice?" Nothing before it: no "Imagine", no date, no name, no fact. Check the script's
   first two words before generating the voice, and check the whisper word timings afterwards; if the voice doesn't
   start with "What if", fix the script and regenerate.
   Then 3–5 beats that escalate, each with ONE concrete number or picture, then the twist/answer, then
   "Subscribe for more weird what-ifs." Short spoken sentences; write numbers as
   words ("seven thousand three hundred") so George reads them right. Clean it with the `humanizer` skill's rules.
4. **Voice**: `vidiq_voiceover_generate`, voiceId `JBFqnCBsd6RMkjVDRZzb` (George), the whole script as ONE `script`
   string. NEVER `scriptLines` (per-line voicing gave every fragment a sentence ending — the owner noticed).
5. **Drawings** (≤ 3 new): `vidiq_image_generate` in ONE call, `background: "transparent"`, `aspectRatio` "9:16"
   for tall subjects or "1:1", no `model`. Prompt = the subject + this style line: "hand-drawn cartoon illustration,
   bold dark ink outlines, warm muted colours with cream and bone highlights, characters are simple stick figures
   with round white heads, expressive faces and black line limbs, one isolated subject, no text, no frame, no
   background". Poll each with `vidiq_job_poll` for its imageUrl.
6. **Download** (the workspace can't reach vidIQ hosts): write `story/fetch/<slug>.txt` with lines
   `story/<slug>/art/raw/<name>.png <imageUrl>` and `story/<slug>/narration.mp3 <audioUrl>`, commit, push, then
   `git pull` every ~20 s until the files exist (~1 min; `.github/workflows/fetch-media.yml`).
7. **Word timings**: write `story/align/<slug>.txt` containing `story/<slug>/narration.mp3`, commit, push, poll
   `git pull` until `story/<slug>/narration.words.json` exists (~4–6 min; `.github/workflows/align-words.yml`, whisper).
   If a list file with the same content already exists, use a new file name (the workflow fires on changes).
8. **Build**: `python3 story/engine/story.py prep story/<slug>` (trims, adds the cream sticker outline so black
   stick figures read on our dark background). Write `story/<slug>/story.json` (format in the engine's docstring;
   `story/eiffel-bones/story.json` is the worked example): one shot per beat, a new shot every 3–6 s, each with an
   amber kicker (≤ 3 words), l1/l2 ≤ ~22 characters, `num` + `num_at` on the beat's key number, art moving
   (sway/bob/pulse), `grid` for "enough for 24 towers"-style counts, `dim_at`/`out_at`/`in_at` for before→after.
   Use `at_s` / `word_fix` if whisper timed a word badly (check words around long pauses).
9. **Look before rendering**: `stills` for BOTH formats at the busiest moment of every shot; view them. Fix text
   overlapping art, empty stages, unreadable captions, anything outside x 100–980 / y 180–1640 (9:16).
   Then `render` 16x9 and 9x16 (~75 s each) and `thumb`. Check: duration ≈ voice + 3 s, `LUFS -14.0`,
   captions match the speech, a frame from the middle of each format looks right.
10. **Title**: `vidiq_generate_titles` (type "long", numTitles 6, previousTitles = recent titles in story/HISTORY.md).
    Pick the highest-scoring honest one (no clickbait the video doesn't deliver).
11. **Publish**: copy to `reels/stories/YYYY-MM-DD-<slug>-16x9.mp4`, `-9x16.mp4`, `-thumb.jpg`; add the
    `story/HISTORY.md` row; commit + push (pull --rebase, retry); confirm the raw URLs return 200.
    Metricool `createScheduledPost` (blogId 7560268, autoPublish true, timezone Asia/Calcutta):
    providers [youtube], media [16:9 raw URL], videoThumbnailUrl = thumb raw URL (if the call is rejected with
    VIDEO_THUMBNAIL_NOT_APPLICABLE, resend without it), youtubeData {title, type "video", privacy "public",
    madeForKids false, category "ENTERTAINMENT" (EDUCATION for fact stories), tags 8–12 plain keywords}.
    text (the YouTube description) = 2–3 plain lines on the story, blank line, "Sources:" + the links from notes.md,
    blank line, "#whatif #storytime #whatiffun" (3 hashtags).
12. **Instagram (both A and B)**: schedule YOUR story's 9:16 cut as an Instagram TRIAL REEL — A at 11:30 IST, B at 20:30 IST:
    providers [instagram], instagramData {type "TRIAL_REEL"}, caption = `<title>`, blank line, one or two calm
    lines setting it up, "Sound on. 🎧", blank line, exactly 5 hashtags ending #whatiffun (e.g. #whatif #facts #science
    #storytime #whatiffun). First check Metricool: if a non-draft Instagram post is already within 45 minutes of that time, move
    yours to the nearest free half hour. Read it back later; if it shows ERROR, re-post once 45+ minutes later.
13. **Report**: SendUserFile the 16:9 and the 9:16 + SendUserMessage: title, when each posts, credits left.
    Plain words.

## The look (fixed — the owner's UI guidelines)
Warm near-black radial background with a soft amber floor light; amber spaced Inter SemiBold kicker; cream
Instrument Serif headline (2nd line italic); big amber serif numbers; Inter SemiBold cream captions at the bottom;
`@whatiffun` mark; the dark rounded end card "Subscribe / @whatiffun / for more …" with a soft 3-note chord.
Drawings = stick-figure cartoon cut-outs with the cream sticker outline. All of this is built into the engine —
never switch to a white background or another font.
