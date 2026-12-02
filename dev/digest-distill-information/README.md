# Digest and distill information

When I research something, I watch the review, I look at what the camera shows, I read the comments where owners correct the reviewer, and I look at the photos in an owner's post. This skill makes Claude take in material the same way, in any form, on any platform and in any language, and bring back only what bears on the question.

It answers one question: *what does the actual material say and show about this?* It does not decide what counts as evidence in a domain, how much a claim is worth, or what the final answer is. The skill that needs the material decides those, or Claude does.

## How it works

The asker gives a question (open or narrow), the kinds of evidence that would settle it, and what the answer is worth. The skill finds the items, takes in the most relevant first, and stops when the question is answered well enough for what it is worth:

- **Which item:** rank by how likely each item is to settle the question, using cheap signals (title, description, chapters, uploader, date, top comments). Open the top one first.
- **Which part:** go to the chapter or the transcript stretch that answers the question.
- **Which form:** words for what was said, a frame for what was shown.

It returns findings with their evidence and where they are (timestamps), who is speaking (sponsored, gifted, affiliate links), leads for the next question, gaps, and how the material was read.

## Tools

| Tool | What it does | Needs |
| --- | --- | --- |
| `video-to-text <url>` | Details, chapters, description and every word with timestamps: the video's own captions, or its audio transcribed on this computer | the [video-to-text](https://github.com/yi-li-yang/video-to-text) command, installed with `uv tool install` |
| `frames.py <url> 12:40 13:05` | One frame per moment, 768 pixels wide, fetched by seeking (never the whole video) | yt-dlp, ffmpeg or imageio-ffmpeg |

`frames.py` is in `plugins/yili-skills/skills/digest-distill-information/scripts/`. `video-to-text` is its own repository, because reading a video's words is one job that anything on this computer can use. It has no options: Claude sends the output to a file and searches the file.

Until 2.13.0 the skill had its own `transcript.py`, with modes for details, search, a time window and speech-to-text. It read captions without a sign-in, so for Bilibili and Douyin Claude took caption and audio addresses from the user's signed-in Chrome, one step at a time, and speech-to-text ran on the CPU (305 seconds for a 16-minute talk). That was slow and failed often. `video-to-text` needs no sign-in: where a site shows no captions, it transcribes the audio on the GPU.

## Sites

`references/sites.md` in the skill records what was seen on some sites: what worked, what failed, and under which conditions, each with its date. It is a record and not a route. A new site gets its own section in that file; SKILL.md gives no site's route.

## Tests

```
python -m pytest dev/digest-distill-information
```

This covers `frames.py`. The tests of `video-to-text` are in its own repository.

Real runs of `video-to-text` on 2026-12-02, on the Windows computer (RTX 4090), not signed in:

- YouTube, three videos from 15 minutes to 3.5 hours: captions in 2 to 13 seconds.
- Bilibili, which shows no captions without a sign-in: 10 minutes of audio in about 17 seconds and 59 minutes in about 46 seconds. Two Chinese lectures came out as readable Simplified Chinese with no punctuation and some words replaced by words that sound the same.
- Douyin: refused without a browser's cookies. The same item is usually on Bilibili. On 2026-12-02 every way to the audio of one video was tried and failed; `references/sites.md` has the list.

## Evals

[evals/prompts.md](evals/prompts.md) lists the cases, each to run with and without the skill.
