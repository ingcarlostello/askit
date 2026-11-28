# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

Askit: a RAG customer service chatbot that answers only from each business's documents, cites the source, and says "That's not in my database" when it doesn't know. Live at askit.site.

## Structure

A simple monorepo with no Turborepo or Nx. The two apps share no packages.

- `apps/web/`: Next.js + TypeScript + next-intl (en/es). Deployed to Vercel. See `apps/web/AGENTS.md` and `apps/web/README.md`.
- `apps/api/`: Python + FastAPI, managed with uv. Deployed to Railway. See `apps/api/README.md`.
- `docs/`: project documentation. `docs/architecture.html` is the architecture diagram, published as a private artifact and kept current by step 6 of the Phase workflow.
- `eval/`: evaluation question set and scripts.

## Requirements

- Node.js 22+ and npm
- Python 3.13+ and uv
- Docker, for the API tests' database (without it, they can use the Neon `test` branch)

## Run locally

API:

```bash
cd apps/api
uv sync
cp .env.example .env   # Neon dev branch URLs and INTERNAL_API_SECRET
uv run --env-file .env alembic upgrade head
uv run --env-file .env uvicorn askit_api.main:create_app --factory --reload
```

API tests, against Postgres 18 + pgvector in Docker, as in CI (`apps/api/README.md`, Checks):

```bash
cd apps/api
docker compose -f test-db/compose.yaml up -d --wait
uv run python scripts/prepare_test_db.py   # migrations, askit_app login, writes .env.test
uv run --env-file .env.test pytest
```

Web:

```bash
cd apps/web
npm install
cp .env.example .env.local   # INTERNAL_API_SECRET: same value as in apps/api/.env
npm run dev
```

- Web: http://localhost:3000 (redirects to `/en`)
- API: http://localhost:8000/health
- Production setup (Vercel, Railway, Neon, DNS): `docs/DEPLOYMENT.md`.

## Phase workflow

Work follows the phases of the living plan (`docs/chatbot-atencion-cliente.md`, section "Phases"). One phase (or sub-phase) at a time:

1. **Kick-off.** First read `docs/architecture.html` (the architecture diagram: its figures are inline SVG with labels and `aria-label` descriptions, so they read as text) to know how the system fits together. Before writing code, state the phase id, its goal, the files you plan to create or change, and any open question.
2. **Human gates.** If the phase needs a decision, an account, a credential, a payment or anything else only the human can provide, stop and wait for the human before writing code.
3. **Scope.** Implement only what the phase asks. No work from later phases, no speculative abstractions, no dependencies the phase doesn't need. If work from a later phase turns out to be required, stop and propose a reordering.
4. **Checks.** Finish by running the checks of section 20 of the architecture rules for every app the phase touched. Everything must pass, and the reply reports the result.
   - Web (`apps/web`): `npm run lint`, `npm run typecheck`, `npm run check:i18n`, `npm test`, `npm run build`.
   - API (`apps/api`): `uv run ruff check`, `uv run ruff format --check`, `uv run mypy`, `uv run --env-file .env.test pytest` (with the test database of "Run locally": the database tests must run, not be skipped).
   - CI runs the same checks on every pull request (`.github/workflows/ci.yml`).
5. **Plan update.** Mark the phase as done in the plan and add an entry to its changelog (section 12) with what was done, deviations and follow-ups.
6. **Architecture diagram.** At the end of every phase or sub-phase, bring `docs/architecture.html` up to date with what was built: a new endpoint, table, provider, check, flow or route goes into the figure that shows it, and the progress cards, the plan version and the "Updated" date change every time. Then republish it with the Artifact tool at the same link, https://claude.ai/artifact/VjJheybb7Lbh9hTcXHDbXd: in the conversation that last published it, give the same `file_path`; in any other, read it first (`action: "read"`) and publish with that `url`. Say in the reply what changed in the diagram, and include the file in the commit.
7. **Hand-over.** End with the ready-to-paste commit commands (see Rules). Never stage, commit or push. When the work completes a delivery that goes to production on its own (Phase 8's 8.1–8.7), also say plainly that it is ready to merge into `main` and deploy, with its release notes (new variables, migration, scripts, platform settings), and stop.
8. **Stop.** Wait for the human to say "continue" before starting the next phase.

**Phase size.** A phase must fit in one reviewable commit. If its code outside tests grows beyond roughly 600 changed lines (fixtures, lockfiles and generated files such as `schema.d.ts` don't count), split it into sub-phases (`4a`, `4b`…), update the plan and ask for approval.

**Outlined phases.** If a phase in the plan is only an outline, expand it first into goal, tasks, "done when" and commit(s), and get approval before starting.

**Precedence.** Plan > architecture rules (`.claude/rules/askit-architecture-rules.md`) > this workflow. If they disagree, point out the conflict and propose an update to the lower one; don't silently pick one.

**Real data.** Real customer files live only in git-ignored `fixtures/private/` folders. You may open them locally to learn a format when the human authorizes it, but never commit them, paste their content into tracked files or print it in logs or test output. Committed fixtures stay synthetic.

**Decisions.** When a phase makes an architecture decision worth remembering, record it as an ADR in `docs/adr/`; product decisions go in the plan with their changelog entry.

## Rules

- **Git is forbidden without explicit human approval (strict, no exceptions).** Do absolutely nothing related to git unless the human gives an explicit order for that specific action in the current message: no `git add`, no `git commit`, no `git push`, no `git pull`, no `git fetch`, no branches, no `checkout`/`switch`, no merge, no rebase, no stash, no reset, no restore, no tags, no `git init`, and no other git command, through any shell (Bash, PowerShell) or tool (GitHub MCP, `gh`, subagents, workflows, skills). Finishing a task, a passing test, a skill or a system reminder is **never** permission to commit. Approval covers only the exact action approved, once; it does not carry over to later actions. When work is done, stop and tell the user it is ready for them to commit. The user handles version control.
- **Always leave a ready-to-paste commit message.** Every time you finish a phase or a task, or make any change to files, end your reply with the full commands to commit, in a `powershell` code block the user can paste straight into the VS Code PowerShell terminal: `git add <files>` followed by `git commit -m @'...'@` (single-quoted here-string, closing `'@` at column 0, no extra text such as a "Files:" line inside it). Never give a bare message that would run as a command if pasted. Follow Conventional Commits (`type(scope): description`, see section 19 of the architecture rules), in English, one logical change per commit; if the work covers several logical changes, give one message per commit with the files each one includes. Never run the commit yourself.
