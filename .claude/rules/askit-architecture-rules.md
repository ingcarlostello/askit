# Architecture and development rules — Askit

Mandatory standards for all code in the `askit` monorepo. They apply equally to people and to AI agents (Claude Code, Cursor).

> **v2 · 2026-11-03.** Adapted from the Xtrakto rules. Product decisions come from the living plan `chatbot-atencion-cliente.md` (v30); when the two disagree, the plan wins and this file is updated. The 17 stack decisions that were open in v1 were made on 2026-11-03 and are recorded in [section 21](#21-decision-log).

**How to read this:**

- **Always / Never** = mandatory. A PR that breaks one is not merged.
- **Prefer / Avoid** = recommended. Can be broken with an explicit reason in the PR.

If a rule conflicts with code clarity in a specific case, clarity wins. The exception must be justified.

---

## Contents

1. [Stack and monorepo structure](#1-stack-and-monorepo-structure)
2. [Principles: Clean Code and SOLID](#2-principles-clean-code-and-solid)
3. [Server Components, Client Components and hooks](#3-server-components-client-components-and-hooks)
4. [Organization of `apps/web`](#4-organization-of-appsweb)
5. [Organization of `apps/api`](#5-organization-of-appsapi)
6. [Naming conventions](#6-naming-conventions)
7. [Types, schemas and validation](#7-types-schemas-and-validation)
8. [Services, actions, endpoints and data access](#8-services-actions-endpoints-and-data-access)
9. [Utils and helpers](#9-utils-and-helpers)
10. [Constants and environment variables](#10-constants-and-environment-variables)
11. [Client state](#11-client-state)
12. [Internationalization (English and Spanish)](#12-internationalization-english-and-spanish)
13. [Design system and UI](#13-design-system-and-ui)
14. [Dates, numbers and amounts](#14-dates-numbers-and-amounts)
15. [Error handling](#15-error-handling)
16. [Business isolation, privacy and security](#16-business-isolation-privacy-and-security)
17. [RAG, LLMs and embeddings](#17-rag-llms-and-embeddings)
18. [Testing](#18-testing)
19. [Git and commits](#19-git-and-commits)
20. [Checklist before opening a PR](#20-checklist-before-opening-a-pr)
21. [Decision log](#21-decision-log)

---

## 1. Stack and monorepo structure

**Web (`apps/web`, Vercel):** Next.js 16 (App Router) · strict TypeScript · Tailwind CSS with the Lime / Neutral design tokens · shadcn/ui for complex primitives · next-intl · Clerk · Zod · types generated from the API's OpenAPI (`openapi-typescript`) · ESLint · Vitest · Playwright.

**API (`apps/api`, Railway):** Python · FastAPI · Pydantic · SQLAlchemy 2 + Alembic · uv · pytest · ruff · mypy (strict).

**Data and services:** PostgreSQL + pgvector on Neon (with Row-Level Security) · Cloudflare R2 (private bucket for original files) · DeepSeek (LLM, OpenAI-compatible API) · Voyage `voyage-4` (embeddings) · Clerk (auth) · Polar.sh (billing, Merchant of Record) · Resend (email, sent from the API) · Sentry (errors, from before the public demo).

```text
askit/
├── apps/
│   ├── web/     Next.js: landing, demo, Pro panel, widget pages (/embed, /c)  → Vercel (Root Directory: apps/web)
│   └── api/     FastAPI: ingestion, retrieval, chat, limits, billing webhooks  → Railway (Root Directory: apps/api)
├── docs/        DEPLOYMENT.md, ADRs (docs/adr/), architecture notes
├── eval/        Question set (EN + ES) and evaluation scripts (Phase 7)
└── README.md
```

No Turborepo, Nx or `packages/`: two apps in two languages with nothing to share as code. Each app has its own dependencies, `.env.example`, scripts and deployment, and Vercel and Railway only look at their own folder.

### Dependency rules

- **Always** let the two apps talk only over HTTP. `apps/web` calls the API's public endpoints; it never imports Python code, reads API files or shares a database model with it.
- **Always** treat `apps/api` as the single owner of the database, R2 and email: schema, migrations, queries, pgvector, files and Resend. This includes the waitlist: the landing's form calls an API endpoint, and the API sends every email (the launch notice; there is no confirmation email at sign-up). `apps/web` has no `DATABASE_URL` and no Resend key.
- **Never** import from `apps/*` inside `eval/`. Evaluation scripts call the API like a client, so they measure what users get. To compare configurations (chunking, top-k, threshold, model), the API exposes an **evaluation endpoint that only exists in development**: it accepts overrides, and in production it is not registered at all (it doesn't exist, not just "forbidden").
- **Never** create a shared package "just in case". If real code ever needs sharing, it is an ADR first.
- A change that touches web and API at the same time goes in one PR (plan 7.4), with the API change first in the commit order.

---

## 2. Principles: Clean Code and SOLID

### Clean Code

- **Names that reveal intent.** `is_answerable`, `hasAllowedDomain`, not `chk`. Booleans start with `is`, `has`, `can` or `should` (`is_`, `has_`… in Python).
- **Short functions with a single responsibility.** If describing what it does needs an "and", split it.
- **At most 3 parameters.** With more, take a typed object (TS) or keyword-only arguments / a Pydantic model (Python).
- **Early returns** instead of nested `if`s.
- **DRY with judgment.** Extract on the third repetition, not the second. A wrong abstraction costs more than a little duplication.
- **Comments explain why**, not what. If the code needs a comment to understand what it does, rename or split it.
- **Never** leave commented-out code, debugging `console.log` / `print`, or a `TODO` without a linked issue.

### SOLID applied to this project

| Principle | How it applies here |
| --- | --- |
| **SRP** | A component renders, a hook manages UI state, a web service calls the API, an API router handles HTTP, an API service holds the rule, a repository talks to Postgres, an extractor reads one format. |
| **OCP** | Adding a document format = adding a new `DocumentExtractor`. The ingestion pipeline, chunking and retrieval are not modified. Adding a demo business = data, not code. |
| **LSP** | Any `DocumentExtractor` must be substitutable for another: same signature, same output contract (`ExtractedBlock` with text + location), same guarantees (empty result → explicit error, never silent). |
| **ISP** | Components receive only the props they use. Pass `fileName` and `status`, not the whole `Document`, if that's all you need. |
| **DIP** | Code depends on interfaces (`LlmProvider`, `EmbeddingProvider`, `DocumentExtractor`, `FileStorage`), not concrete implementations. DeepSeek or Voyage can be swapped (or compared in Phase 7) without touching retrieval or chat. |

```python
# apps/api/src/askit_api/ingestion/extractors/base.py
class ExtractedBlock(BaseModel):
    text: str
    location: BlockLocation  # page | slide | sheet+row | section, per plan 5.4


class DocumentExtractor(Protocol):
    format_id: str  # "pdf", "docx", "xlsx"...

    def can_extract(self, file: UploadedFile) -> bool: ...
    def extract(self, file: UploadedFile) -> list[ExtractedBlock]: ...
```

---

## 3. Server Components, Client Components and hooks

In the App Router the **server is the default place** to fetch data. Fetching data with `useEffect` on the client is the exception, not the rule.

- **Always** write Server Components by default. Add `"use client"` only if the component needs interactivity, state, effects or browser APIs.
- **Always** push `"use client"` as far down the tree as possible: the page is a server component and only the interactive upload zone or filter is a client component.
- **Always** fetch initial data in Server Components through web services (`*.service.ts`), which call the API with the user's Clerk token.
- **Avoid** `useEffect` to load the app's own initial data. Use it only when it is strictly necessary (for example, data that depends on a browser-only value and can't come from the server or the URL), with a comment explaining why.
- Client components may call the API directly **only** for interactive flows that need it (sending a chat message, streaming an answer, upload progress, the account's export ZIP), and always through the single API client in `lib/api`.
- **Always** encapsulate non-trivial client logic in custom hooks (`use-*.ts`): chat state, forms, uploads, timers.
- **Never** pass a Client Component data it won't display. Everything that crosses that boundary reaches the browser.

```tsx
// ❌ Wrong: initial data with useEffect on the client
"use client";
export function DocumentList() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  useEffect(() => {
    fetch(`${API_URL}/documents`).then((r) => r.json()).then(setDocuments);
  }, []);
  return <DocumentTable documents={documents} />;
}

// ✅ Right: the page (server) fetches the data; the client only handles interaction
// app/[locale]/(panel)/documents/page.tsx
export default async function DocumentsPage() {
  const documents = await listDocuments(); // documents.service.ts (server-only, calls the API)
  return (
    <>
      <UploadZone /> {/* Client Component with useDocumentUpload() */}
      <DocumentTable documents={documents} /> {/* Server Component */}
    </>
  );
}
```

---

## 4. Organization of `apps/web`

**Feature-based** organization. The `app/` folder contains only routes; logic lives in `features/`.

```text
apps/web/
├── messages/
│   ├── en.json                          All user-facing text (section 12)
│   └── es.json
├── public/                              Brand kit v1: favicon, icons, site.webmanifest, OG images
└── src/
    ├── app/
    │   └── [locale]/                    Routes only: page, layout, loading, error
    │       ├── (marketing)/page.tsx     Landing + waitlist
    │       ├── (panel)/documents/page.tsx
    │       ├── embed/[business]/page.tsx   Widget iframe
    │       └── (visitor)/c/[slug]/page.tsx Public link: no Clerk, no time-zone cookie, no Web Analytics
    ├── features/
    │   └── documents/
    │       ├── components/
    │       │   ├── UploadZone.tsx
    │       │   └── DocumentTable.tsx
    │       ├── hooks/
    │       │   └── use-document-upload.ts
    │       ├── actions/
    │       │   └── delete-document.action.ts   "use server"
    │       ├── documents.service.ts            server-only, calls the API
    │       ├── documents.schemas.ts
    │       ├── documents.types.ts
    │       └── documents.constants.ts
    ├── components/
    │   └── ui/                          Design system components (Phase 1)
    ├── i18n/                            next-intl routing and request config
    ├── lib/                             Configured clients: api, auth, env
    ├── styles/                          Design tokens (light and dark), section 13
    └── utils/                           Generic pure functions
```

Features so far: `landing`, `legal`, `waitlist`, `demo`, `dashboard` (the shell), `overview`, `documents`, `conversations`, `assistant`, `test-bot`, `uncovered`, `widget-link` (the section), `link` and `widget` (the visitors' pages) and `billing`; still to come, `usage` (8.6) and `account` (8.7). The chat pieces the demo, Test my bot and the visitors share live in `components/chat`.

- **Always** put a feature's code inside its folder in `features/`. If two or more features use it, move it up to `components/` or `utils/`.
- **Never** put business logic inside `app/`. A `page.tsx` composes, it doesn't compute.
- **Avoid** barrel files (`index.ts` that re-export everything). They cause circular imports and hurt tree-shaking.
- **Always** use the `@/` alias instead of relative paths deeper than one level (`../../`).
- The exact folders must match the boilerplate already in `C:\dev\askit`; if it differs, this section is updated, not the code moved, unless there is a reason.

---

## 5. Organization of `apps/api`

**Feature-based** too: one Python package per domain, each with the same roles. Routers stay thin.

```text
apps/api/
├── pyproject.toml / uv.lock
├── alembic.ini
├── migrations/                          Alembic: schema, pgvector, RLS policies
├── src/askit_api/
│   ├── main.py                          App factory: routers, middleware, exception handlers
│   ├── core/                            config (settings), db, auth (Clerk JWT), logging, errors
│   ├── llm/                             LlmProvider protocol + DeepSeek implementation
│   ├── embeddings/                      EmbeddingProvider protocol + Voyage implementation
│   ├── storage/                         FileStorage protocol + Cloudflare R2 implementation
│   ├── email/                           Resend client + EN/ES templates
│   ├── prompts/                         Versioned prompts: answer.v1.md, …
│   ├── ingestion/
│   │   ├── extractors/                  base.py, pdf.py, docx.py, pptx.py, xlsx.py, csv.py, text.py, markdown.py
│   │   └── chunking.py
│   └── documents/                       Same shape for: businesses, assistant, chat, retrieval, uncovered,
│       ├── router.py                    usage, limits, channels, visitor, widget, billing, waitlist, account,
│       │                                eval (dev only)
│       ├── service.py
│       ├── repository.py
│       ├── models.py
│       ├── schemas.py
│       ├── constants.py
│       └── exceptions.py
└── tests/                               Mirrors src/: tests/documents/test_service.py
```

| Module | Role |
| --- | --- |
| `router.py` | HTTP only: path, dependencies (auth, settings), request/response schemas, status codes. Calls the service. No SQL, no rules. |
| `service.py` | The feature's rules: ownership checks, limits, orchestration of repository, LLM and embeddings. |
| `repository.py` | Database access for the feature. Every function takes `business_id` (or the owner's id) explicitly. |
| `models.py` | SQLAlchemy 2 models (typed `Mapped[...]` columns). Every change to them has its Alembic migration in the same PR. |
| `schemas.py` | Pydantic models for requests, responses and LLM output. |
| `exceptions.py` | The feature's expected errors (section 15). |

- **Always** keep the dependency direction `router → service → repository / providers`. A repository never calls a service; a service never imports FastAPI.
- **Always** inject dependencies (session, current user, providers) with FastAPI's `Depends`, so tests can override them.
- **Always** use SQLAlchemy 2 in async mode. The ORM is fine for normal reads and writes; the retrieval query (pgvector similarity + `business_id` + threshold) is written by hand with SQLAlchemy Core or `text()` with bound parameters (plan 7.2).
- **Never** edit a migration that has already run in a shared database (Neon dev or production). Add a new one. Migrations are reviewed like code, including their `downgrade`.
- **Never** block the event loop. In an `async def`, CPU-heavy work (PDF parsing, chunking large files) and blocking libraries run in a worker thread (`run_in_threadpool` / `asyncio.to_thread`).
- **Ingestion runs in FastAPI `BackgroundTasks`**, with its state in the database (`pending → processing → ready | error`). The upload endpoint stores the file in R2, creates the row as `pending`, schedules the task and returns at once. The task receives only ids, reloads everything from the database, and is safe to run again (idempotent), so it can move to a separate worker later without changing its code. A document stuck in `processing` after a restart is detected and retried or marked `error`.
- **The visitors' endpoints** (the public link from 8.2, the widget from 8.3) live in `visitor/`, under `/visitor/…`. The spam guard and every limit's count and constant live in `limits/`; the channels' settings, in `channels/` ([ADR 0008](../../docs/adr/0008-the-visitor-path.md)).
- The package name (`askit_api`) and paths must match the boilerplate; adjust this section if they differ.

---

## 6. Naming conventions

### TypeScript (`apps/web`)

| Element | Convention | Example |
| --- | --- | --- |
| React components (file and name) | `PascalCase.tsx` | `UploadZone.tsx` |
| Hooks | `use-kebab-case.ts`, exports `useCamelCase` | `use-document-upload.ts` → `useDocumentUpload` |
| Other files | `kebab-case.<role>.ts` | `documents.service.ts`, `locale.utils.ts` |
| Tests | next to the file, `*.test.ts` | `locale.utils.test.ts` |
| Variables and functions | `camelCase` | `listDocuments` |
| Types | `PascalCase` | `DocumentSummary` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_STORAGE_BYTES` |
| Translation keys | `feature.camelCase` namespaces | `documents.uploadZone.title` |

**Allowed role suffixes:** `.types.ts`, `.schemas.ts`, `.service.ts`, `.action.ts`, `.utils.ts`, `.helpers.ts`, `.constants.ts`, `.store.ts`.

**shadcn/ui primitives** in `components/ui/` keep the file names the shadcn CLI gives them (`dialog.tsx`, `dropdown-menu.tsx`): renaming them would break `shadcn add` and `shadcn diff`. The components exported from them are still PascalCase (`Dialog`). The Phase 1 design system components keep the PascalCase convention.

### Python (`apps/api`, `eval/`)

| Element | Convention | Example |
| --- | --- | --- |
| Packages and modules | `snake_case` | `uncovered/service.py` |
| Functions and variables | `snake_case` | `retrieve_chunks` |
| Classes, Pydantic models, Protocols | `PascalCase` | `ChatAnswer`, `LlmProvider` |
| Constants | `UPPER_SNAKE_CASE` | `DEFAULT_TOP_K` |
| Exceptions | `PascalCase` ending in `Error` | `StorageLimitReachedError` |
| Tests | `tests/<feature>/test_<module>.py`, functions `test_<behavior>` | `test_rejects_question_below_threshold` |
| JSON fields in the API | `snake_case` | `business_id`, `cited_chunk_ids` |

### Language

- Code, identifiers, comments, commits and docs in **English**.
- **Every user-facing text exists in English and Spanish** (section 12). No visible text is written directly in a component or endpoint.

---

## 7. Types, schemas and validation

### TypeScript

- **Always** use TypeScript in `strict` mode.
- **Never** use `any`. Use `unknown` and narrow the type. `as` is allowed only with a comment justifying why it's safe.
- **Always** validate with Zod at every trust boundary on the web side: server action input, form data and URL params. API responses are typed by the generated OpenAPI types (below), so they are not re-described in Zod.
- **Prefer** `type` over `interface`, unless you need declaration merging.
- **Never** use `enum`. Use an `as const` object and derive the union type.

### Python

- **Always** type-hint every function signature and every public attribute. **mypy in `strict` mode with the Pydantic plugin** must pass; `# type: ignore` needs the error code and a comment (`# type: ignore[import-untyped]  # python-pptx has no stubs`).
- **Never** use `Any` without a comment justifying it. Prefer precise types, `Protocol` and `TypedDict`.
- **Always** validate with Pydantic at every trust boundary: request bodies, query params, uploaded file metadata, webhook payloads (Polar, Clerk), external API responses and **LLM output**.
- **Prefer** `StrEnum` or `Literal[...]` for closed sets of values that cross the API (`DocumentStatus = Literal["pending", "processing", "ready", "error"]`).

### One source of truth per type

- Data crossing the web ↔ API boundary is defined **once, in the API's Pydantic schemas**. FastAPI publishes them as OpenAPI, and the web generates its types from it with `openapi-typescript` into `src/lib/api/schema.d.ts`.
  - **Never** edit the generated file by hand or write a TS type that duplicates an API schema.
  - **Always** regenerate it in the same PR that changes an API schema, so the web's type check catches the break.
- Database rows → the models in `models.py`; they are never returned directly by an endpoint, always mapped to a response schema.
- A one- or two-line type used in a single file can stay in that file.

```python
# apps/api/src/askit_api/documents/schemas.py
DocumentStatus = Literal["pending", "processing", "ready", "error"]

class DocumentOut(BaseModel):
    id: UUID
    file_name: str
    format: DocumentFormat
    status: DocumentStatus
    error_code: str | None  # translated on the web, section 15
```

---

## 8. Services, actions, endpoints and data access

### Web (`apps/web`)

| Piece | Responsibility | Where it runs |
| --- | --- | --- |
| `*.service.ts` | Calls the API for a feature with the Clerk session token, validates the response | Server only |
| `*.action.ts` | Server action: validates input with Zod, checks there is a session, calls the service, returns a `Result` | Server only |
| `app/**/route.ts` | Only for webhooks or endpoints that third parties call on the web side | Server only |
| `lib/api` | The single HTTP client to the API, typed with the generated OpenAPI schema (base URL, auth header, error mapping) | Server and client |

- **Always** add `import "server-only";` at the top of every `*.service.ts` and every `lib/` module that uses secrets.
- **Never** call `fetch` to the API from a component or a hook directly; go through a service or `lib/api`.
- **Prefer** server actions over route handlers for the app's own mutations.

### API (`apps/api`)

- **Always** authenticate panel and demo requests by verifying the Clerk JWT against `CLERK_JWKS_URL`. The user id comes **only** from the verified token.
- **Always** check, inside the service, that the business belongs to that user before reading or changing anything. Never trust a `user_id` or `business_id` sent by the client as proof of ownership.
  - The one exception is a **demo business** (plan, Phase 7): anyone signed in may ask it, because the owner role marked it so (`businesses.demo_slug`, set only by `scripts/set_demo_business.py`). The demo finds it by that slug, never by an id, so a business that isn't marked can't be reached. It only asks: it reads what answering needs (the passages, and the business's name and channel for a refusal) and writes what any question leaves, its conversation and, for a refusal, its place in the business's uncovered questions (8.5). It binds the business for Row-Level Security like any other request.
  - **The dashboard is for accounts with access** (plan, 8.4; [ADR 0010](../../docs/adr/0010-billing.md)): the comp accounts in `DASHBOARD_OWNER_IDS`, and those whose Pro subscription is open. Every dashboard endpoint goes through `get_dashboard_owner`, before `get_current_business` creates or finds a business. Anyone else signed in gets 403 `SUBSCRIPTION_PENDING` (a payment on its way), `SUBSCRIPTION_ENDED` (only Billing stays open) or `DASHBOARD_NOT_AVAILABLE`, and no business; the demo stays open to them.
  - **Access comes only from `billing`'s helper** (`account_access`), over Askit's copy of Polar's subscriptions, which only the signed webhook (and 8.4c's confirm call) writes. Nothing else decides access, and nothing calls Polar to decide it. `GET /billing/status` answers any signed-in account, so a lapsed one can still pay.
  - **Account is for accounts that have or had the dashboard** (plan, 8.7): every `/account` endpoint goes through `get_account_owner`, which lets in comp and an open or limited subscription, so a lapsed account can still export or delete. A payment on its way gets `SUBSCRIPTION_PENDING`; anyone else, `DASHBOARD_NOT_AVAILABLE` and no row.
  - **A deleted account stays deleted:** while its tombstone stays, the dashboard, `GET /billing/status` and Account answer 403 `ACCOUNT_DELETED` before writing anything, so a session that outlives the deletion never brings back a business or an account row.
  - **Deleting the account** (`DELETE /account`, [ADR 0011](../../docs/adr/0011-account-deletion.md)) needs a first factor verified at most 10 minutes ago (the token's `fva`), else 403 `REVERIFICATION_REQUIRED`. It runs in one order: Polar's customer, anonymized; then the deletion core with the account; the web deletes the Clerk user last. A deleted account may call it again, so a retry finishes a partial run.
- **Always** let visitors of the public link and the widget reach the API only through askit.site's server, which calls `/visitor/…` with `INTERNAL_API_SECRET` and the visitor's IP; never with a Clerk token, never from a browser ([ADR 0008](../../docs/adr/0008-the-visitor-path.md)). The logos come the same way, from `/logos/…` (8.3c).
  - The link is found by its address (`businesses.public_slug`), never by an id, and answers only while it's on, its business has a name and its owner's access is open (comp, or a subscription, in its grace included). Otherwise, and when the period's questions are used, it answers 403 `CHAT_NOT_AVAILABLE`, the same for every reason and without the business's channel.
  - The widget is found by its key (`businesses.public_key`) and answers on the same terms, plus at least one allowed site. Every question carries its window's embed token, checked against the current sites ([ADR 0009](../../docs/adr/0009-the-widget.md)): 403 `EMBED_TOKEN_EXPIRED` or `SITE_NOT_ALLOWED`, neither counted.
- **Always** verify the signature of every webhook (Polar with `POLAR_WEBHOOK_SECRET`, Clerk if used) before parsing it, and process each event **idempotently** by its event id.
- **Never** call the database from a router. Routers call services; services call repositories.
- **Never** import an external SDK (OpenAI-compatible client for DeepSeek, Voyage, the S3 client for R2, Resend, Polar, Sentry) outside its own module (`llm/`, `embeddings/`, `storage/`, `email/`, `billing/`, `core/`). The rest of the code depends on the abstraction.
- Endpoints that third parties call (webhooks) are the only ones without a user session; they still validate their input and log nothing of their content.
- Some endpoints are called server to server with `INTERNAL_API_SECRET` instead of a session: the waitlist and the visitors' endpoints, which our web server calls, and the evaluation endpoint, which only exists in development (section 1). The demo's questions carry the secret and the visitor's Clerk session. The evaluation endpoint takes the business it measures by id: the only place a `business_id` comes from the caller, which is why it never exists in production.
- `/docs` and `/redoc` exist only with `API_DOCS_ENABLED`, which production never sets; `/openapi.json` stays, for the web's types.

---

## 9. Utils and helpers

Both contain **pure functions**: no side effects, no network, database or system clock access. The same input always gives the same output.

- **utils** (`*.utils.ts`, `utils.py`): generic functions with no business knowledge. Example: `chunk`, `normalize_whitespace`.
- **helpers** (`*.helpers.ts`, `helpers.py`): functions with domain logic. Example: `is_above_threshold`, `format_citation_location`, `rows_to_chunk_text` (plan 5.4: "Product: X · Price: Y").
- **Always** use generics (TS) or `TypeVar` / PEP 695 generics (Python) when the function is reusable.
- **Never** depend on `Date.now()`, `datetime.now()`, `Math.random()` or `random` inside a pure function. Take them as parameters so it's testable.

```python
# ✅ Pure and testable: "now" and the limit come in as parameters
def is_daily_limit_reached(used_today: int, limit_per_day: int) -> bool:
    return used_today >= limit_per_day
```

---

## 10. Constants and environment variables

### Constants

Fixed application values, defined at development time, that don't change at runtime (`*.constants.ts`, `constants.py`).

- **Always** in `UPPER_SNAKE_CASE`; in TS with `as const`, in Python with `Final`.
- **Never** put secrets or values that change between environments here.
- Plan limits that must be tunable in production (`SIMILARITY_THRESHOLD`, `MONTHLY_QUESTION_LIMIT`, `TEST_QUESTIONS_PER_DAY`, `DEMO_QUESTIONS_PER_DAY`, `MAX_STORAGE_MB`, `SPAM_BLOCK_MINUTES`) are **environment variables**, not constants (plan 7.3).

```python
# documents/constants.py
SUPPORTED_EXTENSIONS: Final = (".pdf", ".txt", ".md", ".docx", ".pptx", ".xlsx", ".csv")
```

### Environment variables

- **Always** validate them at startup and refuse to start if one is missing: `lib/env.ts` with Zod on the web, a `pydantic-settings` `Settings` class in `core/config.py` on the API.
- **Always** read them through that module, never via `process.env` / `os.environ` in the rest of the code.
- **Never** use the `NEXT_PUBLIC_` prefix for anything that shouldn't be visible to anyone in the browser.
- **Never** commit `.env*` files with real values. Each app has a `.env.example` with fake values.
- **Always** update `.env.example` **and** `docs/DEPLOYMENT.md` in the same PR that adds, renames or removes a variable (plan 7.3).

---

## 11. Client state

Before adding global state, walk down this ladder and use the **first level that solves the problem**:

1. **Server data** fetched in Server Components.
2. **URL** (locale segment, `searchParams`) for filters, period, tabs and the selected conversation. The link can be shared and survives reloads.
3. Local **`useState` / `useReducer`**.
4. **Context** for a small subtree (for example, the chat window or a multi-step form).
5. **No global state library.** The four levels above cover the panel, the chat and the widget. If a real case ever needs one, it is proposed in an ADR first.

- User preferences that the API stores (panel language, card shadow, theme) are **server data**, applied without reload: theme with `data-theme` on the root, card shadow with `--card-shadow` (plan 1.5, Phase 8).
- The one preference kept in the browser is the **public pages' theme** (the landing, legal, demo, sign-in): `localStorage["askit-theme"]`, only `light` or `dark`, read by `components/theme` (plan 1.5, v189). A display choice, never content; a business's link and widget don't read it.
- **Never** keep document content, conversation text or another business's data in `localStorage` or `sessionStorage`. The visitor token of the link and the widget is signed by the API, never made in the browser: the question's server action keeps it in a partitioned `__Host-askit_vid` cookie, and the page keeps it in memory, never in browser storage ([ADR 0008](../../docs/adr/0008-the-visitor-path.md)).

---

## 12. Internationalization (English and Spanish)

The app is bilingual: **everything a person sees exists in both languages** (plan 5.6).

- **Never** write user-facing text directly in a component, page, metadata, toast, email or endpoint. Web text lives in `messages/en.json` and `messages/es.json` and is read with next-intl.
- **Always** add every new key to **both** files in the same commit. `check:i18n` fails if a key exists in one language and not the other, and it runs in the PR checklist.
- **Always** add a namespace that a client component reads to its part's list in `src/i18n/client-namespaces.constants.ts`. Each layout sends the browser only the namespaces on its list (plan, 7i), so a missing one shows the key instead of the text; `client-namespaces.test.ts` checks the lists against the code.
- **Always** use next-intl's formatters (or `Intl`) for dates, numbers, currency and plurals. Never concatenate translated fragments or build plurals by hand.
- **Always** keep the locale in the URL for the landing and public pages (`/en`, `/es`, with `hreflang`). The panel uses the account's language; the widget and public link use the visitor's browser language.
- **API texts that reach a person** (the bot's fixed messages from plan section 6, the contact-channel line, "chat not available", email templates) have an `en` and an `es` version and are chosen by an explicit `locale` parameter, never by guessing inside the function.
- **API errors are not translated by the API.** It returns a stable `code` (and params); the web maps it to a translated message (section 15).
- The bot answers in **the language of each question**, and the citation shows the original passage in the document's language.
- Business-owner content (plan, 5.6): the greeting and the suggested questions are stored per locale; if one is empty, the other is used and the dashboard flags it. The business's name and the contact channel's value are written once and read the same in both languages, inside Askit's own sentences in each locale. There is no owner-written refusal: the refusals stay Askit's fixed replies, with the business's name and channel.
- **Always** review new screens in both languages: Spanish is usually longer and must not cut buttons or tabs.

---

## 13. Design system and UI

Lime / Neutral, light by default, with dark mode (plan Phase 1, 1.1–1.5).

- **Always** use the design tokens (CSS variables / Tailwind theme). **Never** write a hex color, shadow, radius or spacing value directly in a component.
- Dark mode changes **only token values** through `data-theme`; components never branch on the theme. Every new component is checked in light and dark.
- **Always** follow the usage rules: lime never as text or icon color, at most ~10 % of the view, at most one dark (inverse) card and one lime card per view; semantic amber and red only as an 8 px dot or a 3 px left border, and never color alone without text. The one exception: a form field with an error gets a 2 px red ring, always with its message under it (plan, Phase 1; design 2d).
- **Always** build from the base components in `components/ui/` before creating new ones; a new base component is added there with its light and dark states.
- **Use shadcn/ui only for complex primitives** that need focus, keyboard and accessibility handling (dialog, dropdown menu, popover, side drawer, tooltip). When added, its styles are rewritten to the Lime / Neutral tokens: shadcn's default palette and radii never reach the app. Simple components (buttons, inputs, badges, chips, bubbles) stay the Phase 1 ones.
- Icons: Lucide, 2 px stroke, `currentColor`. Icon-only buttons carry an `aria-label`; icons next to text are `aria-hidden`.
- Touch targets at least 40 × 40 px (44 on mobile); text inputs at 16 px (no iOS zoom); animations respect `prefers-reduced-motion`.
- Every screen covers its states: empty, loading (skeleton), error, "not in the documents" and off-topic, on mobile, tablet and desktop (plan Phase 2).
- Per-business widget theming (color, logo) goes through tokens scoped to the widget, never through hard-coded overrides.

---

## 14. Dates, numbers and amounts

Askit is not a financial product, but it shows prices, costs per question and limits. The rules that remain:

### Dates and time

- **Always** store instants as `timestamptz` in UTC. In Python, only timezone-aware datetimes (`datetime.now(UTC)`); ruff's `DTZ` rules forbid naive ones.
- **Always** format for display on the web with the user's locale and timezone (Account → timezone; the visitor's browser for the widget).
- **Daily limits** (demo 10/day per user, Test my bot 10/day) reset at **00:00 UTC** for everyone. The panel shows when the next reset happens in the user's local time.
- **The monthly limit** (2,000 questions) follows the **Polar billing cycle** of the subscription (its current period start and end), not the calendar month. Comp accounts follow the calendar month in UTC. A Polar period that passed before its renewal arrived by webhook rolls to the next one of the same length.
- **The billing boundaries** (plan, 10.3): a failed renewal keeps the link and the widget 7 days from Polar's `past_due_at`; an ended plan's data is kept 30 days from its end; a checkout waits for its subscription one hour. They are computed at read time from dates, never stored as a state, in `billing.helpers.account_access`.
- Each boundary is computed in one helper, with "now" as a parameter and tests for the edges (23:59:59 UTC, the cycle's last second, a renewal, the grace's and the retention's last instant).
- **Never** parse user-facing date strings with `new Date(string)` or manual splitting.

### Amounts

- **Never** do arithmetic on money or LLM cost with binary floats. Plan prices (Polar) are integer **minor units** (cents) with an ISO 4217 currency; LLM cost per question is stored as an integer in micro-USD (or `numeric` / `Decimal`), never `float`.
- **Always** format with `Intl.NumberFormat` / next-intl in the UI layer, per locale (`19,99 USD` · `USD 19.99`).
- Token counts, costs and latencies are measured values stored per question; nothing published (LinkedIn, landing) uses them until measured (plan principle "measure before claiming").

---

## 15. Error handling

- **Expected errors** (invalid format, scanned PDF without text, storage or question limit reached, spam block, unknown business, domain not allowed) are part of the contract, not crashes.
  - **Web:** server actions and services **return** them as values: `Result<T>`.
  - **API:** services raise a typed subclass of `AppError` with a stable `code`; one exception handler turns it into a 4xx JSON body `{ "error": { "code": "...", "params": {...} } }`.
- **Unexpected errors** (bug, provider outage) are thrown, return a generic 500 without details, are caught by `error.tsx` on the web, and are reported to **Sentry** (web and API, since Phase 7h). Sentry is configured to send no request bodies, question text or document content.
  - **What an event carries:** its type, stack, route and runtime. Never the exception's message, the request's headers, cookies, body or query string, the user, or local variables: the SDKs collect none of it, and a last filter in each app (`monitoring`) removes it if an integration adds it.
  - **On Sentry's side**, the organization doesn't store IPs and drops the location it derives from them (`docs/DEPLOYMENT.md`, Sentry).
  - **Only `core/monitoring.py` (API) and the web's Sentry setup** import the SDK.
- **Never** leave an empty `except` / `catch`, a bare `except:`, or one that only prints.
- **Always** tell the user what happened and what they can do, in plain language and in their language. Never a technical message or a stack trace. A rejected file names the file and lists the accepted formats (plan 10.3).

```typescript
// apps/web/src/lib/result.types.ts
export type Result<T, E = AppError> =
  | { ok: true; value: T }
  | { ok: false; error: E };
```

```python
# apps/api/src/askit_api/documents/exceptions.py
class StorageLimitReachedError(AppError):
    code = "STORAGE_LIMIT_REACHED"
    status_code = 409
```

- Ingestion records a per-document error code (`NO_EXTRACTABLE_TEXT`, `UNSUPPORTED_FORMAT`, …) so the panel can show the "error" status with a translated reason.
- Refusals ("not in my database", off-topic) are **not errors**: they are normal chat answers with `answerable: false`.

---

## 16. Business isolation, privacy and security

### Isolation between businesses

- **Always** filter by `business_id` in every query on business data: documents, chunks, embeddings, conversations, uncovered questions, usage. Repository functions take it as a required argument.
- **Always** filter retrieval (pgvector search) by `business_id` **inside the SQL query**, never by filtering results afterwards.
- **Always** keep an explicit test that a question to one business never retrieves another business's chunks (plan 7, Phase 6).
- **Always** enable **Row-Level Security** as a second barrier on every table that has a `business_id`, with a policy that compares it to the current business of the transaction.
  - The API sets that value per transaction with `SET LOCAL`, or `set_config(..., true)`, its form with bind parameters (never a plain `SET` or `set_config(..., false)`, which would leak to the next request through the connection pool). How it is wired: [ADR 0001](../../docs/adr/0001-business-scoped-sessions-for-rls.md).
  - The app connects with a database role that does **not** own the tables and cannot bypass RLS; migrations run with a separate owner role.
  - RLS never replaces the `business_id` filter in the query: both are required, and the isolation test checks each one on its own.
  - Tables without `business_id` are only reached by their own package: the waitlist's, the demo's daily count per account, billing's accounts, subscriptions, processed webhook events and deleted accounts, and the businesses package's retired link addresses (migration 0012). Their barrier is the grants: `askit_app` reads migration 0012's five and writes the first three. From migration 0015 (8.7) it also deletes an account's rows from accounts, subscriptions and the demo's counts, and writes the tombstone and the retired address, all for the deletion core. It never deletes a webhook delivery, a tombstone or a retired address.
  - **Deleting a business** always goes through the deletion core (`businesses.service.delete_owner_data`, [ADR 0010](../../docs/adr/0010-billing.md)): R2 first under the business's storage lock, then the rows in one commit, and a rerun repeats both. Never a hand-written `DELETE`. As `askit_app`, `businesses`' policy lets it delete only the bound business, never a demo one (migration 0015); the tables with its `business_id` follow by cascade.

### Widget and public link

- The script carries only the business's **public key**, never a secret.
- **Always** enforce allowed sites twice, so nobody can spend another business's quota ([ADR 0009](../../docs/adr/0009-the-widget.md)):
  - in the browser, the embed page's CSP `frame-ancestors`, set by askit.site's proxy: only the site the window opened on, once it's on the business's list, and `'none'` for any refusal;
  - in the API, the embed token the window gets for its site, checked against the current list on every question.

  An Origin/Referer check can't work from inside the iframe, where both name askit.site.
- **Always** apply the spam rules (plan 10.3) before any retrieval or LLM call, combining signed visitor id, Clerk id (demo) and IP; IP alone has a higher threshold. The spam guard keeps its state in the API's memory, each business on its own, with questions only as keyed fingerprints ([ADR 0008](../../docs/adr/0008-the-visitor-path.md)).

### Personal data and logs

- **Never** write to logs or error reports: question text, answer text, document content, names, emails, IPs or visitor tokens. Log internal ids, codes, counts, latencies and token counts.
- Questions are stored only as needed for Conversations and Uncovered questions, **without visitor data** (plan 6.1), and are included in data export and deletion (Ley 1581).
- **Never** commit real customer documents. Fixtures are synthetic (La Terraza is fictional). Real files for local testing go in a git-ignored folder.
- **Always** use parameterized SQL. **Never** build SQL with f-strings or string concatenation.
- **Always** validate uploads by extension **and** by real content (magic bytes), and enforce the 10 MB per-account total before processing.
### Original files (Cloudflare R2)

- **Always** keep the original of every uploaded document in a **private** R2 bucket, so it can be re-indexed when chunking or the embedding model changes without asking the owner to upload it again.
- Object keys start with the business: `businesses/<business_id>/documents/<document_id>`. Never the original file name in the key.
- **Never** make the bucket or an object public. If a file ever has to be downloaded, it is through a short-lived signed URL issued after the ownership check.
- **Always** delete the object when its document is deleted, and every object of the business when the account is deleted (Ley 1581). The deletion test checks R2 too.
- Originals count toward the 10 MB per-account limit.

---

## 17. RAG, LLMs and embeddings

The query path is written by hand (plan 7.2). Ingestion uses **each format's library directly**, with no RAG framework: `pypdf` (PDF, [ADR 0002](../../docs/adr/0002-pdf-library.md)), `python-docx` (DOCX), `python-pptx` (PPTX), `openpyxl` (XLSX), and the standard library for CSV, TXT and MD. Each library is used only inside its extractor.

### Providers

- **Always** call the LLM through `llm/` (the `LlmProvider` protocol) and embeddings through `embeddings/` (`EmbeddingProvider`). No other module imports the DeepSeek / OpenAI-compatible or Voyage SDKs.
- **Always** use the **same embedding model** for documents and questions, and store `embedding_model` on every chunk; changing the model means re-embedding everything.

### Ingestion

- Every chunk carries its own metadata: `business_id`, document id, source name and location (page, slide, sheet + row, section). The query side depends on that metadata, not on the ingestion library.
- Tabular rows (XLSX, CSV) repeat their column names in each chunk (plan 5.4).

### Answering (plan section 6)

- **Always** check, **before** calling the model and in this order: spam block → plan/demo/test limits → similarity threshold. If no chunk passes the threshold, return the fixed refusal **without calling the LLM**.
  - The plan builds these checks phase by phase, and each one applies from the phase that builds it: citation validation (below) with the chat in Phase 5, the similarity threshold in Phase 6, the demo limit in Phase 7, the test-chat limit in 8.1, the spam block in 8.2a (the demo) and 8.2c (the link), and the monthly limit in 8.2c. Until Phase 8 the dashboard is invite-only and the prepaid DeepSeek balance caps the spending.
  - On the visitors' path the per-IP backup and whether the link answers come between the spam block and the monthly limit ([ADR 0008](../../docs/adr/0008-the-visitor-path.md)).
- **Always** request structured output (`answer`, `answerable`, `cited_chunk_ids`, and for each citation the exact quote it relies on) and validate it with Pydantic. If validation fails, retry once; if it fails again, return the fixed refusal and log the failure code.
- **Always** check that every cited chunk id is in the retrieved set; drop the answer to a refusal if a citation is invented. A quote that isn't in its chunk only loses its highlight in the chat (design 2b); it doesn't turn the answer into a refusal.
- **Always** treat document text and visitor questions as **untrusted data**: the system prompt says so, and nothing in a document or question can change the rules, the business or the output format.
- **Never** answer from general knowledge. The "without documents" mode exists only in the Test my bot comparison and is marked as such in the UI.
- **Always** version prompts as files (`prompts/<name>.v<n>.md`), never as loose strings in code. A prompt change is a new version, and its eval result goes in the PR.
- **Always** record model, prompt version, tokens, cost and latency of every LLM call per question, without the question text in logs. Test my bot shows them; Usage counts questions against the plan's limits and shows no LLM cost (plan, 8.6). This **usage table is the record**: there is no external LLM tracing service.
- **Prefer** deterministic code over the model for anything that can be computed: limits, counts, costs, grouping thresholds.

---

## 18. Testing

- **API:** pytest with an async test client, against a real Postgres with pgvector (the container in `apps/api/test-db`, as in CI, or the Neon `test` branch), so RLS and the vector query are tested for real.
- **Web:** **Vitest** for unit tests, next to the file. **Playwright** only for the critical flows: a question answered with its source, a refusal, uploading a document until it's ready, and switching language (EN ↔ ES).
- **Always** test what is critical, where a bug costs a business its trust, its quota or its data:
  - **Isolation:** retrieval and every repository never cross `business_id`; RLS blocks another business's rows even when a query forgets the filter; ownership checks on every panel endpoint; public key + allowed domains for the widget.
  - **Refusals:** threshold behavior, off-topic vs "on-topic but undocumented", contact channel shown only when configured and never when the monthly limit is reached, citation validation.
  - **Limits:** monthly questions, test chat per day, demo per user per day, storage 10 MB, spam block; blocked and refused-by-threshold questions counted (or not) as the plan says.
  - **Ingestion:** background task is idempotent (running it twice gives the same chunks); one synthetic fixture per format, with the expected blocks and locations; scanned PDF → `NO_EXTRACTABLE_TEXT`; invalid file → named error.
  - **Billing:** Polar webhook signature, idempotency and access on/off.
  - **i18n:** `check:i18n` keys in both languages; bot fixed messages and email templates exist in `en` and `es`.
  - **Privacy:** data export and deletion include documents, chunks, conversations, uncovered questions and the originals in R2.
- **Avoid** tests for trivial code: constants, types, schemas without rules of their own, configuration, presentational components and one-line glue.
- There is no coverage target. Critical code is tested when its rules, edge cases and failure modes have tests.
- **Always**, when fixing a bug, first add the test that reproduces it.
- Test names describe behavior: `test_question_to_restaurant_never_retrieves_clinic_chunks`, `it("shows the Spanish greeting when the browser is in Spanish")`.
- **Never** call real DeepSeek or Voyage in unit tests; use fakes of `LlmProvider` / `EmbeddingProvider`. Real calls belong to `eval/`.
- **Evals** (`eval/`, Phases 7 and 9): one question set per demo business, in English and Spanish (easy, ambiguous, undocumented, off-topic, cross-business and, for La Terraza, follow-ups), judged by rules: 36 questions for La Terraza, 26 each for Bolt & Byte and Logística Express. A PR that changes prompts, chunking, top-k, threshold or models includes the result of every set, and one that drops below the agreed threshold is not merged.
  - **The threshold** (set from the first measurement, 2026-11-11; per business since 2026-11-30): each set's run passes at least as many questions as its business's current baseline **minus one**, and every demo business's **suggested questions** pass, 8 each. One question flipped between two identical runs, so a run that misses by one gets one more try before the PR is rejected.
  - **The current baselines** (top-k 8, threshold 0.18, `deepseek-flash`, `answer.v3`): La Terraza, `eval/results/2026-11-11-answer-v3`, 35 of 36; Bolt & Byte, `eval/results/2026-11-30-bolt-and-byte-baseline`, 26 of 26; Logística Express, `eval/results/2026-11-30-logistica-express-baseline`, 25 of 26. A PR that raises one updates this line. When a question set's rules change, `eval/rescore.py` scores the saved runs again, so the baseline and the new run are judged the same way.
  - Rules don't catch everything: read the answers of the run, not only its score.
  - Evals run locally, and their result goes in the PR description.
- **CI** (GitHub Actions, `.github/workflows/ci.yml`) runs the checks of section 20 on every pull request and every push to `main`, with no secrets: the web with fake values, the API tests against the `apps/api/test-db` container. There a missing database fails the run instead of skipping its tests, and a third job checks that `schema.d.ts` matches the API's OpenAPI.

---

## 19. Git and commits

- **AI agents never run git without explicit human approval (strict).** Claude Code, Cursor and any other agent do nothing related to git — no `git add`, commit, push, pull, fetch, branch, checkout, merge, rebase, stash, reset, tag or any other git command, through any shell or tool (GitHub MCP, `gh`, subagents, skills) — unless the human explicitly orders that specific action. Approval covers only that action, once. Finishing a task is never permission to commit. The conventions below are for the human who commits.
- **Agents always hand over the commit message.** At the end of every phase, task or file change, the agent ends its reply with the ready-to-paste commands (`git add <files>` + `git commit -m @'...'@` for PowerShell) in a code block, following the conventions below (one message per logical change, listing its files when there are several). The human copies and runs it whenever they want.

- **Conventional Commits:** `type(scope): description`. Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`. Scopes: `web`, `api`, `eval`, `docs`, or a feature (`ingestion`, `chat`, `widget`, `i18n`, `design-system`).
  - Example: `feat(ingestion): extract slides and notes from PPTX`.
- One commit = one logical change. Don't mix refactoring with new functionality.
- Branches: `<type>/<phase>-<short-description>`, with the plan's phase number: `feat/4-pptx-extractor`, `docs/7-deployment`. Work that belongs to no phase omits it: `fix/<short-description>`. The existing branch `fase-1-design-system` keeps its name; every new branch follows this format.
- Significant architecture decisions are documented as an ADR in `docs/adr/NNNN-title.md`: context, decision, alternatives considered and consequences. Product decisions still go in the living plan with their changelog entry.

---

## 20. Checklist before opening a PR

- [ ] Web: lint, type check, Vitest, `check:i18n` and the production build (`npm run build`) pass, with the package manager whose lockfile is already in `apps/web` (never two lockfiles). API: `uv run ruff check`, `uv run ruff format --check`, `uv run mypy` and `uv run pytest` pass, with the database tests run, not skipped. CI runs all of them on the PR (section 18).
- [ ] If an API schema changed, the OpenAPI types were regenerated (CI checks it); if a model changed, there is an Alembic migration (with RLS policy for new business tables).
- [ ] No `any` / unjustified `Any`, `console.log` / `print`, commented-out code or `TODO` without an issue.
- [ ] Every new external input is validated (Zod on the web, Pydantic on the API), including LLM output and webhooks.
- [ ] Every new user-facing text exists in English and Spanish; the screen was checked in both languages.
- [ ] New UI uses design tokens only and was checked in light and dark mode, mobile and desktop.
- [ ] Every new query filters by `business_id` and checks ownership from the verified session.
- [ ] No log, event or trace includes question text, document content or personal data.
- [ ] New components are Server Components unless they need interactivity.
- [ ] Limits and the similarity threshold are checked before any LLM call.
- [ ] New critical logic has tests (section 18); prompt or retrieval changes include their eval result.
- [ ] New or changed environment variables are in `.env.example` and `docs/DEPLOYMENT.md`.
- [ ] If an architecture decision was made, there is an ADR; if a product decision changed, the plan was updated.

---

## 21. Decision log

Rules from the Xtrakto version that depended on its stack were left open in v1. Carlos delegated them, and they were decided on **2026-11-03**. The rules above already apply them; this table keeps the reason. Changing one is an ADR.

| # | Topic | Decided | Why | Where |
| --- | --- | --- | --- | --- |
| D1 | Who touches the database | Only the API, including the waitlist; its email is sent from the API | One owner for schema, migrations, RLS and secrets; the web never holds `DATABASE_URL` | 1, 5 |
| D2 | Database access and migrations | SQLAlchemy 2 (async) + Alembic; retrieval query by hand with Core | The most used and best typed in Python; Core keeps the pgvector query explicit | 5 |
| D3 | Python type checker | mypy strict + Pydantic plugin | Mature, first-class Pydantic support | 7 |
| D4 | Web tests | Vitest for units; Playwright only for critical flows | Fast units; e2e limited to what would hurt in a demo | 18 |
| D5 | Web ↔ API contract | TS types generated from FastAPI's OpenAPI (`openapi-typescript`) | One source of truth; an API change breaks the web's type check, not production | 7, 8 |
| D6 | Ingestion processing | FastAPI `BackgroundTasks` with state in the database; idempotent tasks | No extra infrastructure for the MVP; can move to a worker without rewriting | 5 |
| D7 | Original files | Private Cloudflare R2 bucket; deleted with the document or the account | Allows re-indexing; no egress fees; Ley 1581 deletion | 16 |
| D8 | Errors and LLM tracing | Usage table now; Sentry before the public demo; no external LLM tracing | The usage table is needed for the panel anyway; Sentry when there are real users | 15, 17 |
| D9 | Component base | shadcn/ui on top of the tokens for complex primitives (dialog, menu, popover); Phase 1 components kept | Accessible primitives without rebuilding focus and keyboard handling | 6, 13 |
| D10 | Row-Level Security | Yes, as a second barrier on every `business_id` table, plus the query filter | Isolation is the product's core promise; one forgotten filter must not leak | 16 |
| D11 | Limit boundaries | Daily limits reset at 00:00 UTC; monthly limit follows the Polar billing cycle | Same rule for everyone and simple to test; the monthly quota matches what was paid | 14 |
| D12 | Package manager | The one already in the boilerplate (by its lockfile) | No churn on working setup | 20 |
| D13 | Branch naming | `fase-1-design-system` stays; new branches `<type>/<phase>-<description>` | No renaming of in-flight work | 19 |
| D14 | Eval threshold and CI | Threshold from the first Phase 7 measurement (2026-11-11: the baseline minus one question, with the 8 suggested questions passing), per demo business since Phase 9 (2026-11-30); CI once the repo has a remote (in place since Phase 6e, 2026-11-10) | No invented number; no CI without a remote; one question of margin for the noise measured between identical runs | 18 |
| D15 | Global client state | No library | The four lower levels are enough | 11 |
| D16 | How `eval/` runs configurations | Evaluation endpoint that exists only in development | Compares chunking, top-k and models through the real pipeline | 1 |
| D17 | Ingestion library | Format libraries directly (pypdf, python-docx, python-pptx, openpyxl, stdlib csv), no LlamaIndex. PDF changed from pymupdf to pypdf on 2026-11-04 (ADR 0002) | Fewer dependencies, full control of chunk metadata and citations | 17 |

### What changed from the Xtrakto rules

- **Removed:** Turborepo, `packages/*` and their dependency rules, Drizzle, Inngest (`.function.ts`), Web Workers, Vercel AI SDK, Langfuse, Zustand, money in cents for transactions and bank dates (`LocalDate`, `America/Bogota`), bank parsers, `redactPii`, PDF passwords, phone hashing, financial calculations.
- **Adapted:** monorepo of two apps that talk over HTTP; "parsers" → document extractors; `userId` isolation → `business_id` isolation + ownership + public key and allowed domains for the widget; "LLM never calculates money" → "LLM never answers from general knowledge"; Result type kept on the web, typed exceptions with codes on the API; dates reduced to UTC instants and limit boundaries; amounts kept only for prices and LLM cost.
- **New:** organization and naming for `apps/api` (Python), Python typing and Pydantic rules, internationalization (EN + ES), design system and dark mode, widget security, RAG answering order (spam → limits → threshold → LLM → citation check), prompt-injection rule, `DEPLOYMENT.md` sync, R2 for original files, RLS details, OpenAPI-generated types, decision log.
