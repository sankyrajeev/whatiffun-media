# HOW THINGS WORK (owner, 2027-01-01: "make that educational... how things works. Like a ball point pen")
Replaces the daily what-if, which is STOPPED (owner said yes, 2027-01-01).
- 30-36 s, 9:16, real 3D cutaways (three.js), one everyday object, opens on a detail people have seen but never understood. George voice, one take, about 600 characters, plain words.
- He named Zack D. Films as the kind of thing he likes: fast, 3D, one idea. Learn the pace only. Never copy his shots, scripts, characters or topics shot for shot.
- Every fact needs 2 sources. No brand names or exact product designs.
- No. 1 pen: `how/01-pen/` (scene.js shots, build.py timings + sound, render.mjs). Render about 8 min with 2 processes. Captions at y 1460; lift the picture with SHY so nothing important sits behind them.
- Pen sources: BIC FAQ (barrel hole = equal pressure; cap hole = ISO 11540), Snopes (honey-thick ink), HowStuffWorks (ball and socket), Princeton paper (ball about 1 mm).
- Status: No. 1 sent to the owner for a look. Not posted until he says yes. No daily task yet.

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
