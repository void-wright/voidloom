# Security policy

Voidloom runs on your own machine against a local SQLite database. It has no
server, no account system and no telemetry. The parts that matter most for
security are the ones that read your files, run on a schedule, or call an AI
model with a token you supply.

## Reporting a vulnerability

**Please do not open a public issue for a security problem.**

Use GitHub's private reporting instead: go to the
[Security tab](https://github.com/void-wright/voidloom/security) of this
repository and choose **Report a vulnerability**. Only the maintainer sees it.

Please include:

- what an attacker could do, and what they need first (local access, a crafted
  memory, a malicious file in a watched folder, ...);
- the steps to reproduce it, and the Voidloom version (`voidloom --version`, plus `git rev-parse --short HEAD` if you run from a clone);
- your operating system and Python version.

You can expect an acknowledgement within 7 days. This is a one-person project, so
fixes are best-effort; a confirmed issue gets a fix or a documented mitigation
before details are made public, and you are credited unless you ask not to be.

## Supported versions

Only the latest release on `main` receives security fixes.

## Things that are by design

- **Locality is the access control.** The brain is protected by living on your
  local filesystem with your user's permissions; anyone who can already read your
  home directory can read your memories. Voidloom refuses to open a brain on a
  network or cloud-synced path, but it does not encrypt the database at rest.
- **The folder you stand in is data.** Typing `voidloom`, or opening an assistant with the session hook, in a folder runs
  nothing that lies there (since 1.3.3; on Python 3.13 and newer since 1.3.4). Three things are outside Voidloom's reach:
  `python3 -m voidloom`, where Python itself looks in the current folder first; your shell, when `PATH` has an empty or
  relative part (Windows `cmd` does it always: use PowerShell there, or the full path); and Python itself, when
  `PYTHONPATH` has an empty or relative part: it then loads part of its own library from the current folder before any
  program starts, so an organ you start as `python3 <file>` is not protected. Keep such parts out of both. The same for a
  relative `PYTHONUSERBASE` or `HOME`: Python then runs `.pth` files from the current folder. The Linux and macOS
  launcher drops those, `voidloom.cmd` and the session hook do not; keep them absolute. A database you
  name is data too: no program named beside it is run. A hook entry laid before 1.3.3 should be removed and installed once;
  the changelog says why.
- **Scheduled jobs are off by default.** Nothing runs on a timer unless you install
  with `--with-crons`. [`docs/FIRST_NIGHT.md`](docs/FIRST_NIGHT.md) lists every job
  and exactly what each one sends to a model.
- **Outside text is marked and framed; relay is not prevented.** Text stored with `--outside` or `--research` is shown
  behind a warning, and so is anything the database can see was written from it. A model that reads it and then stores
  its own restatement as a plain memory is not seen, and a 1.1.3 program on the same brain cannot mark what it stores.
  Do not treat an unframed memory as proof that no outside text reached it.
- **Nothing researches by itself.** Gap research sends a topic to a model only when you name the gap (`--gap-ids`) and the
  exact topic is written in `approved_research_topics.json` in the folder that really holds the brain. One fixed sentence
  and that topic are what is sent. There is no environment switch, and no setting adds to the sentence.
- **An enacted proposal is a model's words.** When you approve a self-evaluation proposal, the memory that records it was
  written by a model. It says `author: model` and carries no mark: nothing records what the proposal was written from.
- **Text an earlier release copied out of memories** (gap topics, community summaries, council and manifest records) carries
  no mark. Gap topics and manifests are shown framed; council and counterfactual records are shown as they were written.
- **Recall keeps no query text.** Earlier releases stored it in the access log; those rows are yours and are left alone.
- **No token ships with the package.** Jobs that call a model read a token you put
  in `~/.voidloom/wizard-library-env` (mode `0600`).
