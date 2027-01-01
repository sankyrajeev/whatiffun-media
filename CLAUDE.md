# whatiffun reels — playbook

This repo hosts the videos for **@whatiffun** (Instagram Reels + YouTube Shorts; public raw links are what
Metricool posts from) and the code + rules for making them. FOUR reels a day from 2026-11-13 (owner's
call): 10:00, 13:00, 15:00 and 18:00 IST. From 2026-12-09: 10:00 = MARBLE MUSIC (see 🎵), the other three = SPOT IT. (Weekly review 2026-12-06 recommends cutting to three — the owner decides.)

## CURRENT PLAN (2026-11-10) — read this first; it overrides older sections where they conflict
The owner: "You are free to make decisions and constantly upgrade." Decide, ship, measure, improve.
No need to ask the owner anything; report what you did.

**🔁 RESET (2026-12-29, after the owner: "Our videos were getting 8M views in 30 days. You are failing."). READ FIRST. Overrides every puzzle, look, difficulty and review rule below wherever they conflict.**
Facts: 30-day account views fell from 8.95M (11-11 to 12-10) to 3.31M (11-29 to 12-28). Four puzzles (Nos. 43, 17, 20, 21) made 71% of all plays. The part of the fall we caused:
- On 11-15 we banned "a little slower / longer". That was the best family we had: ONE CALM WAVE, ONE OBJECT OUT OF TIME. 5 of 6 passed 45k (Nos. 17 1.82M, 20 1.52M, 25 89k, 33 73k, 29 46k; miss: No. 28 with 147 tiny objects). Being early may have helped them too.
- The hits are DARK, CALM and THIN: small elegant objects with space round them on near-black, one wave you see across the whole board at once. Later boards were crowded, chunky, or flat cartoons.
- The blind review does not predict plays (No. 43, 4.3M, scored 6). It held 4 puzzles in a row and left the page with no puzzle for two days.
0. **⬛ BIGGER BOARDS (owner, 2027-01-01, on the No. 195 fans: "add a lot more rows and columns and reduce the size so it gets harder and people stay"). From 2027-01-02, every puzzle. Overrides every older object count and minimum size in this file.**
   - 13:00 = **9 columns x 12 rows = 108**. 18:00 = **10 columns x 13 rows = 130**. One size per slot for a week (01-02 to 01-08), so we can see which is better. The weekly review compares plays, skip rate and average watch time with the 60-72 boards (Nos. 189-196) and picks one.
   - Use the free space: about 85-95 px per cell, grid from x 90 to 1010 and y 480 to 1640, with clear space round each object. Column letters go to I or J. Headline stays big.
   - Smaller means simpler: one bright moving part per object, strong contrast, no fine detail. Our old big boards (No. 24 candles, No. 28 compasses) did only 3-5k, and the objects were tiny and fussy. At 360 px wide you must still see each object move. If not, simplify the object; do not cut the count.
   - The odd one still breaks one clear rule for the whole loop, or for the whole rest period. check.py must find only that cell on the bigger board.
1. **Both slots, until the numbers say stop: the WAVE family.** 108 or 130 (rule 0) thin, real, familiar objects doing their normal swing, tick, bounce or spin in one wave (spiral, ripple, diagonal, two-armed). One does 11 cycles while the rest do 12 in a 12 s seamless loop, or keeps going when the rest stop (No. 43), or turns the other way (No. 21). Pendulums, metronomes, springs, tops, hourglasses, lanterns, fans, swings, wind chimes, clock pendulums. Never the same object twice in 7 days; a different wave and colours each time. Start from `src/2026-12-29-spot-pendulums2/pend.py`.
2. **2D or 3D, whichever looks better.** Glassy, brass, soft glow, light trails. Near-black background, clear space round each object. The "fill 80% of the frame" and "no dark areas" lines in LOOK FIRST do not apply to these. A smooth two or three colour sweep, never random colours.
3. **Very hard, but fair:** put the odd one where neighbours already differ (near a swirl centre or a wave front), never touching another object, never in the outer ring. It starts in step. No sound clue.
4. **Must pass before posting (yes/no, no scores):** check.py on the finished file finds only the odd cell; the loop is seamless; nothing overlaps, is cut off or unreadable at 360 px wide; it does not look like yesterday's. If something fails, fix it, and keep fixing until it passes. **No more holding a puzzle because a reviewer scored it below an old hit. Do not leave a puzzle slot empty.**
5. **Instagram is the judge.** At 24 h look at the skip rate: under 36% = make another of that kind within 3 days with a new object; 36-42% = change the first frame; over 42% twice = stop that kind. Log it daily.

**🎯 BACK TO WHAT WORKED (owner, 2026-12-24: "You are randomly posting stuff... the puzzles are way too easy. You aren't learning. You need to verify these videos. It's extremely sad that you went from very good to horrible... Make 3d videos if you have to"; "do web research do trending topics go off course sometimes"). THIS BLOCK OVERRIDES every older puzzle, slot, badge, rule-type and family rule in this file wherever they conflict.**
The evidence (Metricool lifetime plays, 12-24): No. 43 fans 4.28M, No. 17 pendulums 1.79M, No. 20 metronomes 1.51M, No. 21 tops 897k. Nos. 164-179 were mostly 0.4k-7k, skip 44-62%.
The same object shows why: tops in one clean swirl (No. 21) 897k; tops flopping at random on a busy board (No. 109) 8k. What drifted: hypnotic patterns became
random chaos with decoys, elegant physical objects became clip-art cartoons, and rules became jokes (a wig, a head popping off). Likely causes, not proven ones: the big hits also came early.
1. **PATTERN FIRST.** Every object moves in ONE synchronised wave, swirl or ripple that is beautiful with no puzzle at all. NO random phase, NO decoys, NO speed jitter, no scenery.
2. **HARD BY DESIGN.** The odd one shares the pattern exactly and breaks one property all the time that you only see by looking straight at it (spin direction, rhythm, order).
   **A single still must never reveal it.** Never a flash event twice a loop, never a gag.
   **🧠 VERY HARD (owner, 2026-12-28: "make the puzzle very hard"). Both slots, from 12-29; overrides every softer difficulty line in this file.**
   a. **56-72 objects**, each still at least 95 px wide at 1080 px. Hard because there is a lot to check, never because things are tiny, dark or blurred. (The held 30-pinwheel board is too easy.)
   b. **One hidden property only.** Size, colour, brightness, speed, tilt, shadow and timing of the odd one are identical to its neighbours. No sound clue and no hint in the caption.
   c. **The shared wave hides it.** The whole board moves in one big visible wave (tilt or height), so the eye follows the wave and not the odd one. Still no decoys and no random phase.
   d. **Fair.** The odd one is wrong for the whole loop, so once you look straight at it for about a second you are 100% sure. Never a trick, never a tiny change of amount.
   e. **Placement:** not in the outer ring, not in the middle 3x3, and not the same letter or number as the last four answers.
   f. **Measure it** in check.py: only the test for the hidden property finds the odd cell. On plain signals (brightness, colour, amount of movement, flicker) it must rank between 25% and 75% of the board.
   g. **Find test:** give a fresh reviewer motion crops of the full board, without the answer. If it names the right cell from the first 6 seconds, it is too easy: make it harder once and test again. Given a close crop of that one cell and a neighbour, it must be able to tell which is wrong.
   h. The pill says something true, such as "MOST PEOPLE GIVE UP" only if comments back it; otherwise "PAUSING WON'T HELP YOU".
3. **REAL 3D, premium.** three.js in headless Chrome: about 1.5 s a frame at 1080x1920, so a 4 s seamless cycle looped x3 renders in ~3 minutes. Start from `src/2026-12-24-spot-plates3d/`
   (scene.js, render.mjs, compose.py, params.json; `npm i three puppeteer-core` in /tmp/tops). Lacquer, brass, glass, porcelain, soft shadows, near-black room. NO cartoon characters, NO clip-art, NO emoji art, NO bright flat panels.
4. **TWO reels a day, 13:00 and 18:00**, not four. 15:00 and MARBLE MUSIC (1.45-1.6k every time for two weeks) are paused. Never fill a slot with a weak reel: skip it and tell the owner.
   - 13:00 = 3D SPOT IT under rules 1-3; a new object AND a new pattern every time.
   - 18:00 = 💥 MULTIPLY (owner, 2026-12-24, sent a 96k-like reel where one ball dodges a press, then multiplies: "Make shit like this and replace one of the puzzle with stuff like this";
     "You can come with many ideas like this"). See the 💥 block. Balls are allowed here.
   - 13:00 may instead be an illusion built on a trending mechanic (like No. 183) up to twice a week; search the web for one before choosing.
5. **VERIFY WITH A MEASUREMENT, on the finished file.** Write a check.py that finds the answer from the video without being told it (plates: optical flow finds exactly one odd cell, E6) and confirms that
   single frames don't show it. Hidden-in-motion reels: also re-encode to 720p/1.5 Mbps and confirm the shape is still readable. No passing check = no post.
6. **BLIND REVIEW** against No. 140 goldfish AND a recent flop, unlabelled: ours must beat the goldfish and its first frame must rank first. The reviewer must NOT find the answer from stills.
   Word-answer reels: the caption must contain "Comment all" so tools/reply_bot.py posts the answer; add any new answer words to its regex.
7. The pill under the headline is a true hook ("PAUSING WON'T HELP YOU"), or "ONLY X% CAN FIND IT" (owner's idea, 11-20) when a real figure from comments backs it.
8. **LEARN DAILY.** Before making anything, pull plays + skip rate (Metricool IGRE23, IGRE30) for our reels 24-72 h old, add one line to HISTORY.md under "## Daily learning" (what won, what lost, what changes today), and act on it.
   A mechanic under 5k plays twice at 48 h is dropped. A mechanic over 50k is repeated with a new object within 3 days.

**✨ LOOK FIRST (owner, 2026-12-27, on the ball split videos: "The look. And idea. It needs to look bett[er]"). Applies to every 3D reel, both slots, before any full render.**
What looked bad in No. 188: a small object in a big empty black frame, plastic-looking materials, ten confetti colours at once, dice too small to read, cracks like white scribble, flat grey shards. The idea was also the same story every day with nothing to work out.
1. **Fill the frame.** The objects take up at least 80% of the width and most of the height between headline and caption. No large dead black areas.
2. **Two or three colours, chosen together.** One rich main colour, one metal or neutral, one accent. Never a rainbow.
3. **Materials that look real.** Visible reflections of a softbox, rounded edges that catch light, fine surface detail, contact shadows, some depth blur. Nothing that reads as plain plastic.
4. **Look test on ONE full-size frame before building the rest.** Render the same frame in three.js and in Blender Cycles (`src/3d-pipeline/`, `src/marble-music/`) and use the better-looking one, even if it is slower. If Cycles is too slow for the slot, use fewer frames in a shorter seamless loop, not worse materials.
5. **View it at phone size (360 px wide)** next to No. 182 plates. If it does not look clearly as good or better, change the look or the object. Do not animate it.
6. **The idea must give people something to do** (find, guess, choose), and be clear in one second. Something that only escalates is not an idea.

**⛔ MULTIPLY IS STOPPED (owner, 2026-12-27: "The ball split videos are horrible").** Nos. 184, 185, 187, 188. No more balls, dice or coins splitting in a machine until something breaks, in any form; the "last fixed round" (Nos. 189-190) is
cancelled. This overrides every MULTIPLY line in this file, including rule 4 above and the 2026-12-28 changes list. 18:00 is now a second 3D SPOT IT under rules 1-3, a different object, pattern and colour from the 13:00 one; if it fails the review,
skip the slot and tell the owner. Lesson: three of the four got 1.7-2.1k plays and 0-1 comments even though the blind reviews kept scoring them higher (No. 188: 8 vs 5). Beating our own weak reel is not a pass: compare against a real hit.
The block below is history only.

**💥 MULTIPLY, daily at 18:00 (owner, 2026-12-24). First: No. 184 axe-tank, code `src/2026-12-24-axe-tank/` (sim.c physics + launch search, build.py break and loop, scene.js, compose.py).**
The recipe: ONE machine with a steady beat + ONE thing that keeps JUST missing it + a limit on screen + every hit multiplies + the limit breaks something for real + a seamless loop.
1. Big live count at the top, one line under it naming the stake ("THE GLASS BREAKS AT 1,000"). No other text but @whatiffun.
2. 2-4 visible near misses, first hit at 2-3 s (search launches; never a 5 s wait). Limit reached by 11-14 s. Break 2 s. Loop back to one. 14-18 s total. **(Review 2026-12-27: for Nos. 188-190 use 10-12 s total and the "Guess the count when it breaks" comment hook; see "Changes for the week of 2026-12-28".)**
3. Real sim, real collisions; every sound is a sim event (beat, whoosh, hit note by generation, bounce); the break is the loudest moment. Nothing passes through the machine without being hit.
4. Real 3D, saturated glossy objects, near-black warm room; the machine recognisable at a glance as what it is, solid, in front of the objects.
5. New machine AND new break AND new container every day; the multiplying object may change too (coins, cubes, capsules, bolts, sweets, dice). Never a press with two plates in a ring (that is @orbitgoboom's), never their look or text.
   **⬆️ MUST BEAT No. 184 (owner, 2026-12-24 18:05: "Yeah, this is good, but can be better"). Found on a frame-by-frame look at it; every one is required from the next reel on:**
   a. **Every hit must LAND.** In No. 184 the ball slid behind the blade and two came out: no flash, no spark, no recoil. Now: the split happens in plain view at the machine's edge, with a flash of light, 8-15 sparks or chips, the two
      halves squashing and springing apart, a tiny camera kick, and the machine reacting (jolts, rings, glows). First hit = the biggest: 5-6 frames of slow motion and a low thump. Scale the effect down as the count rises.
   b. **No sparse middle.** No. 184 had only 36 balls at 7 s. Target: 10 by 4 s, 50 by 6 s, 200 by 8 s, the limit by 10-12 s. Use fewer, bigger objects (radius ≥ 16 px; a limit of 500 is fine) so they read on a phone.
   c. **The container suffers on the way.** No. 184's glass was perfect until 1,000, then went in 0.3 s. Now: first crack at 25% of the limit, spreading at 50% and 75%, creaking and bulging, the count turning red, so people see it coming.
   d. **A bigger finish.** Half a second of near silence and slow motion at the limit, then the burst: bright catch-light on the shards (No. 184's were dull grey), pieces and objects flying at the camera, a light flash, 1.5 s of slow-motion
      fall before full speed. The machine is hit by the blast too.
   e. **Camera and light move.** Slow push-in as the count climbs (about 8%), kicks on hits, snap back at the burst; light follows the action. Short motion trails on fast objects. The arena fills more of the frame.
   Blind review: show the new one and No. 184 side by side. It must score HIGHER than No. 184, not equal.
6. Check: count curve, first-hit time, near misses, loudness per second, then the blind review (must beat No. 184, see above).
**Idea bank (strike out when used, add three new ones each week):** guillotine drop, a dam wall bursts · spinning propeller in a pipe, the pipe splits · piano hammers, the strings snap · scissors closing on a ribbon of
cubes, the table collapses · anvil and hammer, the anvil cracks through the floor · stamp press minting coins, a vault door blows open · rotating door that lets out two for one, the room's windows pop · sewing-machine needle,
the hoop tears · mousetraps snapping, the crate bursts · lightning rod striking on the beat, the bulb explodes · metronome arm batting dice, the case breaks · ~~a clock's minute hand sweeping, the clock face shatters~~ (No. 187) ·
~~sawblade in a wooden box, the planks give way~~ (No. 185) · a bell clapper, the bell cracks · bear-trap jaws, the chain breaks · a laser gate that clones, the mirror shatters · ~~windmill sails, the snow globe bursts~~ (No. 188) · bubble wand, one giant bubble pops ·
drum sticks on a drum, the skin rips · a zip opening and closing, the bag bursts · typewriter keys, the page tears · a frozen lake with a pick swinging, the ice gives way · balance scale that tips at the limit · an hourglass whose neck cuts, the glass bursts.

**📺 YOUTUBE ONLY BETWEEN 13:35 AND 21:00 IST (2026-12-24).** Metricool shares one daily YouTube upload quota among all its users; it is often used up before it resets at 13:30 IST (midnight Pacific), so
morning uploads fail with "Quota exceeded". Never schedule YouTube before 13:35 IST. For anything that posts to Instagram earlier, make TWO posts: Instagram at its slot, YouTube-only the same afternoon.
Afternoon times: STORY A 13:40, the 13:00 puzzle 14:05, STORY B 16:00, the 18:00 reel 18:00. This overrides every other YouTube time in this repo and in the task prompts. (In US summer time the reset is 12:30 IST; these times still work.)

**🚫 QUALITY GATE (owner, 2026-11-14, took No. 30 down: "Did you genuinely think the ball video … was even
nice? … it looks dumb. You are supposed to make it interesting and keep people at it.")** No. 30 "one hole"
(1,006 plays) failed because for 12.5 s of 24 s the screen was ONE ball bouncing on a thin line over an
empty black jar, then balls appeared from nowhere into a perfect fake lattice. Rules for EVERY reel:
1. **Frame 1 is full and beautiful.** The thing at stake (a colourful wall, a field of objects, a pattern)
   fills most of the frame from the first frame. Never a mostly-black screen with one small object.
2. **Something worth watching changes every second.** If any 2-second stretch would look the same as a
   screenshot, cut it. Build-ups are ≤ 5 s, not 10–14 s.
3. **The payoff is physical and believable.** Nothing appears from nowhere; no perfect lattices; things
   pile, scatter, bounce and settle like real objects.
4. **Independent review before posting — CALIBRATED (revised 2026-11-15).** On 2026-11-15 the first version
   held ALL THREE reels (scores 6–7) and nothing posted; the owner asked "Nothing posts today?". Stills 1.5 s
   apart make any moving puzzle look frozen, and an absolute score has no anchor. Now:
   - Give a FRESH reviewer (Agent tool; not your plan, not the answer) TWO sheets per video: (a) a filmstrip
     of 12 frames 0.25 s apart from the busiest 3 s, (b) 12 frames spread over the whole video. Do the same
     for a KNOWN HIT as the anchor (SPOT IT → No. 21 tops or No. 20 metronomes in reels/; satisfying →
     No. 26 break-out), shuffled and labelled only "Video X" / "Video Y".
   - Ask it to score BOTH 1–10 ("a stranger scrolling Instagram: would you stop, watch to the end, and
     comment?") and name each one's dullest moment.
   - PASS if new ≥ anchor − 1 (or ≥ 7 outright). If it fails, fix the named problem once and re-review.
   - If it still fails: do NOT leave the slot silently empty. Save it as a Metricool DRAFT and IMMEDIATELY
     SendUserMessage + SendUserFile the owner: "Held: <title> scored X vs our hit's Y because <reason>.
     Reply 'post' to publish it." (If the Agent tool isn't available, apply the same test yourself.)
   - Avoid the common fails up front (2026-11-15 lessons): puzzle motion must be BIG — at least half the
     object spacing, across the row, every object visibly moving every second (No. 32 pinwheels and No. 33
     lanterns read as stills); keep satisfying-slot cameras close through the payoff (No. 34).
**🎵 10:00 = MARBLE MUSIC "Guess the song" (owner, 2026-12-08: "Yes go ahead! The views and followers are dropping",
approving the sample after he sent @satisfy3dverse on 2026-11-26: "Maybe add one such video a day instead of a
puzzle").** From 2026-12-09 the 10:00 slot is NOT a puzzle: one striped marble bounces down a walnut wall of chimes and
every bounce plays one note of a public-domain melody; caption asks "Comment the song". This is the ONE allowed
exception to the ball ban (the owner asked for it). Engine + how-to: `src/marble-music/README.md`. 13:00, 15:00 and
18:00 stay SPOT IT puzzles (the 12-06 review's "3 puzzles a day" is now in effect). Rules: only melodies whose
composer died 100+ years ago (never film/game/pop tunes), our own synthesised performance, never the same song twice
in 30 days, sections switch instrument family and speed up so it escalates. Length from 2026-12-21: **12–14 s seamless loop**
(was 22–30 s; see "Previous review (2026-12-20)"). PAUSED since 2026-12-24.

**❌ GUESS THE DRAWING sample rejected (owner, 2026-12-14: "I don't like, the image looks cheap").** A flat 2D Fourier-circles machine drawing a gold cat outline on black (`src/2026-12-14-guess-drawing/`, never posted; the review gate also scored it 5 vs 7). Thin glowing lines on our black background read as cheap, the same "looks flat" verdict as No. 13. Any progressive-reveal idea needs real 3D materials and lighting (the Blender pipeline in `src/marble-music/`) and the owner's OK before it is used.

**✅ CHECK BEFORE ASKING (owner, 2026-12-14: "You did a terrible job. Sorry. You should do a check before asking me").** Never send the owner a sample, draft or new format for approval until it has PASSED the QUALITY GATE (rule 4) against our best hit. If it fails, fix it and re-check yourself (cheap previews first: 2D tests, stills, a low-res cut) before any long render. Only bring him work that passed, or a clear reason why it can't. (The 3D pin-board sample scored 4 vs 7 and was sent anyway; that is what this rule stops.)

**❌ GUESS-THE-PICTURE pin board (2026-12-14/15, `src/2026-12-14-pin-reveal/`, never posted).** Real 3D (Blender) 64×64 pin board, coloured pin caps, a picture sharpening 9 → 4,096 blocks, ripple payoff. Six blind gate rounds vs No. 118 cats: best 6 vs 7–8 (peacock: colours give it away by ~256 blocks), owl 5 vs 7 (nothing to guess until 576, then obvious). Reviewers keep preferring the SPOT IT hunt: a reveal you only watch gives no reason to stay once guessed. Don't retry without a new mechanic that makes the viewer hunt.

**🚨 PUSH CHECK (2026-12-09).** From 12-07 15:00 to 12-09 every run made its video but `git push` failed (Claude lost
GitHub write access), so nothing posted for ~2 days and nobody knew. Every run: if any `git push` fails with 403 /
"doesn't have GitHub access", STOP and immediately SendUserMessage the owner: "Posting is blocked: Claude lost GitHub
access to whatiffun-media. Reconnect GitHub at https://claude.ai/customize/connectors?auth_start=github&auth_start_force=1
and reply 'done'." Never finish a run silently without a scheduled post or a message saying why.

**🔥 HARDER (owner, 2026-11-26: "You are making the puzzles too easy. I mean come on. Only the tougher ones are getting
people to stay on for it longer.") — OVERRIDES every "hard for ~3 s, findable by ~5–8 s" line in this file and in the
slot tasks.** The data agrees (Nos. 57–75, grouped by the badge we gave): badge ≤ 9% → 133% avg watched, median 14k IG
plays (Nos. 58, 61, 64, 68, 69, 74); 11–15% → 118%, 7.6k; ≥ 18% → 102%, 4.4k (Nos. 62, 65, 70, 71, 73, 75). And the
puzzles had drifted easy: badges for Nos. 70–77 were mostly 18–24%.
1. **Target:** nobody finds it in the first ~5 s; a careful viewer finds it around 10–12 s (end of the first loop); most
   need the second loop. Still 100% sure once seen: a categorical rule break you can verify, never a parameter tweak.
2. **Make it hard with timing and decoys, not tiny objects** (motion stays BIG, objects ≥ ~85 px). Use at least three:
   - The odd one breaks the rule only once or twice per 12 s loop, for ≤ 0.6 s, at a moment when most others are
     mid-motion (not every 2–3 s).
   - 3–6 DECOYS do something that looks similar at the same moment but is legal (a few wheels slow down and restart
     the right way; some bottles wobble before landing upright; a couple of lids bounce before closing).
   - Heavy random phase and ±25% speed jitter, so no wave or pattern makes the odd one pop out.
   - 60–80 objects. The odd one is never in row 1, column A, the last column or the centre 3×3 cells.
   - The sound clue is subtle (a slightly different tick, not a different instrument).
3. **Review adds a find test:** the fresh reviewer (QUALITY GATE rule 4) is also asked, without the answer, to find the
   odd one in the motion filmstrip and the whole-video sheet and say how many frames it needed. If it names the right
   cell from the first 4 frames of either sheet, the puzzle is too easy: make it harder once (step 2) and re-review.
   Still score against the anchor; a hard puzzle must still be beautiful and moving every second.
4. **Badge X is now 2–12% only** (rule 7's 16–50% bands are retired): BREAKS PHYSICS or found only after ≥ 8 s → 2–6%;
   found in 5–8 s → 7–12%. Never raise the badge to excuse an easy puzzle; make the puzzle harder instead. Don't repeat
   the same X three puzzles running.
**🧩 ALL PUZZLES (owner, 2026-11-18: "stop with the balls videos they are getting horrible by the day. Stick to the
puzzles. It's getting us amazing reach").** ALL FOUR daily slots — 10:00, 13:00, 15:00 and 18:00 — are SPOT IT v3
puzzles. The 15:00 "satisfying chain reaction" format is RETIRED (its last reel was No. 46 wrecking-ball), and
balls / marbles / beads / glass spheres are BANNED as objects in every reel. This overrides the 15:00, RACE, demo and
"balls allowed" sections below. The day's puzzles must each differ in object family, rule type AND arrangement
from the other three that day and from the last four SPOT IT rows (puzzle fatigue is the main risk now).

**🧩 SPOT IT v3 (owner, 2026-11-15 16:00: "your puzzle videos are getting horrible", sent the reference "WHO EXITS
THE WRONG SIDE?" — 99 capsules, dots glide through, one turns back). This OVERRIDES older SPOT IT layout/difference
rules below. First reel made this way: No. 35 spot-clocks (`src/2026-11-15-spot-clocks/spot_clocks.py`, copy its layout).**
What went wrong (Nos. 28–35): thin serif "SPOT IT / One lantern hangs / on a shorter cord." headers that don't read at
phone size; rainbow gradients + ornate objects (lanterns, seesaws with blocks) = visual noise; SUBTLE PARAMETER
differences (a touch shorter / heavier / slower) that nobody can verify, so nobody comments with confidence.
1. **Headline = a big bold QUESTION**, 2 lines, uppercase, InterDisplay ExtraBold ~84 px, line 1 cream, line 2 amber
   ("WHICH CLOCK / RUNS BACKWARDS?", "WHICH GATE / LETS IT THROUGH?", "WHICH ONE / NEVER STOPS?"). Readable in 1 s.
   No `SPOT IT` kicker, no serif rule lines, no countdown ring (the countdown is DROPPED — clutter, and the owner's
   references don't have one).
2. **The odd one breaks a RULE you can see and verify, every 2–3 s**: turns the other way, exits the wrong side,
   goes up instead of down, stops when the others don't, skips a beat, bounces back, never lands, passes through a
   wall. CATEGORICAL, never "slightly longer / heavier / slower / shorter cord". Once seen = 100% sure → people comment.
   (BREAKS PHYSICS at most ONCE A DAY (review 2026-11-22; was every third puzzle): the headline names the object, "WHICH BALLOON / BREAKS PHYSICS?", + a clear law break shown as a big motion.)
3. **Simple identical objects, one calm colour scheme** (cream/brass/amber on our warm black, or ONE accent colour);
   no rainbow across the grid, no ornate props. 45–80 objects (up to ~90 if very simple), each ≥ ~90 px.
4. **Everything moves all the time with BIG motion** (whole turns, full-width glides), randomly phased so you must
   check each one (difficulty: see 🔥 HARDER — nobody finds it in the first ~5 s, found around 10–12 s). A pretty underlying pattern is a bonus but must not make the odd one
   pop out instantly.
5. Bottom CTA under the grid: "Comment its letter + number" (Inter SemiBold ~42, cream) + "Like it if you found it 👍"
   (serif italic, 60%), `@whatiffun` at ~1636. 12 s seamless loop, soft ticks, the odd one's sound slightly different.
6. Fresh rule every time — never the reference's dots-in-capsules; rotate rule types (direction, side, up/down, stop,
   rhythm, pass-through) AND object families (clocks, gates, turnstiles, valves, doors, coins, fans, wheels, drops…).
7. **"ONLY X% CAN FIND IT" badge (owner, 2026-11-20: "Under each video, add 'only 2% can solve this puzzle' change the
   2-50 based on complexity. It gives a nice kick").** A red pill right under the headline (y ≈ 400–462, InterDisplay
   ExtraBold ~38 px, white text, fill (0.75, 0.2, 0.14) at 92%; see `src/2026-11-20-solve-it-sample/solve_it.py`);
   start the grid's column letters at y ≥ 500 so nothing collides. Set X from the puzzle's real difficulty, using the
   reviewer's find time and this scale: 2–5% = BREAKS PHYSICS, or the odd one shows itself less than once per 4 s, or
   70+ objects; 6–15% = shows every 2–3 s among 55–70 objects; 16–30% = shows every ≤ 2 s among ≤ 55 objects;
   31–50% = the reviewer found it within ~3 s. Vary the number honestly; never the same X three puzzles running.
   (SUPERSEDED 2026-11-26 by 🔥 HARDER: SPOT IT badges are 2–12% only.)
   Put the same line as the caption's first line under the title ("Only 4% can find it 👀").
   **SOLVE IT (still equation puzzles) calibration, checked 2026-11-21 on No. 55 (gears, answer 52, badge "Only 3%"):**
   of 18 answers in the comments, 8 said 52 (44%), 6 said 60 (the left-to-right trap) and 4 said 17 (misread the
   operators). Commenters lean towards solvers, so the real rate is lower, but 3% was far too low. For a one-trap
   order-of-operations puzzle use 25–40%; go below 15% only with two or more traps stacked (e.g. order of operations
   + a hidden count change in the last line). The badge must be believable when people check the comments.

**🔁 SAMENESS (weekly review 2026-12-06; updated 2026-12-20) — read "What the numbers say (2026-12-20)" before making a puzzle.** Same
rules as the 50k–290k week, but plays fell 7× (median 37k → 5k) and skip rose 38% → 45%, most likely because every puzzle now looks
and reads like yesterday's (same palette, same three rule types on a fixed daily rota, "NEVER STOPS" six times).
From 2026-12-07: no rule-type quota, rule types capped, NEVER STOPS rested, one accent colour per
puzzle that differs from the day's others, no object family repeated within 14 days. Details in the changes list.
**Slot plan from 2026-11-18: ALL FOUR slots = SPOT IT puzzles (see 🧩 ALL PUZZLES).** (Before: 10:00, 13:00, 18:00 puzzles; 15:00 satisfying.) The 18:00 race/demo slot hit the switch rule (two under 5k: No. 22 1.9k, No. 27 337). Three
puzzles a day must differ from each other in object family, kind of difference AND arrangement.

**🔥 VIRAL (2026-11-11) — THIS OVERRIDES THE SLOT PLAN BELOW. Owner: "that pendulum video went viral.
stick to stuff like that. that was amazing."** No. 17 SPOT IT pendulums (2D, 12 s loop, 7×10 lettered grid,
one pendulum a touch longer drifting out of a diagonal wave, "Comment its letter + number", lower tick as
an audio clue): **60,753 IG plays in ~11 h, 114% avg watched (people loop it), 14 comments, 11 saves, 344
likes** — 35× every other reel. The 3D reels the same day (No. 18 equation-knight 1.8k, No. 19 bismuth 0.3k
early) and every 3D/ASMR reel before sat at ~1.6k. What worked: (1) a question the viewer answers by
watching — a hunt; (2) a 10–15 s seamless loop, so the watch % passes 100%; (3) a mesmerising physics
pattern (pendulum wave) that is pretty even if you never find it; (4) a one-word comment answer (E7) —
cheap to comment; (5) a fair audio clue. Flat 2D in our look was FINE here — the idea beats the rendering.
**New slot plan from 2026-11-12:**
- **10:00 and 13:00 — SPOT IT puzzles** (format 1 below), each a different object family + difference,
  and different from each other the same day. Pendulums and round bobs are allowed again (they're what
  went viral). Rotate families: pendulum wave rows/rings, double pendulums (one with a slightly heavier
  lower bob — chaos makes it brutal, so make the difference visible after ~5 s), metronomes (one beats
  out of sync), coupled spring-mass chains, spinning tops (one precesses the other way), clock hands,
  Newton's cradles in a grid (one ball is slightly heavier), orbiting moons (one orbit slightly slower),
  wave pools… Vary the hunt too: "one is a little longer / heavier / slower / one starts later / one spins
  the other way / one never syncs". Keep difficulty: hard for ~3 s, findable by ~6–8 s, obvious by the
  loop point. Same layout DNA as No. 17 (lettered columns, numbered rows, 3-line header, @whatiffun).
- **18:00 — a famous physics demo with a chaos → order (or order → chaos) arc** in our look (the two
  earlier breakouts: 48 metronomes syncing 7.1k, 1,000 double pendulums 5.3k): pendulum waves, metronome
  sync, Kuramoto fireflies, double-pendulum divergence, coupled oscillators, Galton board, Chladni
  sand. 12–20 s, open mid-action, a live count, a caption question/prompt that invites a comment
  ("Which one breaks first?" style is fine in the CAPTION; on screen keep it calm). 2D in our look is fine;
  3D only if it doesn't slow the slot down.
- 3D Blender reels and EQUATION DRAWS are paused (no lift vs 2D). Keep the pipeline code for later.
**Upgrades (2026-11-12, after No. 20 metronomes also hit 41k in 5.5 h, 163% watched, and No. 17 passed
275k plays but only ~25 follows):**
- **Answer loop (REVISED 2026-11-15, owner: "You always leave a comment saying answer in the next puzzle. But there's
  never an answer").** The answer goes ON THE PUZZLE ITSELF: every SPOT IT adds its entry to `answers.json`
  ({"<No.>": {"answer": "E6", "what": "the clock running backwards"}}) in the same commit, and the reply bot
  (`tools/reply_bot.py`, GitHub Actions every 15 min) comments "Answer: E6 🎯 It's the clock running backwards…" on
  that reel 24 h after it posts. Every SPOT IT Metricool post sets `firstCommentText` to
  "Answer drops right here tomorrow 👀". The caption also reveals the previous puzzle in the same slot, named:
  "Answer to No. <N>: <cell> 🎯" (skip if none). Never write "Answer in tomorrow's puzzle".
- **No sameness.** Each SPOT IT must change the ARRANGEMENT as well as the object (rectangular grid,
  ring/clock face, spiral, staggered rows, concentric rings…) — never the same layout two puzzles running.
  Keep the lettered/numbered addressing (for rings: letters around, numbers outward).
- **18:00 slot rule.** If the 18:00 famous demos (from No. 22 on) stay under ~5k IG plays at 24 h for two
  in a row while SPOT IT keeps beating them, switch 18:00 to a third daily SPOT IT (the weekly review
  checks this and edits the 18:00 task's prompt).
- **18:00 tension → release (2026-11-12 reference):** build the demo around a near-miss — a long "almost" (it nearly syncs, the gap nearly closes, the last one nearly falls) with ticks building tempo — then a sudden cascading payoff. Comment prompt in the caption can ride the tension ("Guess the second it happens.").
- **SPOT IT upgrades (2026-11-12, from two owner-sent puzzle reels):** (1) add a small line under the
  "Comment its letter + number" line: "Like it if you found it 👍" (italic, ~32 px, 50% cream); (2) BIG FIELDS ARE
  DROPPED (weekly review 2026-11-15: No. 24 120 candles 3.2k, No. 28 147 compasses 3.4k vs 40k–286k for every
  normal field) — every puzzle uses 45–80 objects, each big enough to read on a phone; difficulty comes from
  a subtle difference, not from tiny objects; (3) COUNTDOWN: the A/B week ended with the countdown arm
  (No. 25 76k, No. 29 40k) far ahead of the no-countdown arm (Nos. 24/28, ~3k — but those were also the big
  fields, so it is not a clean win). Decision: every SPOT IT now shows the slim 12 → 0 countdown ring above the
  grid (calm, a soft tick per second at most); (4) a shared visible CAUSE helps (wind, a wave, a
  push, a magnet field) with one element defying or lagging it.
- **BREAKS PHYSICS puzzles (2026-11-12, owner reference):** [REVISED 2026-11-22: now at most ONCE A DAY, see What the numbers say] every THIRD SPOT IT (whichever slot is next after
  two normal ones in HISTORY.md) hides one object that VIOLATES a law instead of a small parameter change.
  Two serif lines: "One of these / breaks physics." Our own violations (never the reference's cradle where 1
  ball in → 2 out): a pendulum that swings a little HIGHER each time (gains energy); a bouncing ball that
  bounces higher than it fell; a spinning top that never slows while the rest wind down; an hourglass whose
  sand trickles UP; a ripple that converges back into the stone; a spring that stretches when unloaded; a
  domino that falls and then stands back up; a coin whose spin speeds up; a candle flame leaning INTO the
  wind. Subtle enough to take ~5 s, unmistakable once seen. Caption: "Comment its letter + number — and
  tell us which law it breaks." (an invitation to longer comments).
- Reply to comments early (owner) — comments are what pushed No. 17. Pin No. 17 on the profile.

**15:00 — SATISFYING CHAIN REACTION (owner, 2026-11-12, after No. 23 "One gap": "This is nice. Tomorrow after
plan to post stuff like this around 3pm… stick to similar video like I told. Satisfying").** A FOURTH daily slot.
DNA of No. 23 (code: `src/2026-11-12-one-gap/`): ONE clear goal the viewer instantly gets (get in / break
through / reach / fill), a SHORT near-miss build-up of ≤ 5 s (REVISED 2026-11-14 after No. 30 — the old 10–14 s made dead
air) while the frame is already full of the colourful thing at stake, then a RELEASE into an exploding,
satisfying cascade (things multiply, break, clear, fill) that keeps escalating for 8–12 s, a live count
racing up, "cleared/filled" moment + chord, end card; 16–22 s total. Best so far: No. 26 break-out
(7.5k) and No. 23 one-gap: a full block wall from frame 1. Never an empty arena with one ball. 2D in our look, crisp glossy objects, colour gradients; the arena must read
at phone size (big, bright hero object during the build-up). Kicker = the goal in 2 words ("ONE GAP"),
rule lines ≤ 6 words ("Find the gap. / Then it multiplies."). Caption prompt rides the tension: "Guess the
second it slips through." Balls are ALLOWED in this slot (that's the format); keep the other slots' reels
not ball-led. Change the arena + mechanic every day — never the same board twice: a round arena with one
gap in a spinning-free steel ring; a honeycomb of hex blocks; a spiral wall with one opening; a glass jar
whose lid has one hole and the balls multiply until it overflows; a dam of blocks that one drip erodes until
it bursts; a lock of nested rings with one gap each (inner rings only open after the outer is cleared)…
Tune the sim headless so the near misses are VISIBLE (search launch angles/positions for the most spread
near misses, like gap.py's search) and the cascade lasts 5–7 s (not < 2 s, not > 9 s). NEVER copy another
creator's game, layout or face-cam. The owner rejected "One spark" (top-down matches, invisible tension):
if a viewer can't tell what is almost happening, it fails.

**RACE (owner, 2026-11-12: "You can add this too", after a "1 vs 100 vs 10,000" lane race).** The 18:00 slot
now ALTERNATES: RACE on odd days of the month, famous physics demo on even days (start 2026-11-13 = race).
Format: 3 side-by-side lanes (labelled A / B / C, each its own colour), one goal readable in 1 second
("First to the bottom wins", "First jar full wins"), the same start, a different PHYSICAL setting per lane;
the early leader must NOT be the winner (a real comeback), the finish is close and the margin is shown
("C wins by 0.18 s"). Live per-lane counters (time / distance / count). Real, deterministic physics so the
result is true — and ideally counter-intuitive, so people argue in the comments: brachistochrone (straight
ramp vs steep drop vs cycloid curve), honey vs oil vs water fall-through (viscosity), 1 big vs 100 medium
vs 10,000 grains through a funnel, heavy vs light vs hollow cylinders rolling down a slope, pendulum
lengths, spring stiffness, Galton boards with different peg spacing, dominoes with different spacing… Our
look (warm black, cream serif header, amber kicker `RACE`), ASMR sound per lane panned left/centre/right,
a chord + "A/B/C wins" at the finish, end card; 18–28 s. Caption: one line on the setup + "Pick your lane
before it starts: A, B or C 👇" (the cheap one-letter comment that made SPOT IT work) + "Sound on. 🎧".
Never copy that creator's columns-of-HP-floors, ball counts, neon look or wording.

**UPDATE (owner, 2026-11-11) — overrides the NO BALLS rule and the older "too generic" verdicts below:**
"You can resume the metronome style, generic ones. You can use the balls one too. But not for everything."
Why: Metricool 2026-11-11 shows the two real breakouts were famous chaos → order / chaos demos with a
question in the caption — the 48 metronomes syncing (IG 7,110 views, 13.1 s avg watch) and the 1,000 double
pendulums (5,325) — while every calm ASMR reel (Nos. 5–16, 2D and 3D) sat at 1.5–1.8k with ~0 shares.
So: (a) well-known physics demos ("generic ones": metronome sync, pendulum waves, double-pendulum chaos,
coupled oscillators, Galton boards, Chladni, Kuramoto fireflies, Newton's cradle variants…) are allowed
again, done in our premium look and with a clear chaos → order (or order → chaos) arc and a live count;
(b) balls/marbles/beads are allowed again as main objects, but at most ONE reel in any run of 3 consecutive
HISTORY.md rows may use them; the rest keep using other objects (idea bank below).
**NO BALLS (owner, 2026-11-10) — now relaxed, see the update above:** "Stop with the balls. It's getting too much, too boring." Balls, marbles,
beads, pearls, spheres, bubbles-as-dots and glowing orbs were BANNED as the main objects in every reel, all
formats, from No. 18 on. (Reels 1–17 used them to death.) Every reel must be about a different KIND of thing
and a different KIND of action than the last 5 rows in HISTORY.md. Innovate: surprise the owner every time.

**Idea bank (pick fresh, combine, invent better ones; never repeat a row of HISTORY.md):**
- 3D ASMR, tactile actions: jelly cubes pushed through a brass wire grid → 1, 4, 16, 64… cubes; a wax
  block sliced by 1 → 10 → 100 hot wires; kinetic sand shaved into ribbons; a stack of 1,000 glass tiles
  toppling in a spiral; soap bars stamped into hexagons; honey/viscosity ladder pours (thin → thick)
  onto a walnut board; silk cloth draping over 1 → 100 pins; a glass slab cracking in a fractal; paper
  folding in half 1 → 10 times; gears meshing in a growing train (1 → 50) that turns a tiny clock; chain
  links settling into a pile; coins stacking into a spiral tower; crystal (bismuth-like) staircase growth;
  ice cubes melting into a mirror pool; ferrofluid spikes rising in rings; springs compressing in a wave;
  a Jenga-style tower losing one block per beat; origami crane unfolding into a tessellation; dominoes
  laid in a golden-angle spiral; wooden sticks (cobra weave) chain-reacting; sand pendulum drawing a
  harmonograph in sand (the trace is the pattern, not a ball).
- SPOT IT objects: metronome needles, spinning tops, slinkies/springs, gears, clock hands, hourglasses,
  falling dominoes rows, spinning coins, flags in wind, candle flames, windmills/turbines, swinging
  doors, seesaws, wind chimes (tubes), lily pads on ripples, origami birds flapping, piano hammers,
  paper lanterns, rotating cubes, folding fans. Difference: one is a touch faster/slower,
  heavier, longer, reversed, out of phase, stiffer, a slightly different shade or size.

**Three formats, one per slot** (each slot's task runs in its own session; after `git pull`, check today's
HISTORY.md rows and make something with a different object, material and action from the other slots):
0. **10:00 — 3D LADDER** (peak hour, premium). Real 3D, same pipeline as the 18:00 slot. ONE tactile action
   repeated at an escalating setting, each stage ~2–3 s with a small label for the stage under the rule line
   (e.g. "1 wire → 10 → 100 → 1,000 wires" slicing a wax block; "Softness 0% → 100%" pressing a jelly
   stamp; "Thickness: water → honey → tar" pouring), the count/label jumping with a soft thump. Open on the
   most dramatic stage (or a 1-second flash-forward of it), 12–16 s of action. Kicker `LADDER` (or the
   setting's name), rule line ≤ 6 words. Exaggerated tactile foley per stage. Never knives (another page's
   format) and never balls.
   **EQUATION DRAWS (owner, 2026-11-10, "this is what I meant: see how a cool equation is developed"; he
   loved a reel where a Fourier series of spinning circles slowly draws a dragonfly as N climbs 1 → 8,192
   and it finally turns into a real one).** Alternate the 10:00 ladder with this every other day (start
   2026-11-11). Our own version, never a dragonfly, never a copy of that reel's layout:
   - A 3D brass MACHINE draws the picture: a chain of polished brass rings/arms (epicycles = the Fourier
     series) turning on a walnut desk, with a fine nib dragging a glowing gold line (or a groove in sand,
     or ink on cream paper). Real equation, real rotation speeds: arm k turns k times as fast.
   - The ladder IS the number of arms: 1 → 4 → 16 → 64 → 256 → 1,024 (stage label "1 arm", "16 arms"…).
     The drawing goes from a wobbly loop to an unmistakable picture. Each stage change = a soft brass
     clunk + a chord; the arms tick softly as they turn; the nib makes a fine scratch.
   - Pick a subject people instantly recognise and want to share (a chess knight, a cat, a hummingbird,
     a violin, a seahorse, the Taj Mahal outline, a heart, a treble clef…). Outline recipe:
     `matplotlib.textpath.TextPath` of a DejaVu Sans glyph (♞ ♛ ♫ ✈ ❀ ☂ ♥) or a hand-built polyline →
     resample to 4,096 points along arc length → complex FFT → keep the N largest terms, sorted by size.
   - The payoff: at the top stage the line closes, holds a beat, then the outline rises into a real 3D
     object of that subject (extrude + bevel the same outline in brass, glass or walnut) on the desk.
   - On screen: kicker `ONE EQUATION`, the series in one elegant line of serif maths
     (x(t) + i·y(t) = Σ cₖ e^{ikt}) as the rule line (this format is the one exception to "no formulas"),
     and the arm count as the live number. No error %, no lecture, no "why…" title.
   - 3D budget: instance the rings (one point cloud + GN) and draw the trail as a curve with a bevel and
     an emission shader; ≤ 16 s of action; open on a striking mid-drawing frame (a flash-forward of the
     dense stage), then rewind to 1 arm.
1. **13:00 — "SPOT IT" puzzle** (fast to make, built for comments + rewatches). A 10–15 s SEAMLESS LOOP of
   a beautiful physics grid/field (metronomes, tops, springs, gears, clock hands, dominoes, fans,
   flags… never balls) where exactly ONE element differs subtly (longer, heavier, slower, reversed, different
   friction…). Laid out with letter columns + number rows. Kicker `SPOT IT` (amber, spaced), two serif
   lines naming the difference ("One pendulum is / a little longer."), a small italic line "Comment its
   letter + number". It should be hard at first and findable within ~5–8 s. The motion should be a
   gorgeous pattern on its own (a rolling wave, a spiral, a ripple). ASMR sound: soft ticks/clicks, the odd
   one with a slightly different tone (an audio clue). No end card (it loops); `@whatiffun` mark at the
   bottom. Never reuse another creator's puzzle (no orbiting-dot grids, no "going backwards" dots).
   Reference: `src/2026-11-11-spot-pendulums/spot_pendulums.py`.
2. **18:00 — 3D ONE RULE ASMR** (the premium look the owner asked for: "looks flat" was the complaint). Real 3D in
   Blender (`pip install --break-system-packages bpy==5.2.3` ≈ 25 min download) rendered with Cycles on CPU:
   see `src/3d-pipeline/` — `split3d_gn.py` (scene: dark warm studio, walnut pedestal, brass, instanced
   objects driven by a 2D/3D sim — that reel used marbles, which are now banned; reuse the set, lights and
   instancing, not the objects; 540x960 at 6 samples + OpenImageDenoise ≈ 9 s/frame on 2 cores)
   and `composite.py` (upscale + our header/count/mark/end card + sound). Budget: ≤ 18 s of action
   (≈ 540 frames ≈ 80 min render). Use instancing (one point cloud + Geometry Nodes) for many objects.
   Ladders of one setting, gliding, tactile materials (glass, brass, walnut, jelly-like gloss), rich
   lighting. The 2D kit look (flat dots on black) is no longer acceptable for this slot.

**What the numbers say (weekly review 2026-12-27, Nos. 165–187; full table in HISTORY.md "Metrics (week of 2026-12-20 → 12-27)"):**
- **The week the plan changed.** 12-20 → 12-23 ran the old 2D SPOT IT (12 puzzles, Nos. 166–180): 66.8k IG plays, median 2.35k (344k / 3.4k the week before).
  From 12-24 the owner's new plan: 3D SPOT IT at 13:00 + 💥 MULTIPLY at 18:00 + stories on Instagram at 11:30 and 20:30.
- **Best: No. 182 3D plates (one spins the wrong way in a synchronised swirl) 30.1k plays, 34.5% skip, 123% watched, 48 comments** (the most of any reel this week),
  then No. 166 pigs (one flies) 27.9k and No. 180 snails 13.9k (199% watched). **Worst: No. 186 3D spirals 437 at ~22 h, 56% skip**; No. 178 robots 602, No. 183 pause-to-vanish illusion 723.
- **Same object type, opposite results in 3D:** plates on sticks (a real thing everyone knows, plate-spinning) won; abstract black-and-colour spiral discs ("sucking you in", op-art)
  lost at the first frame. 3D lacquer alone doesn't stop the thumb: the object must be a recognisable physical thing doing its normal motion.
- **💥 MULTIPLY is stuck in the test pool:** No. 184 axe 1,833 (~3 days), No. 185 saw 2,097 (~2 days), No. 187 clock 1,680 (~16 h). They have our LOWEST skip (27–31%) but only
  ~50% watched (7.6–8.3 s of 15–16 s), 0–1 comments, 0 shares. People start watching, then leave before the break, and nobody has a reason to comment.
  Nos. 184 and 185 are both under 5k at 48 h = the playbook's drop rule. The owner asked for this format, so: one last fixed round (change 1), then his call.
- **What broke the ~1.7k test-pool ceiling** (Nos. 166, 171, 172, 180, 182): watched > 100% (people loop it) AND 6+ comments, and 4 of 5 had skip ≤ 39%. Low skip alone is not enough (MULTIPLY).
  Every reel without a cheap one-word comment answer stayed at 0.4–2.1k this week.
- **MARBLE MUSIC 12–14 s loops (Nos. 169, 173, 177, 181): 1.47–1.58k each, 40–50% watched, 52–60% skip** — the same as the long versions. The owner paused it on 12-24; the data agrees.
- **Story reels on Instagram (7 since 12-22): 244–1,415 plays, 46–83% skip, 0–1 comments.** On YouTube the story long-form videos get 1–84 views. Same verdict as 11-29.
- **Followers 2,334 → 2,358 (+24; +65 the week before).** Daily reach fell from ~60k (12-19/20) to 27–34k (12-21 → 12-24) and 12.7k on Christmas Day.
- **YouTube:** Shorts still ~1.0–1.9k each (best No. 179 bats 1.9k), subs 67 → 76. Seven Shorts posted 12-19 15:00 → 12-20 (Nos. 162 re-post, 163–168) are stuck at 19–44 views —
  YouTube held that whole batch back, probably after the quota errors and re-posts that day. No. 158 never reached YouTube (not retried). Every other ERROR this fortnight was re-posted.
- Gate scores and vidIQ title scores still don't predict plays.
**Changes for the week of 2026-12-28:**
1. **💥 MULTIPLY, last fixed round (Nos. 188–190):** (a) give it a one-word answer to comment: the caption's first line and first comment ask "Guess the count when it breaks 👇"
   and the limit is NOT shown in the caption title (it is still on screen); (b) 10–12 s total, the break landing in the last 2 s so the loop restarts straight into the first near miss
   (aim for > 100% watched, not 50%); (c) keep every ⬆️ upgrade. If two of Nos. 188–190 are under 5k at 48 h, the 01-03 review recommends the owner swap 18:00 to a second 3D SPOT IT.
2. **3D SPOT IT objects must be recognisable real things doing their normal motion** (plates spinning, tops, records, fans, wheels, coins, wind-up toys, metronomes, desk toys) — never abstract
   shapes or op-art discs (No. 186). The OPENING-FRAME TEST now uses No. 182 plates as the anchor next to No. 140 goldfish, and the flop is No. 186 spirals. Keep the caption's
   "Comment its letter + number": it is the comment hook every ceiling-breaker had.
3. **YouTube re-posts:** when a quota ERROR is re-posted, re-post at most ONE Short per afternoon slot and never two Shorts within 60 minutes (the 12-20 burst got buried).
   Recommended to the owner (his formats, not changed here): keep MARBLE MUSIC paused, and move the story reels off Instagram (YouTube only, or stop).

**Previous review (2026-12-20, Nos. 137–165), kept for context:** 20 puzzles got 344k IG plays, median 3.4k; No. 140 goldfish (swims backwards) 141k was 41% of it, then No. 142 planes 57k,
No. 162 snowmen 35k, No. 163 ice-cream vans 31k. Skip ≤ 38% → all ≥ 15k; ≥ 44% → all ≤ 7k. Hits' frame 1: one big object per cell in ONE bold colour on a plain background;
duds had scenery as loud as the object or tiny objects. Up vs down never passed 4.6k. Its changes (opening-frame test, favoured rule types, a 12–14 s marble loop) were overtaken by the owner's 12-24 plan.
**Previous review (2026-12-13, Nos. 115–137), kept for context:** puzzles recovered to 271k plays, median 4.2k. Hits: No. 118 cats (lands on its head)
95k, No. 128 cars (runs the red light) 50k, No. 130 rubber ducks (sinks) 36k, No. 127 frogs (jumps backwards) 29k. Flops: cable cars, buckets, curtains,
diggers, cranes, fireworks. Still in force: at least 2 of the day's 3 puzzles star an ANIMAL/CHARACTER or a VEHICLE doing one action everyone knows the
right way; avoid construction machines, cable cars, buckets, curtains, fireworks, and anything the headline has to explain.

**Previous review (2026-12-06, Nos. 87–114), kept for context:** a big drop with the same rules (median 37.4k → 5.3k,
skip 38% → 45%), most likely from sameness: same palette, same frame, NEVER STOPS six times (median 2.1k), a fixed daily
rule rota. Its changes are still in force unless the list above overrides: (1) recommended 3 puzzles a day — superseded
by the owner's 12-08 marble-music call (10:00 = marble music, 3 puzzles); (2) no rule-type quota, three different types a
day, ≤ 3 per type per week, NEVER STOPS rested, line 2 of the headline never repeats the last 6; (3) one accent colour per
puzzle that differs from the day's others and the previous puzzle, no object family from the last 14 days (except one
deliberate re-run of a 50k+ hit a week), and the gate's frame-1 check shows the reviewer the previous two puzzles' frame 1.

**Previous review (2026-11-29, Nos. 61–87), kept for context (its change 3, the winning-types quota, is DROPPED):**
- **HARDER won, clearly.** Nos. 78–86 (badge 3–6%, rare short rule break + decoys): median **30.0k** IG plays, avg
  **179% watched**, 652k plays from 9 reels. Nos. 61–77 (mostly easy, badges 8–35%): median **7.1k**, 111% watched.
  Hits: No. 79 garage doors (wrong way) **291k, 242% watched, 2,047 likes, 98 comments, 68 saves**; No. 83 records
  (wrong way) 124k, 291% watched; No. 80 staplers (twice) 102k; No. 73 rocking chairs (never stops) 77k; No. 67 pedal
  bins 57k; No. 78 taxi wipers 56k; No. 68 washing machines 41k with **188 comments** (most this week). Followers
  1,002 → **1,758** (+75%). ~0.97M IG plays on this week's puzzles. Skip rate back to ~37% (from 46% on 11-20/21).
- **The first-second skip decides it.** All 7 reels over 50k had skip ≤ 37.5%; every reel with skip ≥ 42% did ≤ 7.6k
  (Nos. 66, 71, 72, 76, 81, 84). Watched % no longer separates hits from flops (No. 81 drinking birds: 172% watched but
  44% skip → 3.5k). So the OPENING FRAME + headline is what to optimise: a big, instantly familiar object that fills
  its cell, already moving, and a headline anyone gets in one second.
- **Object family matters more than slot or rule.** Winners are big, chunky, everyday MECHANICAL things with a
  whole-object swing or spin: garage doors, records, staplers, rocking chairs, pedal bins, washing machines, car-park
  barriers, wipers. Flops are fiddly or less familiar: toasters/toast (No. 53 6.8k, No. 65 4.8k, No. 84 3.4k — three
  flops, so RETIRED), drinking birds (3.5k), cuckoo clocks (1.5k), books (3.0k), toll gates (2.3k), chimneys (3.1k).
- **No fixed best slot any more.** Last week 13:00 had a 99k median; this week it was the WORST (3.4k: 10:00 10.4k,
  15:00 30.0k, 18:00 24.8k). The 11-22 "strongest idea at 13:00" rule is dropped; the idea, not the hour, decides.
- **Rule types:** WRONG WAY (garages, records) and TWICE (staplers, jack-in-the-boxes) and NEVER STOPS (rockers,
  washers) are the winners again. BREAKS PHYSICS is mid (windsock 62k, sprinklers 19k, taps 10k, chimneys 3.1k).
  Inside out did badly this week (plungers 5.7k, tulips 7.1k). Flips: toast 4.8k, toasters 3.4k.
- **Story reels on Instagram are dead weight:** 7 "What If" stories (Nov 22–28) got 289–888 plays, 6–10% watched,
  62–79% skip (Eiffel bones 2.6k was the best). They don't fit what IG followers came for and their skip rate may
  weigh on the account. Recommended to the owner: keep stories off Instagram (YouTube only, or stop).
- **YouTube is still flat:** 60 videos got 49k views in 14 days (median ~1k each), subs 40 → 43. Not worth extra
  work; keep cross-posting as-is.
- Title score still doesn't predict views.
**Changes for the week of 2026-11-30:**
1. **Keep 🔥 HARDER exactly as written** (badge 2–12%, rare ≤ 0.6 s break, 3–6 decoys, 60–80 objects). Keep 4 a day
   (median is far above the 5k cut-off).
2. **Opening-frame check in the review gate:** the fresh reviewer also answers "from frame 1 alone, can you tell in
   one second what the objects are and what the question is?" If not, enlarge the objects or change the family.
   Pick chunky everyday mechanical families first: e.g. revolving doors, letterbox flaps, piano keys, swing-arm desk
   lamps, ceiling fans, light switches, car boots/bonnets, drawbridges, lift doors, folding chairs, turnstiles,
   seesaws, roller shutters, cash-drawer tills, car-wash brushes, dartboards spinning. Retired: toasters/toast;
   avoid cuckoo clocks, drinking birds, books.
3. **Re-use the three winning rule types** (wrong way, twice, never stops) for at least 3 of the 4 daily puzzles;
   the 4th can try something new. BREAKS PHYSICS stays at most once a day.

**Previous review (2026-11-22, Nos. 33–61), kept for context:**
- **The page broke out.** IG followers 97 → **1,002** in a week; ~3.5M IG plays on this week's reels. No. 43 fans
  ("WHICH FAN / NEVER STOPS?", 68 objects, 18:00) did **2.79M plays, 200% watched, 10.5k likes, 889 comments,
  2,744 shares, 1,833 saves**. Other hits: No. 37 doors 158k, No. 45 pancakes 132k, No. 41 hammers 113k, No. 49
  umbrellas 86k, No. 36 tea glasses 72k. Last week's hits kept growing (No. 17 490k, No. 20 472k, No. 21 330k).
- **The hits share one shape:** a familiar everyday object + ONE plain wrong MOTION you catch out of the corner of
  your eye — keeps spinning while all stop, swings the other way, hits twice, never flips, turns inside out.
  **The flops needed you to READ or LISTEN**: the dice face "7" (No. 57 3.0k), the backwards "R" stamp (No. 60
  7.2k), the bell that never rings (sound-only, No. 59 3.7k), the missing toast slice (No. 53 6.3k), the yo-yo that
  doesn't come back (No. 56 3.7k), the arrow through the target (small, No. 52 3.6k). Rule from now on: the odd
  one's difference must be a BIG MOTION contrast visible without reading anything or hearing anything.
- **13:00 IST is our best slot by far**: 4 of the 6 v3 13:00 reels went 86k–158k (median 99k) vs 10:00 median 5.8k,
  15:00 18.8k, 18:00 7.0k (one 2.79M outlier). Metricool's "10:00 is peak" did not hold for our reels.
- **Reach fell from 2026-11-20** (median 10.8k for Nos. 35–54 → 3.7k for Nos. 56–60) and the first-second **skip
  rate jumped from ~36% to ~46%**. Things that changed at the same time: the 4th daily puzzle (from 11-19), the
  red "ONLY X% CAN FIND IT" badge (from No. 56), SOLVE IT (No. 55: 3.7k, 67% skip), and story reels on IG. Not
  separable yet; the weaker rule types above explain part of it.
- **BREAKS PHYSICS no longer pulls ahead**: median 8.7k vs 7.0k for the rest, and the generic "WHICH ONE / BREAKS
  PHYSICS?" headline never made a 100k+ hit except No. 36 (72k). Comments per 1,000 still higher (No. 51 3.6).
- **Satisfying 15:00 is retired and the data agrees**: Nos. 34/38/42/46 did 2.7k–4.7k, 39–59% watched, 0–1 comments.
- **YouTube is still flat** for Shorts (0.5k–2k each, puzzles and satisfying alike; subs 32 → 40). Two Shorts sat
  near zero (No. 45 45 views, No. 57 30 views) — likely held/limited by YouTube, worth a look in Studio. Long-form
  (10-min physics ASMR, 49 views) and story videos are too new to judge.
- Title score still doesn't predict views; watch % is >100% on most puzzles, so the first-second skip is the signal.
**Changes for the week of 2026-11-23 (still in force unless the 11-30 list above overrides):**
1. **Motion-contrast rule for every SPOT IT**: the odd one must differ in a big, whole-object motion (moving vs
   still, opposite direction, double vs single, flips vs doesn't, shape inverts). No differences you must read
   (digits, letters, faces) or hear (sound-only) or that are small in the cell. Re-use the WINNING rule types
   (never stops, wrong way, twice, never flips, inside out) on new everyday objects (e.g. windmills, washing
   machines, rocking chairs, ferris wheels, garage doors, wipers, swing bins, toasters-that-flip-not-pop).
2. ~~Put the week's strongest idea at 13:00~~ (DROPPED 2026-11-29: 13:00 was the worst slot that week).
3. **BREAKS PHYSICS at most once a day (not every third)**, and its headline names the object
   ("WHICH BALLOON / BREAKS PHYSICS?", not "WHICH ONE"). Keep the badge (owner's rule) but watch the skip rate:
   if 4 puzzles/day keep a median under 5k at 24 h next week, the next review cuts to 3 puzzles a day (drop 10:00).
- Track per-reel plays, watched %, skip rate, shares, saves and comments in HISTORY.md (the weekly review
  fills them in).

## THE DIRECTION: calm, satisfying ASMR (owner, 2026-11-05) — this overrides everything older
The owner called the "science lesson" reels (Fermi string, stochastic resonance, metronomes, Chladni) junk:
"It needs to be ASMR videos. People watch this because they are calm and satisfying."
The three reels the owner approved are THE template — study their code in `src/2026-11-05-asmr-samples/`
(`kit.py` = shared look + sound toolkit, use it):
- **No. 5 "Every bounce splits it in two."** One big glossy sphere in a round glass bowl, zero-g; each wall
  bounce splits it into two smaller ones → ~2,000 glittering beads (purple → pink → gold), sound from deep
  thumps to a high shimmer; then gravity fades in and the glitter rains down into a golden pool.
- **No. 6 "Every note drops a new ball."** Glowing glass chimes in a tall jar; every ring drops a new ball
  from the top; the melody multiplies into a cascade; the rising pile buries the chimes until it fades.
- **No. 7 "Touch it and you stick."** Glass beads rain onto a brass pin; any bead that touches the crystal
  sticks → a frosty coral tree grows upward, each bead a soft rising glass click.

What every reel must be:
1. **ASMR first.** The sound is the product: every collision/contact is a real event in the sim with a
   crisp, pleasant, physically-matched sound (glass clicks, chimes, soft thumps), stereo-panned by x,
   level-balanced so it never gets harsh. Pitch tied to something visible (size, height, which object).
   Calm tonal palette (major pentatonic). No music, no voice.
2. **One dead-simple rule**, 2 short lines on screen from frame 1 (≤ 6 words), e.g. "Every bounce / splits
   it in two." Kicker above it: `ONE RULE`. A live count under it.
3. **Escalation into something gorgeous**: 1 → hundreds/thousands of glossy objects, colour shifting as it
   grows, building density and sound.
4. **A soft, satisfying ending**: settles, fills, buries, rains down, grows to the top — then a short hold,
   the end card, and a crossfade loop back to frame 1. A gentle resolving chord under the end card.
5. **Calm. No interruptions.** NEVER freeze the action, never put questions, choices, quizzes, countdowns
   or "which one?" prompts on screen. Nothing that breaks the flow.
6. **No explanations, no science lessons, no formulas or technical readouts** (the count is the only number).
7. **Fresh every time**: a new rule + new setting/material/arena each reel (never repeat a rule from
   HISTORY.md). Variations on the format are good (multiplying, splitting, sticking, filling, melting,
   magnetising, chain-ringing, stacking, crystallising...), but each must feel new.

## LEVEL UP (owner, 2026-11-09): "I like the direction, but it's becoming a little too simple"
Keep the calm ASMR feel, but make every reel richer. The owner's ideas — use them, never copy any page:
- **Escalation ladders.** The same satisfying action at exploding scale, in stages: 1 → 10 → 100 → 1,000 →
  10,000 (each stage ~3–5 s, the count jumping with a soft thump + chord, the scene getting denser and
  more beautiful each step). The owner loved a page doing "1 knife, 2 knives, 1,000 knives…" — the FORMAT is
  the idea; never knives or anything from that page.
- **Patterns from physics equations.** People love patterns. Balls, beads and lines driven by real equations
  that create shapes nobody drew: harmonic motion with phase offsets (a ring of straight-line sliders that
  rolls as a circle, then blooms into roses), pendulum waves, Lissajous/harmonograph traces, spirographs,
  phyllotaxis (golden-angle spirals), standing-wave grids, orbital resonances, strange-attractor ribbons,
  vortex lattices… Rainbow colour by phase or angle makes the pattern pop.
- **Gliding.** Things gliding smoothly through things: beads sliding on rails, objects passing through
  gates/rings/layers, ribbons, slices, smooth eased motion. Silky > jittery.
- **Combine two layers per reel** (a ladder + a pattern, a rule + a reveal, gliding + a twist) so it's never
  just one effect. A secret that is revealed as the count grows is ideal ("each ball only moves in a straight
  line… and yet").
WARNING: No. 13 (straight-lines: dots sliding on lines forming rose curves) was REJECTED as "too basic" —
flat dots on thin lines read as a screensaver. Patterns must come from real, tactile, satisfying physical
objects and events (things colliding, cutting, squishing, pouring, stacking, gliding through), richly
rendered, with lots happening — not abstract dots tracing curves.
Keep the rule text ≤ 6 words, the count, no questions, no lectures.

## 3D, NOT FLAT (owner, 2026-11-10): asked what made No. 13 too basic → "Looks flat"
The owner's latest references are realistic 3D CGI (studio lighting, soft shadows, depth, real materials:
wood, brushed metal, glass, jelly, marble, liquid), plus a ladder of one setting per stage ("Soft 0% → 100%",
"10 → 1,000 cuts") and exaggerated tactile foley (chop, squish, shatter, splat). Flat 2D dots/circles on a
black screen now read as basic. Move to real 3D scenes (Blender via `bpy`) on our dark warm studio
background, with objects on a pedestal/surface, a key light + rim light, shadows and reflections.

Look (fixed): the warm near-black radial background, cream text, Instrument Serif rule lines, Inter
kicker, the serif count, the small `@whatiffun` mark near the bottom, the dark end card
"Follow / @whatiffun / for more" — all exactly as `kit.py` draws them. Colours of the objects are free
(glossy glass/candy spheres with highlights and soft shadows; soft glows on events).

## Format (must)
- 1080x1920, 30 fps, H.264 yuv420p + AAC, 22–28 s total, motion and sound from frame 1.
- Keep everything inside x 100–980, y 180–1640 (Instagram UI covers the edges/bottom).
- File < 95 MB (GitHub limit). Re-encode with -crf 21 -maxrate 14M if larger.

## Caption (must)
`No. N: <title>`, blank line, one or two calm lines that set up the rule, a short "Sound on. 🎧"-style
line, blank line, exactly 5 hashtags ending with `#whatiffun` (usually #asmr #satisfying #relaxing
#physics #whatiffun). No questions needed; never "oddly satisfying" in the text.
Title: draft your own, then `vidiq_generate_titles` (type "short", numTitles 6, your title + a plain
description of the video, recent titles from HISTORY.md as previousTitles). Pick the highest-scoring one
that doesn't spoil the ending; strip hashtags from it. Log the score in HISTORY.md.

## Pipeline
0. `git pull` first (the other slot may have pushed). Check Metricool (`getScheduledPosts`, blogId 7560268,
   timezone Asia/Calcutta) — if a NON-DRAFT post is already scheduled within 45 minutes of your slot today, do
   nothing and finish (the owner may have queued one by hand).
   In the same call look at the last 24 h: if one of OUR non-draft posts shows `ERROR` on one network (Instagram "media container not created",
   YouTube "quota exceeded") and no later re-post exists, schedule the same media + caption again to THAT network only, at least 45 minutes
   away from any other post. If it fails a second time, tell the owner. (Nos. 141, 158 and 162 were lost this way.)
1. Pick a new rule (not in HISTORY.md). Build the sim (pymunk / numpy, seeded, deterministic). Tune it
   headless until the arc lands: count timeline, when it peaks, when it settles, 20–25 s of action.
2. Render with skia-python via `kit.py` (`pip install --break-system-packages skia-python pymunk scipy`).
   Draw full-size preview frames at frame 1, the busiest moment and the ending, and LOOK at them; fix
   anything off (objects escaping, overlaps, text collisions, ugly colours) before the full render.
3. Pipe frames into ffmpeg (kit.Writer); build the soundtrack from the sim's own events (kit.Mix); check the
   per-second loudness stays even (no harsh peaks, no dead stretches except the intended ending); mux.
4. Save `reels/YYYY-MM-DD-<slug>.mp4` and the code in `src/YYYY-MM-DD-<slug>/`, add a HISTORY.md row,
   commit and push to main (pull --rebase and retry if rejected). Confirm the raw URL returns 200/206.
5. ONE Metricool post (blogId 7560268) to Instagram + YouTube: providers instagram + youtube,
   autoPublish true, timezone Asia/Calcutta, your slot time today, media = the raw GitHub URL,
   text = caption, instagramData {type: "REEL", showReelOnFeed: true}, youtubeData {title: "No. N: <title>"
   (≤ 100 chars, no hashtags), type: "short", privacy: "public", madeForKids: false,
   category: "SCIENCE_TECHNOLOGY", tags: 8–12 plain keywords}.
6. Send the owner the video and caption.

Numbering: next No. = highest number in HISTORY.md + 1.

## Reference reels from the owner — learn principles, NEVER copy
See `REFERENCES.md`. Never reuse another creator's concept, mechanism, layout, look or branding. Principles
worth keeping: a visible cause for the rule; growth legible at a glance; rhythmic, physically-driven sound
with a soft low thump under the glassy detail; a big final count; brand mark on screen throughout.
