<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

## Git is forbidden without explicit human approval

AI agents must not run any git command or git-related tool (`git add`, commit, push, pull, branch, checkout, merge, rebase, stash, reset, GitHub tools, `gh`…) unless the human explicitly orders that specific action. Approval covers only that action, once. When work is done, stop and let the human commit. At the end of every phase, task or file change, end your reply with ready-to-paste PowerShell commands (`git add <files>` + `git commit -m @'...'@`) using a Conventional Commits message. See the root `CLAUDE.md`.
