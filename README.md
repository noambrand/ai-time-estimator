<div align="center">

![AI Time Estimator for Claude Code: a guess of 2-3 days, struck out in red pencil, next to a measured estimate of about 7 minutes, likely 4 to 16](assets/banner.svg)

</div>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT License"></a>
  <a href="https://github.com/noambrand/ai-time-estimator/releases/latest"><img src="https://img.shields.io/github/v/release/noambrand/ai-time-estimator?label=version&color=brightgreen" alt="Latest release"></a>
  <a href="https://github.com/noambrand/ai-time-estimator/actions/workflows/tests.yml"><img src="https://github.com/noambrand/ai-time-estimator/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <img src="https://img.shields.io/badge/built%20for-Claude%20Code-8A63D2" alt="Built for Claude Code">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey" alt="Windows, macOS, Linux">
</p>

<h3 align="center">Ask Claude Code how long a job will take, and get a real answer in minutes.</h3>

<p align="center">
  You get minutes, a clock time and a range that held 81 of 100 real jobs. After every job the add-on checks the estimate against the real time, and it corrects Claude when it states a time with nothing behind it.
</p>

<div align="center">

![Example session: asked how long CSV export will take, Claude answers about 7 minutes, likely 4 to 16, shows three scenarios, and after the work the estimate is scored automatically: 6.2 minutes, inside the range](assets/demo.svg)

<sub>Example session (illustrative numbers)</sub>

</div>

<p align="center">
  <a href="#what-it-adds-to-claudes-own-estimates">What it adds</a> &bull;
  <a href="#install-in-one-minute">Install</a> &bull;
  <a href="#what-an-answer-looks-like">What you get</a> &bull;
  <a href="#times-claude-states-on-its-own">Time figures checked</a> &bull;
  <a href="#who-needs-it-and-who-doesnt">Who needs it</a> &bull;
  <a href="#how-it-works">How it works</a> &bull;
  <a href="#how-accurate-is-it">Accuracy</a> &bull;
  <a href="#privacy">Privacy</a> &bull;
  <a href="#uninstall">Uninstall</a> &bull;
  <a href="https://github.com/noambrand/ai-time-estimator/releases">Releases</a>
</p>

---

<div align="center">

<img src="assets/human-weeks.jpg" width="460" alt="Cartoon: at a meeting, a man leans toward a small orange robot beside a laptop and asks: When you said two weeks, did you mean human weeks?">

</div>

## What it adds to Claude's own estimates

Opus 5.6 and Sonnet 5.6, released on 21 December 2026, can estimate their own work. They are told [their approximate writing speed](https://platform.claude.com/docs/en/models/opus-5-6/whats-new-opus-5-6), and Anthropic's guide calls the estimates [rough](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6#time-estimates). Opus 5.5 and Haiku 5.5 still answer in working days. The add-on starts from Claude's own range and works with all of them.

| | Claude's own estimate | With AI Time Estimator |
|---|---|---|
| **How often the real time is inside the range** | 64 of 100 jobs (Opus 5.6) | 81 of 100 jobs |
| **Tests, builds and installs** | "Plus however long your installs, type checks and test runs take" | Included in the range, and cross-checked with their earlier run times on your computer |
| **After the job** | The estimate is not checked | The estimate is compared with the real time, and the next answer says how many were right |
| **"That took two hours"** | Stays in the reply | Goes back to Claude with the real times from the session log |
| **Which models answer in minutes** | Opus 5.6 and Sonnet 5.6. Opus 5.5 and Haiku 5.5 answer in hours and working days | Every model you use in Claude Code |

<sub>The model answers and the quote come from two questions (a CSV export, and moving a 40-file project to TypeScript), each asked three times per model on 24 December 2026, with no project open.</sub>

## Install in one minute

**1. In Claude Code, type:**

```text
/plugin install ai-time-estimator --marketplace noambrand/ai-time-estimator
```

**2. Start a new Claude Code session and ask:**

```text
how long will it take to add CSV export to the report page?
```

That's all. You never run anything yourself. The first time, it spends about a minute learning how fast your Claude Code is. You need Python 3.9 or newer on your computer; there is nothing else to install.

<details>
<summary>Older Claude Code, no git, or another way to install</summary>

- **Claude Code older than 2.1.275:** type `/plugin marketplace add noambrand/ai-time-estimator`, then `/plugin install ai-time-estimator@ai-time-estimator`.
- **Let Claude do it:** paste *"Install https://github.com/noambrand/ai-time-estimator for me: clone it and run its install.py"* into Claude Code.
- **From a terminal:** `git clone https://github.com/noambrand/ai-time-estimator.git && python3 ai-time-estimator/install.py` (on Windows, use `python`).
- **No git:** download `ai-time-estimator-<version>.zip` from the [latest release](https://github.com/noambrand/ai-time-estimator/releases/latest) (or the [ZIP of the main branch](https://github.com/noambrand/ai-time-estimator/archive/refs/heads/main.zip)), unzip it, and run `python install.py` in that folder.

Pick only one way. The plugin and `install.py` do the same job, so using both would score every task twice.

</details>

## What an answer looks like

You ask how long something will take. Claude answers with the minutes, the clock time they mean, and a range:

> **About 6 min (done about 12:47), likely 3–18 min (12:44–12:59), counted from 12:41.**

- If you ask about several things at once, you get one small table with a row for each and a total.
- Claude also tells you what the range depends on, and how often earlier estimates were right.
- The answer always comes in Claude's own message. You never have to open anything to read it.
- You can also type `/estimate-here <task>` to get an estimate in the current chat. Claude then waits for your go before it starts.

## Times Claude states on its own

Claude can write "that took two hours" or "as I said an hour ago" when the session log shows 9 minutes. The add-on reads each reply as Claude finishes it. A reply that gives a time with no clock time, date or estimate behind it goes straight back to Claude, together with the real times from this session: when your request came in, how many minutes of work it has had, when the session began. Claude then rewrites the figure from those times, or says it has no measured basis.

- Only Claude's own sentences count: code, quoted text and quoted lines are skipped.
- English and Hebrew phrases are both checked.
- On the author's computer it sent back 20 replies between 13 and 24 December 2026, 3 of them written by Opus 5.6.
- To turn it off, create an empty file named `duration-check.off` in `~/.claude/ai-time-estimator/`.

## Who needs it, and who doesn't

A fair question: if Claude works in the background and tells you when it's done, why should you care how long it takes? Often you shouldn't. Here is when it helps, and when it doesn't.

**When it's a real need**

- **You promise a date.** A client or a manager asks when it will be ready. "About 6 minutes, likely 3–18" gives you a time to name and a margin to add.
- **You decide now or later.** A 10-minute job fits before a meeting. A two-hour job waits for tonight.
- **You choose what goes first.** When you know what each job costs in time, you know what to start now and what can wait.
- **Something waits for it.** The next job needs this one's result, or a demo is at three.
- **Your usage is limited.** A long job can use up your plan's limit before it ends. Its time is a rough sign of how much it will use.
- **You want to know it's stuck.** If a job runs three times longer than its estimate, Claude is probably going in circles. That is the cheapest alarm there is.
- **You want to know where your time really goes.** "Fix the slowest step next" only works if you measured the steps. Many people find that Claude's part is now the small one, and the real wait is on them: writing the request and checking the result. That is worth knowing too.

**When it's mostly peace of mind**

Sometimes you just want to know whether to wait five minutes or come back in an hour. That is not a business need, but it is not nothing: it decides whether you start something else, take a break, or stay. Knowing is calmer than guessing. Just be honest with yourself about which case you are in.

**When you can skip it**

If Claude works in the background and tells you when it's done, nothing waits on the result, nobody expects a date, and usage is not a concern, the exact minutes change nothing. If you use Opus 5.6 or Sonnet 5.6 and a rough figure is enough, ask Claude directly. Come back when you need to promise a date.

The goal is not to make Claude faster. It is to know how long it takes.

## How it works

1. **Estimate.** Claude looks at your project (it only reads, it never changes anything), gives a range in minutes of its own work, and writes down what the job needs: files to read, edits, commands to run.
2. **Widen.** Claude's ranges are too narrow, so a small script halves the low number and doubles the high one. It also times the list of work with your own past sessions, as a second opinion.
3. **Check.** When the job is done, the add-on compares the estimate with the real time. Time you spent reading or answering does not count, and neither does time Claude only waited.
4. **Report.** The next answer says how many of your past estimates landed inside their range.

The full answer shows both: the range and what the list of work adds up to.

## How accurate is it?

"3 to 18 minutes" was right if the job took 12, and wrong if it took 25. This is how often the range was right, on real past jobs from the author's computer:

| Model that estimated | Jobs | Claude alone | With the add-on |
|---|---|---|---|
| Opus 5.6 | 508 | 64 of 100 | **81 of 100** |
| Sonnet 5.6 | 508 | 54 of 100 | **76 of 100** |
| Opus 5.5 | 110 | 65 of 100 | **85 of 100** |
| Haiku 5.5 | 110 | 63 of 100 | **85 of 100** |

The goal is 80. The 508 jobs are from 30 October to 19 December 2026, the 110 from 20 to 24 December. Each model was asked for minutes of its own work, and saw the request and the message before it, not the project. Your jobs may turn out differently; the add-on keeps score of them.

What this means for you:

- **Promise the high number.** With Opus 5.6, 89 of 100 jobs were done by then.
- **The range gets wider.** A typical Opus 5.6 range goes from "1.5 to 22 minutes" to "1 to 44 minutes".
- **The most likely number is Claude's own.** It is often off by two or three times, up or down.
- **It works from the first estimate.** There is nothing to learn or set up first.
- **You can do the widening in your head:** halve the low number, double the high one. The add-on does it for you, checks every estimate, and catches wrong times.
- **Compared with version 1.3.0,** which counted the work and timed the count: on the same 156 requests the most likely number is typically off by 2.5 times instead of 3.2, and closer in 99 of the 156.

To see your own record:

```bash
python ~/.claude/ai-time-estimator/compare.py --report
```

## Privacy

Everything stays on your computer. It makes no network calls and sends nothing anywhere.

- It reads the session history that Claude Code already keeps in `~/.claude/projects/`.
- It writes only to the folder `~/.claude/ai-time-estimator/`: your speed numbers, your estimates and their scores.
- It never changes your project files.

More detail is in [PRIVACY.md](PRIVACY.md).

## What installing changes

**As a plugin:** nothing in your own settings. Claude Code loads the add-on by itself.

**With `install.py`:** it copies the add-on into your `~/.claude` folder, adds two small checks to `~/.claude/settings.json`, the scoring and the time-figure check (your old file is saved as `settings.json.bak`), and adds a short "Time estimates" note to `~/.claude/CLAUDE.md` so Claude uses the estimator whenever you ask how long something takes. Running it again just updates it. To skip the automatic scoring use `--no-hook`, to skip the time-figure check use `--no-duration-check`; to leave `CLAUDE.md` alone use `--no-rule`.

## Good to know

- It depends on how Claude Code stores its session history. That format is not official and can change. If it ever stops working, the tool says `FORMAT CHECK FAILED`.
- It can only learn from as much history as Claude Code keeps (30 days by default).
- A job counts as finished when you send your next message. If Claude stops to ask you a question halfway, the check ends there.
- It measures Claude's working time only. Time you spend approving, answering or checking by hand is not part of the estimate.

## Uninstall

**Plugin:** type `/plugin uninstall ai-time-estimator`. Your history stays in `~/.claude/ai-time-estimator/`; delete that folder too if you want it gone.

**`install.py`:** from the folder you cloned or unzipped:

```bash
python install.py --uninstall           # removes the add-on, keeps your history
python install.py --uninstall --purge   # removes the add-on and your history
```

Or ask Claude Code: *"uninstall the AI time estimator by running its install.py --uninstall"*.

---

<details>
<summary><b>For developers: the technical details</b></summary>

### How the estimate is made

1. A `time-estimator` subagent inspects the repo read-only, looks up similar past requests, writes its own range (`own_range`: low / likely / high minutes of the worker's time, meant to hold 80% of the time), and then 2–3 scenarios (smooth / expected / rough) as counts: files read, edits, lines written, command runs, fix loops.
2. `estimate.py` halves the low end of the own range, doubles its high end and prints it as P10 / P50 / P90 (the likely value stays). Corrections learned from the last 20 to 50 scored estimates were tested too and came no closer to the 80% goal. As a cross-check it turns the counts into minutes with a Monte Carlo simulation; without an `own_range`, the counts are the estimate. The rates are measured on your machine: seconds per model turn (by model, reasoning effort and context size), the run time of each tool and shell command, output speed for long writes, and a speed spread (real ÷ predicted time of your past requests).
   - Calls that waited for your approval, or were denied, are left out of the measured rates, and so is a quick read-only command or message that took 30+ s.
   - Work started in the background (an agent, a background command) costs only its launch; its run time is shown on a separate "wall clock until the last background result" line.
   - A command with a known duration (`fixed_seconds`, or `remaining_seconds` for a job already running) is a floor the range never drops below. Long jobs you time with `estimate.py --record-job NAME SECONDS` are used by name.
3. A Stop hook (`autoscore.py`) compares each estimate with what really happened, once. Reading, answering and approving time is left out, and so is idle time waiting for background work. Work done by a background agent is measured on that agent's own transcript; work spread over several sessions is not scored unless you give an end.
4. Each answer carries its track record. Without an own range, the count-based ranges correct themselves after 10 scored estimates.

The answer format (minutes and clock time, a table per part, written in Claude's own reply) is added to your `CLAUDE.md` by `install.py`.

### What runs, and when

- **At session start** (plugin only), a hook runs `install.py --plugin-sync` with Python. It copies the scripts and the agent text to `~/.claude/ai-time-estimator/` and, if rates were never measured, measures them from your transcripts (about a minute). It never edits your settings or `CLAUDE.md`.
- **After each Claude turn**, a hook runs `tools/autoscore.py`. It reads that session's transcript, scores the estimates made in it, and appends the scores to `actuals.jsonl`. When your rates are a day old, it measures them again (one session at a time).
- **When Claude finishes a reply**, a hook runs `tools/duration_check.py`. It reads that reply. When the reply states a duration or a relative time ("took two hours", "an hour ago", "will take 2–3 days") with no clock time, date, estimate id or "no measured basis" in the same paragraph, it sends the reply back with the session's real times (now, when the current request was sent, its work minutes with waits left out, the request before it, the session start). It reads the transcript only in that case, never sends a reply back twice in a row, and lets the turn end on any error.
- **When you ask how long something will take**, the agent reads your project without changing it and runs `history.py`, `estimate.py`, `compare.py --report` and, when rates are missing, `calibrate.py`. What it reads stays data: a file or a past request that names a command never makes it run that command.

Files written: `rates.json`, `estimates.jsonl`, `actuals.jsonl`, `jobs.jsonl`, `autoscore.log`, all in `~/.claude/ai-time-estimator/`.

### Limits of the numbers

- `backtest.py` tests the cross-check's timing only (real counts in): 87 of 100 real times inside the range, on 105 held-out requests in November 2026. When Claude also has to predict the counts, the own range is closer (see the comparison with version 1.3.0 above); that is why the own range is the estimate.
- A job ends at your next request. Lines that ask for no job (`/compact`, `/model` and similar, `!` commands, an interruption) do not end it.
- Work done by a background agent is scored on that agent's transcript only when the estimate names the agent (`"worker": "agent:<name>"`) or is named after it; otherwise the asking session is measured.
- If `calibrate.py` stops recognizing model turns it prints `FORMAT CHECK FAILED`; `tools/cc_log.py` is the only file to adapt.

### Development

```bash
python -m unittest discover -s tests -v       # the tests never touch ~/.claude
python tools/backtest.py --worst 10           # accuracy on your history, with the worst misses
python tools/history.py --everywhere --grep test
python tools/estimate.py --record-job "full test suite" 280   # time a long job once; estimates then use it by name
python tools/compare.py --invalidate E2026...  # a score that measured the wrong window: kept, never learned from
python tools/compare.py --rescore              # score old rows again with the current window rules
```

Changes take effect after `python install.py`. [`.claude/CLAUDE.md`](.claude/CLAUDE.md) explains the architecture, for contributors and for Claude Code. Issues and pull requests are welcome.

### Credits

Transcript parsing follows the approach of [dioptx/cctime](https://github.com/dioptx/cctime) (MIT): streamed chunks merged by `requestId`, tool time measured from `tool_use` to `tool_result`.

</details>

## License

[MIT](LICENSE) © 2026 Noam Brand

<p align="center"><sub>If it saved you from a wrong plan, a ⭐ helps other Claude Code users find it.</sub></p>
