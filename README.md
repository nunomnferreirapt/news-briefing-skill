# news-briefing-skill

A Claude Code plugin that builds a personal news briefing as one private page for your phone. A topic covered this week stays out unless something real changed, a few essays you choose come back as takeaways, and your taps on the page decide what gets more room next time. Mistral, or any model you can call from the shell, can check what Claude picks and writes. It runs when you ask, or every morning on its own.

## Preview

<p>
<img src="examples/screenshots/front.jpg" width="250" alt="Front page: a lead story with a large photo, two second stories side by side, a big-picture line, then a swipeable row per section">
<img src="examples/screenshots/story.jpg" width="250" alt="An opened story: key number, Claude's So what, a chart, the detail, background and reactions, how the sources differ, and the Read, Like, Skip and Discuss buttons">
<img src="examples/screenshots/reads.jpg" width="250" alt="Worth reading: an essay reduced to three takeaways, a quote, and Mistral's second opinion after both read it blind">
<img src="examples/screenshots/longview.jpg" width="250" alt="The long view: a question, a headline that states the argument, and the analysis">
</p>

The 23 Nov 2026 evening edition at phone width: the front page, an opened story with Claude's "So what" under the summary, an essay from Worth reading, and the long view. Press photos are blurred here; on your own page they show as the outlet published them, with the credit. The edition file is in [`examples/`](examples/2026-11-23.json).

## What it does

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 600, "nodeSpacing": 30, "rankSpacing": 32}}}%%
flowchart TB
    Q(["You: /news-briefing"]):::human
    S(["Your settings: the first run asks, you can edit"]):::human
    N(["Or launchd, every morning"]):::human
    subgraph RUN["One run, 20 to 40 minutes"]
        R0["`**Claude skill:** reads state and last edition's taps`"]:::sys
        SC["Mistral searches the news on its own"]:::sys
        RS["`**Claude skill:** one researcher per section, and the essays`"]:::sys
        MG["`**Claude skill:** merges, holds back repeats`"]:::sys
        SEL["Mistral checks the selection"]:::sys
        LV["`**Claude skill:** long view and essays, two blind readings each`"]:::sys
        DC["Mistral checks the draft against excerpts"]:::sys
        B["build.py and a render check"]:::sys
        R0 --> SC & RS
        SC & RS --> MG --> SEL --> LV --> DC --> B
    end
    Q --> R0
    S --> R0
    N -. "builds only; your next run publishes" .-> R0
    B --> P["One private page: front page, stories, essays, long view"]:::out
    P --> T(["You read, tap more or less like this, ask"]):::human
    T -. "taps feed the next run" .-> R0

    classDef sys fill:#1f3a5f,stroke:#7aa2d8,color:#ffffff
    classDef human fill:#6b4514,stroke:#e0a95a,color:#ffffff
    classDef out fill:#1e4d3a,stroke:#6fcf97,color:#ffffff
    style RUN fill:transparent,stroke:#7f8c9a,stroke-dasharray:4 3
```

<img src="assets/diagram-key.svg" alt="Key: rounded amber, a person decides or acts; navy, a step a system runs; Claude in bold, a step Claude runs; green, what comes out">

1. **Read state.** The settings, your notes, the last edition, and every tap saved on the page since then. On the very first run it asks you who you are, which beats and countries to follow, and whether you have a second model, and writes the settings for you. `tally.py` turns the taps into two tables: what the stories were about (tags) and what kind of story they were (angles).
2. **Research.** One Claude subagent per section searches and reads the pages in parallel, about 25 candidates in all. A fact goes on the page only from a page read in that run; a story known only from a headline or a digest says so. Every story gets a photo from a page that was read, never a generated one.
3. **Mistral, blind.** Mistral searches the news on its own before it sees Claude's list, so its picks are not anchored on Claude's. Stories only Mistral found are checked against a second source.
4. **Merge.** A topic covered in the last seven days is held back unless something significant changed: a deal signed or collapsed, a vote, a ruling, a resignation. Engaged tags get fuller treatment; skipped ones shrink to a one-line brief, but a major story always runs.
5. **Selection and draft checks.** Mistral drops, ranks and flags. Claude follows it where its reason holds and overrules it where it does not, and records both. A flag counts only if it cites a source excerpt. Each story leads with "So what": Claude's position on what it changes and what would prove it wrong, kept apart from the facts below it, with the second model's read right under it when it differs. The second model is told that Claude wrote the draft and checks it for slant; where it agrees, it still gives its strongest objection, and the page shows that and any slant note in its own words. Below come only the facts the summary leaves out, the background, perspectives on a story with sides (one card per actor: who it is, what it wants or how it reads the result, and the source; one card may name a side the coverage leaves out), and how the sources differ: splits on facts and who is not covering it. The build flags any part that repeats the summary.
6. **Worth reading.** One to three new essays from writers you chose, each read whole and boiled down to a few takeaways, a quote checked word for word, and the case where you should open the original. Claude and Mistral each read the essay blind, then compare notes; Mistral's view stays on the page in its own words. A link you paste into the Inbox goes first.
7. **The long view.** One analysis piece per edition. Claude and Mistral each answer the same question blind from the same evidence pack, then reply once. The page shows Claude's argument, a few quotes from the published analysis behind it (each checked word for word, with what the speaker has at stake), Mistral's position in its own words, and one call that could turn out wrong, with a date.
8. **Build and publish.** `build.py` turns the edition file into the page, with the press photos shrunk and stored beside it; `check_render.js` opens every story in a stand-in browser before anything is published to the fixed private link.

**Constraints:** nothing about you is in the skill. Your reader line, sections, writers and second model live in `settings.md` and `sources.md`; what the briefing learns lives in `state/preferences.md`, which you can edit, and your own notes there win over the counts. Only public news text, essay text and the reader line go to the second model; never your taps, questions, preferences or job search. Without a second model, every step runs on Claude alone and the page says so.

## Why this exists

I follow four beats: the world, the Netherlands (where I live), Portugal (where I am from) and AI. A news briefing in a chat window gave me a long list, repeated yesterday's stories, and had no idea what I had actually read. I wanted one page on my phone that reads like a front page and shows where trusted sources disagree. Mistral argues with Claude's choices, and the page learns from what I open, like, skip and ask about.

## Requirements

- Claude Code with plugins, signed in to a claude.ai account that can publish Artifacts. The page uses two Artifact capabilities: saved data (your taps) and Claude chat (the Discuss box under each story).
- Python 3.12 or later and Node.js on the PATH (`python3 --version`, `node --version`). The scripts use the standard library only; Node runs the render check before every publish. On macOS, `sips` shrinks the photos; elsewhere they are kept as served.
- Optional: a second model you can call from the shell. Mistral through its Vibe CLI is the worked example in `settings.md`; Codex, Gemini or a local Ollama model work the same way.
- Optional, for the nightly run: macOS.

## Install

It is a Claude Code plugin, and this repo is its marketplace. In Claude Code:

```
/plugin marketplace add nunomnferreirapt/news-briefing-skill
/plugin install news-briefing@news-briefing-skill
```

On Claude Code 2.1.275 or later, one line does both: `/plugin install news-briefing --marketplace nunomnferreirapt/news-briefing-skill`. From a terminal, the same works as `claude plugin install news-briefing --marketplace nunomnferreirapt/news-briefing-skill`.

The plugin holds the steps, scripts, prompts and page. Your own files live in the folder you run it from, so give the briefing a folder of its own; the page can only be published from files inside the folder Claude Code is working in.

## Usage

```bash
mkdir -p ~/news-briefing && cd ~/news-briefing
claude
```

Then type `/news-briefing` (or `/news-briefing:news-briefing` if another skill already uses that name).

- **First run.** It creates `news-briefing/` in that folder from the plugin's templates, then asks a handful of questions: who you are in one line, your beats, your countries, an optional local scene, whether you are job hunting, which essay writers, and an optional second model. Then it writes `settings.md`, trims `sources.md` to your countries, and makes the first edition. It publishes one private page and writes its link into `news-briefing/state/CURRENT.md`.
- **Every later run** updates the same link. Open it on your phone, tap Read, More like this or Less like this, ask questions under a story, and pick the next long-view question if you want to. The next run reads all of it.
- **Settings** stay yours: edit `news-briefing/settings.md` and `news-briefing/sources.md` at any time. To add or drop an essay writer, edit the Worth reading table in `sources.md`. To have a single piece judged without following its publisher, paste the link under "Inbox" in `sources.md` (or in Discuss): the next edition reads it whole and puts it first if it qualifies.

## Three things to try

1. `/news-briefing` in an empty folder: it asks who you are and what you follow, then makes your first edition.
2. "Run the briefing, and make the long view about the question I picked on the page."
3. "Add a writer to Worth reading" or "less of the polls from now on": the next edition follows it.

## Optional parts

- **A local section.** One scene you follow closely, such as a city's startup scene: funding rounds, offices opening, senior hires, rankings, and events in the next five weeks.
- **Job search.** Fill in `seeking` in `settings.md` and each local story gets a "For your search" note, with only what the sources support. Essays about the job market move to a "Career reading" block, and companies on your watch list are marked. None of it is ever sent to the second model.
- **Worth reading** can be switched off in `settings.md`.

## The nightly run (macOS)

The briefing can build itself every morning, so it is ready when you wake up. The first run offers to set it up; later, ask Claude Code in your briefing folder to "install the nightly run". It runs the plugin's `news-briefing-nightly-install`, which copies one small runner into `news-briefing/nightly/`, writes `~/Library/LaunchAgents/local.news-briefing.<folder>.plist` with your current PATH (launchd starts jobs with almost no PATH), and loads it. The time comes from `nightly:` in `settings.md` (06:00 by default). It prints how to check the job and how to run it now.

What to expect:
- **It builds but does not publish.** A run that launchd starts gets no page tools, so it stops after the render check. The next time you type `/news-briefing`, the night's build is published first and your taps are saved for the next night; `/news-briefing publish` does only that. If you skip a morning, the next night's build replaces it: only the newest is ever published.
- **It is fenced in.** It reads the open web with nobody watching, so on your Mac it may read only your briefing folder and the plugin, and write only in `news-briefing/state/` and `news-briefing/out/`, never your settings or its runner. The scripts it runs are the plugin's own commands, which live outside your folder. Everything else is refused without asking. It never commits or pushes.
- **It skips** until the first run has done the setup, when today's edition already exists, or when another run is still going.
- **It leaves a trace.** The full log is `news-briefing/out/nightly.log`. A night that failed or skipped adds one line to `news-briefing/state/nightly-runs.md`, and your next run tells you about it. Taps from the page reach the night run one edition late.
- **Cost:** a full edition every day, with four research agents, plus the second model's calls if you set one.

To remove it, ask Claude Code to "uninstall the nightly run" (it runs `news-briefing-nightly-uninstall`).

## What it runs, sends and fetches

- **Runs:** the plugin's own commands (`news-briefing-build`, `news-briefing-tally`, `news-briefing-render`, `news-briefing-second`, `news-briefing-setup`, and the nightly installer and uninstaller): Python and shell scripts, plus one Node script for the render check. They need nothing beyond Python and Node themselves and install nothing. `news-briefing-second` runs the second-model command you wrote in `settings.md`, if you set one. There are no hooks and no MCP server.
- **Fetches:** Claude searches the web and reads public news pages and essays. `build.py` opens each story's page and downloads its photo from that page or from the image server it points to. No code is downloaded.
- **Sends:** to Anthropic, the same as any Claude Code session. The page is published as a private Artifact in your own claude.ai account, and it saves there what you do on it: which stories you open and for how long, your Read, More like this and Less like this taps, your Discuss messages, and the long-view question you pick. To a second model, only if you set one: public news text, essay text, your one-line reader description, the names and scope of your sections, and the long-view question. Nothing is sent to me.
- **Writes:** only in the `news-briefing/` folder of the project you run it from.
- **Only if you install the nightly run:** one file, `~/Library/LaunchAgents/local.news-briefing.<folder>.plist`, which starts Claude Code (`claude -p`) once a day and keeps the Mac awake while it runs, for up to two hours. Nobody is there to answer questions, so that run works from a fixed list of what it may do (`--permission-mode dontAsk`): search and read the web; read your briefing folder and Claude Code's plugin folder (`~/.claude/plugins/`); edit files only in `news-briefing/state/` and `news-briefing/out/`; and run the plugin's four build commands plus `ls` and `mkdir`. The build command writes the page to `news-briefing/site/` and thumbnails to `news-briefing/cache/`, and `news-briefing-second` runs your second-model command. Anything else is refused without asking, except what your own Claude Code settings already allow. It changes no Claude Code settings file, and the uninstaller removes the launchd file.

[PRIVACY.md](PRIVACY.md) has the same in full.

## When something goes wrong

- **The page did not change after a run:** the run stops before publishing when the render check fails. Ask Claude Code what the check reported, or type `/news-briefing publish` to publish the newest build.
- **The nightly run did nothing:** read `news-briefing/out/nightly.log`, and `news-briefing/state/nightly-runs.md` for the one-line reason. The Mac must be on at that time. If the log says `claude` was not found, ask Claude Code to "install the nightly run" again from your briefing folder.
- **The second model fails:** every step still runs on Claude alone, and the page says so. Copy the second-model command from `settings.md` and run it on its own in Terminal.

## Update and uninstall

- **Update:** `/plugin marketplace update news-briefing-skill`, or switch on auto-update for this marketplace under Marketplaces in `/plugin`. An update replaces the plugin's steps, scripts, prompts and page, and never touches your `news-briefing/` folder. The next `/news-briefing` after an update refreshes the nightly runner if it changed.
- **Uninstall:** remove the nightly run first if you installed it, then `/plugin uninstall news-briefing@news-briefing-skill`, and delete your briefing folder if you want your settings gone too. The page stays in your claude.ai account until you delete it there.

## How the page learns from your taps

<img src="examples/screenshots/how-it-learns.jpg" alt="Taps become signals per story; tally.py turns the last three stories of each tag into a standing; the standing sets how much room the tag gets in the next edition">

Every tap is saved on the page. At the start of each run, `tally.py` rebuilds every standing from scratch, for stories and essays alike:

- **Engaged:** the latest story was read for 30 seconds or more, marked More like this, or discussed. Full cards and first claim on borderline slots.
- **Cooling:** passed over once. Shorter cards.
- **Skipped:** a Less like this, or passed over twice. One-line briefs.

Only the last three stories count, so one read brings a tag back. An edition you never opened counts for nothing. A Discuss message like "less of the polls" is a request for the next run. Your notes in `preferences.md` overrule the counts, and the day's major stories run regardless.

## Repository layout

```
.claude-plugin/         plugin.json (the plugin) and marketplace.json (this repo as its marketplace)
skills/news-briefing/
  SKILL.md              the steps Claude follows
  scripts/              build.py, tally.py, check_render.js, second.sh, and the nightly runner and installer
  page/                 template.html, the page; SCHEMA.md, the edition format
  prompts/              the eight prompts for the second model
  templates/            what the first run copies into your news-briefing/ folder: settings.md,
                        sources.md (outlets and the Worth reading writers), and empty state
bin/                    the commands the skill runs (news-briefing-build and the others), on Claude Code's PATH
examples/               the 23 Nov 2026 edition and the images in this README
tests/                  pytest for build and tally, no network
```

To run the tests: `uv sync && uv run pytest`.

## License

MIT, see `LICENSE`.

Built by [Nuno Ferreira](https://www.linkedin.com/in/nunomnferreira).
