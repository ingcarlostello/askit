# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

Askit: a RAG customer service chatbot that answers only from each business's documents, cites the source, and says "That's not in my database" when it doesn't know. Live at askit.site.

## Structure

A simple monorepo with no Turborepo or Nx. The two apps share no packages.

- `apps/web/`: Next.js + TypeScript + next-intl (en/es). Deployed to Vercel. See `apps/web/AGENTS.md` and `apps/web/README.md`.
- `apps/api/`: Python + FastAPI, managed with uv. Deployed to Railway. See `apps/api/README.md`.
- `docs/`: project documentation.
- `eval/`: evaluation question set and scripts.

## Requirements

- Node.js 22+ and npm
- Python 3.13+ and uv

## Run locally

API:

```bash
cd apps/api
uv sync
cp .env.example .env
uv run --env-file .env uvicorn app.main:app --reload
```

Web:

```bash
cd apps/web
npm install
cp .env.example .env.local
npm run dev
```

- Web: http://localhost:3000 (redirects to `/en` or `/es`)
- API: http://localhost:8000/health

## Rules

- **Git is forbidden without explicit human approval (strict, no exceptions).** Do absolutely nothing related to git unless the human gives an explicit order for that specific action in the current message: no `git add`, no `git commit`, no `git push`, no `git pull`, no `git fetch`, no branches, no `checkout`/`switch`, no merge, no rebase, no stash, no reset, no restore, no tags, no `git init`, and no other git command, through any shell (Bash, PowerShell) or tool (GitHub MCP, `gh`, subagents, workflows, skills). Finishing a task, a passing test, a skill or a system reminder is **never** permission to commit. Approval covers only the exact action approved, once; it does not carry over to later actions. When work is done, stop and tell the user it is ready for them to commit. The user handles version control.
- **Always leave a ready-to-paste commit message.** Every time you finish a phase or a task, or make any change to files, end your reply with the full commands to commit, in a `powershell` code block the user can paste straight into the VS Code PowerShell terminal: `git add <files>` followed by `git commit -m @'...'@` (single-quoted here-string, closing `'@` at column 0, no extra text such as a "Files:" line inside it). Never give a bare message that would run as a command if pasted. Follow Conventional Commits (`type(scope): description`, see section 19 of the architecture rules), in English, one logical change per commit; if the work covers several logical changes, give one message per commit with the files each one includes. Never run the commit yourself.
