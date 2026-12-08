# Privacy

news-briefing is a set of files that run on your Mac inside Claude Code. It has no server and no account, and I collect nothing: no usage data and no reading habits. GitHub shows me anonymous clone and visit counts, as it does for any public repo, and nothing that identifies you.

## What leaves your Mac, and to whom

- **Anthropic.** The briefing is written by Claude Code under your own Claude account, like any other session. The page is published as a private Artifact in your claude.ai account; what you do on the page is saved with it: which stories you open and for how long, your Read, More like this and Less like this taps, your Discuss messages, and the long-view question you pick. The Discuss box talks to Claude.
- **News sites.** A run searches the web and reads public pages. `build.py` opens each story's page and downloads its photo from that page or from the image server it points to. Those sites see an ordinary page request.
- **A second model, if you set one.** It gets public news text, essay text, your one-line reader description, the names and scope of your sections, and the long-view question (the one you picked on the page, if you picked one), through that vendor's own tool and your own account. Your taps, Discuss messages, preferences and job search are not put in its prompts. Its tool starts in an empty working folder, which is a starting point, not a wall: such a tool can open other files by full path.

Nothing is sent to me.

## What stays on your Mac

Everything the briefing knows about you is in the `news-briefing/` folder you created: `settings.md`, `sources.md`, and `state/` (your preferences, past editions, the taps saved from the page). Delete the folder and it is gone from your Mac; delete the page in claude.ai and the taps stored there are gone too.

## The nightly run

If you install it, a macOS launchd job starts Claude Code once a day on your Mac. It keeps the Mac awake while it runs. It sends nothing more than a run you start yourself, and it does not publish: the page is only updated the next time you run the briefing.

## Contact

Questions or a privacy concern: open an issue at https://github.com/nunomnferreirapt/news-briefing-skill/issues.
