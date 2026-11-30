# Invest with reasons

An investing mentor that stays. It answers one question: how do I invest: does what I hold still match my reasons, and what do my reasons point to that I do not hold?

## The mechanism

I buy the index by default, because it beats most professionals. For everything else I own or want, a notebook says what kind of holding it is, why I hold it, and what would show I am wrong. I write that before I buy; if I cannot write it in my own words, I do not understand the thing. Claude reads the notebook next to what I really hold and what is happening in the world. It looks first for anything I could not recover from. Then it tells me three kinds of thing: a reason that stopped being true, something I hold with no reason, and something I want whose price has become good. Once a year it writes me a letter: what I thought, what happened, what I learned. I decide.

That is the whole system: a notebook and a way to read it. Nothing is installed, and there is no code.

One comparison, of written reasons against facts, gives everything:

- a holding with no live reason is drift;
- a reason with no holding is an opportunity;
- a reason set against the index over years is the score.

## Why it is built this way

Three things change at different speeds, so they are kept in three places.

| Layer | Changes over | Where it lives |
| --- | --- | --- |
| The method | years | this skill |
| Beliefs and reasons | months | the person's notebook, each row with a date |
| Facts | hours | read live |

So the skill holds no belief, no number and no holding. A belief such as "this technology will change the world" is a row in the notebook, where it has a date and can be checked.

The design also rests on one piece of evidence: most professional investors lose to the index after costs. So the index is the default and the measure, effort goes only where it pays, and the skill does not assume that the person has an edge or that they have none. The score finds out.

## The parts

- **`SKILL.md`**: the mechanism, the three questions (is it good, is the price good and why would I know better, is it right for me), the chain from a belief to a holding, what to look for first, when research goes deep, and how the voices of the field are used.
- **`references/the-game.md`**: why the default wins, where effort pays, and what the record says about copying other investors.
- **`references/business.md`**, **`references/price.md`**, **`references/fit.md`**: one for each question. Each says what professionals agree on and where they disagree, and names the people on each side with their way of thinking and their blind spot.

Each claim and each quotation in the reference files was read on its source page before it went in, and the source and its date are beside it. A quotation that no source showed was left out.

## The notebook

The notebook is the person's own, and private. A sheet is enough. One row for each note; rows are added and never changed.

| Column | Example (made up) |
| --- | --- |
| Date | 2026-03-02 |
| About | Example Robotics |
| Kind of holding | a conviction |
| Tickers | EXRB |
| The reason, in my words | It makes the arms that most new warehouses buy, and the software ties customers in. It must keep its share as cheaper makers arrive. I am wrong if two large customers leave, or if its margin falls for a year. |
| Where the idea came from | a trade show, then its annual report |
| Look again | after the next results |
| Research | a link to the research document |

A row for a thing that is not held is a candidate, and its reason says what price would be good and why. Cash has a row: its job and what it waits for. The index has a row: the default and the measure. A lesson is a row.

Each row links one research document with a fixed shape: the five links of the chain, and for each link what is known, the evidence with its source and date, how sure, what would change it, and what is unknown. That shape is what makes missing or old research visible, and a link in doubt on a row that matters is what sends deep research there.

## How it was tested

Runs on 2026-11-30. The inputs and the answers hold private holdings, so they are not in this repository.

- **Routing.** `python dev/routing/run.py` on the six new cases: 6 of 6 passed (about 0.28 USD). A holding question in English and three questions in Chinese (risk, interest rates, a candidate) loaded this skill. A question about how a fund works did not. A choice of account provider loaded the purchase skill and not this one.
- **One whole session.** `python dev/routing/session.py` with a request for a deep look at one large holding, a draft notebook and the holdings, and with the research subagents on a cheaper model: 838 seconds, 7.43 USD. The session loaded this skill from its description and read the four reference files. It sent four researchers who did not share a brief (the business, the price, the case against the written reason, the investors on both sides), and each loaded the three research skills from the questions in its brief. It then sent a fresh checker to read the key figures again on primary filings. The answer started from what could not be repaired, said which parts of the written reason held and which had broken, found that the person's own test of being wrong measured the wrong thing, taught one new measure of price from the measure the person already used, read what the price assumed, said plainly whether the fall was a panic or a repricing, gave both sides of the investors, listed what it had not verified, and did not say buy or sell.
- **What the session did not do.** The answer had no links to the pages behind its facts, and it offered the research document instead of writing it. The skill now has the template `templates/research-document.md`, and says to write the document, to save it or give it below the answer, and to link each fact that could change an answer. That change was not run again.

## What it does not do

It does not forecast markets, rates or elections. It does not promise to beat the index. It fixes no schedule, threshold or form of answer: the agent judges each time. The decision and the trade are the person's.

## Install

This skill ships inside the `yili-skills` plugin. Install the plugin, not the skill alone. The steps for Claude Code and for claude.ai are in the [repository README](../../README.md).
