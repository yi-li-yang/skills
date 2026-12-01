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

The scripts are in `plugins/yili-skills/skills/digest-distill-information/scripts/`.

| Script | What it does | Needs |
| --- | --- | --- |
| `transcript.py <url> --info` | Details, chapters, description and caption tracks, without words | yt-dlp |
| `transcript.py <url> --grep <terms>` | Only the stretches that mention a term, with timestamps | yt-dlp |
| `transcript.py <url> --from 12:00 --to 15:30` | One stretch | yt-dlp |
| `transcript.py <url> --speech` | Speech-to-text when there are no captions | yt-dlp, faster-whisper |
| `frames.py <url> 12:40 13:05` | One frame per moment, 768 pixels wide, fetched by seeking (never the whole video) | yt-dlp, ffmpeg or imageio-ffmpeg |
| `page.py <url> --out <folder>` | Loads the page in a headless browser and keeps what it fetched: JSON, page globals, caption files, its audio or video. Stops (exit 4) when the page shows a captcha or leaves the item | playwright, a Chromium |
| `transcript.py <file> [--speech]`, `frames.py <file> 12:40` | The same, on a caption, video or audio file saved on this computer | faster-whisper or ffmpeg |
| `--cookies cookies.txt` | Passes a browser's cookies to yt-dlp, in `transcript.py` and `frames.py` | |

Install what you want Claude to have: `python3 -m pip install --user yt-dlp imageio-ffmpeg`, and `faster-whisper` for speech-to-text. The skill tells Claude never to install them without asking. Details and words are cached in the system temp folder, so a second `--grep` on the same video does not fetch it again.

`transcript.py` began in `updated-domain-expert` (then called `expertise`), which read captions only. It moved here with `--info`, `--grep`, the time window, the cache and speech-to-text.

## Tests

```
python -m pytest dev/digest-distill-information
```

Live checks on 2026-11-21, with yt-dlp 2026.10.26 and imageio-ffmpeg in a separate environment:

- A YouTube video with captions (Steve Jobs' 2005 Stanford address, 15 minutes): `--info` gave the chapters and the caption tracks; `--grep dots` returned two stretches (0:42 and 4:44) instead of the full transcript; `--from 2:00 --to 2:40` returned one stretch; `frames.py` saved frames at 1:00 and 13:30 and skipped a moment past the end.
- A Bilibili video without captions (乡音计划《四川成都话入门100句》): `--info` worked; asking for words exited with code 5 and said that speech-to-text was not installed; `frames.py` at 0:30 saved a frame that shows lesson 2's ten phrases on screen, which no caption holds.

Douyin, 2026-12-01, from a cloud network with yt-dlp 2026.11.23 (`涌现EmergenceHK`, video 7704277279044195786):

- yt-dlp: "Fresh cookies are needed", with the short link and the full URL. With a headless browser's guest cookies and its user agent, the detail request still got 403.
- `page.py`: the page's own detail request also got 403, a captcha frame loaded, and the page moved to its feed. The first version kept a 2-second site effect clip as if it were the video; the script now stops with exit 4 instead. A YouTube control from the same network was sent to Google's check page and stopped the same way.
- Not tried, on purpose: getting past the check, for example by posing as another kind of device. A site that answers with a captcha wants a person. The route left is the user's signed-in browser, or a file the user saved, which `transcript.py --speech` now reads.
- `page.py` was checked end to end on a local page: it kept the fetched JSON, the percent-encoded JSON in the HTML, a `window._ROUTER_DATA` object, a caption file and the whole video, and repaired text that the browser had read as Windows-1252.

## Evals

[evals/prompts.md](evals/prompts.md) lists the cases, each to run with and without the skill.
