# Projects

Where everything is and what state it is in. Update a section when its project changes. The artifacts are private to the user's account, so listing their ids here is safe.

## Learning journal
- This repository, public, made on 25 Dec 2026. The Default environment's setup script clones it beside the session's repositories and writes ~/.claude/CLAUDE.md, which tells every session a person starts to pull it and follow CLAUDE.md here.
- Private lessons go to the playbook instead, and only when the user says yes.
- Checked on 25 Dec 2026: a fresh session ran git pull here first, read the lessons, and answered a question from them without being told where to look.

## The study app
- Artifact 8911d2ae-be62-4999-8ac4-15f298452782 (pinned). Live version on 26 Dec 2026: 1798246506-9703 (483 of the 512 files one version may hold; the page itself unchanged since 1798219162-4e5c). Check get_artifact for the current one.
- Files: index.html (the whole app), content.json (all content, with the simulations under sims), style.css, v7.js and DESIGN.md (reference copies the page does not load), lesson videos (video.mp4 and poster.jpg for fever; cough/, abd/, fs/), simulations in sim/ (fever, cough, abd, fs: 720p .mp4, .jpg, .vtt), production notes in package/ and <chapter>/package/, images in img/ and img/th/.
- v8, 25 Dec 2026: video first. Watch is second in navigation; home leads with the next video; a Watch page per chapter; one player (back or forward 10 s, speed 0.75 to 2x remembered, scene list, verified basis, transcript, resume, keyboard); captions off by default; a quick check after each video, then Up next, with no auto-play. 35 Playwright checks passed on desktop and phone.
- Simulation sources and tests: projects/medical-sims/.
- Full video series (from 25 Dec 2026): every item of every section on video. 1,789 items listed with ids (Fever 322, Cough 500, Abdominal pain 592, Febrile seizures 375). Fever: 18 videos, 2 h 17 min. The item list, scripts, rendering code and README are in the app under series/src/, so a new session can continue from them; videos go to series/<chapter>/ or, past the 256 MiB file limit, to the app's assets (map in series/src/videos/assets.json); the index goes to series/index.json.
- 25 Dec 2026: Fever finished and live (1798209587-bd16): 18 videos, 2 h 17 min, 302 MB, 322 of 322 items on video, every video passed its checks. Videos 1 to 5 are files in series/fever/; 6 to 18 are the app's assets (213 MB), because one version holds only 256 MiB of files (239 MiB used). The planner puts Cough at 21 videos (about 156 min, 340 MB), Abdominal pain at 31 (231 min, 505 MB) and Febrile seizures at 31 (214 min, 470 MB): about 1.3 GB against 0.86 GB of asset room left. Proposed to the user: a separate video artifact for each further topic, shown inside the app by a live embed (try one video on the user's phone first), or one app per topic. The user chose a separate artifact per topic (next line).

- 25 Dec 2026, later: each further topic keeps its videos in its own store artifact, shown inside the app. Abdominal pain store: artifact 824b3123-0398-478c-8c6c-821ddd05f741. Abdominal pain has 36 videos for 592 items: videos 1 to 6 passed every check, 7 failed only its layout check, and voices are made up to video 28 (all 36 by the evening). Video 7 then passed too, after an MCQ layout fix in tools/player.html; the copy of the rendering code in the app's series/src/ needs that file at the next app update. Video 1 is in the store and waits for the user's phone test. After the topic, report per section and wait for approval before Cough.
- 25 Dec 2026, evening: all 36 Abdominal pain videos were rendered once; then picture labels, credits and dose cards were fixed in tools/player.html (labels drawn from the plain copies, credits inside the frame, the ruler's box inside the picture), two plain pictures were copied from the app's img/, and every picture scene's frames were checked by eye. 25 videos are being rendered again; 03, 12 and 33 keep their earlier files (their dose scenes were already right). At the next app update, copy tools/player.html, say.py, check.py, videos/marks.json and the new data/img plain copies into series/src/, and upload the passing videos to the store, video 1 again.
- 26 Dec 2026: all 36 Abdominal pain videos passed every check after the last speech fixes (592 of 592 items); their mp4s are in the store's assets (558.5 MiB), recorded in series/src/videos/stores.json. The scripts, checks and each video's small files are saved in the app as three bundles (tools/bundle.py), with the README's status and next steps. Users still see only video 1 until the user confirms the phone test. Open: the phone test; two questions about the app's own text; then the store page, the small files into the app's assets (the 512-file limit) and series/index.json.

## Simulation videos
- Fever, "the body's thermostat" (2:10); cough, "the reflex, step by step" (1:47); abdominal pain, "why appendicitis pain moves" (1:50); febrile seizure, "the first minutes" (2:20).
- The 1080p masters were sent to the user on 25 Dec 2026; the 720p copies are in the app's sim/ folder. To remake or change one, see projects/medical-sims/README.md.

## Video studio (free video maker)
- Artifact cca2f2dc-2d05-4344-8d63-7a85f2df97ae (pinned). The engine (engine/*.py, setup.sh, SKILL.md) is in the artifact's files; jobs and status are in its database.
- Scheduled tasks (list_triggers): "Video studio renderer" (the page starts it), "Video studio weekly upkeep" (Sundays), "Kaggle check for Video studio" (one run on 25 Dec 2026).
- Free GPU routes: Hugging Face ZeroGPU and Kaggle; their keys are saved as network secrets on the Default environment. On 24 Dec Kaggle refused the account as too new; status/engines records the latest check.

## My agent (personal assistant)
- Playbook: the my-agent plugin (skill my-agent:my-assistant) and the playbook collection of the My agent page's database. Keep the two in step; after a change, the user has to press Save plugin.
- 25 Dec 2026: two private notes added; the page's playbook copy is updated and my-agent 1.0.1 was sent to the user as a .plugin file, waiting for Save plugin. Sent again on 26 Dec 2026 at the user's request.
- Page: artifact 5883daca-987f-41a0-b26b-12c53a86dcdf (pinned). Tasks queue in its database; the "My agent runner" scheduled task does them when the page starts it.

## Cine studio (camera moves from one photo)
- The cine-studio skill (claude-skills, .claude/skills/cine-studio), free and CPU only: one photo becomes a moving camera shot with real parallax (68 moves, 26 looks, 34 effects), shots join into reels, and a prompt compiler writes each move in the camera words of 9 AI video models. 58 of Higgsfield's 65 motion presets map to a move; the other 7 need the subject or the world to change.
- Models, downloaded on first use to ~/.cache/cine-studio/models (about 486 MB): Depth Anything V2 Small, IS-Net, LaMa (Apache-2.0) and YuNet (MIT).
- Speed on 4 CPUs at 1080p: dolly in 73 s plus 51 s of analysis; arc left with a look and two effects 145 s; crash zoom with a look and two effects 263 s; drafts 3 to 4 times faster. A second run, with another job running at low priority: 80 s, 167 s and 328 s, so the docs say 1¼ to 5½ minutes. A fresh session made its first 3 s draft in 33 s, model downloads included. The framing now aims again when a tight fit would cut off the face or head (vertical shots from landscape photos).
- Page: artifact 0e32803e-42bc-4135-8861-f3cc1933d444 (Cine studio), a phone page with every move, look and effect as a preview, the command or sentence to ask Claude, and each model's prompt. Its build scripts are in its src/ folder.

## Skills and setup
- Public repository r31438078-sketch/claude-skills: the user's own skills in .claude/skills/ (youtube-research, skill-autopilot, medical-learning-app, video-render-quality, capacity-building-kit, presentations-and-reports, credit-saver, poe-review-reports, code-any-app, cine-studio) and copies of licensed third-party skills. Last commit on 25 Dec 2026: 0828c23 (cine-studio's selftest writes into a temporary folder).
- The Default environment's setup script (99 of its 100 lines) installs every skill at session start (pinned commits), clones this journal, writes ~/.claude/CLAUDE.md, and installs the npm CLIs, matplotlib, OpenCV (for cine-studio), raea and the Mesa Vulkan driver.
- my-skills plugin: on 26 Dec 2026 the user saved 0.5.1 (it replaced 0.3.0 and adds code-any-app and cine-studio; build with plugin/build.sh). 0.5.2 (cine-studio's self-test writes its clips to a temporary folder) was then sent and waits for Save plugin; the repository's plugin/plugin.json still says 0.5.1 until that bump is committed.

## Open offers (ask before acting)
- Redo the report-table tint fix in claude-skills (see lessons, 2026-12-22).
