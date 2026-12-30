# The agent patterns playbook

[![License: MIT](https://img.shields.io/github/license/seyhunak/agent-patterns-playbook?color=0B5563)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/seyhunak/agent-patterns-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/agent-patterns-playbook/stargazers)
[![GitHub forks](https://img.shields.io/github/forks/seyhunak/agent-patterns-playbook?color=0B5563&logo=github)](https://github.com/seyhunak/agent-patterns-playbook/forks)
[![Open issues](https://img.shields.io/github/issues/seyhunak/agent-patterns-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/agent-patterns-playbook/issues)
[![Last commit](https://img.shields.io/github/last-commit/seyhunak/agent-patterns-playbook?logo=github&color=0B5563)](https://github.com/seyhunak/agent-patterns-playbook/commits/main)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-0B5563)](CONTRIBUTING.md)

[![Built with Claude Code](https://img.shields.io/badge/Built_with-Claude_Code-D97757?logo=claude&logoColor=white)](https://claude.com/claude-code)
[![Co-authored by Claude Opus 5.6](https://img.shields.io/badge/Co--authored_by-Claude_Opus_5.6-D97757?logo=anthropic&logoColor=white)](https://github.com/seyhunak/agent-patterns-playbook/commits/main)

Nine ways to arrange AI models, code and people. Each pattern gets a diagram, pseudocode, evidence and the ways it fails. It comes as a 21-page PDF, a 20-slide deck you can edit and present, an 80-second GIF of the slides and a small program that compares designs before you build them.

**[Read the playbook (PDF)](Agent-patterns-playbook.pdf)** · **[Download the slide deck (PPTX)](https://github.com/seyhunak/agent-patterns-playbook/raw/main/Agent-patterns-playbook.pptx)** · **[Open the animated version (GIF)](Agent-patterns-playbook.gif)** · **[Read the blog post](https://seyhunakyurek.com/blog/agent-patterns-playbook)**

![Animated preview of all 20 slides, from the question of who decides the next step through the nine patterns, a worked example and a six-week plan](Agent-patterns-playbook.gif)

## The idea

Five steps, each right 95% of the time, give you a job that works only 77% of the time. So the shape of an AI system matters as much as the model in it. One question sorts all nine patterns: **who decides the next step, code or the model?**

| What the model decides | Patterns | What you give up |
|---|---|---|
| **Nothing about the path** | One call, chain, side by side | Very little. You can test each step alone |
| **One turn** | Router | You must test the choice as well |
| **When it is good enough** | Draft and test, with a real test | A fixed cost, unless you limit the tries |
| **Every step** | Tool loop, plan first | A known path. Two runs can differ |
| **Who does what** | Manager and workers, handover | A clear owner, unless you store it in code |

Move down only when the work forces you to.

## The nine patterns

| | Question | Best for | How it usually fails |
|---|---|---|---|
| **1. One call** | Can one call do it? | Drafts, labels, summaries | Too much in one request |
| **2. Fixed chain** | Do you know the path? | Casework with a fixed order | Errors that multiply |
| **3. Router** | Do you know the path? | Mixed inboxes | A wrong turn, unnoticed |
| **4. Side by side** | Do you know the path? | Separate checks, short answers | Shared mistakes |
| **5. Draft and test** | Can something test the answer? | Code, queries, structured text | A test that proves little |
| **6. Tool loop** | Is the path unknown? | Research, debugging | Wandering |
| **7. Plan first** | Is the path unknown? | Migrations, large changes | Plans nobody checks |
| **8. Manager and workers** | Is the path unknown? | Wide research | Work that does not split |
| **9. Handover** | Is the path unknown? | Service desks | Lost details |

## Try the example

One job, seven designs. Each step is right 95% of the time, and one call for everything 80%. Which design leaves the fewest unnoticed errors?

```bash
git clone https://github.com/seyhunak/agent-patterns-playbook
cd agent-patterns-playbook
python3 src/example/compare_patterns.py
```

It runs offline, calls no model and needs only Python 3.9 or later. Output:

```text
Per 1,000 cases

Design                          Right  Wrong, unnoticed  To a person   Calls    Cost  Seconds each
One call                          800               200            0   1,000     $37            15
Fixed chain                       774               226            0   5,000     $57            30
Chain, three votes per step       865               135            0  15,000    $171            30
Chain, code checks each step      847                65           88   5,295     $60            32
Tool loop                         735               265            0   7,000    $242            40
Manager and workers               698               302            0   7,000    $121            30
Manager and workers, checked      792                86          121   7,413    $128            32
```

To see where each design goes wrong, add `--steps`.

To compare your own designs, write down what you know or guess about each step:

```json
{"prices": {"in": 2, "out": 10},
 "same": 0.5,
 "designs": [{"name": "My chain", "steps": [
   {"name": "Read", "right": 0.95, "in": 2500, "out": 400, "seconds": 6},
   {"name": "Decide", "right": 0.9, "catch": 0.8, "alarm": 0.02, "retries": 1, "votes": 3}]}]}
```

```bash
python3 src/example/compare_patterns.py --data my.json
```

`prices` are dollars per million tokens. `same` is how often a second try or vote repeats the mistake. For each step, `right` is how often it is right, `catch` the share of errors a check notices, `alarm` the share of good results it stops by mistake, `votes` an odd number of answers, and `group` a label for steps that run at the same time.

**The numbers are invented, and the result follows from them.** With workers that are right 99% of the time, the manager would beat the plain chain. The program assumes that one wrong step spoils the case and that steps fail independently. Use it to compare designs, not to promise a result.

## What's inside

| Topic | PDF page | Slide |
|---|---|---|
| Five rules | 2 | – |
| Who decides the next step? | 3 | 2 |
| Find your pattern | 4 | 3–4 |
| The nine patterns | 5–13 | 5–13 |
| All nine compared | 14 | 14 |
| One agent or several? | 15 | 15 |
| Put patterns together | 16 | – |
| The arithmetic of steps | 17 | 16 |
| Compare designs before you build | 18 | 17 |
| Climb one step at a time | 19 | 18 |
| Printable checklist | 20 | – |
| Sources | 21 | 20 |

The deck has speaker notes on every slide. Its tables and diagrams are native objects, and its colors come from the theme, so you can rebrand it in PowerPoint.

## Sources

| Source | Used for |
|---|---|
| [LLMs Get Lost In Multi-Turn Conversation, 2025](https://arxiv.org/abs/2505.06120) | Giving everything at once |
| [Agentless, 2024](https://arxiv.org/abs/2407.01489) | Fixed steps against a free agent |
| [RouteLLM, 2024](https://arxiv.org/abs/2406.18665) | What routing saves |
| [Large Language Models Cannot Self-Correct Reasoning Yet, 2024](https://arxiv.org/abs/2310.01798) | Voting, debate and self-review |
| [RAG-MCP, 2025](https://arxiv.org/abs/2505.03275) | Choosing from a long list of tools |
| [τ-bench, 2024](https://arxiv.org/abs/2406.12045) | How often repeat runs succeed |
| [LLMs Can't Plan, But Can Help Planning, 2024](https://arxiv.org/abs/2402.01817) | Why plans need a check |
| [Towards a Science of Scaling Agent Systems, 2025](https://arxiv.org/abs/2512.08296) | One agent against several |
| [Why Do Multi-Agent LLM Systems Fail?, 2025](https://arxiv.org/abs/2503.13657) | Failures between agents |
| [How we built our multi-agent research system, Anthropic, 2025](https://www.anthropic.com/engineering/multi-agent-research-system) | A vendor's own gain and token use |
| [Building effective AI agents, Anthropic, 2024](https://www.anthropic.com/engineering/building-effective-agents) | Common names of patterns |

Several are preprints, some authors tested their own method, and two sources come from a company that sells AI models. Most tests used models from 2023 to 2025, so trust the direction more than the size. For each one, the abstract or the passage with the quoted figures was checked, not every page.

Most of the patterns are common knowledge. The choice of nine, the rules, the plan and the checklists are this playbook's recommendations, not findings from these sources. The pseudocode is illustrative and has not been run. The example has been run and tested.

### Not affiliated

This is an independent project. It is not affiliated with, sponsored by or endorsed by any organization or project named here. Names and trademarks belong to their owners.

## Build it yourself

You need Node.js 18 or later and Python 3.9 or later. The PDF build downloads fonts from Google Fonts, so it needs a network connection.

```bash
npm install
npx playwright install chromium
npm test
npm run build
```

`npm run build` makes the PDF and the deck. To make one, use `npm run pdf` or `npm run deck`.

The GIF is made separately from the finished deck. It needs [Poppler](https://poppler.freedesktop.org/) and [ffmpeg](https://ffmpeg.org/). Export the deck to PDF from Keynote, PowerPoint or another app, then run:

```bash
npm run gif -- slides.pdf
```

On a Mac, `npm run gif` without a file tries to export through Keynote for you.

Edit the sources, not the finished files:

```text
src/content/patterns.json  The nine patterns, shared by the PDF and the deck
src/playbook/build.py      The other PDF pages, diagrams and styles
src/deck/build.js          The other slides, charts and speaker notes
src/deck/gif.js            GIF export from the finished deck
src/example/               The worked example, its data and its tests
```

## Contributing

Corrections, better evidence and lessons from real systems are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

See also the companion playbooks on [document extraction](https://github.com/seyhunak/document-extraction-playbook), [going live](https://github.com/seyhunak/go-live-playbook), [human in the loop](https://github.com/seyhunak/human-in-the-loop-playbook), [AI evals](https://github.com/seyhunak/ai-evals-playbook), [RAG architectures](https://github.com/seyhunak/rag-architectures-playbook), [agent security](https://github.com/seyhunak/agent-security-playbook), [AI cost](https://github.com/seyhunak/ai-cost-playbook), [MCP implementation](https://github.com/seyhunak/mcp-implementation-playbook) and [AI-native software delivery](https://github.com/seyhunak/ai-native-sdlc-playbook).

## License

[MIT](LICENSE). You can use, adapt and share the playbook and its source, including commercially, if you keep the copyright notice. Cited figures belong to their publishers.
