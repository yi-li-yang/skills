# Sites

What was seen when items were read on some sites. Each entry was seen once, with its date and its conditions. A site, a network and an item can each change the result, so try the simplest way first each time, also where an entry says it failed. Use an entry to know a failure when you see one, and to know what to try next. Add what you learn, with the date and the conditions.

## On any site

- The same item is often on more than one site. A talk that was posted on Douyin is usually on Bilibili too, and a Chinese interview on YouTube often is as well. A copy that another account posted can be cut or silent, so compare its length with the original and expect `video-to-text` to say when it finds no speech.
- Speech-to-text gets names and numbers wrong, it writes some words as another word that sounds the same, and it does not say who speaks. Many videos show their words on screen, burned into the frames, and show each speaker's name on a label. Check names and numbers against those frames at the moments that matter, and against the title and the description.

## YouTube

**Worked, 2026-12-02.** The user's Windows computer, not signed in. `video-to-text` read the captions of three videos, from 15 minutes to 3.5 hours long, in 2 to 13 seconds each.

**Failed, 2026-12-02, from a cloud session.** yt-dlp got 403 from the session's network proxy on youtube.com. In the user's Chrome, the video (Chinese, 28:29) had no caption tracks: `ytInitialPlayerResponse.captions` was absent and the page offered no transcript. The browser tool refused to return the `streamingData` addresses ("Cookie/query string data").

**Worked, same video, 2026-12-02.** The uploader also posts on Bilibili, under a slightly different channel name and a different title. A Bilibili search for the channel name and title words found it; the length (28:29) and the date confirmed it was the same item, and Bilibili had AI captions. See the Bilibili entry of the same date.

## Bilibili

**Worked, 2026-12-02.** The user's Windows computer, not signed in. Bilibili shows captions only to a signed-in user, so `video-to-text` downloaded the audio and transcribed it: about 17 seconds for a 10-minute video and about 46 seconds for a 59-minute one, on the GPU. On two Chinese lectures the text was readable Simplified Chinese with no punctuation, and the word for criminal law came out in places as another word that sounds the same.

**Worked, 2026-12-02.** A cloud session, with the user's Chrome on a Mac, signed in. A cloud session cannot use the GPU of the user's computer, and its network refused Bilibili's caption hosts (aisubtitle.hdslb.com and i0.hdslb.com), so the words came from the signed-in page. The page's own request to `https://api.bilibili.com/x/player/wbi/v2?aid=<aid>&cid=<cid>` (both are in `window.__INITIAL_STATE__`) lists the caption tracks under `data.subtitle.subtitles`; a track that the uploader uploaded is better than an AI track such as `ai-zh`. The page's own `fetch` of the track's `subtitle_url` returned it, and the script joined it into lines with timestamps and kept them in a page variable. The browser tool cuts a long result, so the text was read back in slices of about 1,500 characters.

## Douyin

**Failed, 2026-12-02.** The user's Windows computer, not signed in. yt-dlp, which `video-to-text` uses, asked for fresh cookies and read nothing. An earlier try from a cloud session, on 2026-12-01, got 403. Look for the same item on Bilibili.

**Failed on every way to the audio, 2026-12-02.** One video (6:54, a finance explainer with its words burned into the picture). Without cookies, the share page `iesdouyin.com/share/video/<id>/` loaded but held no data about the video. yt-dlp could not read the cookies of Chrome or Edge on Windows (DPAPI error). In the user's Chrome on a Mac the page played, the video element was a `blob:`, and the browser tool refused to return the addresses of its media ("Cookie/query string data"). Searches for the title found no copy on Bilibili and one on YouTube from another account, of the same length, but its audio was silent.

**Worked, same video, 2026-12-02.** The words were only in the picture. Another session read them from the page in the user's Chrome: about 200 captures of the subtitle strip, one every 2 seconds. The result was complete, and it cost many times what a transcript costs. `frames.py` also read the silent YouTube copy, and the subtitles were readable at 480 pixels wide.

## Xiaohongshu (rednote)

**Failed, 2026-12-26.** In the user's Chrome, on a Mac and on a Windows computer, a search on `xiaohongshu.com` showed a sign-in window in place of the results. On the Windows computer the user was signed in, but on `rednote.com`: `xiaohongshu.com/explore` redirected there, and the search page did not.

**Worked, 2026-12-26.** The user's Chrome on Windows, signed in on `rednote.com`, with three image posts opened from the search page `https://www.rednote.com/search_result?keyword=<words>`. The page holds the open post as data: `window.__INITIAL_STATE__.note.noteDetailMap`, unwrapped with `_rawValue`, under the id that ends the address. `note` has the title, the text (`desc`), the dates and `imageList`; `comments.list` has the comments with their replies. A script that returned only these gave about 3,200 characters for the three posts. The full page tree was about 30,000 to 38,000 characters for each post (one was read, two were estimated), because it also holds the search results behind the post. It was not faster, because loading the page takes most of the time.

- The browser tool's page text worked on the search page. On an open post it returned a single comment, without the post itself, three times out of three.
- The browser tool cuts a string at 1,000 characters, so the script returned a list of short strings.
- The data does not hold what the pictures show. In two of the three posts, the daily meter readings and the month's total were only in a picture. A screenshot of the open post showed the first picture well enough to read; the arrow on it leads to the others.
- Only the first ten comments or fewer were loaded, each with one reply, of up to 192. The rest needs scrolling, which was not tried.
