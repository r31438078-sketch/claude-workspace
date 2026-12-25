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
- 2026-12-25: Videos say and show every drug dose exactly (patient group, route, dose, maximum, repeat); never send the viewer to a text page. This replaces the 24 Dec rule of no doses in videos.
- 2026-12-25: The study app gets a full video series per topic: every item of every section said aloud and shown, nothing summarised or skipped; one subject per video, about 8 to 10 minutes and under 30 MB, with Part 2 and more as needed, and Play all. This replaces the earlier keep-videos-short rule and any skill that asks for short lessons. The present lessons stay as quick overviews and do not count as coverage.
- 2026-12-25: Series videos: moving pictures, not bullet slides; only key words and figures on screen, readable on a phone; real openly licensed images with credits, pointing at each finding; MCQs are read, then a 5-second pause, then every option explained. Kokoro af_heart at 0.95, a full pause at every full stop, numbers and units in words. A CORRECTED statement is taught correct first, then what the book printed and why; a REMOVED one is shown as rejected with the app's reason. Ask the user when two parts of the app disagree.
- 2026-12-25: Series workflow: start a topic with its video list, update the app as each video passes its checks, then stop after the topic, report per section and wait for approval before the next topic.
- 2026-12-24: Mastering: two-pass loudnorm to -16 LUFS and -1.5 dBTP at 48 kHz; a 1080p master plus a 720p copy for the app; captions of at most two lines of 42 characters, timed to the spoken words (faster-whisper).
- 2026-12-25: Quiet narration needs loudnorm's limiter to reach -16 LUFS, and the AAC encode adds up to 2 dB (a video came out at +0.3 dBTP). Put a peak limiter (alimiter) after loudnorm at its 192 kHz output: the file stays near -2 dBTP at about -16.4 LUFS. Lowering loudnorm's own peak target instead costs loudness (-17.0). Measure the finished file anyway.
- 2026-12-25: Speech for the voice (Kokoro with misaki) is written by meaning, not by symbol. A bare 1 takes the singular; a slash is per, over, or, a drug pair or a list by context; dosing patterns like 1-1-1 and table numbers like 231-1 are not ranges. Before voicing a topic, list how every slash and short form will be read.
- 2026-12-25: misaki reads a spelled short form that starts with A ("A K I", "A L T", "8 A M") as the article "uh": give that A its letter sound inline, [A](/ˈA/), and use the caption to leave a real article alone ("A PPI"). Capitals said as words (STAT, DRESS, ELISA, PET, NICE) and AND written for emphasis must not be spelled.
- 2026-12-25: Rare medical words fall back to espeak and come out wrong: list the words misaki does not know and give each its phonemes inline, [word](/phonemes/). Words one sound apart (hyperthermia, hypothermia) need phonemes and a check that fails when one is heard as the other.
- 2026-12-25: Whisper does not know rare words ("Aedes" comes out "yeeties", "piperacillin" "paparicillin"). To tell an unknown word from a wrong sound, transcribe the line again with the word as a capitalised one-word hint. A whole-line hint is copied back (useless), a hint naming two words often brings back only one (give each word its own), a hint sometimes returns nothing (retry without), and split or joined words must count ("anti pseudomonal"; "add vancomycin" written "advancomycin", accepted only when the extra letters begin the word before). The transcript comparison must accept a drug name the hint step confirmed, or the two checks contradict each other.
- 2026-12-25: Shortened on-screen phrases drop filler words: compare case-sensitively, because a word in capitals is a short form ("WHO", the source, was dropped as the pronoun "who"). Compare the on-screen text with the narration on the contact sheet.
- 2026-12-25: Teaching frames: a figure belongs to its own line and goes at the next one; no frame shows only a heading (an opening icon fills it, clear of the section card), and where the section card is the only thing drawn, it stays up until the next line. A timeline drops the number of a tick at the axis end, under the unit. Extend the layout check to every new kind of element and prove each check catches the bug it is for: a blank test that counted the top bar's words as content could never fire.
- 2026-12-25: A drawn picture shows the whole criterion: bare numbers listed before a unit share it (">38 or <36°C" marks 38 and 36). Labels keep the sign before the number ("~80%", "≥3 weeks", "≈10–15 mg/kg": without it the cut-off changes) and the whole unit ("≤30 mL/min", never "≤30 mL"), but not the sentence's full stop ("≥2", not "≥2."). Figures stacked without their words mislead ("1 g / ≥50 kg / 15 mg/kg"): show one beside the whole sentence. Look for these on every contact sheet, then scan every script for the same pattern.
- 2026-12-25: A render queue that waits on file times misses changes made elsewhere (new speech rules change the voice, not the script) and blocks on changes that do not touch the voice. Rebuild the narration from the voice cache and compare it sample by sample (fresh.py): this needs no fingerprint, so it also covers narrations voiced before one existed.
- 2026-12-24: Photoreal footage needs a paid model through vidIQ: quote first, and at 20 credits or more ask "This costs [total] credits. Proceed?". The free GPU routes (Hugging Face ZeroGPU, Kaggle) often fail; the Video studio's status/engines document records which ones work.

## The study app
- 2026-12-24: UI work never changes medical text. Febrile seizures: show no interval between benzodiazepine doses ("5 min after the second dose" is audit item FS-21), and the heading is "Second-line options (Nelson):". Do not depict how Rovsing's sign works.
- 2026-12-25: The page is one script. Inside boot(DATA) a later function declaration replaces an earlier one, so add features as a module placed before the boot call (as v8.js was) and change the rest with exact one-match edits (tools/app/patch_v8.py).
- 2026-12-25: `el.replaceChildren(array)` prints "[object HTMLParagraphElement]": arrays and nulls become text. Use `put(el, ...kids)`, which flattens arrays and skips null and false.
- 2026-12-25: A row that scrolls sideways inside a grid's auto column made the phone page 1648 px wide. Fix: `grid-template-columns: minmax(0, 1fr)`. The tests check that the page is no wider than the screen.
- 2026-12-25: Python's http.server ignores byte ranges, so videos do not seek in local tests; serve the test folder with projects/medical-sims/tests/rangeserve.py.
- 2026-12-25: The lesson videos (video.mp4 and <chapter>/video.mp4) exist only in the live app. Local tests use stand-ins; never upload from a test folder.
- 2026-12-25: Full-screen captions: build the text track in code (addTextTrack and VTTCue) from the app's own cue data, so no caption file has to load.
- 2026-12-25: The series layer is patched onto a saved base page (series/src/app-base.html.txt in the app). Change the app's own code there, never in the patched page.
- 2026-12-25: Progress lives in localStorage under nc_state_v1. New keys must not break old ones (lesson resume positions stay keyed by chapter id).

## Artifacts
- 2026-12-25: Before updating a multi-file artifact, call list_files for the live version and file hashes and check your base copy against them; publish_files in patch mode with base_version; then call list_files again and compare the sha256 of every file you sent.

## This environment
- 2026-12-25: The container is wiped after a while. Keep anything worth keeping in this repository, an artifact or claude-skills.
- 2026-12-25: The machine can also restart during a long idle gap: files survive but every background job stops. After a gap, check `uptime` and the job logs, and write queues so that rerunning them skips finished work.
- 2026-12-25: The Default environment's setup script may have at most 100 lines of 200 bytes each, and it is nearly full: merge lines before adding any. It cannot fetch a private repository. This one is public: the script clones it beside the session's repositories and writes ~/.claude/CLAUDE.md, which every session loads, pointing here. Pushing still needs add_repo (access push).
- 2026-12-25: In a cloud session SavePlugin refuses. Zip the plugin folder's files as <name>.plugin and send it with SendUserFile; the user presses Save plugin on its card. A saved plugin reaches only the sessions started after the save.
- 2026-12-25: rsync is not installed; copy folders with tar and --exclude.
- 2026-12-25: Stop only your own processes, by PID, and their children too: killing a shell leaves its node and Chrome running. Never pkill by a pattern. Do not edit a shell script while it runs; sh reads it as it goes. A recursive shell function that lists child PIDs needs `local` for its loop variable, or the recursion overwrites it and PIDs are missed: check with ps afterwards.
- 2026-12-25: Run a project's Python tools with its venv (num2words and kokoro are not in the system Python); under python -I a script must add its own folder to sys.path to import its neighbours.
- 2026-12-25: To test the setup script without touching the live skills, run it from an empty folder with HOME set to a test folder that holds a copy of /root/.gitconfig. The proxy and certificate settings are environment variables, so they still apply.

## Public repositories
- 2026-12-25: This repository is public. Keep private lessons out of it: offer them for the private playbook instead ("For your playbook"), after checking that the playbook (collection playbook of the My agent page's database) does not already hold them.
- 2026-12-25: Fonts under the SIL Open Font License may go into a public repository only with their licence beside them; get it from google/fonts at ofl/<family>/OFL.txt.
