# HOW THINGS WORK (owner, 2027-01-01: "make that educational... how things works. Like a ball point pen")
Replaces the daily what-if, which is STOPPED (owner said yes, 2027-01-01).
- 30-36 s, 9:16, real 3D cutaways (three.js), one everyday object, opens on a detail people have seen but never understood. George voice, one take, about 600 characters, plain words.
- He named Zack D. Films as the kind of thing he likes: fast, 3D, one idea. Learn the pace only. Never copy his shots, scripts, characters or topics shot for shot.
- Every fact needs 2 sources. No brand names or exact product designs.
- No. 1 pen: `how/01-pen/` (scene.js shots, build.py timings + sound, render.mjs). Render about 8 min with 2 processes. Captions at y 1460; lift the picture with SHY so nothing important sits behind them.
- Pen sources: BIC FAQ (barrel hole = equal pressure; cap hole = ISO 11540), Snopes (honey-thick ink), HowStuffWorks (ball and socket), Princeton paper (ball about 1 mm).
- No. 2 zip: `how/02-zip/` uses ONE camera path for the whole film (no sections), a Voronoi shatter of the slider's front plate (fx.js makePlateShatter), woven tape with real displacement + slope mask (fx.js tapeMaterial), instanced teeth, and `cutify` so sliced solids look solid. If a sliced part shows dark, unclipped faces, put it on a material that is known to clip (the second cutify material with the same colour did not clip).
- Status: owner approved No. 1 on 2027-01-01 ("yeah come up with more like this. We can maybe do wonders"). One a day. Each run makes TOMORROW's video, so he can see it the evening before. Ideas: how/IDEAS.md. Log: how/HISTORY.md.
- Posts: Instagram TRIAL_REEL 11:30, YouTube Short 15:30 IST (two separate posts, both with the thumbnail).
- Setup in a fresh workspace: `mkdir -p /tmp/tops && cd /tmp/tops && npm i three puppeteer-core`; check google-chrome exists; `pip install --break-system-packages scipy pillow numpy`; Inter Display and Instrument Serif fonts must show in `fc-list` (CLAUDE.md kit notes), or the captions change look.
- Voice: vidIQ, George, about 600 characters = 14 credits. Put `story/<slug>/narration.mp3 <url>` in story/fetch/<slug>.txt and push; cut the pauses with cut.py; push story/align/<slug>.txt for word timings. Both are GitHub Actions and can take 10 minutes.
- Full render with motion blur: about 35-45 min with two processes. Run it in the background and poll.

## Look and ending (owner, 2027-01-01) - required in every one
- **End card, always: "Follow us for more" + @whatiffun**, on screen and spoken (`how/01-pen/follow.mp3`, reuse it, no credits).
- He asked for these ten; they live in `how/01-pen/fx.js` (copy it for each new object): procedural modelling, displacement (paper), instancing (paper fibres), PBR materials, shadow maps, image based lighting (softbox studio), slope masking (fibre sides), volumetric light, shader particles (dust, air), procedural destruction (Voronoi shatter, played backwards on the end card).
- This workspace has no graphics card: Chrome runs the same shaders on the processor. About 20 min per video at 1080x1920, 30 fps, two processes.
- Keep light beams at about .19 and backgrounds dark, or the picture burns out to white. Look at full-size frames before the full render.

- **No sound effects (owner, 2027-01-01: "The background noise is too much! Remove it! Like breaking glass, paper, wooshes").** Voice and very quiet music only, in every one.

## Camera and thumbnail (owner, 2027-01-01) - required in every one
- "Sometimes the frame transition is very bad! Check the video frame by frame, and fix it. I'd like zooming into the part more seamless." **No hard cuts.** One camera path per section (PATH in scene.js), smoothed; the camera dives from the whole object into the part without leaving it. Where the object must change, both sides meet on a matching picture (blue ink fills the frame) and zoom through each other for 0.4 s. Fast moves get motion blur. Last frame = first frame.
- **Run `python3 check.py video.mp4` on the finished file before sending or posting. It must say "jumps: none".** Then look at a contact sheet of every join.
- "Everytime you add such videos it should have a thumbnail before you post it." **No thumbnail = no post.** `node render.mjs thumb <file>.jpg` (words in build.py `cover`): a question of 4-8 words, the detail circled, all inside the middle 3:4 (y 240-1680). Save as reels/<date>-<slug>-thumb.jpg, pass it as `videoThumbnailUrl` on Instagram and YouTube, and read the post back to confirm it is attached.
