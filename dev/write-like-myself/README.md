# write-like-myself

This skill helps AI agents write text that I would sign as my own. The aim is that no reader suspects a machine wrote it. It applies to any text that a person reads, from a paper or a grant proposal to a web page or an email. It does not apply to code, data or configuration.

## How it works

Machine text is not caught by its mistakes. Its grammar, content and words are right. It is caught by ear, because the sentences are arranged for effect and no person talks like that. The arrangements change from one model to the next, so the skill holds no list of them. It tells the agent to keep its precision in the words, to write what a good native writer in the genre would put on the page after explaining the matter to the reader face to face, and to have the draft read by a reader who did not write it.

The standard is a good native writer in the genre, not my own sentences. I want text that is better than mine and that no reader takes for a machine's. The skill is judged by reading, not by a count, because a text that is tuned to a count starts to sound like one.

Version 2.19.0 changed the skill after I read a research plan that 2.18.0 wrote. It put an exception before the subject, left short sentences without a link to the one before, and invented a fact about my work. These are not separate faults. The model writes to produce the look of good writing, dense, specific, crisp and credible, when those qualities should be the result of making one reader understand. 2.18.0 made this worse, because it asked for precision and warned against length, and it described the fault only as sentences built for effect, which packed sentences do not feel like to a model. The skill now names that cause, keeps precision in the choice of words, and lets a face-to-face explanation to the reader decide the order and the links, with the genre deciding the sound. A Fable 5.2 agent wrote this version and a second one reviewed it blind.

Until version 2.18.0 the skill explained what good writing asks of a writer, from Lindsay, Schimel, Strunk and ASD-STE100. A capable model already writes by those principles, and the text still sounded like a machine.

## Install

In a terminal, run this command.

```sh
claude plugin install write-like-myself --marketplace yi-li-yang/write-like-myself
```

Inside a Claude Code session, run these two commands instead.

```text
/plugin marketplace add yi-li-yang/write-like-myself
/plugin install write-like-myself@write-like-myself
```

For another agent, give it the file [SKILL.md](../../plugins/yili-skills/skills/write-like-myself/SKILL.md) as instructions.

## Testing

This test was of the earlier version. I tested the skill on eight writing tasks, two each from papers, letters, web text and everyday email. Each task was written twice, once with the skill and once with the writing rules my agents followed before. I read the sixteen texts unlabelled and in a shuffled order, and I would use all sixteen without changes. I then compared the two texts for each task side by side. I preferred the skill's text in three pairs and the old rules' text in four, and I could not choose in one. The agent chose to read the skill in all eight runs where it was installed.

The tools folder holds the scripts for these tests and a guard that keeps private material out of this repository. The scripts read texts that stay on my computer, so they will not run elsewhere.

## Licence

MIT. See [LICENSE](LICENSE).
