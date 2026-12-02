# Sites

How items were read on some sites. Each entry is one way that was seen to work or to fail once, with its date and its conditions. It is not the only way. A site, a network, a sign-in and an item can each change the result, so try the simplest way first each time, also where an entry says it failed. Use an entry for two things: to know what to try next when the simplest way fails, and to know a failure when you see one. Add what you learn, with the date and the conditions, and keep the old entries, because a way that failed may work again.

## On any site

- The same item is often on more than one site. A Chinese video with no captions on YouTube often has AI captions on Bilibili.
- To keep what a page fetched, listen before the page fetches it. A listener that starts after the page has loaded finds nothing. One way: open the item's page, start listening, go to another item from inside the site and come back, so that the page fetches the item again while you listen.
- The browser tool can hide part of what a page script returns, such as a key in an address's query or text that looks encoded. Try the address without that part, or on another host of the same site; a file that needs the key may not need it on every host.
- Do not send a page's signed request again yourself. The page signs each request, and a copy can be refused or answered with a check for robots.
- Before you transcribe a downloaded file, check that its length is the item's length. A page also loads other media, such as a sound effect or the next item in a feed.
- Speech-to-text gets names and numbers wrong, and it does not say who speaks. Many videos show their words on screen, burned into the frames, and show each speaker's name on a label. Check names and numbers against those frames at the moments that matter.

## Bilibili

**Worked, 2026-12-01.** The user's Chrome, signed in. On the video's page, `window.__INITIAL_STATE__` holds the `aid` and the `cid`. The page's own request to `https://api.bilibili.com/x/player/wbi/v2?aid=<aid>&cid=<cid>`, sent with the page's sign-in, lists the caption tracks under `data.subtitle.subtitles`. The track with `lan` `ai-zh` has a `subtitle_url` that works for a short time without the sign-in. Download it on this computer with the header `Referer: https://www.bilibili.com/`, then give the file's path to `transcript.py`. Bilibili shows the AI captions only to a signed-in user.

**Worked, 2026-12-02.** A session on the user's Windows computer, with the user's Chrome on a Mac, signed in. A 1:53:46 interview.

- yt-dlp on this computer, not signed in, gave the details (title, uploader, date, length, views) but no captions.
- On the signed-in page, the request above listed seven tracks: `zh-CN`, uploaded by the uploader, and AI tracks (`ai-zh`, `ai-en` and others). The uploader's track is checked by a person, so it is better than the AI track.
- The browser tool hid the `auth_key` part of each `subtitle_url`. The uploader's track downloaded without it from `https://i0.hdslb.com/bfs/subtitle/<file>.json`; the same path on aisubtitle.hdslb.com got 403. Its length matched the video. Not tried: an `ai-zh` path without `auth_key` on i0.hdslb.com.

## Douyin

**Failed, 2026-12-01, from a cloud session.** yt-dlp got 403, also with fresh guest cookies and a browser's user agent. A headless browser that was not signed in got a captcha, and the page then moved to its feed and loaded a sound effect clip. Not tried: yt-dlp from the user's own computer, with the cookies of a signed-in browser.

**Worked, 2026-12-02.** A session on the user's Windows computer, with the user's Chrome on a Mac, signed in.

- The item's details were not in the page's embedded data (`RENDER_DATA` had `aweme` null). They came from the page's own request to `/aweme/v1/web/aweme/detail/`: `desc`, `author.nickname`, `author.signature`, `create_time`, `duration` in milliseconds, `statistics`. The listener started after the page had loaded, so it caught the request only after a visit to a related item and back. The same request sent again from the page's script got an HTML page in place of JSON.
- Captions would be at `video.cla_info.caption_infos[].url` or `interaction_stickers[].auto_video_caption_info.auto_captions[].url`. This item had neither.
- Audio: the page loaded a DASH audio track (`.../media-audio-und-mp4a/` on a zjcdn.com host) whose signature is in the address's path. It downloaded on this computer with `Referer: https://www.douyin.com/`, at the full length (23.8 MB, 16:23). Not tried: `music.play_url`, a plain mp3 on douyinstatic.com when the sound is the video's original sound; check its length.
- Words: `transcript.py <file> --speech --lang zh --timestamps`, 305 seconds on the CPU. The subtitles burned into the frames corrected the model names and confirmed the numbers, and the name labels showed who spoke.
