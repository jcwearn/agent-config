# agent-config

Global [Claude Code](https://code.claude.com) config: the rules, skills and settings that apply in every project. The repo's work tree is `~/.claude`, so every file here lives at the same path under `~/.claude/`.

It's managed with [yadm](https://yadm.io) as a second repo next to [`jcwearn/dotfiles`](https://github.com/jcwearn/dotfiles), whose bootstrap clones it. The `yac` alias in `.zshrc` is `yadm --yadm-repo ~/.local/share/yadm/agent-config.git`.

## What's here

| Path | What it does |
|---|---|
| `rules/*.md` | Instructions Claude Code loads in every session: communication, code quality, git workflow, planning, security, testing |
| `settings.json` | User settings: start in plan mode, a read-only allow list and a short deny list, no Claude attribution in commits or PRs, the Go/TypeScript/Python LSP plugins, iTerm2 status hooks, the status line |
| `statusline.sh` | Status line: model, folder, git branch, context used, 5-hour usage limit |
| `skills/plan-create` | `/plan-create <name>`: scaffold `docs/plans/<name>/` with `plan.md` and `progress.md` |
| `skills/pr-create` | `/pr-create`: push the branch and open a PR with a generated description |
| `skills/review-diff` | `/review-diff`: review uncommitted changes |
| `skills/job-search` | `/job-search`: scrape fresh postings with JobSpy, skip ones already in JobSync, score and log the rest |
| `skills/job-apply` | `/job-apply`: fill applications in Chrome for high-scoring jobs; you click submit |

## Setup

Normally `yadm bootstrap` in dotfiles does this. By hand:

```sh
yadm --yadm-repo ~/.local/share/yadm/agent-config.git clone -w ~/.claude git@github.com:jcwearn/agent-config.git
```

If `~/.claude` already has files, yadm keeps the local versions. Compare with `yac status` and `yac diff`, and take the repo's with `yac checkout -- ~/.claude`.

Machine-level pieces that live in dotfiles, not here:
- the language servers the LSP plugins need (`gopls`, `pyright`, `typescript-language-server` in `~/.Brewfile`)
- the `~/.config/iterm2/cc-status` link the hooks call (the hooks skip it silently if it's missing)

The plugins in `enabledPlugins` come from the `claude-plugins-official` marketplace. The dotfiles bootstrap installs them; by hand it's `claude plugin install <name>@claude-plugins-official`.

## Day to day

Edit files in `~/.claude`, then:

```sh
yac status
yac diff
yac add ~/.claude/settings.json
yac checkout -b feat/thing && yac commit -m "..." && yac push -u origin feat/thing
gh pr create -R jcwearn/agent-config
```

Settings changed through Claude Code (`/config`, `/plugin`, etc.) land in `settings.json` and show up in `yac diff`. Commit the ones you want everywhere.

Everything else Claude Code writes to `~/.claude` (sessions, projects, caches, plugin installs) stays untracked, and yadm hides untracked files from `yac status`. The same goes for skills installed by other tools.

## This repo is public

Keep personal details out of it. Skills that need them read a private file instead. For example, the job skills read `~/.config/job-search/profile.md`, which holds the search criteria and standing application answers.
