# Working on ProjectKhrusch

Read HOW_IT_WORKS.md for how the mod plays, README.md for the generator and map format, IDEAS.md for design goals, DECISIONS.md for technical choices and TESTING.md for gameplay checks. CLAUDE.md contains older environment notes. Treat paths and timings there as historical.

## Before editing

- Read the working tree and recent history. Preserve other changes, private saves and local releases.
- Allow for voice transcription errors. Use context to recognize ProjectKhrusch, KhruschLab, wings, map size, BRICC and PC-BRICK. Respect the last correction. Ask when competing readings would change the work. Never infer approval from a guessed correction.
- Answer open review questions before changing the code they concern. Keep changes small. Prefer clear names, short comments and a blank line between steps.
- Keep design goals in IDEAS.md. It begins with a list of every idea and what became of it: add each new idea of Pavel's there on the same day, and move its line when it is built or dropped. Record significant choices in DECISIONS.md with their date, evidence, alternatives, owner, costs and revisit conditions. Label proposals as open. Link superseded entries instead of deleting them. When a rule or a number of the game changes, change it in HOW_IT_WORKS.md too.

## Build and test

- Set KHRUSCH_MEDIA to a matching B42 media directory. Use Python with Pillow and NumPy. Build in a development copy because generation replaces map output.
- Run python Tools/build_map.py --courts 7 --jobs 2 --no-previews for the plant fixture. Then run python Tools/check_map.py --courts 7 --jobs 2. Check the problem count. A full release requires its own build and checks.
- Development and testing now share the primary checkout. Use a new profile, a fresh command file, the Build 42 reset marker, a verified copy of the mod and no personal saves. Choose a spawn from that build. Keep the game visible and the character protected with LAB.safe(true).
- Record the revision, build parameters, evidence, observed position and errors. Confirm the rendered scene. Close only the test instance. Keep machine-specific paths, exported history, logs and screenshots private.

## Git

Stage explicit paths or hunks. Group dependent code and tests together. Split independent documentation work. Use imperative subjects of five words or fewer, without bodies or trailers. Keep generated files and editor caches out of commits. Report unstaged work. Do not rewrite published history. Pavel approved publication on December 30, 2026; `main` holds everything.
