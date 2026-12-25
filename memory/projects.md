# Projects

Where everything is and what state it is in. Update a section when its project changes. The artifacts are private to the user's account, so listing their ids here is safe.

## Learning journal
- This repository, public, made on 25 Dec 2026. The Default environment's setup script clones it beside the session's repositories and writes ~/.claude/CLAUDE.md, which tells every session a person starts to pull it and follow CLAUDE.md here.
- Private lessons go to the playbook instead, and only when the user says yes.
- Checked on 25 Dec 2026: a fresh session ran git pull here first, read the lessons, and answered a question from them without being told where to look.

## The study app
- Artifact 8911d2ae-be62-4999-8ac4-15f298452782 (pinned). Live version on 25 Dec 2026: 1798209587-bd16. Check get_artifact for the current one.
- Files: index.html (the whole app), content.json (all content, with the simulations under sims), style.css, v7.js and DESIGN.md (reference copies the page does not load), lesson videos (video.mp4 and poster.jpg for fever; cough/, abd/, fs/), simulations in sim/ (fever, cough, abd, fs: 720p .mp4, .jpg, .vtt), production notes in package/ and <chapter>/package/, images in img/ and img/th/.
- v8, 25 Dec 2026: video first. Watch is second in navigation; home leads with the next video; a Watch page per chapter; one player (back or forward 10 s, speed 0.75 to 2x remembered, scene list, verified basis, transcript, resume, keyboard); captions off by default; a quick check after each video, then Up next, with no auto-play. 35 Playwright checks passed on desktop and phone.
- Simulation sources and tests: projects/medical-sims/.
- Full video series (from 25 Dec 2026): every item of every section on video. 1,789 items listed with ids (Fever 322, Cough 500, Abdominal pain 592, Febrile seizures 375). Fever: 18 videos, 2 h 17 min. The item list, scripts, rendering code and README are in the app under series/src/, so a new session can continue from them; videos go to series/<chapter>/ or, past the 256 MiB file limit, to the app's assets (map in series/src/videos/assets.json); the index goes to series/index.json.
- 25 Dec 2026: Fever finished and live (1798209587-bd16): 18 videos, 2 h 17 min, 302 MB, 322 of 322 items on video, every video passed its checks. Videos 1 to 5 are files in series/fever/; 6 to 18 are the app's assets (213 MB), because one version holds only 256 MiB of files (239 MiB used). The planner puts Cough at 21 videos (about 156 min, 340 MB), Abdominal pain at 31 (231 min, 505 MB) and Febrile seizures at 31 (214 min, 470 MB): about 1.3 GB against 0.86 GB of asset room left. Proposed to the user: a separate video artifact for each further topic, shown inside the app by a live embed (try one video on the user's phone first), or one app per topic. Open: the user's choice, then Abdominal pain.

## Simulation videos
- Fever, "the body's thermostat" (2:10); cough, "the reflex, step by step" (1:47); abdominal pain, "why appendicitis pain moves" (1:50); febrile seizure, "the first minutes" (2:20).
- The 1080p masters were sent to the user on 25 Dec 2026; the 720p copies are in the app's sim/ folder. To remake or change one, see projects/medical-sims/README.md.

## Video studio (free video maker)
- Artifact cca2f2dc-2d05-4344-8d63-7a85f2df97ae (pinned). The engine (engine/*.py, setup.sh, SKILL.md) is in the artifact's files; jobs and status are in its database.
- Scheduled tasks (list_triggers): "Video studio renderer" (the page starts it), "Video studio weekly upkeep" (Sundays), "Kaggle check for Video studio" (one run on 25 Dec 2026).
- Free GPU routes: Hugging Face ZeroGPU and Kaggle; their keys are saved as network secrets on the Default environment. On 24 Dec Kaggle refused the account as too new; status/engines records the latest check.

## My agent (personal assistant)
- Playbook: the my-agent plugin (skill my-agent:my-assistant) and the playbook collection of the My agent page's database. Keep the two in step; after a change, the user has to press Save plugin.
- 25 Dec 2026: two private notes added; the page's playbook copy is updated and my-agent 1.0.1 was sent to the user as a .plugin file, waiting for Save plugin.
- Page: artifact 5883daca-987f-41a0-b26b-12c53a86dcdf (pinned). Tasks queue in its database; the "My agent runner" scheduled task does them when the page starts it.

## Skills and setup
- Public repository r31438078-sketch/claude-skills: the user's own skills in .claude/skills/ (youtube-research, skill-autopilot, medical-learning-app, video-render-quality, capacity-building-kit, presentations-and-reports, credit-saver, poe-review-reports, code-any-app) and copies of licensed third-party skills. Last commit on 24 Dec 2026: c7596b2.
- The Default environment's setup script (98 of its 100 lines) installs every skill at session start (pinned commits), clones this journal, writes ~/.claude/CLAUDE.md, and installs the npm CLIs, matplotlib, raea and the Mesa Vulkan driver.
- my-skills plugin: 0.3.0 is on the account; 0.4.0 (adds code-any-app) was sent on 24 Dec 2026 and waits for the user to press Save plugin.

## Open offers (ask before acting)
- Redo the report-table tint fix in claude-skills (see lessons, 2026-12-22).
