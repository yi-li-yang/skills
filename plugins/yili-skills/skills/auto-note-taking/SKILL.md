---
name: auto-note-taking
description: >-
  Use when the user wants the core of a piece of material taken in and kept as a note for later: a video, a podcast, an interview, a talk, an article or a thread, in any words and any language, including a link they watched only part of. Also use when an answer, a judgment or an analysis may depend on what the user has kept from material they found worth hearing, or when a task in progress asks which voices or material the user has kept on a subject: those notes are in a library that this skill knows how to find and read. Not for a one-off question about what some material says when nothing is to be kept.
---

# Auto note-taking

**Takes:** material that the user found worth keeping, usually a link, and what they keep it for if they say. Later: a question that what they kept may bear on.
**Returns:** for new material, the note, shown to the user first; when they choose to keep it, one note in the user's library and one row in its index. For a question, the kept voices that bear on it, each with who said it, when, and where to find it.

## The idea

The user sees more than they can remember. When something is worth keeping, they want what a careful listener would write down: the claims that bear on their work, who made each claim and when, and the place to find it again. Later, when a question touches what they kept, the note comes back as a voice that they chose to hear.

A voice is not a conclusion. A library that is read every time can become a cage, where one person's view takes the place of the facts. So a kept voice is weighed next to the voices that disagree, and its date counts: a view of the market recorded in September is a view of September.

## The library

The library is one folder in the user's Google Drive, `Claude library`. Drive is the place that every way the user talks to Claude can read and write: Claude Code, claude.ai, the phone and subagents. The folder holds:

- `index`: a Google Sheet with one row for each note: the date it was recorded, the date it was published, the speaker, the title, the subjects, the projects and the link to the note.
- `notes/`: one file for each piece of material.
- `voices/`: one Google Doc for each speaker who comes back, with their recurring views, their blind spots, and their dated predictions with how each one turned out.

Keep these names. Every channel finds the library by them. Create files through the Drive connector, because it can rename, move or trash only the files it created. Drive cannot change a file's text, so what changes is in a form that another connector edits in place: add a note's row to `index` with the Sheets connector, and edit a voice page with the Docs connector. If this session cannot write a row or a page, give it in the reply so that it can be added later. If this session has no Drive, say so, and give the note in full in the reply.

The library keeps notes only, never the video, the audio or the transcript. Each claim carries its link and its timestamp, so the source is one click away, and the library stays small to store and cheap to read.

## Taking a note

Read the whole material, also when the user stopped halfway. The question is *what does the actual material say and show?* Use the simplest way to read it: the fewest steps that give the full text reliably. If the simplest way is a page that needs the user's login, ask the user to sign in, or to let you use a browser where they are already signed in. Never get past a login on your own. Do the reading in a subagent when you can, so the raw text stays out of the conversation; a cheaper model than yours does this reading well.

What to keep depends on what the user keeps it for. Ask *what does this person want from this project or field?* Their own words answer it, or a project's own files, or a skill for that field. Keep a claim when it bears on that answer. A project is a free label, such as investing; one note can serve several projects, so write it once and list them all. Test each line: if the user lost it, would their picture change? Drop the small talk, the repetition and the speaker's filler. A note is read again each time it bears on a question, so keep each claim to a sentence or two; the timestamp leads to the detail.

A claim earns its place when the user could not get it elsewhere and can use it: the speaker's own numbers, what happened to the speaker, and a question that the user can put to their own case. What a textbook holds needs no note, because you can say it whenever it is needed. A claim that fits only another person's country, account or product needs none either. When several items are one speaker's one line of thought, such as a series, the same claims come back in each item, so write one note for all of them and give each claim its own link.

Write the note in the language of the material, because each translation can change a claim or a quote. Use the shape in `templates/note.md`.

Say who is speaking with signals, not a verdict: how they earn, what they sell, and what they hold, if they say. When a claim is worth only what its source is worth, ask *how much is this claim worth?* Mark a fact that can be checked and that an answer could turn on. Check it when it is used, not now, because facts are read when they matter.

The library holds what the user chose to keep, and they cannot choose before they see the note. So show them the whole note first, and save it only when they say to keep it. They may change it or drop it; make their changes before you save, because a saved note is not changed afterwards. What the speaker said then is the only fair test of the voice. When the note is saved, add its row to `index`. When a speaker comes back, write or update their page in `voices/`. The voice page changes; the notes do not.

Tell the user where the saved note is.

## Using the library

When an answer may depend on what the user kept, search the library for the subject before you answer. Drive search finds the words of a note in any language, but a note written in the last few minutes may not show yet; `index` lists it. Read the short results, and open only the notes that bear on the question. Do not read the whole library.

Use each kept claim as one voice: name the speaker and the date, and give the link and the timestamp. Set it next to the voices that disagree, and say where the evidence settles it. Before an answer turns on a fact from a note, read that fact in a primary source. If nothing in the library bears on the question, do not mention the library.

When a dated prediction in a note has come due, record on the speaker's voice page what happened. Over the years, the voice pages show which voices were worth hearing.

When `index` grows too long to read cheaply, read only the columns that the question needs, such as the speakers, the subjects and the projects.
