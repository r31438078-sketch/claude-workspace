# Simulation videos for the study app

Four narrated medical simulations (fever, cough, abdominal pain, febrile seizure), made with free tools only, and the code of the app's video-first build (v8, 25 Dec 2026).

## What is here
- `tools/specs.py` writes `specs.json`: each simulation's narration, built only from statements that the app's verification log marks VERIFIED, CORRECTED or ADDED (audit ids in `aud`). `sub` is the subtitle and `say` the same sentence respelled for the voice. Running it also checks that every audit id exists.
- `tools/scenes_fever.py`, `scenes_cough.py`, `scenes_abd.py`, `scenes_fs.py`: the drawings and motion of each scene. `tools/sim_lib.py` is the shared drawing, layout and timing code; `measure.cjs` and `measure-cache.json` measure text.
- `tools/tts.py`: the narration, voiced by Kokoro (voice af_heart, speed 0.95), into `audio/<sim>/narration.wav` and `timing.json`.
- `tools/words.py`: word timings from faster-whisper into `audio/<sim>/words.json`, so that labels appear on the spoken word. `tools/check_say.py` checks pronunciation.
- `tools/build.py`: writes the HyperFrames projects to `projects/<sim>/` (not kept in git: rebuild them).
- `tools/master.py`: loudness (-16 LUFS, two passes), the 1080p master, the 720p copy for the app, the poster and VTT and SRT captions, into `out/<sim>/` (not kept in git).
- `tools/app_sims.py`: adds the simulations and their quick-check questions to the app's content.json.
- `tools/app/`: the v8 build. `v8.js` and `v8.css` are the Watch page, the player and the quick check; `patch_v8.py` turned the v7 page into v8.
- `audio/`: the final narration and timings. Keep them: voicing a line again changes every timing after it.
- `assets/fonts/`: Atkinson Hyperlegible Next and Literata, with their licences.
- `tests/`: `test_v8.js` (Playwright, 35 checks on desktop and phone), `rangeserve.py` (a local server with byte ranges, which video seeking needs) and `local-fonts.css`.

Simulation ids: sim-fever, sim-cough, sim-abd, sim-fs. Their names in the app: fever, cough, abd, fs.

## Remake or change a simulation
Work in `tools/`, with a Python virtual environment that has torch (CPU build), kokoro==0.9.4, misaki[en]==0.9.4, soundfile and faster-whisper.
1. Change the words in `specs.py` or the pictures in `scenes_<sim>.py`. Keep to verified statements and give no drug doses.
2. `python3 specs.py`. Only if the words changed: `<venv>/bin/python -I tts.py <sim>` and `<venv>/bin/python words.py <sim>`.
3. `python3 build.py <sim>`.
4. In `../projects/<sim>`: `node ~/.claude/skills/hyperframes/scripts/plugin-cli.mjs render --quality delivery --fps 30 --quiet -o ../../out/<sim>/render.mp4`
5. `python3 master.py <sim>`, then look at the frames and the captions (video-render-quality skill).
6. `python3 app_sims.py <folder with the live content.json> <output folder>` if the quick checks or timings changed.
7. Upload `out/<sim>/<sim>-720.mp4`, the poster and the VTT to the app as `sim/<name>.mp4`, `.jpg` and `.vtt`, together with content.json if it changed.

## Change the app
The live index.html is already v8. For a new change, read the live page (read_artifact), patch it, test it, then update it.
1. Make a test folder with the live index.html (its Google Fonts link replaced by `local-fonts.css`), the live content.json, `sim/`, `img/`, the fonts, and stand-ins for the lesson videos. Never upload from that folder.
2. `python3 -I tests/rangeserve.py <test folder> 8788`, then `APP_URL=http://127.0.0.1:8788/index.html CONTENT_JSON=<test folder>/content.json SHOTS_DIR=<folder> node tests/test_v8.js`.
3. Update with publish_files (patch mode, base_version from list_files), then compare the sha256 of every file you sent with list_files.

## Credits and licences
- Fonts: Atkinson Hyperlegible Next and Literata, SIL Open Font License 1.1 (`assets/fonts/OFL-*.txt`).
- Voice: Kokoro-82M (Apache-2.0). Word timings: faster-whisper (MIT). Rendering: HyperFrames (Apache-2.0).
- Medical statements: from the study app's verified content; the sources are named in `specs.json`.
