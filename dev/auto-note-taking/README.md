# auto-note-taking

Takes in material that Yili found worth keeping (a video, a podcast, an interview, an article) and keeps it as a note in one library that every way of talking to Claude can read. Later, when a question touches what was kept, the note comes back as one voice among others.

## Why it exists

Yili watches interviews and talks that are useful but not systematic, and does not always watch them to the end. The wish was an external knowledge base: whatever Yili adds is found again when it is relevant, in Claude Code, on claude.ai, on the phone and in subagents. The first use is the investing framework, where a kept voice joins the "many voices" step.

## How it is built

- **One library in Google Drive**, folder `Claude library`, with `index`, `notes/` and `voices/`. Drive is the one store that Claude Code, claude.ai and the phone can all read and write through the Drive connector. The connector can rename, move or trash only the files it created, so the skill creates everything through it. It cannot change a file's text at all. So what changes lives in a form that another connector edits in place: `index` is a Google Sheet, and a new note adds one row through the Sheets connector; a voice page is a Google Doc, edited through the Docs connector. Notes are written once, so they stay Markdown files. Drive's plain read returns the whole Sheet as a table, so a session with Drive alone can still read the index.
- **Notes only.** No video, audio or transcript is kept. Each claim carries its link and timestamp. A note is about 5-7 KB, so ten years at 20 notes a month is under 20 MB.
- **A note is written once and not changed**; a voice page for a recurring speaker is updated and records how the speaker's dated predictions turned out.
- **Facts in a note are checked when they are used**, not when the note is written.
- **The note is in the language of the material**, so no claim is changed by translation. Everything else is in English.
- **Reading is cheap**: a search in the library, then only the notes that bear on the question.

Things that were considered and not built: a vector database or a retrieval service (too much machine for hundreds of notes), a library in a git repository (claude.ai and the phone cannot write to it), library tools in the finance connector (code to maintain), and keeping transcripts (tokens and storage, when the link already leads to the source).

## The first test (2026-12-01)

The note on Fu Peng's interview "为什么每次市场崩盘，大多数人都跑不掉？" (不会就问, recorded 2026-09-20) was written from the link alone, through the investing lens, without knowing which points Yili valued. Yili had kept several points in mind and did not say them; all of them were in the note.

The interview had no captions on YouTube. The same interview on Bilibili had AI captions that need a sign-in; they were read through Yili's signed-in browser, which is now described in the reading skill, and `transcript.py` reads such a saved caption file.

## What the runs showed (2026-12-01)

- **Routing, 12 cases, all passed (about 0.25 USD).** Three wordings of "take this in and keep the core" found the skill, in English and Chinese, including "I watched half". A question about one fact in a video and an unrelated task did not. "总结一下这个视频" loaded only the reading skill, so a plain summary does not take a note. The nearby cases for the reading and investing skills still pass.
- **A cheaper model takes notes well enough.** Sonnet, blind to the first note, wrote one with the same claims, one more dated prediction and finer doubts, but 12.7 KB against 5 KB. The skill now asks for a sentence or two for each claim.
- **Drive search finds a Markdown note in Chinese and in English**, a few minutes after the note is created.
- **An unrelated question did not touch the library** (renting a flat in London).
- **Recall inside a running skill failed three times.** For "Nvidia beat expectations and the price fell; what does it mean for my AI hardware holdings?" the investing skill loaded each time, and its answer never used the Fu Peng note, which bears directly on it. Moving the investing skill's question about kept voices into its opening scan did not change that. A clause in this skill's description ("those notes are in a library that this skill knows how to find") made the session search Drive, but for the notebook of reasons, not the library. The cause: Claude does not know the library exists, so it does not look, and inside a running skill it answers the question itself, as `dev/routing/RESULTS.md` found before.
- **The fix is a fact about where things are, not pressure to load.** Yili's own settings now say where the library is: one line in the global `CLAUDE.md` for Claude Code, and the same line in the claude.ai preferences for claude.ai and the phone. Run again with the line in place, the same question found the library through Drive, read the Fu Peng note, and used it as one dated voice: it linked the note, matched "beat and fell means priced in", declined to count one quarter of falling margin as proof of his prediction, and flagged his unchecked claim about Alphabet's free cash flow as one to check before it is used (about 0.50 USD). It still did not look for a kept voice that disagrees, because the library has only one.

## Real notes (2026-12-02)

- **Douyin, 涌现EmergenceHK, Kerry Zhang and 林超 on cash and AI (16:23).** No captions. Read through the user's signed-in Chrome on the Mac, the audio downloaded and transcribed on the Windows computer; the words burned into the frames corrected the model names and confirmed the numbers. Speech-to-text failed twice before it worked (see the reading skill's README).
- **Bilibili, 方三文 with 段永平 (1:53:46).** yt-dlp gave the details; the signed-in page listed captions that the uploader had uploaded, and they downloaded without a key. A cheaper model read the whole transcript in a subagent and returned the claims; the key quotes matched the text when checked.
- Neither recording date was stated, so the template now asks for an estimate and what it rests on, and `index` has a column for each date.
- Each new line in `index.md` needed a new `index.md`, because Drive cannot change text. `index` is now a Google Sheet (tab `notes`): the Sheets connector appended a row, and both `get_values` and Drive's plain read returned all rows. A new sheet's first tab is not always named `Sheet1` (the locale decides), so the tab was renamed by its sheet ID 0.

## A playlist of nine videos (2026-12-02)

A YouTube playlist, 巫师's nine videos on household money, 3 hours 37 minutes. Eight had no captions.

- **The first try failed.** A session with the installed plugin still at 2.12.0 wrote its own download and speech-to-text scripts, fell back to the CPU, and had no transcript after 22 minutes. With `video-to-text` the nine videos took about 4 minutes, and about 8 minutes after the speech-to-text was changed to the mode that leaves no speech out.
- **Nine notes were far too long.** Three Sonnet agents wrote one note for each video, about 32,000 Chinese characters in all. Yili asked for only what is not repeated, holds beyond one case, is not already known to Claude, and is of use to him. That came to one note of 7 claims, about 1,200 characters. What went: textbook content, steps for a US broker and US tax rules, and the claims that came back in several videos. The skill now says what earns a place in a note, and that a series is one note.
- **Yili reads the note before it is saved**, and here he chose not to keep it. The skill now shows the whole note first and saves it only when he says so.
- **A reading agent caught a fault in the tool.** One agent saw from the speech rate that about 2.5 minutes of one video were missing. The cause was the batched speech-to-text pipeline; `video-to-text` now transcribes one stretch after another.

## Checks

- `python -m pytest dev`: shape of the skill, no skill names another, versions match.
- `python dev/routing/run.py note-*`: the routing cases for this skill in `dev/routing/cases.json`.
- An end-to-end run before the pull request, judged by Yili: one new note from a link, one related investing question, one unrelated question.
- After the merge: one related question on the phone, because claude.ai gets the plugin from the marketplace.
