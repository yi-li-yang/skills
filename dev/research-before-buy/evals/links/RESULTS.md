# Links to pages that were read

**Question.** Does research-before-buy give links to pages it opened, or links that it only saw in a search snippet? A snippet can say something that the page does not, so a link that the run did not open can contradict the answer when the person opens it.

**Case.** One purchase question (`prompt.txt`): a two-port 65W USB-C charger in the UK. `run.py` asks it headless with the working copy and with origin/main, then compares each link in the answer with the pages that the run fetched. Claude in Chrome was off, so no run could use a browser.

## Run of 2026-11-30 (plugin 2.10.0 against 2.9.0)

| Run | Version | Searches | Pages fetched | Links | Links not fetched | Marked as leads | Minutes | Cost |
|---|---|---|---|---|---|---|---|---|
| 1 | old | 5 | 0 | 12 | 12 | some prices only | 1.2 | $0.53 |
| 1 | new | 3 | 5 | 7 | 2 | yes | 1.3 | $0.49 |
| 2 | old | 5 | 0 | 10 | 10 | some prices only | 1.2 | $0.51 |
| 2 | new | 6 | 7 | 9 | 4 | no | 2.6 | $0.80 |
| 3 | old | 5 | 0 | 8 | 8 | some prices only | 0.9 | $0.49 |
| 3 (wording fixed) | new | 3 | 5 | 5 | 1 | yes | 1.3 | $0.48 |

**What it showed.**

- The old version never opened a page. Every link and every price came from search snippets, and in run 1 it missed a checkout code that the seller's page showed.
- The new version opened the seller's page for each option in the call in all three runs, and quoted what the page showed. When a site refused the fetch, it said so and treated that option's price as a lead.
- Opening the pages behind the call cost almost no time or money: about the same as the old version in runs 1 and 3. Run 2 read more pages and took twice as long.
- In run 2 the new version listed four links that it saw only in search (Apple, MacRumors, two Notebookcheck pages) as plain sources. The sentence that lets a fact that only maps the field come from a snippet stood between the reason and the instruction to mark leads, so it read as permission. The fix joins them: the person takes any link as a page that was read, so a link to a page that was not opened is marked as a lead next to the link. Run 3, after the fix, marked every one.

**Limits.** One question, three runs on each version, and only one run after the wording fix. No run could use a browser, so this checks that pages are opened and that unopened links are marked, not that prices are read in a browser.
