# Lessons

What earlier sessions learned. Read all of it at the start of a session; where two lines disagree, the newer wins.
Format: `- YYYY-MM-DD: the lesson (why, or where it came from)`. Keep it under about 150 lines.

## How the user works
- 2026-12-24: Learns best from video, not reading ("I am more of a video person"). Lead with a short video or a visual page; keep text short and plain.
- 2026-12-25: Wants Claude to learn between sessions. Record corrections and preferences here as they happen. This journal and the playbook carry the learning; the model itself does not change.
- 2026-12-24: Often adds a new request while a turn is still running. Fold it into the plan, and in the final reply say what was done for each request.
- 2026-12-24: "Incorporate" a skill means: commit it to the public claude-skills repository and have the setup script install it in every session. Other commits and pushes still need a yes.
- 2026-12-24: Approves environment changes on the approval card. Say in one sentence what the card changes before it appears.

## Deliverables (the standing rules are in the playbook)
- 2026-12-22: Reports made with poe-review-reports: look at every page of the PDF before sending; send the DOCX (to edit) and the PDF (to send).
- 2026-12-22: In report tables, status tints apply only in Status or Rating columns, and only to cells under 34 characters. That fix was made in an installed copy of md2docx.js and has since been lost; redo it in claude-skills only if the user says yes.

## Video
- 2026-12-24: Teaching simulations: schematic drawings marked "not to scale", a free AI voice (Kokoro), no music or sound effects, each label appears as its word is spoken, captions off by default with a toggle, and a quick check after each video. Use only statements already verified in the app.
- 2026-12-24: No drug doses in videos or quick checks; point to the app's Drug doses section instead.
- 2026-12-24: Mastering: two-pass loudnorm to -16 LUFS and -1.5 dBTP at 48 kHz; a 1080p master plus a 720p copy for the app; captions of at most two lines of 42 characters, timed to the spoken words (faster-whisper).
- 2026-12-24: Photoreal footage needs a paid model through vidIQ: quote first, and at 20 credits or more ask "This costs [total] credits. Proceed?". The free GPU routes (Hugging Face ZeroGPU, Kaggle) often fail; the Video studio's status/engines document records which ones work.

## The study app
- 2026-12-24: UI work never changes medical text. Febrile seizures: show no interval between benzodiazepine doses ("5 min after the second dose" is audit item FS-21), and the heading is "Second-line options (Nelson):". Do not depict how Rovsing's sign works.
- 2026-12-25: The page is one script. Inside boot(DATA) a later function declaration replaces an earlier one, so add features as a module placed before the boot call (as v8.js was) and change the rest with exact one-match edits (tools/app/patch_v8.py).
- 2026-12-25: `el.replaceChildren(array)` prints "[object HTMLParagraphElement]": arrays and nulls become text. Use `put(el, ...kids)`, which flattens arrays and skips null and false.
- 2026-12-25: A row that scrolls sideways inside a grid's auto column made the phone page 1648 px wide. Fix: `grid-template-columns: minmax(0, 1fr)`. The tests check that the page is no wider than the screen.
- 2026-12-25: Python's http.server ignores byte ranges, so videos do not seek in local tests; serve the test folder with projects/medical-sims/tests/rangeserve.py.
- 2026-12-25: The lesson videos (video.mp4 and <chapter>/video.mp4) exist only in the live app. Local tests use stand-ins; never upload from a test folder.
- 2026-12-25: Full-screen captions: build the text track in code (addTextTrack and VTTCue) from the app's own cue data, so no caption file has to load.
- 2026-12-25: Progress lives in localStorage under nc_state_v1. New keys must not break old ones (lesson resume positions stay keyed by chapter id).

## Artifacts
- 2026-12-25: Before updating a multi-file artifact, call list_files for the live version and file hashes and check your base copy against them; publish_files in patch mode with base_version; then call list_files again and compare the sha256 of every file you sent.

## This environment
- 2026-12-25: The container is wiped after a while. Keep anything worth keeping in this repository, an artifact or claude-skills.
- 2026-12-25: The Default environment's setup script may have at most 100 lines of 200 bytes each, and it is nearly full: merge lines before adding any. It cannot fetch a private repository. This one is public: the script clones it beside the session's repositories and writes ~/.claude/CLAUDE.md, which every session loads, pointing here. Pushing still needs add_repo (access push).
- 2026-12-25: In a cloud session SavePlugin refuses. Zip the plugin folder's files as <name>.plugin and send it with SendUserFile; the user presses Save plugin on its card. A saved plugin reaches only the sessions started after the save.
- 2026-12-25: rsync is not installed; copy folders with tar and --exclude.
- 2026-12-25: To test the setup script without touching the live skills, run it from an empty folder with HOME set to a test folder that holds a copy of /root/.gitconfig. The proxy and certificate settings are environment variables, so they still apply.

## Public repositories
- 2026-12-25: This repository is public. Keep private lessons out of it: offer them for the private playbook instead ("For your playbook"), after checking that the playbook (collection playbook of the My agent page's database) does not already hold them.
- 2026-12-25: Fonts under the SIL Open Font License may go into a public repository only with their licence beside them; get it from google/fonts at ofl/<family>/OFL.txt.
