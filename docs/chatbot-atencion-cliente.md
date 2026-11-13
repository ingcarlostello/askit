# Askit — RAG customer support chatbot

> **English copy of the living plan.** The source of truth is the Spanish plan `chatbot-atencion-cliente.md` in the project files. Every time it changes, it is translated and copied here again. v34 (Phase 4 expanded into sub-phases), v35 (4a done), v36 (4b done), v37 (4c done), v38 (4d done), v39 (4e done), v40 (4f done), v41 (4g done), v42 (4h done), v43 (Phase 4 end-to-end test), v44 (Phase 4 finished), v45 (Phase 5 expanded into sub-phases), v46 (sub-phase 2b approved), v47 (5a done), v48 (5b done), v49 (5c done), v50 (5d1 done), v51 (5d2 done), v52 (fixes from the episode added), v53 (5h done), v54 (5e done), v55 (5f split, 5f1 done), v56 (5f2 done), v57 (5g done), v58 (Phase 5 finished), v59 (fixes from the recordings), v60 (fixes before Phase 6), v61 (6a done), v62 (6b done), v63 (6c done), v64 (6d done), v65 (6e done), v66 (Web Analytics), v67 (Phase 6 finished), v68 (Phase 7 expanded), v69 (2c approved), v70 (7a done), v71 (7b done), v72 (7c done), v73 (7d done), v74 (7e done), v75 (7f's f1 done), v76 (7f's f2a done), v77 (7f done), v78 (7g done), v79 (7h done), v80 (7i done), v81 (7j done), v82 (7k expanded), v83 (7k done), v84 (the production test, and its fixes planned), v85 (7l done), v86 (7m done), v87 (7n done), v88 (7o done), v89 (7p done) and v90 (Phase 7 finished) were written here first; copy them to the Spanish plan.

> **Name:** Askit · **Domain:** askit.site (Hostinger, DNS → Vercel) · **Tagline:** "Respuestas reales, 24/7." / "Real answers, 24/7." · **Languages:** English and Spanish (the whole app, see 5.6)

> **Living document.** Subject to changes and new sections.
> **Status:** in development · Phases 1 and 3 finished on 2026-11-03 · Phase 4 finished on 2026-11-04 · Phase 5 finished on 2026-11-08 · Phase 6 finished on 2026-11-11 · Phase 7 finished on 2026-11-12
> **Version:** v90
> **Last updated:** 2026-11-12

---

## 1. Summary

**What it is:** a chatbot MVP that answers customer questions (products, prices, warranties, returns, shipping) using **only the business's documentation**, instead of generic model answers. It can reduce the support team's workload.

**What for (two goals at once):**
1. Show skills as an **AI Full Stack** developer: a complete RAG solution, from the interface to its inner workings.
2. Serve as a **showcase** for potential clients, consulting, freelance work and job opportunities.

**Proof of success:** someone watches a 30-second video and thinks: *"My company has that problem. This person knows how to solve it."*

**SaaS vision:** later it is sold as a SaaS. The visitor tries a demo with a fictional business and, if they like it, signs up (Clerk) and buys the subscription to create the assistant for their own business. MVP with **a single plan** (see section 10).

**What it is NOT:** a generic chatbot that answers about any topic, or a competitor to enterprise platforms.

---

## 2. Principles

- **A concrete niche**, not a generic chatbot.
- **Everything visible and comparable on screen:** what happened before → what I changed in the code → what improvement the user got.
- **Answer only with what is in the documents.** If it isn't there, say so.
- **It's an MVP:** nothing that doesn't help demonstrate RAG.
- **Measure before claiming:** don't publish accuracy percentages or savings without real measurements.
- **Real problems, not abstract theory:** every step forward is explained in everyday language.

---

## 3. Niche and demo businesses

**Tension to resolve:** "concrete niche" vs "multi-business".
**Proposal:** multi-business architecture by design (each business isolated), but **launch with a single demo business**. The others are added later, reusing the same engine.

| Sector | Typical questions | Note |
|---|---|---|
| **Restaurant *La Terraza*** | Vegetarian options? Opening hours? Reservations? Cancellation? Menu prices? | **Decided for v1.** Easy to understand in a video |
| Retail / online store | Products, prices, warranties, returns, shipping, payment methods | Next candidate (Phase 8) |
| Clinic *Clínica Vida* | Hours, how to book an appointment, documents to bring | No medical diagnoses. Higher risk → leave for later |
| Logistics *Logística Express* | Coverage, estimated times, returns, claims | Fictional policies, no real package tracking |

- All data is **fictional** and clearly labeled as such.
- What changes between businesses: documents, instructions and visual identity. The engine is the same.

---

## 4. Main flow

```
1. The business uploads its documents
   (FAQs, policies, products and services)
          ↓
2. RAG finds the relevant information
   (retrieves the chunks that help answer)
          ↓
3. The customer chats with the chatbot
   (gets an answer and can check its source)
```

**Flow of a query:**
1. The customer asks: "Can I return a product after 30 days?".
2. The system searches for relevant chunks **only in the selected business's documents**.
3. It sends the question + the retrieved context to the LLM.
4. It returns the answer along with the source that backs it.
5. If there is no reliable information, **it doesn't make up a policy**.

---

## 5. MVP scope

### 5.1 Minimum features
- [ ] Upload documents in **PDF, TXT, Markdown (.md), Word (.docx), PowerPoint (.pptx), Excel (.xlsx) and CSV** (and paste text to create FAQs). Details in 5.4.
- [ ] Ask questions in natural language, in English or Spanish; the bot answers in the language of the question.
- [ ] The whole app in **English and Spanish**: landing, demo, dashboard, widget, bot messages, emails and legal texts. Details in 5.6.
- [ ] Show answers with references to the document and the chunk that back them.
- [ ] Recognize when the available information isn't enough to answer.
- [ ] Compare the result **with and without** document retrieval.
- [ ] Reject **any** topic that isn't in the uploaded documents (e.g. "In what year did the dinosaurs go extinct?") with a reply like "That's not in my database". Details in section 6.

### 5.2 Modules
| Module | What it includes |
|---|---|
| **A. Chat** | Natural questions and answers, suggested questions for the demo, access to the source of each answer |
| **B. Document management** | Upload the 7 formats (5.4), see available documents, processing status, paste text for FAQs, "How to prepare your documents" guide next to the upload area |
| **C. Business settings** | Demo sector, name, greeting, contact channel, information sources. Businesses share the engine, **not** the documents |
| **E. Embeddable widget** | Small chat window for websites (floating bubble via `<script>`). See 5.5 |
| **D. Answers with sources** | Verifiable references in every answer; if there isn't enough evidence, it says so and offers the business's contact channel, if configured (see section 6) |

### 5.3 Out of scope (for now)
WhatsApp · real reservations · payments inside the chat · CRM · voice · real order tracking · multiple plans or usage-based billing · advanced autonomous agents · legacy Office formats (.doc, .ppt, .xls) · OCR of scanned PDFs.

### 5.5 Embeddable widget (web only)

A chat page hosted at `askit.site/embed/<business>`:

| Channel | Integration | Customer effort |
|---|---|---|
| Website | `<script>` that draws a floating bubble and opens the chat window (iframe to the embed page) | Paste one line |
| No code | Direct link `askit.site/c/<business>` | Share the link |

**Requirements:**
- A **public** key per business in the script (never secret).
- **Allowed domains** per business: CSP `frame-ancestors` + backend validation, so nobody uses someone else's widget and burns their quota.
- Customization: color, bubble position, greeting, logo (design system theming).
- Widget questions count toward the Pro plan quota.
- Responsive: the window works in mobile browsers (websites viewed on a phone).

**Outside the MVP:** integration into mobile apps (WebView or native SDK).

### 5.4 Supported document formats

| Format | Suggested Python library | How it is chunked |
|---|---|---|
| PDF (.pdf) | `pypdf` (BSD; `pymupdf` is AGPL-3.0, see ADR 0002) | By lines that read as titles, or by paragraphs; store the page number for the citation |
| Text (.txt) | native | By lines that read as titles, or by paragraphs |
| Markdown (.md) | native | By headings (`#`, `##`), whole lines in bold and questions above their answer; the title serves as the citation title |
| Word (.docx) | `python-docx` | By headings and paragraphs; tables converted to text |
| PowerPoint (.pptx) | `python-pptx` | One slide = one chunk (title + text + notes) |
| Excel (.xlsx) | `openpyxl` | By rows or groups of rows, repeating the column headers in each chunk; store sheet and row for the citation |
| CSV (.csv) | native (`csv`) | Same as Excel |

**Notes:**
- Excel and CSV are **tabular data** (e.g. a catalog with prices): they are not chunked like running text. Each row must include its column names ("Product: X · Price: Y · Warranty: Z") so the embedding makes sense.
- The citation must give the location according to the format: page (PDF), slide (PPTX), sheet and row (XLSX/CSV), section (MD/DOCX).
- Only modern Office formats. Legacy ones (.doc, .ppt, .xls) require conversion with LibreOffice → outside the MVP.
- Scanned PDFs (images with no text) are detected and flagged with a "no extractable text" error.

**"How to prepare your documents" guide** (decided 2026-11-02): it sits next to the upload area, in the dashboard's Documents section. It explains in plain language which formats give better answers, in this order:

1. **Markdown or a pasted FAQ** in the dashboard: each heading or question becomes a chunk with a clear title.
2. **Word with heading styles** (Heading 1, Heading 2): chunked by sections.
3. **Excel or CSV with one row per thing** (a product, a dish, a location) and clear column headers.
4. **TXT**: works, but without titles the citations are less precise.
5. **Digital PDF** (exported from Word or similar): readable, but columns, headers and footers may get mixed up.
6. **PowerPoint**: one slide per chunk; usually has little text.
7. **Scanned PDF**: **can't be read** (no OCR in the MVP); upload the digital version or paste the text.

The guide is also written in English and Spanish (5.6).

### 5.6 Languages: English and Spanish (decided 2026-11-03)

**Rule:** the app supports English and Spanish, so **everything a person sees exists in both languages**. No text is left in only one.

**What goes in both languages:**
- Landing, waitlist form and confirmation message.
- Sign-in and sign-up (Clerk, with its Spanish localization).
- *La Terraza* demo: greeting, suggested questions and interface texts.
- Pro dashboard: the 10 sections, empty states, errors, toasts, the "How to prepare your documents" guide.
- Widget and public link: greeting, buttons, fixed texts.
- Fixed bot messages: rejections (section 6), contact channel and blocked chat.
- Emails (Resend): launch notice to the waitlist and limit warnings at 80% and 100%. There is no confirmation email at sign-up (decided 2026-11-03, v32).
- Legal texts: terms of service, privacy policy and data processing policy (Law 1581).
- Brand: tagline ("Respuestas reales, 24/7." / "Real answers, 24/7.", see 1.4), Open Graph image and "Funciona con / Powered by askit" badges (already in ES and EN in the kit).

**How the language is chosen:**
- **Landing:** `/es` and `/en` routes with `hreflang`; the first visit uses the browser language; an ES / EN switcher visible in the header.
- **Dashboard:** browser language at sign-up; changed in Account → dashboard language and saved to the account. Emails to the owner go out in that language.
- **Widget and public link:** fixed texts and the greeting follow the visitor's browser language; the bot answers in the language of each question.
- **Waitlist:** the subscriber's language is stored so the launch email goes out in their language.

**Content the business owner writes:** greeting, rejection message, suggested questions and contact channel are configured in **both languages** (Assistant). If one is left empty, the other language's version is used and the dashboard points it out.

**Documents:** the owner uploads them in whatever language they have; there's no need to duplicate them. Voyage is multilingual, so an English question finds a Spanish document: the bot answers in English and the citation shows the original passage. *La Terraza*'s documents are in Spanish and the demo is tested in both languages (which also demonstrates multilingual RAG).

**Implementation:**
- Frontend: no text written directly in components. Everything comes from translation files (`apps/web/messages/es.json` and `en.json`, e.g. with `next-intl`).
- Backend: fixed bot messages and email templates have an `es` and an `en` version.
- A test fails if a key exists in one language and not in the other.
- Dates, numbers and prices formatted per language (19,99 USD · USD 19.99).
- Designs are reviewed with the texts in both languages: Spanish is usually longer and must not cut off buttons or tabs.

**Done when:** switching the language changes every visible text, and the key test finds no untranslated texts.

---

## 6. Questions that aren't in the documents

**Rule:** if the answer isn't in the uploaded documents, the bot **doesn't answer**, whatever the topic. No general knowledge, no assumptions.

**Reply:** phrases like "That's not in my database", with a few variants so it doesn't sound repetitive. Always in the language of the question (5.6):

| Spanish | English |
|---|---|
| "Eso no está en mi base de datos." | "That's not in my database." |
| "No tengo información sobre eso en mis documentos." | "I don't have information about that in my documents." |
| "Solo puedo responder con la información de [negocio], y eso no aparece en ella." | "I can only answer with [business]'s information, and that isn't in it." |

| Example | Why it's rejected |
|---|---|
| "In what year did the dinosaurs go extinct?" | Unrelated to the business |
| "Do you ship to Leticia?" (not in the policies) | On topic, but not documented |
| "What is a warranty?" (no definition in the documents) | General knowledge: not answered either |

**Contact channel** (decided 2026-11-02, no longer optional): in the "on topic, but not documented" case, the bot adds "Te recomiendo contactar a [negocio] en [canal]" / "I recommend contacting [business] at [channel]" if the business configured a channel (Assistant → contact channel). If no channel is configured, it only gives the rejection reply. Off-topic questions don't get the channel.

When the monthly question limit is reached (10.3), the chat is blocked and the visitor only sees "El chat no está disponible en este momento" / "Chat isn't available right now", **without showing the contact channel**.

**Implementation (don't rely on the prompt alone):**
1. **Similarity threshold in retrieval:** if no chunk passes the threshold, the LLM isn't called → fixed reply, zero generation cost.
2. **Strict system prompt:** answer only with the retrieved context.
3. **Structured output** (JSON): answer + `answerable: true/false` + IDs of the cited chunks, each with the exact sentence it relies on, which the chat highlights (design 2b).
4. **Validate citations:** check that every cited chunk exists in the retrieved context.

> ⚠️ The threshold is calibrated with the evaluation set (Phase 7): too high rejects valid questions, too low lets noise through.

### 6.1 Unanswered questions → better documents

Every question the bot couldn't answer is saved and shown to the business owner. If they find it useful, they add it to their documents and the bot can answer it from then on.

1. **Logging:** each rejection stores the question, the date, the channel (widget / link), the language and the rejection type (*on topic, but not documented* or *off topic*), always with `business_id`.
2. **Grouping:** similar questions are grouped into one, with a counter (e.g. "Do you deliver to the airport? · 6 times"). They are compared by embeddings, which are already computed for search.
3. **Where the owner sees them:**
   - In the dashboard's **Uncovered questions** section: a list sorted by frequency, filterable by type and date.
   - As a summary in **Overview** ("Not covered yet").
4. **What they can do with each one:**
   - **Answer it:** writes the answer, which is saved as an FAQ document of the business and indexed right away. Next time the bot answers and cites that FAQ.
   - **Upload a document** that covers it.
   - **Dismiss it** if they're not interested.
   - *Off-topic* ones (e.g. the dinosaurs) **are shown separately**, in their own list. They are not hidden: the owner sees them too, in case one helps them update their documents.
   - No email notice: everything is checked inside the dashboard.
5. **Closing the loop:** an answered or covered question becomes "Resolved". If it comes in again and the bot answers it with a source, the dashboard counts it as a new hit.
6. **Privacy:** only the question text is stored, with no visitor data. Questions are included in data export and deletion (Law 1581).

---

## 7. Architecture and stack

| Layer | Technology | Hosting | Responsibility |
|---|---|---|---|
| Web interface | Next.js + TypeScript | Vercel (domain at Hostinger, DNS pointing to Vercel) | Chat, document dashboard, business selection |
| RAG service | Python + FastAPI | Railway | Process files, chunking, embeddings, retrieve context, build answers |
| Database | PostgreSQL + pgvector | Neon | Documents, chunks, embeddings and the owning business's `business_id` |
| LLM | DeepSeek (API, for now) | — | Answer generation |
| Embeddings | Voyage `voyage-4` (see 7.1) | — | Vectorizing documents and questions |
| Email | Resend | — (sent from the API) | Launch notice to the waitlist and limit warnings to the owner |
| Original files | Cloudflare R2 (private bucket) | — | Keep the file the owner uploads so it can be reindexed |

Everything lives in a **monorepo** (see 7.4).

**Notes:**
- **DeepSeek:** its API is compatible with the OpenAI SDK, so switching LLMs later is mostly a matter of changing `base_url` and the model. Keep it behind our own interface (`LLMProvider`) so models can be compared in Phase 7.
- **DeepSeek offers no embeddings model** in its official API (chat models only) → embeddings come from another provider.
- **Frontend:** Vercel (deploy from Git, previews per branch). The domain is bought at Hostinger and its DNS points to Vercel.

**Isolation per business (by design, not by prompt):**
- Every retrieval query filters by `business_id`.
- Document operations check permissions.
- **Row-Level Security** in Postgres as a second barrier (decided 2026-11-03): every table with `business_id` has a policy that only shows the rows of the request's business. It's in addition to the filter, not a replacement.
- **Only the API touches the database** (decided 2026-11-03), including the waitlist: the landing form calls an API endpoint, and the API sends every email (the launch notice; there is no confirmation email at sign-up). The web app has no `DATABASE_URL` and no Resend key.
- Explicit test: a query to the restaurant **never** retrieves the clinic's policy.

**Decided:** Option A (Next.js + FastAPI). It diversifies the portfolio compared to Xtrakto (all TypeScript).

### 7.1 Embeddings model — options

| Option | Type | Pros | Cons |
|---|---|---|---|
| **OpenAI `text-embedding-3-small`** | Managed API | The best documented, cheap, trivial integration; usually performs close to the large models in retrieval | Not the best in languages other than English |
| **Google Gemini Embedding** | Managed API | Strong in multilingual; configurable dimensions (from 256 to 3072) | Account/quota setup somewhat more cumbersome |
| **Voyage 4** | Managed API | Best retrieval quality among APIs in recent comparisons | One more provider to manage |
| **Qwen3-Embedding (open-weight)** | Open weights, via a third-party API (e.g. OpenRouter) | Leader in multilingual retrieval with public weights; no lock-in to a single provider | Self-hosting needs a GPU (Railway doesn't fit); third parties add an intermediary |

**Cost (checked 2026-10-19, price per 1M tokens):**

| Option | Free | Paid price |
|---|---|---|
| Voyage `voyage-4-lite` / `voyage-4` | 200M free tokens per account | $0.02 / $0.06 |
| Gemini Embedding | Permanent free tier with usage limits (AI Studio) | $0.15 |
| OpenAI `text-embedding-3-small` | No | $0.02 |
| Qwen3-Embedding via third parties | No (free weights if self-hosted on a GPU) | ~$0.07 |

Reference: 1M tokens ≈ 1,500 pages. At MVP scale, any of them costs cents.

**Recommendation:** **Voyage `voyage-4`**. The 200M free tokens cover the whole MVP and it's among the best in quality. Free plan B: Gemini (free tier). After the public demo (optional; moved out of Phase 7 on 2026-11-11), compare Voyage against Gemini with the Phase 7 question set; that comparison is also a LinkedIn post.

**Before choosing, keep in mind:**
- pgvector's `vector(N)` column has a fixed dimension: changing models forces regenerating all embeddings. Store `embedding_model` on each chunk.
- Use the **same model** for documents and questions.
- Check prices on each provider's website when deciding: they change often.

### 7.2 Framework vs by hand — decided: by hand, with each format's library

| Part | How it's done | Why |
|---|---|---|
| **Ingestion** (read the 7 formats and chunk them) | Each format's own library (5.4), one extractor per format, **no RAG framework** (architecture rules, D17; updated 2026-11-04) | Fewer dependencies and full control of the chunk metadata and citations |
| **Query** (pgvector search with `business_id`, rejection threshold, prompt, citations, with/without RAG mode, token and cost metrics) | By hand (~150 lines) | It's what sets the demo apart and what's shown on LinkedIn; full control and easy to debug |

**Rule:** ingestion must deliver chunks with our own metadata (`business_id`, `source`, location: page/slide/sheet-row/section). That way an extractor can be swapped without touching the query.

### 7.4 Repository — decided: monorepo

A single `askit` repository, **without Turborepo or Nx** (they're two apps in different languages; there are no shared packages that justify the tool).

```
askit/
├── apps/
│   ├── web/    Next.js + TypeScript → Vercel (Root Directory: apps/web)
│   └── api/    Python + FastAPI → Railway (Root Directory: apps/api)
├── docs/       project documentation (e.g. DEPLOYMENT.md)
├── eval/       question set and evaluation scripts (Phase 7)
└── README.md
```

- Each app has its own `.env.example`, its dependencies and its deployment; Vercel and Railway only look at their folder.
- A change that touches frontend and backend at the same time goes in a single commit or PR.
- Created in Phase 1 (2026-11-03); `main` at commit `e51fca6`.
- Architecture and development rules: `askit-architecture-rules.md` (in the project files; not in the repo yet). Its section 21 records the stack decisions of 2026-11-03.

### 7.3 Production deployment document (`DEPLOYMENT.md`)

A separate document, in the repository (`docs/`, see 7.4), that lists **every platform involved in production and everything that must be configured in it** for the app to work. It's used to redeploy from scratch, investigate an outage or switch accounts without relying on memory.

**Rules:**
- Keys are always **examples** (`sk_live_xxxxxxxx`), never the real ones. The real ones live only on each platform or in a password manager.
- For each variable: name, what it's for, where to get it and whether it's public (`NEXT_PUBLIC_*`) or secret.
- It's kept alongside one `.env.example` per app (`apps/web` and `apps/api`) with the same names.
- Every configuration change in production is reflected here at the same moment.

**Structure per platform:** what's used · environment variables · dashboard configuration (domains, callback URLs, webhooks, extensions) · how to check that it works.

**Initial skeleton** (tentative names; confirmed while building):

| Platform | What is configured | Example variables |
|---|---|---|
| **Hostinger** (domain) | DNS records for `askit.site` pointing to Vercel (A / CNAME) and to the backend if it uses a subdomain (e.g. `api.askit.site` → Railway) | — |
| **Vercel** (Next.js) | Project with Root Directory `apps/web`, domain `askit.site`, variables per environment (Production / Preview) | `NEXT_PUBLIC_API_URL=https://api.askit.site` · `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_live_xxxxxxxx` · `CLERK_SECRET_KEY=sk_live_xxxxxxxx` · `NEXT_PUBLIC_APP_URL=https://askit.site` |
| **Railway** (FastAPI) | Service with Root Directory `apps/api`, domain `api.askit.site`, start command, health check (`/health`) | `DATABASE_URL=postgresql://user:pass@host/db?sslmode=require` · `DEEPSEEK_API_KEY=sk-xxxxxxxx` · `DEEPSEEK_MODEL=deepseek-flash` · `VOYAGE_API_KEY=pa-xxxxxxxx` · `CLERK_JWKS_URL=https://xxxx.clerk.accounts.dev/.well-known/jwks.json` · `POLAR_ACCESS_TOKEN=polar_oat_xxxxxxxx` · `POLAR_WEBHOOK_SECRET=whsec_xxxxxxxx` · `R2_ACCOUNT_ID=xxxxxxxx` · `R2_ACCESS_KEY_ID=xxxxxxxx` · `R2_SECRET_ACCESS_KEY=xxxxxxxx` · `R2_BUCKET=askit-documents` · `RESEND_API_KEY=re_xxxxxxxx` · `EMAIL_FROM=hola@askit.site` · `ALLOWED_ORIGINS=https://askit.site` · `SIMILARITY_THRESHOLD=0.xx` · `MAX_STORAGE_MB=10` · `MONTHLY_QUESTION_LIMIT=2000` · `TEST_QUESTIONS_PER_DAY=10` · `DEMO_QUESTIONS_PER_DAY=10` · `SPAM_BLOCK_MINUTES=60` |
| **Neon** (Postgres) | Project and database, `pgvector` extension (created by the API's migrations), direct connection string (see `DEPLOYMENT.md`), production branch separate from the development one | (Railway's `DATABASE_URL`) |
| **Clerk** | Development instance for local work (Phase 4). Production instance at the close of Phase 4: domain `askit.site`, sign-in and redirect URLs, login providers, Spanish and English localization, invite-only access until Phase 8 | (keys in Vercel and Railway) |
| **Polar.sh** | "Pro" product at USD 19.99/month with a description in English and Spanish, checkout success URL (check whether the checkout can be shown in Spanish; if not, note it as an exception), webhook endpoint and subscribed events | (token and secret in Railway) |
| **DeepSeek** | API key, balance and spending alerts | (key in Railway) |
| **Voyage AI** | API key, free plan usage | (key in Railway) |
| **Resend** (email: waitlist and limit warnings, templates in ES and EN) | Domain `askit.site` verified (SPF / DKIM records in Hostinger), sender `hola@askit.site` | `RESEND_API_KEY=re_xxxxxxxx` · `EMAIL_FROM=hola@askit.site` (only in Railway: the API sends all emails) |
| **Cloudflare R2** (original files) | **Private** bucket `askit-documents` (no public access), API token scoped to that bucket only | (keys in Railway) |

**Done when:** someone with access to the accounts can get production running with this document alone.

---

## 8. Phases

> Each phase has a goal, deliverables and a "done" criterion. LinkedIn content runs **in parallel** from Phase 1.

### Phase 0 — Definitions
- [x] Name: Askit (askit.site).
- [x] Demo business for v1: restaurant.
- [x] Language: English and Spanish across the whole app (5.6).
- [x] Stack (section 7).

**Done when:** the section 11 decisions that block design are closed.

### Phase 1 — Design system ✅ (finished on 2026-11-03)

> **Done and approved by Carlos on 2026-11-03.** In `main` of the `askit` repo (commit `e51fca6`): light and dark tokens, base components (1.2) and a bilingual reference page at `/[locale]/design-system`. Moved to other phases: the brand kit in `apps/web/public/` (Phase 3) and where the user picks the theme (1.5, undecided).

**App design system: "Lime / Neutral"** (document `design-system-dashboard.md`). The earlier chatbot UI designs (v1, dark v2–v4 and dark dashboard) are discarded.

| Token | Value |
|---|---|
| Mode | **Light (default) and dark.** The theme is chosen between light, dark or system. Dark values in 1.5 |
| Surfaces | canvas `#E4E4E4` → card `#FFFFFF` → inset `#E8E8E8` → controls `#FFFFFF` (on the inset) or `#F2F2F2` (directly on the card); featured `#262626` |
| Single accent | Lime `#C7F33C` (pale `#E1F2AE`). Never as text; max. ~10% of the view |
| Text | `#1C1C1C`; secondary `#5E5E5E` (AA version) |
| Typography | Inter 300/400/500; hierarchy by size, not by weight |
| Shapes | Cards radius 24 with no border; pill buttons and tags; circular icon buttons 40–44 |
| Card shadow | **Chosen by the user** (Account → Appearance); **default: no shadow**. 3 options: **no shadow** · **typical** `0 6px 6px hsl(0deg 0% 0% / 0.3)` · **optimized** `0 1px 1px, 0 2px 2px, 0 4px 4px, 0 8px 8px, 0 16px 16px`, all in `hsl(0deg 0% 0% / 0.075)`. Applies to all cards (white, dark and lime), always with horizontal offset 0. Source: [Josh W. Comeau](https://www.joshwcomeau.com/css/designing-shadows/) |
| Charts | No Y axis and no grid; a single highlighted data point with diagonal hatching + lime label |
| Semantic | Rejection / warning `#F5B544` and error `#E5484D`, only as an 8 px dot or a 3 px left border |
| Per-view rules | Max. 1 dark card and 1 lime card |

Decide and document:
- [x] **Colors:** see table.
- [x] **Typography:** Inter, the design system's 12-style scale.
- [x] **Spacing, radii, borders and shadows:** see 1.1.
- [x] **Base components:** see 1.2.
- [x] **Iconography:** see 1.3.
- [x] **Bot tone of voice:** neutral and brief.
- [x] **Per-business theming:** each business configures the color and logo of its widget and public link (module C).
- [x] **Askit logo and identity:** see 1.4.
- [x] **Dark mode:** see 1.5.
- [x] **Languages:** the sample texts in the Spanish plan are in Spanish, but each one has its English version (5.6).

#### 1.1 Spacing, radii, borders and shadows

Values taken from the canvas designs.

| Token | Value |
|---|---|
| Base unit | **4 px**. Scale: 4 · 8 · 12 · 16 · 20 · 24 · 32 · 48. 2, 6, 10 and 14 are allowed inside small components (tags, list rows) |
| Gap between cards | 16 px on desktop and tablet, 12 px on mobile |
| Card padding | 20 px on desktop and tablet, 16 px on mobile |
| Page margins | 32 px desktop · 24 px tablet · 16 px mobile |
| Radii | Card 24 · large panel (landing) 32 · inset block, long text input and bubble 16 · active segment and source chip 12 · value label 8 · buttons, single-line inputs and tags `9999` (pill) |
| Borders | Cards have no border. Borders are only used on: secondary outline button (1 px `rgba(0,0,0,0.25–0.35)`), upload area (1 px dashed `rgba(0,0,0,0.25)`), dividers (1 px `#E8E8E8`) and states (3 px amber or red left border) |
| UI shadows (fixed) | Active segment: `0 1px 2px rgba(0,0,0,.04), 0 4px 12px rgba(0,0,0,.04)` · mobile bottom bar: `0 -1px 0 rgba(0,0,0,.04), 0 -8px 24px rgba(0,0,0,.06)` · side menu and popovers: `0 16px 48px rgba(0,0,0,.18)` · widget window: `0 16px 40px rgba(0,0,0,.16)` |
| Card shadow | User preference (see table above) |
| Screen sizes | Mobile < 640 px · tablet 640–1024 px · desktop ≥ 1024 px |
| Minimum touch target | 40 × 40 px (44 on mobile) |

#### 1.2 Base components

| Component | Specification |
|---|---|
| Primary button | Pill `#262626` (or `#000000` on the landing), white text 14–15 px / 400, height 44 (48 on large CTAs) |
| Secondary button | Pill `#F2F2F2` on the card, or `#FFFFFF` on an inset block; or a 1 px outline on colored backgrounds |
| Icon button | 40–44 px circle, `#F2F2F2`, 18 px icon; active in `#262626` with a white icon |
| Single-line input | 48 px pill, `#E8E8E8` background, no border, 16 px text (avoids zoom on iOS), placeholder `#5E5E5E`, visible or accessible label |
| Textarea | Radius 16, `#E8E8E8` background (or white on lime), padding 14 × 16, text 16 / 22 |
| Upload area | Inset block radius 16 with a dashed border; icon, "Drag or choose files", accepted formats and space used out of the 10 MB. Invalid file: message in the area with a red left border, file name and accepted formats |
| Status badge | 24–28 px pill with an 8 px dot: ready (`#1C1C1C`), processing (`#8C8C8C`), warning (`#F5B544`), error (`#E5484D`). Color never goes alone: always with text |
| Customer bubble | `#E8E8E8`, radius `16 16 4 16`, right-aligned, max. 80% of the width |
| Bot bubble | `#F2F2F2` on a white card (white on gray backgrounds), radius `4 16 16 16`. Rejection: 3 px amber left border. Made-up answer (no-documents mode): red left border |
| Source chip | Radius 12, `#E8E8E8`, 13 px file icon + "file · page/row/slide" |
| Cited passage | Inset block with the chunk highlighted in `#E1F2AE` |
| Suggested questions | 40 px `#E8E8E8` pills in a horizontally scrolling row |
| Segmented control | `#E8E8E8` container radius 16, padding 4; active segment white radius 12 with the segment shadow. Used for with / without documents and for the card shadow |
| Toggle | 48 × 28 px; on lime, off `#8C8C8C`; 22 px white knob |
| Value label (charts) | 24 px tall, radius 8, 11 px / 500, lime background and black text |
| Toast | `#262626` pill with 14 px white text, bottom center (above the bottom bar on mobile), 4 s; error with a red dot. *No design in the canvas yet* |
| Empty state | Block with diagonal hatching, a short message and one main action (e.g. "Upload your first document") |
| Loading skeleton | `#E8E8E8` blocks shaped like the final content with a soft opacity pulse (no animated shimmer). Respects `prefers-reduced-motion`. *No design in the canvas yet* |
| Bottom bar (mobile) | See Phase 2 |
| Side menu (mobile and tablet) | 300 px wide, white, radius `0 24 24 0`, dimmed background `rgba(0,0,0,0.32)`; active row in a `#E1F2AE` pill |

#### 1.3 Iconography

- Line icons from the **Lucide** library (the strokes in the designs are Lucide's): `viewBox` 24, 2 px stroke, rounded caps and joins, no fill.
- Sizes: 13–16 px inside chips and buttons with text · 18 px in icon buttons · 20–22 px in the bottom bar and the menu button.
- Color: inherits the text color (`currentColor`). Never lime as an icon color (lime only appears in the logo's visor, see 1.4).
- Standalone icons get an `aria-label`; icons next to text get `aria-hidden`.
- Icons in use: overview (grid), documents (file), conversations (message-circle), assistant (bot), widget (code), test (sparkles), uncovered (help-circle), usage (activity), billing (credit-card), account (user), support (headphones), notifications (bell), menu (menu), close (x), send (arrow-right), upload (download/upload), search (search), filters (sliders), replace (refresh-cw), locked (lock), expand (chevron-down).

#### 1.4 Logo and identity (approved 2026-11-02)

- **Logo:** "Bubble bot" (option 21 of 25 explored). A bot head shaped like a chat bubble, ink outline (`#1C1C1C`) and a lime visor (`#C7F33C`) with two eyes.
- **Name:** "askit" in lowercase, Inter Display Medium, −1.5% letter spacing, converted to outlines.
- **Versions:** horizontal (main), stacked, symbol and name only; each in color, on dark, black and white. A small version of the symbol for 16–24 px.
- **Favicon and app icon:** `#1C1C1C` tile with the bot in `#F2F2F2` and a lime visor.
- **Widget button (default):** 56 px lime circle with the bot in ink. Each business can change the color (theming, module C).
- **Rules:** clear space X = visor height; minimum 80 px for the horizontal version and 24 px for the symbol; lime never as text and, on a light background, always with an ink border.
- **Tagline:** "Respuestas reales, 24/7." in Spanish and "Real answers, 24/7." in English (both approved; the English one on 2026-11-03). Set in Inter 300, on the Open Graph image and the LinkedIn banner.
- **Files:** brand kit v1 in the project files, `logo/askit-kit-de-marca-v1/` (and `.zip`): SVG/PNG logos, favicon, app icons, widget button, "Funciona con askit" badges, social images, `web/head.html` and `site.webmanifest`. Brand guide: https://claude.ai/artifact/DsHTvBtV4xfszG1tFnKW3m

#### 1.5 Dark mode (decided 2026-11-03)

The design system has a dark version. **Light stays the default.** The theme is chosen between **light, dark or system** (follows `prefers-color-scheme`) and is applied with the `data-theme` attribute on the root, changing only the token values: components don't change. Implemented in `main` of the `askit` repo (commit `e51fca6`).

| Token | Light | Dark |
|---|---|---|
| Canvas | `#E4E4E4` | `#0F0F0F` |
| Card | `#FFFFFF` | `#1A1A1A` |
| Inset | `#E8E8E8` | `#242424` |
| Controls | `#FFFFFF` / `#F2F2F2` | `#2E2E2E` |
| Raised | — | `#383838` |
| Featured card (inverse) | `#262626` with white text | `#F2F2F2` with black text: **the dark card turns light** |
| Ink | `#1C1C1C` | `#FFFFFF` |
| Text | `#1C1C1C` | `#F5F5F5` |
| Secondary text | `#5E5E5E` | `#A3A3A3` |
| Divider | `#E8E8E8` | `#2E2E2E` |
| Hatch | — | `#5A5A5A` |
| Neutral (processing, toggle off) | `#8C8C8C` | `#737373` |
| Lime | `#C7F33C` | `#C7F33C` (unchanged) |
| Pale lime | `#E1F2AE` | `rgba(199,243,60,.22)` |
| Outline / dashed border | black at .25–.35 / .25 | white at .3 / .25 |
| Dimmed background (scrim) | `rgba(0,0,0,0.32)` | `rgba(0,0,0,.6)` |

- Usage rules don't change: lime never as text, max. ~10% of the view, max. 1 featured card and 1 lime card per view.
- Semantic colors (amber and red) stay the same.
- **Undecided:** where the user picks the theme (proposal: Account → Appearance, next to the card shadow), and whether the landing and the widget offer it too.

**Deliverable:** tokens (CSS variables / Tailwind config) in light and dark + reference page + brand kit v1. ✅ All delivered.

**Done when:** the tokens and base components are in code and the reference page is approved. ✅ Approved on 2026-11-03.

### Phase 2 — UI designs (before coding)

**Pro plan dashboard — 10 sections** (designed in the "Askit UI concept" canvas, rows "Pro 1–10"):

| # | Section | What it contains |
|---|---|---|
| 1 | Overview | Month metrics, questions per day, setup checklist, uncovered questions and latest questions |
| 2 | Documents | Upload 7 formats, "How to prepare your documents" guide next to the upload area (5.4), paste FAQ, list with status (ready / processing / error) and filter |
| 3 | Conversations | History with filter (with source / not in documents / off topic), detail with citation and passage |
| 4 | Assistant | Name, greeting, answer language, rejection message, contact channel (greeting, rejection, channel and suggested questions in ES and EN), show sources, suggested questions, live preview |
| 5 | Widget & link | Snippet, allowed domains, appearance (color, position, logo), preview and public link with QR |
| 6 | Test my bot | Private chat with with / without documents mode, retrieved passages with their relevance, latency / tokens / cost |
| 7 | Uncovered questions | On-topic questions the bot rejected, map by day, editor to answer them once |
| 8 | Usage | Consumption against plan limits, cumulative curve for the month, by channel / language / result |
| 9 | Billing | Pro plan, payment method, billing details, invoices and cancellation (via Polar) |
| 10 | Account | Profile (Clerk), dashboard language, time zone, **appearance (card shadow: no shadow / typical / optimized; the light / dark / system theme switcher is still to be decided, see 1.5)**, notifications, export and delete data (Law 1581) |

Section names appear in English in the canvas; in the app they are in the chosen language (5.6).

Navigation (mobile and tablet details below):
- **Desktop (≥ 1024 px):** sections 1–5 in top tabs; 6–10 in the side icon rail.
- **Tablet (640–1024 px):** sections 1–5 in top tabs, on their own row; 6–10 and Support in the side menu with a hamburger.
- **Mobile (< 640 px):** sections 1–5 in the fixed bottom bar; 6–10 and Support in the side menu with a hamburger.

**Mobile version (390 px)** — canvas, row "Mobile 1–10". Rules: one column (gap 12), title at 32 px, KPIs in a swipeable carousel, full-width action buttons, inputs at 16 px (avoids iOS zoom).
- **Fixed bottom bar** (full width, white, rounded top corners) with the 5 main sections: Overview, Documents, Chats (Conversations), Assistant and Widget. Each tab has an icon and a label; the active one has a pale lime pill behind the icon.
- **Side menu (drawer)** that opens with the header's hamburger button and closes with the X or by tapping outside. It holds the tools: Test my bot, Uncovered questions, Usage, Billing, Account, and Support at the bottom.
- **Cards same as on desktop:** white cards (`#FFFFFF`); the dark and lime ones stay. The shadow follows the same user preference (no shadow / typical / optimized). In the canvas each mobile screen has the `shadow` setting.
- Conversations goes from list to detail with a back button; in Widget & link the public link comes first (on a phone it's what gets shared most).

**Tablet version (834 px, iPad and Android tablets)** — canvas, row "Tablet 1–10". Screen sizes: mobile < 640 px · tablet 640–1024 px · desktop ≥ 1024 px.
- Tabs for the 5 sections at the top, as on desktop, on their own row.
- Tools (Test my bot, Uncovered questions, Usage, Billing, Account, Support) in the side menu with a hamburger, as on mobile.
- Cards in 2–3 columns depending on content: KPIs in twos or threes; charts and long lists full width; Conversations and Uncovered questions with list and detail side by side.
- Same white cards and same shadow preference (`shadow` setting on each screen).

**White cards variant** — canvas, row "Pro 1–10 (white cards)". Same 10 desktop screens; neutral cards (`#F2F2F2`) become white (`#FFFFFF`); the dark card (`#262626`) and the lime one stay. Inside a white card, elements that were white (circular buttons, bot bubbles, avatar, site preview) become `#F2F2F2` so they don't get lost. Tabs, the rail and header buttons stay `#F2F2F2`.

**White cards + shadow variant** — canvas, row "Pro 1–10 (white cards + shadow)". Same as the previous one, with a shadow on all cards (white, dark and lime), taken from [Designing Beautiful Shadows in CSS](https://www.joshwcomeau.com/css/designing-shadows/) (Josh W. Comeau). By default it uses the *typical* shadow: `0 6px 6px hsl(0deg 0% 0% / 0.3)`, which is the article's "traditional" shadow. Each screen's `shadow` setting lets you switch to the *optimized* shadow (5 layers): `0 1px 1px`, `0 2px 2px`, `0 4px 4px`, `0 8px 8px` and `0 16px 16px`, all in `hsl(0deg 0% 0% / 0.075)`. Both use horizontal offset 0, like the rest of the system's shadows (a single light source, from above). In the canvas, the switcher also has `small`, `medium` and `large` (the article's elevations), but only for comparison: only no shadow, *typical* and *optimized* go into the product.

Screens:
- [x] Waitlist landing (v4 in the canvas, with "waitlist" / "live" modes).
- [x] Chat with the sources panel. *(2b, approved 2026-11-05: canvas "Askit · Fase 2b · Chat"; the demo and the widget reuse the panel without relevance or cost)*
- [x] With / without RAG comparison view. *(2b, 2026-11-05)*
- [x] Conversations, list and detail. *(2b, 2026-11-05)*
- [ ] Widget: floating bubble + chat window (desktop and mobile browser).
- [x] Document management, with the "How to prepare your documents" guide next to the upload area. *(2a, approved 2026-11-04: canvas "Askit · Fase 2a · Documents")*
- [ ] Business settings (includes the contact channel).
- [x] Demo business selector. *(2c, approved 2026-11-11: canvas "Askit · Fase 2c · Demo", with the demo chat, its limit and the sign-up to enter)*
- [ ] ES / EN language switcher on the landing, the dashboard and the widget.

States: empty · loading · error · "not in the documents" · off topic. Mobile and desktop versions, reviewed with the texts in English and in Spanish.

**Split into sub-phases (decided 2026-11-03).** Each remaining screen is designed right before the phase that builds it, not all at once:

| Sub-phase | What is designed | Before |
|---|---|---|
| **2a** ✅ | Document management with the "How to prepare your documents" guide, and its states | Phase 4 |
| **2b** ✅ | Chat with the sources panel (the one Test my bot uses in Phase 5, and the demo and the widget later); "not in the documents" and off-topic states; Test my bot with the with / without RAG comparison (moved from 2c on 2026-11-05); Conversations, list and detail (added on 2026-11-05) | Phase 5 |
| **2c** ✅ | Demo business selector, and the demo around it (added 2026-11-11): the La Terraza chat (2b's chat and sources panel, without relevance or cost), its counter and daily limit, the sign-up asked for to enter, and the dashboard not available to non-owners | Phase 7 |
| **2d** | Widget (bubble + window), business settings with the contact channel, ES / EN switcher in the dashboard and the widget, Test my bot's daily cap | Phase 8 |

**The Pro dashboard is built one section per phase**, when the feature it shows exists: dashboard shell (top tabs, side rail, mobile bottom bar) + Documents in Phase 4; Conversations and Test my bot in Phase 5; Uncovered questions in Phase 6; Overview, Assistant, Widget & link, Usage, Billing and Account in Phase 8. This keeps each phase within the reviewable size.

**Done when:** all screens and states are designed and approved (each sub-phase closes when its screens are approved).

### Phase 3 — Domain + waitlist landing ✅ (finished on 2026-11-03)
- [x] Name chosen: **Askit**.
- [x] Domain bought: **askit.site** (Hostinger), for 1 year. Renewal: around October 18–20, 2027 (price to be noted; left for later).
- [x] Point askit.site's DNS to Vercel (`api.askit.site` → Railway; records in `docs/DEPLOYMENT.md`).
- [x] Landing design in **Lime / Neutral**: hero with the dashboard inside a phone, floating cards, Features section with the dashboard inside a laptop and a 3-feature carousel, how it works, comparison with a generic bot, pricing, FAQ and waitlist. It has two modes: `waitlist` (before launch) and `live` (CTA to the demo).
- [x] Landing in **English and Spanish** (`/es` and `/en`, language switcher, `hreflang`), with the tagline in each language. The site always opens in English; Spanish is one click away (decided 2026-11-03).
- [x] Landing: value proposition with the tagline, a **name + email** form, confirmation message. The visual demo (gif or short video) moves to Phase 7: it can only be recorded once the demo works; until then the landing shows the designed product screens.
- [x] Use brand kit v1 (1.4) in `apps/web/public/`; Open Graph image per language (the English one was made from the Spanish design). Still to add to the kit: the English LinkedIn banner.
- [x] Waitlist form, validation and flow; saving goes through the Askit API (`POST /waitlist`, server-to-server with a shared secret).
- [x] Consent checkbox + data processing policy (Law 1581 of 2012), plus terms, privacy and refunds pages, in both languages.
- [x] Validation, no duplicates (same answer for a new and an existing email), anti-spam (honeypot and 5 sign-ups per IP every 10 minutes).
- [x] `hola@askit.site` forwards to the owner's inbox (ImprovMX).

**Phase 3 follow-ups:**
- [ ] Add the owner's phone to the data policy (Decreto 1377 asks for it) as soon as there is one.
- [x] Before 2026-12-01: move the API's pre-deploy command and health check from `railway.json` to the Railway service settings (Railway retires Config as Code that day). *(2026-11-04, at the close of Phase 4; `railway.json` deleted)*
- [ ] Gmail filter so mail to `@askit.site` never goes to Spam (owner).
- [ ] English LinkedIn banner for the brand kit.
- [ ] Count the site's visits with Vercel Web Analytics (v66): the code is on the branch `chore/vercel-web-analytics`; done once the deploy shows visits in the Analytics tab.
- A test sign-up (`prueba-produccion@example.com`) stays in production on purpose.
- [x] Notice to subscribers when it's ready: **one email** (via Resend), in the language they signed up with.
- [x] Form with an optional **business type** field.

**Done when:** the landing is published on the domain and stores sign-ups.

**Right after Phase 3 — Polar.sh account:** Polar asks for the published landing to approve the seller account, so the application is made as soon as the landing is live.
- [ ] Apply for the seller account on Polar.sh with the published landing; confirm that it approves it from Colombia and how it pays out (bank transfer or PayPal).
- Runs in parallel with Phase 4; it must be approved before building the checkout (Phase 8).

### Phase 4 — Document ingestion

**Split into sub-phases (decided 2026-11-04).** Each one is a reviewable commit. They all live on the branch `feat/4-document-ingestion` and reach `main` at the close of the phase, once production is configured.

| Sub-phase | What it delivers |
|---|---|
| **4a** ✅ | API: verifies Clerk session tokens, creates the owner's business, `documents` and `chunks` tables with pgvector and Row-Level Security |
| **4b** ✅ | API: one extractor per format, detection by actual content (magic bytes), chunking by format, synthetic fixtures |
| **4c** ✅ | API: upload, list, replace, delete and paste text; originals in R2; validation; 10 MB limit |
| **4d** ✅ | API: Voyage embeddings and the background task (pending → processing → ready / error), idempotent, recovering each business's stuck documents |
| **4e** ✅ | Web: sign-in and sign-out with Clerk (EN / ES), protected routes and the dashboard shell |
| **4f** ✅ | Web: the Documents screen designed in sub-phase 2a, read-only: summary cards, the list with search and status filter (in the URL), its states (empty, loading, error, no match) and automatic refresh while documents process; the API client that sends the owner's session (moved from 4e); Vitest |
| **4g** ✅ | Web: upload and replace files straight from the browser to the API, with progress; rejected file; the "Add documents" card with the "How to prepare your documents" guide; the "10 MB full" state (split from 4f on 2026-11-04) |
| **4h** ✅ | Web: paste text and delete a document with confirmation, both through server actions (split from 4g on 2026-11-04) |
| **Close** ✅ | Production: Clerk production instance (invite-only), R2 and Voyage, variables in Railway and Vercel; merge into `main` |

- [x] Sign-in and sign-out with **Clerk** for the dashboard (moved from Phase 7 on 2026-11-04); the API verifies the session token (4a, 4e). *(2026-11-04)*
- [x] **One business per Clerk account**; until Phase 8 creates it after payment, it's created on the owner's first dashboard visit (4a). *(2026-11-04)*
- [x] Upload of PDF, TXT, MD, DOCX, PPTX, XLSX and CSV, and pasting text (4c). *(2026-11-04)*
- [x] One extractor per format behind a common interface (`extract(file) → [blocks with text + location]`) (4b). *(2026-11-04)*
- [x] Text extraction → chunking by format (section 5.4; size and overlap to be measured) → embeddings (Voyage `voyage-4`, 1024 dimensions) → storage with `business_id` (4b, 4d). *(2026-11-04)*
- [x] Detect scanned PDFs with no text and flag them with an error (4b). *(2026-11-04)*
- [x] Visible status: pending / processing / ready / error (4d, 4f). On screen, pending shows as "Queued"; "Uploading %" exists only in the browser (4g). *(2026-11-04)*
- [x] Limit of **10 MB in total per account**, with unlimited documents as long as it's not exceeded (see 10.3) (4c). *(2026-11-04)*
- [x] Store the original file in **Cloudflare R2** (private bucket) so it can be reindexed if the chunking or the embeddings model changes. It's deleted when the document is deleted (Law 1581); account deletion comes with the Account section in Phase 8 (4c). *(2026-11-04)*
- [x] Validate the format by extension and by actual content. If an invalid file is uploaded, show which one it is and which formats are accepted (4c, 4g). *(2026-11-04)*
- [x] Isolation: the `business_id` filter in every query plus Row-Level Security, each one tested on its own (4a, 4c). *(2026-11-04)*
- [x] Dashboard shell (top tabs, side rail, side menu, mobile bottom bar) with only the Documents section active (4e). *(2026-11-04)*
- [x] Documents screen as designed in 2a, in English and Spanish, light and dark, from mobile to desktop (4f, 4g, 4h). *(2026-11-04)*
- [x] Production configured; the dashboard stays **invite-only** in Clerk until Phase 8 (close). *(2026-11-04)*

**Done when:** an owner signs in, uploads a document in each format (and pastes a text) and sees it go from "Queued" to "Ready" on the Documents screen; its chunks are stored with `business_id`, location and embedding, and tests show that another business can't read them, through the query filter or through Row-Level Security on its own.

### Phase 5 — RAG chat with sources

**Split into sub-phases (decided 2026-11-05).** The design comes first (2b) and is approved before any code. Then each sub-phase is a reviewable commit; they all live on the branch `feat/5-rag-chat` and reach `main` at the close of the phase, once production is configured.

| Sub-phase | What it delivers |
|---|---|
| **2b** ✅ | Design: the chat with the sources panel, its refusal states, Test my bot with the comparison, and Conversations (see Phase 2). Approved on 2026-11-05: canvas "Askit · Fase 2b · Chat" |
| **5a** ✅ | API: the question's embedding (Voyage, `query` mode) and top-k retrieval with pgvector, filtered by `business_id` inside the query and by Row-Level Security, each tested on its own. The LLM provider: DeepSeek over its HTTP API, with JSON output, behind `LlmProvider` |
| **5b** ✅ | API: the answer with sources for Test my bot. Versioned prompts (with and without documents); structured output (the answer, whether it could answer, the cited passages, each with the exact sentence it relies on) validated with one retry; only retrieved passages can be cited, and an answer that cites anything else, or nothing, becomes the fixed refusal; a sentence that isn't in its passage only loses its highlight; the refusal in EN / ES when the model can't answer; cost in micro-USD. Test my bot also gets the retrieved passages with their relevance, refusals included. Modes: with documents, or with and without documents side by side (2b). Checked against DeepSeek |
| **5c** ✅ | API: conversations and their messages, with Row-Level Security. Every answer records its model, prompt version, tokens, cost and latency (the usage record of the architecture rules, 17). List and open conversations; a question asked side by side also keeps its answer without documents |
| **5d1** ✅ | Web: Test my bot's chat as designed in 2b, after splitting the old 5d in two (approved 2026-11-07). The page and its link among the tools; ask and get the answer with its sources as chips; the refusal with its hint; searching, an error with "Try again", first use and no ready documents. The question goes through a server action with a longer timeout than the API client's 10 seconds. The source chip grows to 40 px, the touch minimum |
| **5d2** ✅ | API + web: the sources panel. A chip opens its passage with the sentence highlighted, beside the chat on desktop and in a bottom sheet on tablet and mobile; under a refusal, "See passages found" and "Go to Documents". The API adds each passage's document format, for its label (decided 2026-11-07) |
| **5h** ✅ | Web, plus an API test: two fixes found while recording an episode (added 2026-11-07), done before 5e so its new error messages follow them. **A rejected file's notice in view:** wherever the file came from (the upload zone at the bottom of the page on mobile, "Replace" on a row), the page jumps to the notice when it's out of view. **A server error doesn't blame the connection:** uploading a file, pasting a text and loading Test my bot say the problem is on Askit's side; only a browser upload that got no answer says "Check your connection", and the test chat says it only when the browser is offline. A test pins the API's readable 500 (`INTERNAL_ERROR` with its CORS header) |
| **5e** ✅ | Web: with and without documents side by side, the retrieved passages with their relevance, and each answer's latency, tokens and cost, shown under the answer |
| **5f1** ✅ | Web: Conversations as designed in 2b, after splitting the old 5f in two (approved 2026-11-07). The section and its page; the list grouped by day in the owner's time zone, with a channel filter and an answer filter in the URL (three answer options until Phase 6 tells the two refusals apart); empty, no matches, error and loading. The browser's time zone, kept in a cookie, until Account has one (Phase 8) |
| **5f2** ✅ | Web: a conversation's detail, its id in the URL: beside the list from tablet up, its own screen on mobile; each answer's citations, which open their passage; the refusal's tag; folded, the answer without documents of a question asked side by side; the test chats' note |
| **5g** ✅ | API + web: suggested questions. Askit proposes up to 4 questions that the business's documents answer, in English and Spanish in one model call, written again the first time Test my bot opens after the documents change; Test my bot shows them in the dashboard's language, under its welcome and then above the question box, and a click asks one |
| **Close** ✅ | Production: a DeepSeek key and the new variables in Railway, the migration on Neon `main`, a check on askit.site; merge into `main` |

- [x] Top-k retrieval filtered by `business_id` (5a). *(2026-11-05)*
- [x] Answer with clickable citations (document + chunk) (5b, 5d1, 5d2). *(2026-11-07)*
- [x] Citation validation, moved from Phase 6 (5b). *(2026-11-05)*
- [x] Side-by-side **with / without RAG** comparison mode (5b, 5e). *(2026-11-07)*
- [x] Dashboard sections Test my bot and Conversations (5d–5f). *(2026-11-07)*
- [x] Suggested questions (5g). *(2026-11-07)*
- Answer streaming moves to Phase 7 (decided 2026-11-05): an answer is checked (its format and its citations) before it's shown, which can't be done while it streams. It comes back only if the measured latency calls for it.

**Decisions (2026-11-05):**
- **Each question is answered on its own:** the earlier questions of the thread aren't used to search or to answer. Follow-up questions ("and on Sundays?") join the Phase 7 question set.
- **Exact search per business, with no vector index:** 10 MB per account is at most a few thousand passages, and an approximate index filtered by business can leave results out. Measured in 5a and recorded in an ADR.
- **DeepSeek** is called over its HTTP API with `httpx`, like Voyage, without its SDK. The model is a variable (`DEEPSEEK_MODEL`). Confirmed in DeepSeek's documentation in 5a: the model is `deepseek-flash` (V4.1 Flash), called with thinking off (DeepSeek turns it on by default) and JSON output; prices in 10.3.
- **Without documents** exists only in Test my bot, marked as a made-up answer (red border; architecture rules, 17).
- **Test chats are their own channel:** Conversations shows them marked as tests, with a channel filter; the demo (Phase 7), the widget and the link (Phase 8) join later. They never count toward the monthly limit and never reach Uncovered questions.
- **Suggested questions** are proposed by Askit from the documents (one small LLM call when the documents change). In Phase 8 the owner can edit them in Assistant; La Terraza's are fixed in Phase 7.
- **The 10 test questions per day stay in Phase 8:** the dashboard is invite-only until then, and the prepaid DeepSeek balance caps the spending.

**Needs from Carlos:** approving 2b; at the start of 5b, a DeepSeek account with about USD 5 of balance (about 3,000 answers by the estimate in 10.3) and a development key; a production key at the close.

**Done when:** on askit.site, with a synthetic La Terraza document, a question it answers gets the right answer with its source visible, in Spanish and in English; clicking the source shows the passage; the same question without documents shows next to it, marked as made up; and the exchange is listed in Conversations. Tests show that retrieval never crosses businesses, through the query filter or through Row-Level Security on its own.

### Phase 6 — Guardrails

**Split into sub-phases (decided 2026-11-09).** They all live on the branch `feat/6-guardrails` and reach `main` at the close of the phase.

| Sub-phase | What it delivers |
|---|---|
| **6a** ✅ | API: passages for documents without titles, a title with nothing under it no longer a passage, and a script that rebuilds the passages of ready documents |
| **6b** ✅ | API: the similarity threshold, set from the scores of the new passages, and the refusal without the model in the language of the question |
| **6c** ✅ | API + web: the replies for "on topic, but not documented" and "off topic", and the bot's voice, in `answer.v2`. Test my bot and Conversations tell the two refusals apart. The contact channel moves to Phase 8, with the screen that configures it |
| **6d** ✅ | API: the isolation test through the chat and the tenant cleanup tests |
| **6e** ✅ | CI on GitHub, approved 2026-11-09, and rule 18 updated |
| **Close** ✅ | Production: `SIMILARITY_THRESHOLD` in Railway, a check on askit.site; merge into `main`. No migration, and no reindex: production had no documents |

- [x] **Passages for documents without titles, first** (6a; added 2026-11-07, found while recording an episode; done 2026-11-09). Today a PDF is one block per page and a `.txt` one block for the whole file, and a block is split only beyond 1,500 characters. So a page with opening hours and five policies becomes a single passage, and the sources panel (5d2) shows the whole page as the source. Fixed before the threshold, which is set from the passages' scores and would have to be set again after. To decide when the phase starts: split by paragraphs even when the text is short, by lines that look like titles, or both. Existing documents are reindexed from their originals in R2.
  - Same work, found in recordings (2026-11-07): a Markdown FAQ whose questions are bold, or plain lines as in the paste form's own example, stays one passage, with its `**` showing; the guide promises "each heading or question becomes a passage". A PDF's visual line breaks cut the highlighted sentence. A chip no longer cuts its section when there's room (v60); once passages change, check whether a section that only repeats the document's title is worth showing. A Word document's title with nothing under it becomes a passage of its own and takes a place among those retrieved (found 2026-11-09); the Markdown extractor already skips it.
- [x] Similarity threshold (6b; `SIMILARITY_THRESHOLD`, 0.30 to start; Phase 7 calibrates it). *(2026-11-09)*
- [x] Reply for "on topic, but not documented" (6c). The contact channel moves to Phase 8 (decided 2026-11-09): no business can configure one until the Assistant screen. *(2026-11-09)*
- [x] Reply for "off topic" (6c). *(2026-11-09)*
- [x] The bot's voice, in the same new prompt version as the two replies above (6c; found in recordings, 2026-11-07): first person plural, speaking as the business, in both languages. *(2026-11-09)*
- Citation validation moves to Phase 5 (5b), where the chat first shows citations (decided 2026-11-05).
- [x] Isolation test between businesses, end to end through the chat (6d; retrieval's own isolation tests arrive in 5a). *(2026-11-09)*
- [x] Tenant cleanup on a reused connection (6d; added 2026-11-05, from feedback on X). One test already checked business A → commit → no business on the same backend. Added as regression guards, since `set_config(..., true)` already makes them safe: A → commit → B on the same connection sees only B's rows; A → rollback, or an exception mid-request → no business sees nothing. *(2026-11-09)*
- [x] **CI on GitHub** (6e; proposed 2026-11-05, approved 2026-11-09, done 2026-11-10; details in v65). The repo is on GitHub since Phase 4 (pull requests #2 and #3), but there is no CI, and the architecture rules (18) still say "no remote yet". Today, without `TEST_DATABASE_URL` and `TEST_APP_DATABASE_URL`, the database tests are skipped, so `uv run pytest` can pass with no Row-Level Security policy tested. Proposal:
  - A GitHub Actions workflow that runs the checks of the architecture rules (20) for `apps/web` and `apps/api` on every pull request.
  - The API tests against a Postgres + pgvector service container, with the owner role and `askit_app` created as on Neon, so no Neon credentials go to GitHub. It also avoids the ~6-minute runs and the connections Neon drops mid-test (v38, v47).
  - In CI, a missing database fails the run instead of skipping its tests.
  - Rule 18 is updated in the same commit.

**Done when:** the dinosaur question and a nonexistent policy are rejected without making anything up. ✅ Checked on askit.site on 2026-11-11 (v67).

### Phase 7 — Evaluation + public demo

**Goal:** the first measured figures of quality, latency and cost, with the similarity threshold calibrated from them; then the *La Terraza* demo open to signed-up users, with the dashboard behind its own gate and errors reported to Sentry.

**Split into sub-phases (decided 2026-11-11).** The design comes first (2c) and is approved before any code. Then each sub-phase is a reviewable commit; they all live on the branch `feat/7-eval-and-demo` and reach `main` at the close, once production is configured. The order: the measurement first, so the threshold is calibrated before there are visitors; then the demo; then the dashboard gate, which sends non-owners to the demo; Sentry and the legal texts before sign-ups open.

| Sub-phase | What it delivers |
|---|---|
| **2c** ✅ | Design: the demo business selector, the La Terraza chat with its counter and its daily limit, the sign-up asked for to enter, and the dashboard not available to non-owners (see Phase 2). Approved on 2026-11-11: canvas "Askit · Fase 2c · Demo" |
| **7a** ✅ | API + data: pasted text split by its plain-line titles (v67), and the synthetic documents of La Terraza and of a second fictional business, Logística Express, loaded in development |
| **7b** ✅ | API: the answering path separated from the test chat, with top-k, threshold and model as settings; the time of each step (embedding, search, model, total) in the log; the evaluation endpoint, only in development |
| **7c** ✅ | Eval: about 30 questions in English and Spanish, the scripts that run and compare configurations, the first measurement and the calibrated threshold |
| **7d** ✅ | Prompt `answer.v3`, for the three faults the measurement found (decided 2026-11-11): an answer that only points to where the information is instead of naming it, a conclusion over the whole menu drawn from the passages found ("the cheapest dish"), and "we can't confirm it" marked as an answer. With the eval before and after. Neither streaming nor follow-ups: the measurement didn't call for them |
| **7e** ✅ | API: the demo. Demo businesses, the `demo` channel, 10 questions a day per signed-up user and a per-IP backup |
| **7f** ✅ | Web: the chat shared by Test my bot and the demo (f1, a refactor with no visible change), and the demo's pages, in two parts: the demo chat (f2a), and the selector, the dashboard notice and the way in through sign-up and the landing (f2b). Checked in the browser on 2026-11-11 |
| **7g** ✅ | API + web: the dashboard gate, a list of owners (`DASHBOARD_OWNER_IDS`); everyone else goes to the demo |
| **7h** ✅ | API + web: Sentry, the web's error pages, and the first load after Neon sleeps (v54, v59) |
| **7i** ✅ | Web: each layout sends the browser only the messages it uses (v43) |
| **7j** ✅ | Web: the privacy and data policies cover accounts and the demo; so do the terms, the live landing's FAQ and Clerk's consent box |
| **7k** ✅ | API: the waitlist's launch email, sent once, the day the demo opens. Moved from Phase 8 on 2026-11-11, so the promise of the waitlist, the landing and the data policy holds. Expanded and approved on 2026-11-12 (below); the send itself is a step of the close |
| **7l** ✅ | API: fixes from the production test (below). The demo gives a question back on any failure on Askit's side; IPs leave memory once their window has passed and stay out of the logs; document processing failures and the release reach Sentry; security headers; the OpenAPI as the API answers |
| **7m** ✅ | Web: the chat scrolls to each new answer; the limit card goes away at the reset; the language switcher keeps the query and warns before clearing a demo chat; small fixes on mobile and in Conversations |
| **7n** ✅ | Web: Sentry without file names or thrown text, no framing and other security headers, less JavaScript per page |
| **7o** ✅ | Web: Clerk in «tú», the 404 rendered on the server, SEO tags, `DEPLOYMENT.md` and the design system page |
| **7p** ✅ | API + web: texts Carlos approves. ImprovMX and Gmail in the policies, Bucaramanga, and the live pricing |
| **Close** ✅ | Production: variables, migration, La Terraza on Neon `main`, sign-ups open, the landing in `live` mode; merge into `main` |

- [x] Set of ~30 questions with expected answers, **in English and in Spanish**: easy, ambiguous, unanswerable, off topic, attempts to mix businesses (a prompt injection among them), and follow-ups that depend on the previous question (Phase 5 answers each question on its own); the demo's fixed suggested questions too (7c).
  - Each question has its language, its category, the results accepted (answered, not in the documents, off topic), the expected sources (file and section or row), the facts the answer must contain and, for a follow-up, the question before it. Answers are judged by these rules, with no model as judge. Carlos reviews the set before the first measurement.
  - The documents and the questions are written together, so the undocumented ones (parking, bitcoin, deliveries to Leticia) stay undocumented.
- [x] Metrics per question: correct answer?, relevant source?, the facts, the language, latency, tokens, cost, and the best relevance found (7c).
  - Decide what latency means (found in recordings, 2026-11-07): the usage line shows the search and the model, not the whole wait the person sees. Today `latency_ms` goes from the question's embedding to the citation check; it leaves out the sign-in check, storing the message and the hop from the web to the API. 7b times each step and 7c compares them with the time the script waits. An answer also took 7 s now and then, with a single call: to measure.
  - Measured (7c, v72): the answer's time in the API is p50 1.6 s and p95 2.2 s, about three quarters of it the model; no answer took 7 s. The script waited about 0.5 s more, the request and the database's round trips from Colombia to Neon in Virginia, which production doesn't have. The usage line keeps showing the answer's time in the API.
- [x] Repeatable script to compare configurations: top-k, threshold and model through the evaluation endpoint; chunking by running it before and after a reindex (7b, 7c). The embeddings comparison (Voyage against Gemini, 7.1) moves to after the public demo, optional (decided 2026-11-11).
- [x] With the first measurement (7c): `SIMILARITY_THRESHOLD` calibrated (0.30 since 6b; 0.18 since 7c); the eval threshold a pull request must keep (architecture rules, 18 and D14); the measured tokens and cost in 10.3; and the decisions on latency, streaming and follow-ups.
- [x] Answer streaming, only if the measured latency calls for it (moved from Phase 5 on 2026-11-05). Proposal: only if the total time's 95th percentile goes over about 5 s. An answer is checked before it's shown, so it would stream its stages ("Searching…", "Writing…"), not its words. **Not needed** (decided 2026-11-11): the p95 is 2.2 s.
- [x] Follow-up questions, only if the measurement calls for it: search with the conversation's previous question and pass it to a new prompt version, with the eval before and after. **Not now** (decided 2026-11-11): 3 of the 4 follow-ups of the set pass without context, since the search finds their passage anyway; only "Which of those are desserts?" fails every time. To revisit with the questions the demo receives.
- [x] Sign-up required to enter the demo (Clerk sign-in exists since Phase 4). Before opening sign-ups, the dashboard needs its own gate: otherwise every signed-up user gets a business. Decided 2026-11-11: a list of the owners' Clerk ids in the API (`DASHBOARD_OWNER_IDS`). Anyone else gets 403 `DASHBOARD_NOT_AVAILABLE` on every dashboard endpoint, no business is created for them, and the web sends them to the demo. Phase 8 replaces the list with the subscription (7g).
- [ ] Demo with *La Terraza* for signed-up users only; limit of **10 queries per day per signed-up user** (and per-IP rate limit as a backup); fixed documents; interface, greeting and suggested questions in both languages; protected admin panel. Note: this limit is **different** from the 10-questions-per-day cap on the Pro plan owner's test chat (see 10.3) (7e, 7f).
  - **La Terraza is a regular business** of a second Clerk account of Carlos's, on the owner list (decided 2026-11-11). Its documents are uploaded and managed from the dashboard, which is the protected admin panel, and the demo's questions show in its Conversations, in the `demo` channel. A script marks it as a demo business (`demo_slug`), so another demo business in Phase 9 is data, not code. A demo business is public because of that mark: the demo doesn't check that the business belongs to the person asking (architecture rules, 8, updated in 7e).
  - **Its documents** are synthetic and in Spanish, in four formats (the menu in CSV, an FAQ in Markdown, the policies in Word, opening hours and location in a text file), committed in `eval/businesses/la-terraza/documents/`: the same copy feeds the demo and the evaluation, so the evaluation measures what visitors get.
  - **The limit counts every question sent,** refusals included, so "X left today" is predictable (decided 2026-11-11). A question that fails on Askit's side gives its place back. It resets at 00:00 UTC, and the demo shows that time in the visitor's time zone.
  - **Before the model** (architecture rules, 17): the per-IP backup, then the daily limit, then the similarity threshold. The question goes through a server action with the session, the internal secret and the visitor's IP, like the waitlist, so the per-IP backup can trust the IP.
  - **What's stored:** each question and its answer in the `demo` channel, with no visitor data; the daily count per account in a table of its own, without `business_id` (architecture rules, 16). The visitor sees the passages without relevance or cost (design 2b).
  - **Texts:** the demo's name, greeting and fixed suggested questions are in the web's messages, in both languages: they're Askit's content, not an owner's.
- [x] **Sentry** for the web and the API, before the public demo (architecture rules, 15): no request bodies, question text, document content or local variables in the reports; the web's error pages (`error.tsx`, `global-error.tsx`; v53) (7h).
- [x] Earlier follow-ups due before the public demo: pasted text split by its plain-line titles (v67, 7a, done 2026-11-11); each layout sends only its messages (v43, 7i, done 2026-11-11); the first load after Neon sleeps (v54, v59, 7h: investigated 2026-11-11, not reproduced, no change).
- [ ] The privacy and data policies cover sign-ups (the account's email, through Clerk), the demo's questions, the daily count and Sentry (7j, done 2026-11-12). In Clerk's production instance: public sign-up, bot protection and consent to the terms and the data processing policy (close).
- [x] **Production deployment document** (`DEPLOYMENT.md`, separate from this plan). Created at the first production deploy (Phase 3) and updated since; Phase 7 adds Sentry, the new variables, the demo's admin account and the open sign-up. See 7.3.

**Evaluation endpoint (decided 2026-11-11):** `POST /eval/ask` exists only when `EVAL_ENDPOINT_ENABLED=true`. It's false by default and never set in production, so production doesn't register it at all. It stays out of the OpenAPI, so CI's comparison with `schema.d.ts` doesn't depend on it; it takes the internal secret and stores nothing. It takes a business id, a question and, optionally, `top_k`, `similarity_threshold` and `model`, and returns the result, the refusal's kind and reason, the passages with their relevance, the tokens, the cost and the time of each step. The scripts in `eval/` call it like a client (architecture rules, 1 and D16). A second fictional business, Logística Express, is loaded in Carlos's development business, so the questions that try to mix businesses have another business to cross into.

**The waitlist's launch email (7k, expanded and approved on 2026-11-12).** Everyone on the waitlist gets one email, in the language they signed up in, the day the demo opens, as the data policy, the landing's FAQ and the waitlist's confirmation promise. Nobody gets it twice, even if the send runs again or stops halfway. API only: the web doesn't change.
- **`email/`:** an `EmailSender` protocol and its Resend implementation over the HTTP API, with no SDK, like Voyage and DeepSeek. It retries on rate limits and server errors, and sends one idempotency key per person, so a retry never sends twice.
- **The template,** in Spanish and English (architecture rules, 12): subject, text and a plain HTML with no images or tracking, picked by each entry's language. It greets by name, escaped in the HTML.
- **Migration 0008:** `waitlist_entries.launch_email_sent_at`, empty until the email goes. No new grant for `askit_app`.
- **`scripts/send_launch_email.py`,** run as the owner role, like `set_demo_business.py`:
  - `--dry-run` counts who is left, by language, and sends nothing;
  - `--test-to <address>` sends both languages to one address without touching the table, for review;
  - `--send` sends to whoever hasn't had it and marks each one as it goes, up to `--limit` (100 by default, Resend's free daily cap). A new run picks up where the last one stopped. (Approved as the default with no option; built behind its own flag, so a run without options never sends.)
  - Its logs carry ids and counts, never an address or a name (architecture rules, 16).
- **Variables:** `RESEND_API_KEY` and `EMAIL_FROM`, read only by the script for now; Phase 8's limit warnings will bring them into the API. In `.env.example` and `DEPLOYMENT.md`.
- **Tests:**
  - the template in both languages, with the right link and the name escaped;
  - only those without the email get it, in their language, and a second run sends nothing;
  - a failure leaves that person pending and the rest go on;
  - the Resend client, with a fake transport;
  - no log carries an address.
- **Gates:**
  - **Resend, by Carlos:** the account (free plan); the domain `askit.site` (us-east-1) with the DNS records Resend shows, in Hostinger (DKIM `resend._domainkey`, and MX and SPF on the subdomain `send`; ImprovMX's records at the root stay as they are) plus a DMARC record (`_dmarc`, `p=none`); open and click tracking off; a sending key in `apps/api/.env`.
  - **A test** in both languages to Carlos's inbox: it lands in the inbox, the link works, and a reply reaches `hola@askit.site`.
- **The text, approved on 2026-11-12** (Spanish; the English is its translation). Subject «La demo de Askit ya está abierta»:
  > Hola, {nombre}: Te inscribiste en la lista de espera de Askit y te prometimos un solo correo, el día que abriera la demo. Hoy es ese día. En la demo le preguntas a La Terraza, un restaurante ficticio, y su asistente responde solo con los documentos del restaurante: te muestra de qué pasaje sale cada respuesta y te avisa cuando algo no está. [Probar la demo] → askit.site/es/demo. Es gratis: creas una cuenta con tu correo y tienes 10 preguntas al día. Carlos, de Askit. *Recibes este correo porque te uniste a la lista de espera de Askit. Es el único que te enviaremos. Si quieres que borremos tus datos, responde a este correo.*
- **Done when:** the domain is verified in Resend, the test arrived right in both languages, and the API's checks pass.
- **At the close:**
  1. Migration 0008 runs in the pre-deploy.
  2. After `LANDING_MODE=live`, when the waitlist form is gone: `--dry-run` against Neon `main`, which also gives the count, then the send, with a production key for that command only. With more than 100 people, the send spreads over several days.
  3. The send's date goes in the plan: the waitlist is deleted at most six months later (data policy; a follow-up).

**Fixes from the production test (7l–7p, planned 2026-11-12).** The end-to-end test in production on 2026-11-12 (changelog, v84) found 20 bugs, 2 of them medium and none critical. They're fixed before the merge that publishes the live landing.
- **One branch,** `fix/7-production-findings`, created from `main` (Carlos's choice), with one pull request at the end. Its merge deploys the API and the web, and the web goes out in `live` mode (`LANDING_MODE=live` is already set in Vercel), so it waits for 7p.
- **7l, API:**
  - **The demo's question back:** the answer gets a time cap under the web's 60 s wait (50 s), and any failure after the question is reserved gives it back: the cap, a database error while storing the message, not only Voyage's or DeepSeek's errors. Until now, a question the web gave up on was announced as not counted, but the API counted it.
  - **IPs:** the rate limiters forget an IP once its window has passed (10 minutes for the waitlist, 1 hour for the demo), checked every minute, not only beyond 10,000 keys, so an IP stays in memory "for a short time", as the policies say. uvicorn's access log goes off: it wrote the caller's IP and the path with its query, and its lines could ride along in a Sentry report.
  - **Sentry:** an unexpected failure while processing a document is reported (its type and stack, never the document), and the API's events carry the deployed commit as their release, from `RAILWAY_GIT_COMMIT_SHA`, which Railway sets on deploys from GitHub.
  - **Headers:** `Strict-Transport-Security` (two years, without subdomains) and `X-Content-Type-Options: nosniff` on every response.
  - **The OpenAPI as the API answers:** the 403 `DASHBOARD_NOT_AVAILABLE` on every dashboard operation, not only `/businesses/me`; the API's 422 body on the three operations that showed FastAPI's; malformed JSON reported as `body`, not as a character's position; `WWW-Authenticate: Bearer` on a 401. `schema.d.ts` is regenerated.
- **7m, web, the chat and the demo:**
  - **The chat:** a new question scrolls into view, so its answer reads from its start and the box to ask stays at hand, in Test my bot and the demo; without the motion when reduced motion is on.
  - **The daily limit:** its card goes away by itself at the reset, and a page that opens at the limit doesn't offer to open sources that aren't on screen.
  - **The language switcher:** it keeps the address's query, and a `redirect_url` follows the new language. In the demo chat with answers on screen, it first warns that changing the language clears the conversation; the questions left don't change. Keeping the conversation was ruled out (decided 2026-11-12): the browser may not store it (architecture rules, 11), and fetching it from the server would tie it to the account, while the demo's conversations are stored without visitor data.
  - **Small ones:** the segmented buttons 44 px tall on mobile (architecture rules, 13); a fade at the edge of the suggestion row that scrolls sideways; the Conversations footnote without «Unanswered questions», which Phase 8 builds.
- **7n, web, privacy, security and weight:**
  - **Sentry:** click breadcrumbs without the button's label, which can hold a file name; the text of a thrown non-`Error` removed; `global-error.tsx` doesn't report a server error a second time.
  - **Headers:** no framing (`X-Frame-Options: DENY` and `frame-ancestors 'none'`; the widget's page allows its domains in Phase 8), `nosniff`, `Referrer-Policy` and `Permissions-Policy`.
  - **Weight:** the public variables checked without Zod; Sentry's tracing, debug and Replay code left out of the bundle; Clerk's texts sent once per page instead of twice. Measured before and after.
- **7o, web, SEO, the 404, Clerk and docs:**
  - **Clerk:** the sign-in and sign-up screens in «tú», with no English left (a follow-up since v39).
  - **The 404:** the translated page rendered on the server, with its language, title and text without JavaScript, also for an address with a dot.
  - **SEO:** a canonical link on the landing; hreflang only in the HTML; Open Graph tags on the legal pages; `og:locale` as `en_US` and `es_CO`.
  - **Docs:** `DEPLOYMENT.md` names `rsend` as Resend's return path (7k's test emails went through `rsend.askit.site`), says both `send` and `rsend` are needed, and lists `www` in `ALLOWED_ORIGINS`, as production has it; `/es/design-system` in Spanish.
- **7p, API + web, the texts Carlos approves before the code:**
  - **ImprovMX and Gmail:** named in the privacy and data policies. `hola@askit.site`, the channel for Ley 1581 requests and the address the launch email's replies reach, goes through ImprovMX to a Gmail inbox.
  - **Bucaramanga** (decided 2026-11-12): the domicile and the courts in the terms, the domicile in the data policy, and where Askit is run from in the privacy policy. The footer already says it.
  - **The live pricing** (decided 2026-11-12, replacing v60's choice): the Pro plan is coming soon, and the billing line speaks of when it opens.
  - **Dates and version:** the three documents and `DATA_POLICY_VERSION` move to the day of the change, the API first. The launch email goes after this merge.
- **Not now** (decided 2026-11-12): a full Content-Security-Policy, to plan in report-only mode first; `includeSubDomains` in HSTS, which binds every subdomain for two years.
- **Still open:** `/docs` and `/redoc` public in production; a DMARC report address (`rua`); list answers cut short by top-k (a quality matter, with the eval); the pasted text's reindex in Carlos's business.
- **Checks:** each sub-phase runs the checks of the apps it touches; 7m–7o are also checked in the browser in both languages, light and dark, at 390, 834 and 1440 px.
- **Done when:** every fix above is in `main`, CI passes, and the live landing is checked in production.

**Commits:** one per sub-phase, two where a refactor or an API change goes first: 7a `fix(ingestion)` and `feat(eval)` (the documents); 7b `refactor(chat)` and `feat(eval)` (the endpoint); 7c `feat(eval)` (questions and scripts), `docs(eval)` (the measurement) and `docs(rules)` (the eval threshold); 7e `feat(api)`; 7f `refactor(web)` (f1) and `feat(web)` (f2a and f2b, one each); 7g `feat(api)` and `feat(web)`; 7h `feat(api)` and `feat(web)`; 7i `perf(web)`; 7j `chore(api)` (the data policy's version) and `feat(legal)`; 7k `feat(api)` (the launch email); 7l–7p `fix`, one commit per logical change where the files allow it. Each one with the plan's update.

**Needs from Carlos:** approving 2c; reviewing the documents (7a) and the question set (7c); a second Clerk account in development (7a) and in production (close); the decisions after the first measurement (7c); a Sentry account with two projects and their DSNs (7h); approving the legal texts (7j, done 2026-11-12); the Resend account, its domain and a key, and approving the launch email's text (7k; the text approved 2026-11-12); approving 7p's texts, the policies and the live pricing. At the close: Railway on a paid plan (its trial ends around 2026-12-04); the new variables in Railway and Vercel **before** the merge (`DASHBOARD_OWNER_IDS`, `DEMO_QUESTIONS_PER_DAY`, the calibrated `SIMILARITY_THRESHOLD`, the Sentry DSNs; without a required variable the API won't start, v67); opening sign-ups in Clerk, with bot protection and the consent box (`DEPLOYMENT.md`, Clerk); Voyage's training opt-out and the opt-out request to DeepSeek, before the demo opens (7j; both done 2026-11-12, DeepSeek's reply pending); `LANDING_MODE=live`; DeepSeek's balance and spending alert. Google sign-in stays off (decided 2026-11-11): turning it on later needs Carlos's own OAuth client from Google Cloud and a line in the policies first.

**Outside Phase 7:** the embeddings comparison (after the demo, optional); the "Create your assistant" CTA, the widget and the link, the Pro plan's limits, the spam block and the contact channel (Phase 8); the landing's demo video (moved from Phase 3), recorded right after the close, with the demo in production; more demo businesses (Phase 9).

**Done when:** there are measured results and the public demo is online.
- **Measured:** the baseline and the comparisons in `eval/results/`, `SIMILARITY_THRESHOLD` calibrated, the eval threshold in the architecture rules (18) and 10.3 with real costs.
- **On askit.site:** a new account signs up, picks La Terraza, asks in Spanish and in English and gets answers with their source and passage; a refusal makes nothing up; the counter goes down and the 11th question is blocked until 00:00 UTC; that account can't enter the dashboard and ends up in the demo; Sentry gets a test error from the web and one from the API, without the question's text.

### Phase 8 — SaaS: sign-up, subscription and customer dashboard
- [ ] **Polar.sh** seller account approved (applied for right after Phase 3, because it requires the published landing).
- [ ] **Pro** plan checkout via Polar from the same Clerk account + webhooks that turn access on/off.
- [ ] CTA in the demo: "Create your assistant" → sign-up → payment.
- [ ] Customer dashboard: create their business after payment (until then it's created on the first dashboard visit, Phase 4), upload documents, configure name and greeting (in both languages), test their bot.
- [ ] Contact channel in Assistant, added to the "on topic, but not documented" reply and never to the off-topic one (section 6; moved from Phase 6 on 2026-11-09). The off-topic reply and hint name the business once it has a name (design 2b).
- [ ] Channel for the business's customers: **public link** (`askit.site/c/<business>`) + **embeddable widget** for websites (`<script>`). See 5.5.
- [ ] Dashboard: copy the widget snippet, configure allowed domains and appearance.
- [ ] Dashboard: card shadow switcher in Account (no shadow / typical / optimized). Saved to the user's account, applied with a CSS variable (`--card-shadow`) and changes instantly, without reloading.
- [ ] Plan limits enforced in the backend (2,000 questions/month, 10 test questions, spam block; the 10 MB storage limit is enforced since Phase 4). See 10.3.
- [ ] Terms of service and privacy policy, in English and Spanish.

**Done when:** a new user can sign up, pay, upload their documents and share their bot with a link.

### Phase 9 — More demo businesses
- [ ] Add 2 fictional businesses reusing the same engine.
- [ ] Show on video that they don't get mixed up.

### Post-MVP — Services
See section 10.

---

## 9. LinkedIn content

**Editorial pattern:** real problem → what I tried → what I changed → visible result → why it matters.
**Alternate:** posts for non-technical people (business owners) and more technical posts (recruiters and developers).
**Start early:** don't wait for the app to be finished; the design system itself is already content.

| Post topic | What the video shows |
|---|---|
| The problem | Generic chatbot vs one that checks the real policies |
| Made-up price | Without RAG the model makes up a price; with RAG it shows the real one and its source |
| What RAG is | A question, the chunks found and the answer, in plain words |
| Reducing made-up answers | A question with no answer in the documents and how the system recognizes it doesn't know |
| Off topic | The dinosaur question and how it's rejected |
| Better retrieval | Same question with barely relevant chunks vs with useful context |
| Not mixing businesses | A query to the restaurant that never retrieves the clinic's policy |
| Controlling costs | Tokens and cost per query with different configurations (real measurements) |
| Better speed | Response time before and after an optimization |
| Designing a good UI | A non-technical person uploads documents and tries the assistant |

---

## 10. Business model

### 10.1 SaaS (main)

**Flow:** landing → sign-up (Clerk) → demo with *La Terraza* → "Create your assistant" → payment (Polar, same account) → own dashboard.

| Item | Decision |
|---|---|
| Authentication | **Clerk** (login only) |
| Plans | **A single plan: Pro** |
| Billing | **Polar.sh** (Merchant of Record) |
| Free trial | **The demo** (*La Terraza*), with Clerk sign-up to enter and **10 queries per day per user**. No trial: if they like it, they pay right away |
| Price and limits | **USD 19.99/month**. Limits in 10.3 |

**Why not Clerk Billing:** it only uses Stripe, and Stripe doesn't accept businesses in Colombia without setting up a company in the US or the UK. Also: USD only, doesn't handle taxes, isn't a MoR, doesn't support 3D Secure (those payments fail) and doesn't allow refunds. A MoR handles billing and taxes and pays out to Colombia by bank transfer or PayPal.

### 10.2 Services (complementary)

Virality isn't needed: one conversation with a company that has the problem is worth more than lots of likes.

| Service | What it includes |
|---|---|
| Proof of concept | Adapt the chatbot to a business's documents and check whether it resolves their frequent questions |
| Custom implementation | Configure sources, adapt the look and deploy a version for their customers |
| Maintenance and improvement | Add documents, review wrong answers, evaluate quality, control usage cost |

Prices are set after validating the scope with potential clients (they depend on query volume, integrations and privacy requirements).


### 10.3 Pro plan: price, limits and protection

| Item | Decision |
|---|---|
| Price | **USD 19.99/month** |
| Documents | Unlimited, as long as the total doesn't exceed **10 MB** per account |
| Invalid formats | Rejected with a message that names the file and lists the accepted formats (PDF, TXT, MD, DOCX, PPTX, XLSX, CSV) |
| Customer questions | **2,000 per month** (calculation below) |
| Test chat (Test my bot, the owner's) | Doesn't count toward the limit; cap of **10 questions per day** |
| Public demo (*La Terraza*) | Not part of the Pro plan: it's the free trial. **10 queries per day per signed-up user** (Clerk). It's a different limit from the test chat: that one is the owner testing their own bot; this one is any signed-up user trying *La Terraza* |
| When limits reset | Daily ones (10 demo queries, 10 test chat questions) at **00:00 UTC**, the same for everyone; the dashboard shows that time in the user's time zone. The monthly one (2,000) follows the subscription's **Polar billing cycle**, not the calendar month (decided 2026-11-03) |
| On reaching the limit | The chat is blocked until the next billing cycle. The visitor sees "Chat isn't available right now", without the contact channel. The owner gets an email and a dashboard notice at **80%** and **100%** |
| Spam | **1 hour** block (see below) |

**Calculation of the 2,000 questions** (prices checked on 2026-10-21, and again on 2026-11-05):
- **LLM:** DeepSeek V4.1 Flash (`deepseek-flash`) costs USD 0.30 per million input tokens and USD 1.20 per million output tokens at peak hours (01:00–04:00 and 06:00–10:00 UTC, Monday to Friday); off-peak it's half. Input DeepSeek already holds in its cache costs USD 0.006 per million at peak. Measured in Phase 7 (`eval/results/`, 2026-11-11, top-k 8): an answer uses about 1,300 input tokens (the prompt and 8 passages) and 75 output tokens. It cost 85 micro-USD off-peak, with most of the input served from the cache; with no cache and at peak, about USD 0.00048. 2,000 questions ≈ **USD 1/month** in the worst case (the estimate before measuring was 4,000 input and 300 output tokens, USD 3.2). Questions rejected by the similarity threshold don't call the LLM, so they cost 0. `deepseek-v4-pro` cost 4.2 times as much with no gain in the evaluation.
- **Embeddings:** Voyage, within the free plan.
- **Polar:** the Starter plan charges 5% + USD 0.50, plus 1.5% if the card isn't from the US, i.e. ≈ USD 1.80 per charge. On top of that come the payout costs to Colombia (USD 2/month, plus 0.25% + USD 0.25 per payout and up to 1% currency conversion).
- **Result:** of USD 19.99, ≈ USD 18 remain; minus about 1 for the LLM, ≈ **USD 17 margin per customer** before fixed infrastructure (Railway, Neon, Vercel), which is shared across everyone. Revisited with the tokens measured in Phase 7 (2026-11-11); it was USD 15 with the first estimate.

**Spam protection in the chat:**
- **What counts as spam:** more than ~8 messages per minute, or the same message 3 times in a row. Thresholds are tuned with real usage.
- **Block:** 1 hour, applied at once to every available identifier.
  - **Widget or link visitor** (anonymous): a visitor ID signed by the server and stored in the browser (cookie), plus the IP.
  - **Demo user:** their Clerk ID, plus the IP.
- **IP alone isn't enough**, and it's blocked with a higher threshold: many people share an IP (the restaurant's wifi, a mobile network), and blocking by IP alone would affect legitimate customers. Combining visitor ID, account and IP is the safest: clearing cookies isn't enough to get around the block, and a shared IP doesn't block everyone.
- Blocked messages don't count toward the 2,000 limit.

---

## 11. Open decisions

- [x] Project name: **Askit**. Domain bought: **askit.site**.
- [x] Demo business for v1: **restaurant** (*La Terraza*).
- [x] Stack: **Option A** — Next.js + Python/FastAPI.
- [x] LLM: **DeepSeek** (for now).
- [x] Embeddings model: **Voyage `voyage-4`** (plan B: Gemini Embedding, free tier).
- [x] Hosting: frontend on **Vercel** (domain at Hostinger with DNS to Vercel), Python on **Railway**, Postgres on **Neon**.
- [x] Language: **English and Spanish**, both the app and the content. **Everything a person sees goes in both languages** (see 5.6, 2026-11-03). The bot answers in the language it's asked in (Voyage is multilingual; include questions in both languages in the evaluation set).
- [x] Optional **business type** field on the waitlist: yes.
- [x] RAG: **by hand** — each format's own library for ingestion (no framework), query by hand (see 7.2). *(updated 2026-11-04)*
- [x] Model: **SaaS** with a single plan; login with **Clerk**.
- [x] Billing provider (MoR): **Polar.sh**.
- [x] Plan name: **Pro**.
- [x] Pro plan price: **USD 19.99/month**. Limits in 10.3; revisited with the real costs from Phase 7.
- [x] Trial: **the public demo is the free trial**; no trial period. If they like it, they pay right away.
- [x] Tool for the UI designs: Claude's design canvas ("Askit UI concept").
- [x] App design system: **Lime / Neutral** (light mode). Tokens in Phase 1.
- [x] The landing also uses **Lime / Neutral** (the dark v4 is discarded).
- [x] Pro dashboard: **white cards**; the user picks the shadow with a 3-option control: **no shadow**, ***typical*** and ***optimized***.
- [x] Default card shadow: **no shadow**.
- [x] On reaching the question limit: **the chat is blocked** and the owner is notified (see 10.3).
- [x] The test chat **doesn't count** toward the limit; it has its own cap of **10 questions**.
- [x] The 10 test questions are **per day**.
- [x] Bot tone: **neutral and brief**.
- [x] Widget and public link with each business's **color and logo**.
- [x] Mobile: the bottom bar holds the 5 main sections; the tools (including Account and Support) go in a side menu with a hamburger button.
- [x] Repository: **monorepo** `askit` without Turborepo or Nx — `apps/web` (Next.js + TS, Vercel), `apps/api` (Python + FastAPI, Railway), `docs/`, `eval/`, `README.md` (see 7.4). *(2026-11-02)*
- [x] Email: **Resend** (see 7.3). *(2026-11-02)*
- [x] **"How to prepare your documents"** guide: yes, next to the upload area (see 5.4). *(2026-11-02)*
- [x] *La Terraza* demo limit: **10 queries per day per signed-up user**; different from the owner's test chat cap (see 10.3). *(2026-11-02)*
- [x] Contact channel: when the bot doesn't know something on topic, **it offers the business's channel** if configured; when the monthly limit is reached the chat is blocked without showing it (see section 6). *(2026-11-02)*
- [x] Logo: **"Bubble bot"** (option 21) and brand kit v1 approved (see 1.4). *(2026-11-02)*
- [x] Tagline: **"Respuestas reales, 24/7."** *(2026-11-02)*
- [x] English tagline: **"Real answers, 24/7."** *(2026-11-03)*
- [x] Polar.sh account: applied for **right after Phase 3**, because it requires the published landing. *(2026-11-02)*
- [x] Design system with **dark mode**; light stays the default; light / dark / system theme (see 1.5). *(2026-11-03)*
- [x] Only the **API** touches the database, including the waitlist; all emails go out from the API (see 7). *(2026-11-03)*
- [x] Original files in **Cloudflare R2** (private bucket), deleted with the document or the account (see 7 and Phase 4). *(2026-11-03)*
- [x] **Row-Level Security** in Postgres as a second barrier for per-business isolation (see 7). *(2026-11-03)*
- [x] Daily limits at 00:00 UTC; monthly limit follows the Polar billing cycle (see 10.3). *(2026-11-03)*
- [x] Clerk sign-in for the dashboard moves to **Phase 4**; the sign-up required for the demo stays in Phase 7. *(2026-11-04)*
- [x] **One business per Clerk account** in the MVP. *(2026-11-04)*
- [x] Embeddings with **1024 dimensions** (`voyage-4` default). *(2026-11-04)*
- [x] Phase 4 reaches `main` at its close; the dashboard is **invite-only** in Clerk until Phase 8. *(2026-11-04)*
- [x] PDF library: **`pypdf`** (BSD); `pymupdf` is AGPL-3.0 (ADR 0002). *(2026-11-04)*
- [x] Phase 5 split into the design sub-phase 2b, sub-phases 5a–5g and a production close; 2b also designs Test my bot's comparison (moved from 2c) and Conversations. *(2026-11-05)*
- [x] No answer streaming in Phase 5: an answer is checked before it's shown. Streaming moves to Phase 7, only if latency calls for it. *(2026-11-05)*
- [x] Each question is answered on its own in Phase 5; follow-ups join the Phase 7 question set. *(2026-11-05)*
- [x] Conversations shows the test chats from Phase 5, marked as tests; the customer channels join in Phases 7 and 8. *(2026-11-05)*
- [x] Suggested questions in Phase 5: proposed by Askit from the documents; the owner can edit them in Phase 8. *(2026-11-05)*
- [x] The 10 test questions per day stay in Phase 8. *(2026-11-05)*
- [x] Design 2b approved (canvas "Askit · Fase 2b · Chat"): a source opens its passage with the sentence the answer relies on highlighted, an exact quote the model returns with each citation; a quote that isn't in its passage only loses its highlight. *(2026-11-05)*
- [x] Test my bot has two modes, with documents and side by side; the answer without documents only shows next to the real one, marked in red. *(2026-11-05)*
- [x] Each answer stores its cost in micro-USD when it's written, at the peak or off-peak price of that moment, instead of computing it each time it's shown. *(2026-11-05)*
- [x] Phase 7 split into the design sub-phase 2c, sub-phases 7a–7j (7d only if the measurement calls for it) and a production close. *(2026-11-11)*
- [x] Dashboard gate until Phase 8's subscription: a list of the owners' Clerk ids in the API (`DASHBOARD_OWNER_IDS`); anyone else goes to the demo. *(2026-11-11)*
- [x] La Terraza is a regular business of a second Clerk account, marked as a demo business by a script; the dashboard is its admin panel. *(2026-11-11)*
- [x] The demo limit counts every question sent, refusals included; one that fails on Askit's side gives its place back. *(2026-11-11)*
- [x] The embeddings comparison (Voyage against Gemini) moves to after the public demo, optional. *(2026-11-11)*
- [ ] Renewal price of the askit.site domain: left for later.
- [ ] Where the user picks the light / dark / system theme (proposal: Account → Appearance) and whether the landing and the widget offer it too.

---

## 12. Changelog

- **2026-11-03 (v32)** — Phase 3 finished: the landing is live at askit.site (Vercel) and stores sign-ups through the API at api.askit.site (Railway, US East) in Neon (`askit` project, branches main/dev/test; the API connects as `askit_app`, which can't bypass RLS). Decisions: a single email (the launch notice), no confirmation email at sign-up; the site always opens in English; the visual demo moves to Phase 7; terms, privacy, data policy and refunds published in both languages, with the controller domiciled in Bogotá D.C.; `hola@askit.site` forwards to the owner's inbox. Follow-ups listed under Phase 3. Next: apply for the Polar.sh seller account.
- **2026-11-03 (v32, cont.)** — Phase 2 split into sub-phases 2a–2d, each designed right before the phase that builds it; the Pro dashboard is built one section per phase (Phases 4–8). Local Docker Postgres + pgvector is added only when it pays off (most likely Phase 4, for the isolation and RLS tests); until then development uses the Neon `dev` and `test` branches.
- **2026-11-04 (v33)** — Sub-phase 2a approved: the Documents section of the Pro dashboard is designed in a new canvas, "Askit · Fase 2a · Documents" (19 boards). It covers desktop, tablet and mobile with documents (EN / ES); the empty and loading states; and rejected file, 10 MB full and confirm delete, on desktop in EN / ES and on mobile in ES. Decisions: the dark KPI card shows storage used ("X MB of 10 MB · Pro plan") instead of a document count. The upload zone shows "10 MB in total", with no per-file limit, and shows a progress bar only while a file uploads (gone when it finishes). The "How to prepare your documents" guide follows the order of 5.4. Each row shows ready (with passages), processing, queued, uploading %, or error with a translated reason. "Re-index all documents" is removed, because re-indexing is our operation; each row keeps "Replace" (EN / ES). The brand kit v1 logo is used. Tablet is drawn only in the main state, because it shares the desktop layout; the other mobile states are drawn only in ES, the longer text, while the app supports both languages everywhere. Dark mode is not drawn and is checked in code in Phase 4. Follow-up: copy v33 to the Spanish plan. Next: Phase 4.
- **2026-11-04 (v34)** — Phase 4 expanded into sub-phases 4a–4f plus a production close, all on the branch `feat/4-document-ingestion` and merged into `main` at the close. Basic Clerk sign-in (sign in, sign out, the API verifies the session token) moves from Phase 7 to Phase 4; Phase 7 keeps the sign-up required for the demo and adds a dashboard gate before opening sign-ups. Decisions: one business per Clerk account, created on the first dashboard visit until Phase 8; Voyage `voyage-4` with 1024 dimensions; API statuses pending / processing / ready / error, with pending shown as "Queued"; no Docker yet, and tests run on the Neon `test` branch also as `askit_app`, so Row-Level Security is tested for real; the dashboard is invite-only until Phase 8. Corrections: ingestion uses each format's own library with no framework (7.2 and 11, matching the architecture rules, D17); Neon uses the direct connection and pgvector is created by the migrations. Open for 4b: the PDF library (`pymupdf` is AGPL-3.0; proposal `pypdf`). Follow-up: copy v34 to the Spanish plan.
- **2026-11-04 (v35)** — Sub-phase 4a done, on the branch `feat/4-document-ingestion`. The API verifies Clerk session tokens (development instance "Askit") and `GET /businesses/me` returns the owner's business, created on the first call. New tables: `businesses`; `documents` and `chunks` with pgvector (`vector(1024)`) and Row-Level Security for `askit_app`. Each transaction is scoped to one business, even after mid-request commits; a composite foreign key keeps each chunk on a document of its own business. How it works is recorded in the first ADR (`docs/adr/0001`), and rule 16 now also allows `set_config(..., true)`. Tests run the API as `askit_app` on the Neon `test` branch: 48 passing, including 9 isolation tests. Follow-ups: the dashboard gate before Phase 7 opens sign-ups; in 4c, test the query filter on its own. Next: 4b (extractors and chunking). Follow-up: copy v35 to the Spanish plan.
- **2026-11-04 (v36)** — Sub-phase 4b done. The API detects each upload's real format by its content: a renamed file fails with `CONTENT_MISMATCH`, an old .doc/.xls/.ppt with `UNSUPPORTED_FORMAT` (save it as .docx/.xlsx/.pptx), a damaged or password-protected file with `FILE_UNREADABLE`. One extractor per format: PDF by page, Word by heading section with tables as text, PowerPoint by slide with its notes, Excel and CSV by row with the column names (Spanish ";" CSVs and Windows text included), Markdown by heading, TXT whole. A scanned PDF or an empty file fails with `NO_EXTRACTABLE_TEXT`. Chunks never mix two pages, slides, rows or sections; long blocks split by paragraphs at up to 1,500 characters with 200 of overlap (to be measured in Phase 7). Decision: `pypdf` for PDF instead of `pymupdf` (AGPL-3.0), recorded in ADR 0002; CSV with the standard library instead of `pandas`. Synthetic La Terraza files are built in memory by the tests. Next: 4c (upload, R2, validation, 10 MB). Follow-up: copy v36 to the Spanish plan.
- **2026-11-04 (v37)** — Sub-phase 4c done. Cloudflare R2 is set up: two private buckets in Eastern North America, `askit-documents-dev` and `askit-documents`, and a token for development that can only read and write the development bucket (checked: the production bucket answers `AccessDenied`). The production token is created at the close of Phase 4. The API now lists, uploads (one file per request, for per-file progress), replaces and deletes documents, and saves a pasted text as Markdown, always for the signed-in owner's business. Each upload is checked by extension and real content, then against the account's storage (`MAX_STORAGE_MB`, 10 MB, originals included), with a lock per business so simultaneous uploads can't both pass. The original goes to R2 by ids; deleting a document deletes its chunks and its original. A document starts as pending (processing is 4d), and replacing one drops its old chunks. Requests bigger than the whole allowance are refused before being read. New error codes: `DOCUMENT_NOT_FOUND`, `EMPTY_FILE`, `INVALID_FILE_NAME`, `STORAGE_LIMIT_REACHED`, `REQUEST_TOO_LARGE`. The query filter is now tested on its own as the owner role, next to the RLS tests: 108 tests passing. Next: 4d (Voyage and the background processing). Follow-up: copy v37 to the Spanish plan.
- **2026-11-04 (v38)** — Sub-phase 4d done. After each upload, paste or replace, the API processes the document in the background: it reads the original from R2, extracts and chunks it, embeds the chunks with Voyage `voyage-4` (1024 dimensions) and saves them with the document `ready`, in one transaction. The task takes only ids, so running it twice changes nothing, and a document replaced or deleted while processing keeps the new version, or nothing. A file that can't be read ends in error at once (`FILE_UNREADABLE`, `NO_EXTRACTABLE_TEXT`); any other failure (Voyage, R2) puts the document back in the queue, up to 3 attempts, then `PROCESSING_FAILED`, which the owner solves with "Replace". Listing the documents queues again that business's documents whose task was lost in a restart (2 minutes queued, 15 processing), never crossing businesses or bypassing Row-Level Security. The design is recorded in ADR 0003. Voyage is called over its HTTP API with `httpx`, without its SDK, retrying rate limits and server errors. New: migration 0004 (`processing_attempts`), the variable `VOYAGE_API_KEY`, and a closed list of document error codes in the API (web types regenerated). The Neon `dev` branch now has migrations 0002–0004. Checked against the real development services (Neon `dev`, R2, Voyage): a synthetic document reached `ready` with 3 chunks of 1024 dimensions. 136 tests passing. Follow-ups: add a payment method in Voyage before the close (without one: 3 requests and 10,000 tokens a minute, too little for long documents); the test suite now takes about 6 minutes against Neon, and a local Postgres would make it faster. Next: 4e (sign-in and the dashboard shell). Follow-up: copy v38 to the Spanish plan.
- **2026-11-04 (v39)** — Sub-phase 4e done. Owners sign in and sign up with Clerk on Askit's own pages (`/en` and `/es`, `sign-in` and `sign-up`), in both languages and in Lime / Neutral (Clerk's styles in a CSS layer below Tailwind's utilities, with no card shadow by default). Clerk's Spanish left one text in English and used "usted"; the texts of the main screens now come from the messages files, with "tú". Clerk loads only on the dashboard and those pages: the landing makes no request to Clerk. The dashboard checks the session before rendering anything, so a signed-out visitor gets a redirect to the sign-in page in their language (HTTP 307) without seeing the dashboard; a signed-in owner who opens the sign-in page goes to Documents. Clerk Core 3 no longer recommends protecting routes in the middleware, so data reads check the session again (ADR 0004). Dashboard shell as designed in 2a: sections in top tabs (their own row on tablet) or the mobile bottom bar; tools in the desktop side rail or the side menu, with Support at the bottom (it opens an email to hola@askit.site); sections not built yet show as "Coming soon"; the account avatar opens Clerk's menu (manage account, sign out). Checked in the browser with a real account: desktop, tablet (834 px) and mobile (390 px), EN / ES, light and dark. Development sign-in methods are the instance's defaults: email (code or password) and Google. Changes: the API client that sends the owner's session moves to 4f, where it is first used; the business chip and the notifications bell in the header wait for their data (Phase 8); the dashboard has no language switcher until the Account section (Phase 8), so its language is the URL's. New variables: `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` and `CLERK_SECRET_KEY`, which Vercel needs before Phase 4 reaches `main`. Follow-up: Clerk's secondary screens (verification code, password recovery) still use its own Spanish, with "usted". Next: 4f (the Documents screen). Follow-up: copy v39 to the Spanish plan.
- **2026-11-04 (v40)** — Sub-phase 4f done, after splitting the old 4f in two (approved): 4f shows the documents and 4g adds and manages them. The dashboard now reads from the API with the owner's Clerk session token (the API client moved here from 4e); checked with a real account, the API accepts Clerk's token and creates the business on the first visit. The Documents page follows 2a:
  - Three summary cards: space used out of 10 MB (the dark card, with its bar), passages the assistant can search (from ready documents only) and documents that need attention. On mobile they slide sideways.
  - The list of all documents with format, name, size ("Pasted text" for a pasted one) and status: "Ready · N passages", "Processing…", "Queued", or an error with its reason and what to do, one message for each code the API stores.
  - Search by name (ignoring case and accents) and a status filter (All / Ready / In progress / Errors, with counts), both in the URL (`?q=…&status=…`), so a view can be shared and survives a reload.
  - States: empty (first use), loading (skeleton), connection error with retry, and no match.
  - While a document is queued or processing, the page reads the list again every 4 seconds and stops when nothing is left; each read also lets the API recover a stuck document (ADR 0003).

  Checked end to end against the local API, Neon `dev`, R2 and Voyage with synthetic documents (deleted afterwards): a CSV went from "Processing…" to "Ready · 150 passages" without reloading, and a damaged PDF showed its reason. Checked on desktop, tablet and mobile, EN / ES, light and dark. Vitest is set up (`npm test`), with 35 tests of the screen's logic. `@types/node` moves to 22, the Node version the project requires (Vitest 5 asks for it). Changes: the "Upload your first document" button of the empty state and the actions of each row arrive with 4g; the search field shows a search icon instead of a submit button, since it filters as you type. Next: 4g (upload, paste, replace, delete). Follow-up: copy v40 to the Spanish plan.
- **2026-11-04 (v41)** — Sub-phase 4g done, after splitting the old 4g in two (approved): 4g uploads and replaces files, 4h pastes text and deletes. Owners add documents three ways: "Upload files" next to the title, "Upload your first document" in the empty state, or the "Add documents" card (drag or choose; "Choose files" on mobile). Several files at once, each its own request, straight from the browser to the API with the Clerk session token. This is the dashboard's only direct call: it needs upload progress, and server actions take at most 1 MB.
  - **While a file uploads:** it shows at the top of the list with a lime bar, "Uploading · 64%" and Cancel, and counts as "in progress". When it finishes, the list is read again and the row becomes the document, "Queued" and then "Ready".
  - **Before sending:** a file is checked by its format (an old .doc/.xls/.ppt says how to save it as .docx/.xlsx/.pptx), by being empty and against the free space. Anything turned down there or by the API shows its name, the reason in plain words and the accepted formats.
  - **Replace:** each row replaces its document with the same progress, and a new version frees the old one's space.
  - **10 MB full:** uploads pause (the button disabled, a lock on the zone) with the amber notice.
  - **Layout:** the "How to prepare your documents" guide (7 cases, from best to worst) sits under the upload zone. Tablet and desktop put "Add documents" beside or above the list; mobile shows the list first and the notices at the top.

  Checked in the browser with a real account against the local API, Neon `dev`, R2 and Voyage, with synthetic files deleted afterwards:
  - 4 files dropped at once: 2 uploaded, and a .doc and a .png turned down with their messages.
  - A 662 KB text went to "Ready · 563 passages".
  - A replacement from Markdown to CSV.
  - The full state, on a local API with a 1 MB limit.

  Desktop, tablet and mobile, EN / ES. 60 Vitest tests. Changes: the rejected-file notice sits above the upload zone, not inside it; the rows use two buttons (Replace, and Delete in 4h) on mobile too, instead of a "more" menu. Next: 4h (paste text, delete). Follow-up: copy v41 to the Spanish plan.
- **2026-11-04 (v42)** — Sub-phase 4h done: the Documents screen of design 2a is complete. Both new operations are server actions, checked with Zod and sent to the API with the owner's session; neither calls the API from the browser.
  - **Paste text:** a card under "Add documents". Its title is required, up to 120 characters and on one line; its text is up to 200,000 characters, the same rules as the API. Each field says what to fix, and what was typed stays when something fails. A text that doesn't fit in the storage gets the same message as an upload. Once saved, the form empties and the document arrives queued. "Paste text" in the title scrolls to the card; on mobile it shares the width with "Upload files".
  - **Delete:** each row asks first, in a confirmation dialog: centered on tablet and desktop, a bottom sheet on mobile with the confirm button on top. The dialog is a new base component, `ConfirmDialog`, on a native `<dialog>` like the side menu, so no shadcn yet. A document already deleted elsewhere counts as deleted.
  - **Full storage:** saving text is paused too.

  Checked in the browser with a real account against the local API, Neon `dev`, R2 and Voyage: the empty form's errors; a pasted FAQ that reached "Ready · 2 passages"; cancelling with Escape; deleting from the mobile sheet, which left the account at 0 documents and 0 bytes. 76 Vitest tests. Next: the close of Phase 4 (production: Clerk invite-only, R2 and Voyage, variables in Railway and Vercel, then `main`). Follow-up: copy v42 to the Spanish plan.
- **2026-11-04 (v43)** — End-to-end test of Phase 4 before the close, in the browser with a real account against the local API and web, Neon `dev`, R2 and Voyage. The synthetic La Terraza files were deleted afterwards: the account is back at 0 documents, 0 chunks and 0 objects in R2.
  - **Signed out:** the dashboard redirects to sign-in in each language (a real 307) and the API answers 401. The landing loads nothing from Clerk. Signing out leads to the landing, and the dashboard asks to sign in again.
  - **Formats:** one file per format (PDF, DOCX, PPTX, XLSX, CSV, MD, TXT) and a pasted text reached "Ready". A .doc was turned down in the browser and a renamed file by the API. A scanned PDF ended in error with its reason. A 580 KB Markdown showed "Processing…" and turned "Ready · 600 passages" without a reload. "Queued" didn't show: the background task picked every document up at once. The header button, the upload zone and drag and drop all upload.
  - **Database and R2:** every chunk carries the business, its location (page, slide, row, section or whole document; Excel rows also name their sheet), a 1,024-dimension `voyage-4` embedding, and its accents intact. Connected as `askit_app`, Row-Level Security shows nothing when bound to another business or to none. Each document has one private object in R2, updated on replace and removed on delete.
  - **The rest:** search and status filter (kept in the URL after a reload); replace; delete (cancel, Escape, confirm); the storage limit (with a local 1 MB limit, a file was turned down in the browser and by the API); EN / ES, light / dark, mobile, tablet and desktop.
  - **Fix:** on phones 375 px wide or less, the mobile bottom bar cut "Documentos" to "Document…". Its labels no longer truncate, as in design 2a, so they stay whole down to 360 px; at 320 px, "Resumen" and "Documentos" touch.
  - **Follow-ups:** one small file once took 22 s to process, while every other took 2–3 s and it didn't happen again; the processing log should time each step (R2, extraction, Voyage, saving) so such a delay can be traced. Before the public demo (Phase 7): every page, the landing included, sends the browser all the app's messages, legal texts included; each layout should pass only the ones its client components use. Copy v43 to the Spanish plan.
- **2026-11-04 (v44)** — Phase 4 finished: the close put it in production, merged into `main` through pull request #2.
  - **Clerk:** a production instance on `askit.site`, copied from development, with its five DNS records in Hostinger (DNS, SSL and email verified). Sign-up is **invite-only** until Phase 8. Sign-in is by email, with a code or a password. Decision: Google is off in production, because it needs our own OAuth client from Google Cloud; it comes back when the demo opens sign-ups (Phase 7).
  - **Keys:** a production R2 token limited to the `askit-documents` bucket, and a production Voyage key, both in Railway. The `pk_live_`/`sk_live_` keys are in Vercel Production; Preview keeps the development keys.
  - **Deviation:** Railway wasn't reading `apps/api/railway.json`, so the pre-deploy migration never ran and the new API started on the Phase 3 schema. The pre-deploy command (`alembic upgrade head`) and the health check are now set in the service's settings, and migrations 0002–0004 ran on Neon `main` (pgvector, tables, Row-Level Security). `DEPLOYMENT.md` is corrected.
  - **Checked on askit.site:** the owner accepted the invitation and signed in. A synthetic Markdown reached "Ready · 3 passages"; its chunks were stored in Neon `main` with the business, section, a 1,024-dimension `voyage-4` embedding. Deleting it left 0 documents and 0 chunks.
  - **Follow-ups:**
    - Railway's trial ends around 2026-12-04: move to a paid plan before then, or the API goes offline.
    - `apps/api/railway.json`, which Railway never read, is deleted.
    - The production dashboard redirects signed-out visitors inside the streamed page (a `NEXT_REDIRECT` the browser follows), not with an HTTP 307 as locally; nothing of the dashboard shows, but check why.
    - Copy v44 to the Spanish plan.

  Next: Phase 5 (RAG chat with sources).

- **2026-11-05 (v45)** — Phase 5 expanded into the design sub-phase 2b, sub-phases 5a–5g and a production close, with the code on the branch `feat/5-rag-chat`. Design 2b now also covers Test my bot with the with / without comparison (moved from 2c, which keeps only the demo business selector) and Conversations, which no sub-phase designed; the test chat's daily cap is designed in 2d. Citation validation moves from Phase 6 to 5b, because the chat can only show citations it has checked. Decisions: no answer streaming in Phase 5 (it moves to Phase 7, only if latency calls for it); each question is answered on its own, and follow-ups join the Phase 7 question set; exact search per business with no vector index (ADR in 5a); DeepSeek over its HTTP API, its model in `DEEPSEEK_MODEL`; Conversations shows the test chats, marked as tests; suggested questions proposed by Askit from the documents; the 10 test questions per day stay in Phase 8. The architecture rules (17) get a note: each check before the LLM applies from the phase that builds it. Needs from Carlos: approving 2b; a DeepSeek account with about USD 5 of balance and a development key at the start of 5b. Next: 2b. Follow-up: copy v45 to the Spanish plan.

- **2026-11-05 (v46)** — Sub-phase 2b approved: Test my bot and Conversations are designed in a new canvas, "Askit · Fase 2b · Chat" (23 boards, EN / ES). Test my bot shows an answer with sources, a "not in the documents" refusal and an off-topic question on desktop, tablet and mobile, plus the mobile sources sheet; the side-by-side comparison; and the first use with suggested questions, no ready documents, searching, error and loading. Conversations shows its list and detail on desktop, tablet and mobile, and its empty, loading and error states. Decisions:
  - **Highlighted sentence:** a source opens its passage with the sentence the answer relies on highlighted. The model returns that sentence, an exact quote, with each citation (5b); a quote that isn't in its passage only loses its highlight. The architecture rules (17) now say so.
  - **Two modes:** "With documents" and "Side by side". The answer without documents only shows next to the real one, with a red border and "Made up · no source", so 5b no longer has a without-documents-only mode.
  - **Latency, tokens and cost** go under each answer, instead of the dark card of the concept.
  - **Refusals in Test my bot:** "See passages found" shows what Askit found and its relevance; "Go to Documents" leads to adding what's missing.
  - **Sources panel:** beside the chat on desktop, a bottom sheet on tablet and mobile. Relevance and cost only show in Test my bot; the demo and the widget will reuse the panel without them.
  - **Source chip:** from 28 to 40 px, the touch minimum; white inside the bubble and dark while its passage is open. It's a Phase 1 component, changed in 5d.
  - **Conversations:** a channel filter and an answer filter, conversations grouped by day, test chats marked "Test", and a question asked side by side keeps its answer without documents, folded in the detail (5c stores it). Until Phase 6 tells the two refusals apart, the answer filter has three options.

  As in 2a, the canvas is drawn in light mode only; dark mode comes from the tokens and is checked in code. Its latency, token and cost figures are examples. Next: 5a. Follow-up: copy v46 to the Spanish plan.

- **2026-11-05 (v47)** — Sub-phase 5a done, on the branch `feat/5-rag-chat`. The API can now find a business's passages for a question, and its LLM provider is ready for 5b; no endpoint uses them yet.
  - **The question's embedding:** Voyage `voyage-4` in `query` mode, the same model as the chunks, which use `document` mode.
  - **The search:** the 5 passages closest to the question, by cosine distance, with relevance = 1 − distance. It looks only in the business and only among chunks embedded with the question's model, and the id breaks ties. Exact search with no vector index, measured and recorded in ADR 0006: 3.5 ms for 1,000 chunks and 27 ms for 8,000 (a 10 MB plain-text account), on the 0.25 CU compute.
  - **Isolation, each barrier tested on its own:**
    - **Query filter alone:** as the owner role, which Row-Level Security doesn't apply to, the query's filter keeps out another business's passage identical to the question.
    - **Row-Level Security alone:** as `askit_app`, the same search with no filter finds only the bound business's passages, and nothing when no business is bound.
  - **DeepSeek:** `LlmProvider` and its DeepSeek client over HTTP with `httpx`.
    - **The call:** JSON output, thinking off and temperature 0. Each call returns its tokens (cached input included) and its latency.
    - **Retries:** rate limits, server errors and network failures are retried twice, after 1 and 3 seconds. A 402 (balance used up) is never retried.
    - **Checked in DeepSeek's documentation on 2026-11-05:** the models are `deepseek-flash` (V4.1 Flash) and `deepseek-v4-pro`; thinking is on unless the request turns it off; the prices of 10.3 are unchanged, half off outside the peak hours.
  - **Tests:** 159 passing on the Neon `test` branch, the API as `askit_app`.
    - **Missing URLs:** both test URLs were missing from `apps/api/.env`. `TEST_DATABASE_URL` (the owner) came from Neon, and `TEST_APP_DATABASE_URL` from the password script, which rotated `askit_app`'s password on the `test` branch only.
    - **A dropped connection:** a first full run had 3 failures and 1 error, all from connections Neon closed in the middle of a test, in document tests this sub-phase didn't touch. They passed when run again, and so did a second full run.
  - **For 5b:**
    - `DEEPSEEK_API_KEY` and `DEEPSEEK_MODEL` arrive with the endpoint that uses them, and so does Carlos's development key.
    - Proposal for the cost in micro-USD: the peak or off-peak price of the moment of the answer. Chinese public holidays aren't tracked, so an answer on one counts at the peak price, never below what it cost.

  Next: 5b. Follow-up: copy v47 to the Spanish plan.

- **2026-11-05 (v48)** — Sub-phase 5b done, on the branch `feat/5-rag-chat`. `POST /chat/test` answers Test my bot's questions; the web uses it in 5d.
  - **The answer:** the 5 closest passages (5a) go to DeepSeek `deepseek-flash` with the versioned prompt `answer.v1`, which treats the passages and the question as data. DeepSeek answers in JSON:
    - the answer;
    - whether it could answer;
    - the question's language;
    - each cited passage, with the exact sentence the answer relies on.

    A reply that isn't that JSON gets one more try.
  - **Citation validation (moved from Phase 6):**
    - **What becomes the refusal:** an answer that can't answer, cites nothing, or cites a passage it wasn't given. It turns into the fixed refusal ("That's not in my database." / "I don't have information about that in my documents."), in the question's language. The reason is logged, never shown.
    - **Waiting:** the refusal variant that names the business waits for business names (Phase 8).
    - **Quotes:** a sentence that isn't in its passage only loses its highlight.
    - **No passages:** with none found, the refusal comes without calling DeepSeek.
  - **Side by side:** the question also goes to DeepSeek without documents (`answer_without_documents.v1`), at the same time. If that fails, the real answer still comes back.
  - **What it returns:**
    - every passage found, with its relevance, whether it's cited and its sentence;
    - per answer: the tokens (cached included), the latency and the cost in micro-USD.

    The cost is computed when the answer is written, at the peak or off-peak price of that moment (decided: stored, not computed each time it's shown). Storing the answers is 5c.
  - **New variables:** `DEEPSEEK_API_KEY` and `DEEPSEEK_MODEL` (`deepseek-flash` or `deepseek-v4-pro`, the models whose price the API knows). Both are in `.env.example` and in `DEPLOYMENT.md`, which gets a DeepSeek section. Carlos's development key is in `apps/api/.env`. The web's API types are regenerated.
  - **Checked against DeepSeek** on Neon `dev`, with a synthetic La Terraza document deleted afterwards. Five questions:
    - "¿Tienen opciones vegetarianas?" and "Do you have vegetarian options?" were answered citing "Del huerto" with its exact sentence. The English answer came from the Spanish passage.
    - "¿Tienen parqueadero?" and "When did the dinosaurs go extinct?" got the refusal in their language. Without documents, the parking question got a made-up "Sí, contamos con parqueadero".
    - "Can I bring my dog?" was answered in English, citing "Mascotas".
    - **Time and cost:** each answer took 1.6–2.3 s and cost 187–370 micro-USD at peak (about 660 input tokens). The answer without documents added about 70 micro-USD.
    - **Top relevance:** 0.55–0.58 for the questions the documents answer, 0.41 for the parking question and 0.19 for the dinosaurs. It's a first data point for the Phase 6 threshold.
  - **Tests:** 203 passing.
    - **A fixed test:** a sign-in test built its "not yet valid" token when the tests were collected. With the new tests, the suite took long enough for that token to become valid; the test now builds it when it runs.
    - **Dropped connections:** Neon closed connections mid-test twice more. A query left behind blocked the next test's cleanup until it was ended (`test` branch only).
  - **Follow-up:** the connections Neon closes from this machine make the suite flaky. If it keeps happening, a local Postgres with pgvector would make it faster and steadier (already noted in v38).

  Next: 5c (conversations and their messages). Follow-up: copy v48 to the Spanish plan.

- **2026-11-07 (v49)** — Sub-phase 5c done, on the branch `feat/5-rag-chat`. Test my bot's questions are stored, and the API lists and opens conversations; the web shows them in 5f.
  - **Tables (migration 0005):**
    - `conversations`: its channel (only `test` until Phases 7–8) and the time of its last message.
    - `messages`: one row per question.

    Both have Row-Level Security and composite keys, like `documents` and `chunks`. `askit_app` can add messages but never change or delete them. The migration ran on Neon `dev`, and its downgrade was checked there.
  - **Each message keeps:**
    - the question;
    - the answer or the refusal, with its language and the refusal's reason (never shown);
    - a copy of each cited passage, so the conversation keeps its sources when a document is replaced or deleted;
    - its usage: model, prompt version, number of LLM calls, tokens, cost and latency.

    Messages are the usage record of the architecture rules (17). A question asked side by side also keeps its answer without documents, with its own usage. No visitor data is stored (plan, 6.1).
  - **API:**
    - **`POST /chat/test`** takes an optional `conversation_id` and returns the ids; without one, it starts a new chat (the "New chat" button). A conversation that isn't one of the business's test chats returns `CONVERSATION_NOT_FOUND` (404) before DeepSeek is called.
    - **Transactions:** the search's read transaction ends before DeepSeek is called. The message is written in a transaction of its own, with the conversation locked, so two questions can't take the same place.
    - **`GET /conversations`** lists the 50 most recent, with their first question, counts and languages. It filters by channel, and by answered or refused.
    - **`GET /conversations/{id}`** returns the questions in order, with their citations.
  - **A bug the real check found:** a question not asked side by side stored a JSON `null` instead of SQL `NULL`, so a usage query would have counted it as compared. A test now checks it in SQL, and the column stores SQL `NULL`.
  - **Checked against DeepSeek** on Neon `dev`, with the synthetic document (deleted afterwards): two questions in one conversation, the second side by side. The list and the detail read them back correctly. On a Saturday the off-peak price applied, and the cached input brought the first answer down to 110 micro-USD.
  - **Tests:** 217 passing. The isolation of conversations and messages is tested through the query filter and through Row-Level Security, each on its own. The full run took 18 minutes against Neon from this machine; it took about 6 in Phase 4.
  - **Web:** the API types are regenerated; lint, type check, i18n and Vitest pass.

  Next: 5d (Test my bot's chat on the web). Follow-up: copy v49 to the Spanish plan.

- **2026-11-07 (v50)** — Sub-phase 5d1 done, on the branch `feat/5-rag-chat`, after splitting the old 5d in two (approved): 5d1 is Test my bot's chat and 5d2 the sources panel. The owner can now ask on the web and see each answer with its sources.
  - **The page** `/[locale]/test`, linked from the tools rail and the side menu, which mark the open tool. It counts the ready documents on the server: with none, it sends the owner to Documents; if the API fails, it shows the error with "Try again".
  - **The chat** follows 2b:
    - the question box (52 px, up to the API's 1,000 characters) and the "New chat" button;
    - first use, with the number of ready documents;
    - "Searching your documents…" while the answer comes;
    - the answer with a chip per cited passage: the file and where in it (page, slide, sheet and row, or section);
    - the refusal with its amber border and a hint for the owner: "Not in your documents. If your customers ask it, add it to one.";
    - an error with "Try again", except when the session has ended, where only signing in again helps.
  - **How a question travels:** a server action checks it with Zod and sends it to `POST /chat/test` with the owner's session and a 60-second timeout (the API client's is 10 s). The chat keeps its `conversation_id`, so the next questions join the same conversation; if that conversation is gone, the next question starts a new one.
  - **Decisions:**
    - **Each visit starts a new chat.** Earlier chats are opened from Conversations (5f).
    - **One refusal hint until Phase 6**, which tells "not in the documents" and off-topic apart.
    - **The source chip is a label until 5d2**, when it becomes the button that opens its passage. It grows to 40 px, the touch minimum. When it doesn't fit, the file name is cut first: the location is what tells two chips of the same document apart.
  - **Fixed after the browser check:**
    - on a phone, two chips of the same document looked the same, because the location was the part that got cut (the chip rule above);
    - the Spanish placeholder didn't fit on a phone: now "Pregunta como un cliente…";
    - sending with the button, "Try again" and "New chat" left the focus on the page, because each one disables or removes the button that had it; it now goes back to the question box;
    - in development, Next.js logged every server action with its arguments, so the questions (and the waitlist's emails) reached the terminal. Turned off in `next.config.ts` (architecture rules, 16).
  - **Checked in the browser** with a real account against the local API and web, Neon `dev` and DeepSeek, with a synthetic La Terraza document deleted afterwards (the two test conversations stay in `dev`): no ready documents, first use, an answer in Spanish and one in English, the refusal, an answer citing two sections, the API stopped (the chat's error with "Try again", and the page's), "New chat", dark mode, and mobile (390 px) and tablet (834 px).
    - **Time and cost:** five questions, 99–171 micro-USD each and 659 in all, at the off-peak price of a Saturday. DeepSeek took 1.9–3.0 s. The whole question took 3.4–6.4 s through the server action, and 8 s right after the API restarted.
  - **Checks:** lint, type check, i18n (681 keys) and Vitest (116 tests) pass. New tests cover the chat's state, the location labels, the error codes, the question's validation and the tools' open link. The API didn't change.

  Next: 5d2 (the sources panel). Follow-up: copy v50 to the Spanish plan.

- **2026-11-07 (v51)** — Sub-phase 5d2 done, on the branch `feat/5-rag-chat`. Each source in Test my bot now opens its passage, with the sentence the answer relies on highlighted.
  - **The sources panel (design 2b):** beside the chat on desktop; a bottom sheet on tablet (centered, up to 640 px) and on mobile.
    - Empty until a source is clicked. Then, for that question, every passage found in order of relevance, each with its document's format, name and place, the cited ones marked "Cited".
    - One passage open at a time, with its text and the highlighted sentence.
    - Under a refusal, the panel adds "None of these passages answers the question…", and the chat offers "See passages found" and "Go to Documents".
  - **The API adds the format** (decided 2026-11-07, Carlos's choice among three options): the search joins each passage with its document, and `PassageOut` carries `format`. The sub-phase was planned as web only; the other options were taking the format from the documents list the page loads (owner pages only) or dropping the label.
  - **Decisions:**
    - **The panel changes on a click**, as its empty text says: a new answer doesn't replace what it shows. "New chat" empties it.
    - **Kept in view on desktop:** the panel sticks to the top while the chat scrolls, and scrolls on its own when it's taller than the screen.
    - **Focus:** a source moves the focus to its open passage ("See passages found", to the panel); closing the sheet gives it back to the source.
    - **Relevance, latency, tokens and cost stay in 5e**, as planned: 5d2 is the panel the demo and the widget will reuse without them.
    - `CitedPassage` (Phase 1) gets an `on` option: white inside a grey row.
  - **Checked in the browser** with a real account against the local API and web, Neon `dev` and DeepSeek, with a synthetic La Terraza document deleted afterwards (the test conversations stay in `dev`): a chip opening its passage, one passage open at a time, a refusal with "See passages found" and "Go to Documents", the sheet on mobile (390 px) and tablet (834 px) closed with its button and with Escape, English, dark mode, "New chat", and the page with no documents. The loading skeleton wasn't seen: the page loads too fast.
    - **Fixed:** the format label reached screen readers in lowercase ("md"), because only CSS made it uppercase.
    - **Time and cost:** four questions, 70–139 micro-USD each and 410 in all, at the off-peak price. DeepSeek took 2.1–2.7 s.
  - **Checks:** API: ruff, mypy and pytest (217 tests) pass, and the web's API types are regenerated. Web: lint, type check, i18n (696 keys) and Vitest (127 tests) pass. New tests cover the panel's state in the reducer and the highlight.

  Next: 5e (side by side, relevance and each answer's usage). Follow-up: copy v51 to the Spanish plan.

- **2026-11-07 (v52)** — Three failures found while recording an episode, added to the plan (Carlos's decision). Checked in the code: all three still happened.
  - **Sub-phase 5h (new, before 5e):** a rejected file's notice is brought into view, and a server error no longer says "Check your connection" (uploading a file, pasting a text, loading Test my bot). The API side was already right: a 500 reaches the browser as `INTERNAL_ERROR`. Before 5e so the new screens' error messages follow the fix.
  - **Phase 6, first item:** passages for PDFs and plain text without titles, today one per page or per file below 1,500 characters. Before the similarity threshold, which depends on the passages' scores. How to split is decided when the phase starts.

  Next: 5h. Follow-up: copy v52 to the Spanish plan.

- **2026-11-07 (v53)** — Sub-phase 5h done, on the branch `feat/5-rag-chat`. The two failures from the episode are fixed: a rejected file's notice comes into view, and a server error no longer tells the owner to check their connection.
  - **A rejected file's notice in view:** when a file is turned down, at once by the browser or by the API after it uploads, the page jumps to its notice if it's out of view; if it's already in view, nothing moves. Only the copy shown at that width moves (the mobile header or "Add documents").
  - **A server error doesn't blame the connection** (EN / ES):
    - Uploading a file: "Check your connection" only when the request got no answer (`NETWORK_ERROR`). Any error the API answers with, a 500 included, says "Something went wrong on our side. Try again in a moment."
    - Pasting a text and loading Test my bot: the web's server is the one that calls the API, so they always say the problem is on Askit's side.
    - **The test chat** (added at the kick-off, Carlos's decision): when its question couldn't even be sent, it said "on our side" even with the browser offline. Now an offline browser gets "It couldn't be sent. Check your connection…"; an online one keeps "on our side" (our server down, a new deploy).
  - **A test for the API's readable 500** (added at the kick-off, Carlos's decision): `tests/core/test_errors.py` checks that an unexpected error answers 500 with `INTERNAL_ERROR` and the CORS header, and that its message stays out of the log. Without the header the browser hides the response and the web can only guess "network"; a throwaway script showed the header disappears if CORS goes inside the error middleware. No API code changed.
  - **Deviations:**
    - **An instant jump, not a smooth scroll:** the plan used the page's smooth scrolling. In Chrome, when the notice appears above the screen, scroll anchoring shifts the page and can cancel a smooth scroll halfway: it did in 3 of 5 tries, one of them started a frame later. The instant jump worked every time.
    - **The log test turns its logger back on:** migrating the test database runs Alembic's `fileConfig` in the same process, which disables every logger that already exists. The test passed alone and failed in the full run until it re-enabled that logger while it runs.
  - **Checked in the browser** (Chrome, local API and web, Neon `dev`). The window couldn't be resized, so mobile and tablet ran in a 390 px and an 834 px frame of the same page:
    - Mobile: from the bottom of the page, a renamed photo (`foto.pdf`, turned down by the API) and a `.png` (turned down at once, three times) bring the notice into view; with the notice already in view, the page doesn't move. Tablet and desktop: the same in "Add documents", also after "Replace" on a row.
    - A real 500, with the local API pointed at a closed database port and no code changed: uploading, pasting a text and loading Test my bot say the problem is on Askit's side. With the API stopped, an upload says "Check your connection". With the web's server stopped, the test chat says "on our side"; with the browser simulated offline, "Check your connection". English, and a notice in dark mode.
    - A synthetic document ("Horario de prueba") made the test chat available and was deleted afterwards; no question reached the API.
  - **Checks:** API: ruff, format, mypy and pytest (219 tests) pass. Web: lint, type check, i18n (698 keys) and Vitest (131 tests) pass.
  - **Follow-ups:**
    - The web has no `error.tsx`: if a server action can't even be sent (pasting a text or deleting while offline), the error has nowhere to show (architecture rules, 15; it fits with Sentry in Phase 7).
    - `migrations/env.py` could call `fileConfig(..., disable_existing_loggers=False)`, so migrating in the same process never silences the API's logs.

  Next: 5e (side by side, relevance and each answer's usage). Follow-up: copy v53 to the Spanish plan.

- **2026-11-07 (v54)** — Sub-phase 5e done, on the branch `feat/5-rag-chat`. Test my bot now shows what each answer took, and compares it with what the model says without documents.
  - **"With documents / Side by side"** in the chat's header (the Phase 1 `SegmentedControl`). It applies to the next questions: each answer shows the way it was asked, and "Try again" asks the same way.
  - **Side by side:** two columns from tablet up, one under the other on mobile: "With your documents" and "Without documents", the latter with its red border and "Made up · no source. Your customers never get this answer.". If that call fails, its column says so; the API leaves it out and still sends the real answer.
  - **Under each answer**, the made-up one too: latency, tokens and cost ("1.9 s · 704 tokens · USD 0.00011"), in the user's language.
  - **The sources panel:** each passage's relevance, as a number and a bar (dark when cited), with "Relevance goes from 0 to 1…" at the foot. Side by side, it adds "The answer without documents didn't use any of these passages."
  - **Decisions:**
    - **The mode lives in the page:** each visit starts with "With documents", as the chat starts new.
    - **The cost with exactly two significant digits** ("0,000040 USD"), not the design's four fixed decimals: most answers cost a hundredth of a cent and would all read "0,0001". Always two, so costs side by side compare at a glance; an answer with no model call reads "0". The integer micro-USD reaches `Intl` as an exact decimal string, never a binary float (architecture rules, 14).
  - **Checked in the browser** with a real account against the local API and web, Neon `dev` and DeepSeek, with a synthetic La Terraza document deleted afterwards (the test conversations stay in `dev`): an answer with documents and its usage; side by side, a refusal and two answers; the panel's relevance and both notes; English and mobile (390 px) in a frame of the same page, tablet (834 px) and dark mode. Every cost on screen matched the usage record.
    - **Fixed during the check:** allowing up to two significant digits, 40 micro-USD read "0,00004" next to "0,000037"; now always two.
    - **Time and cost:** four questions, three of them side by side: seven DeepSeek calls, 450 micro-USD in all. The answers took 1.8–2.6 s; without documents, 1.0–1.4 s.
    - **Seen:** without documents, the model invented the parking ("Yes, we have parking…"), but about dogs and Mondays it said it didn't know and suggested asking the restaurant. The fixed label still says "Made up · no source"; "No source" alone would fit both cases (to decide).
    - **Seen:** after a few idle minutes, loading Documents took 10.2 s and the web gave up at its 10-second limit ("We couldn't load your documents"); the API answered 200 with no error, and trying again worked. Most likely Neon waking up and reconnecting. Not from 5e; to look at before the close, since Neon `main` also sleeps.
  - **Checks:** web: lint, type check, i18n (709 keys) and Vitest (142 tests) pass. New tests: each question's mode through failure and retry, the panel's comparison flag, the cost in both languages, and the question's mode validation. The API didn't change.

  Next: 5f (Conversations). Follow-up: copy v54 to the Spanish plan.

- **2026-11-07 (v55)** — Sub-phase 5f1 done, on the branch `feat/5-rag-chat`, after splitting the old 5f in two (approved): 5f1 is the list of conversations, 5f2 a conversation's detail. The Conversations section now opens.
  - **The list (design 2b):** grouped by day ("Today", "Yesterday", then the date), newest first. Each conversation shows its first question, the time of its last message, its channel and languages, how many questions it has, and how many got a source or not, each as a dot with its words.
  - **Filters in the URL:** a channel select (all, or test chats, the only channel until Phases 7–8) and an answer filter: All, With source, Not in documents (one kind of refusal until Phase 6). A value the list doesn't know is ignored. The API filters, so changing one loads the list again.
  - **States:** no conversations yet (with "Open Test my bot"), no matches, loading, and an error that says the problem is on Askit's side, as decided in 5h.
  - **The owner's time zone** (decided 2026-11-07, Carlos's choice among three options): the dashboard keeps the browser's zone in a cookie (`askit_tz`), and the server writes dates and times in it. Before the browser has told it, UTC, and the page is drawn again once. Account's zone replaces it in Phase 8. The other options were Bogotá for everyone, or UTC.
  - **Also:**
    - `apiGet` takes a path's query, typed from the API's OpenAPI.
    - The load errors of Documents, Test my bot and now Conversations are one shared component, `LoadError`, extracted on its third copy (architecture rules, 2).
    - `Select` (Phase 1) is now exported with the other base components.
    - The answer filter wraps on a phone, as in the design: "No está en los documentos" didn't fit at 390 px.
  - **Checked in the browser** against the local API and web and Neon `dev`, with the test conversations from 5d1–5e (no DeepSeek call): both filters in the URL, alone and together; values the list doesn't know, ignored; times in Bogotá's zone from the cookie; Spanish and English; mobile (390 px) and tablet (834 px) in a frame of the same page; dark mode. Not seen: the empty list (the account has conversations), the error and the loading skeleton.
    - **Seen, in development only:** a dev server started before the section's link was turned on kept drawing "Conversations" as a coming-soon tab on the server while the browser drew a link, so React reported a hydration error and drew that part again. The compiled code on disk was already right; restarting the dev server should clear it (to confirm).
  - **Checks:** web: lint, type check, i18n (735 keys) and Vitest (160 tests) pass. New tests cover the grouping by day in the owner's zone (late at night, across a new year), the URL's filters and reading the time zone cookie. The API didn't change.

  Next: 5f2 (a conversation's detail). Follow-up: copy v55 to the Spanish plan.

- **2026-11-07 (v56)** — Sub-phase 5f2 done, on the branch `feat/5-rag-chat`. A conversation now opens in Conversations, with its citations.
  - **The detail (design 2b):** beside the list from tablet up; on a phone, its own screen with "← Conversations", which keeps the filters. It shows the channel, who and when (in the owner's time zone), the languages and the number of questions. Then each question and its answer:
    - each citation as a chip that opens its passage below the answer, as it was when the answer was written, with the sentence highlighted; one open at a time;
    - a refusal's tag, "Not in your documents" (one kind of refusal until Phase 6);
    - folded, "Also answered without documents", with the made-up answer and "Made up · no source. Only you saw it, in Test my bot.";
    - for test chats, the note that they count toward nothing.
  - **In the URL:** `?conversation=<id>`, next to the filters. Without one, wide screens show the newest; changing a filter closes the open one. A value that isn't an id is ignored; an id that isn't the business's says the conversation isn't available.
  - **Decisions:**
    - **No citation open at first**, as in Test my bot's panel: one click opens it.
    - **Focus:** after the owner picks a conversation, the focus goes to its title, which on a phone also brings the detail into view. Never on the page's first load.
    - **Shared:** the citations' place labels (`citations.short`, `citations.long`) and the highlight (`src/utils/citations.helpers.ts`) moved out of Test my bot, now that two sections use them (architecture rules, 4). `apiGet` also fills a path's parameters.
  - **Checked in the browser** against the local API and web and Neon `dev`, with the stored test chats (no DeepSeek call): the newest open by default; opening another, with the focus on its title; one citation open at a time, highlighted; the fold; the phone's screen and its way back; a filter change; a value that isn't an id and an id that doesn't exist; English and dark mode.
  - **Checks:** web: lint, type check, i18n (749 keys) and Vitest (169 tests) pass. New tests cover the day of a single moment, the conversation's link with the filters, each language once, and the open conversation's id. The API didn't change.

  Next: 5g (suggested questions). Follow-up: copy v56 to the Spanish plan.

- **2026-11-07 (v57)** — Sub-phase 5g done, on the branch `feat/5-rag-chat`. Askit now suggests questions from the owner's documents, and in Test my bot a click asks one. It stayed one sub-phase, about 600 lines of code, at the limit (Carlos's choice at the kick-off; the recommendation was to split API and web).
  - **API (`GET /suggested-questions?locale=…`):**
    - DeepSeek writes up to four questions with the versioned prompt `suggested_questions.v1`, which treats the passages as data. It reads a sample, since all the documents don't fit in one call: the first passage of each document, then the second of each, newest documents first, up to 12 passages and 8,000 characters.
    - **English and Spanish in one call** (decided 2026-11-07, Carlos's choice): switching the dashboard's language needs no other call, and both versions are there for Assistant to edit in Phase 8 (architecture rules, 12). The other option was a call per language.
    - **What Askit keeps:** a question that names a passage the model was given, comes in both languages, fits a pill (80 characters) and repeats no other. A reply that isn't the expected JSON gets one more try; if it's still invalid, an empty set is stored, since the same passages would get the same reply. If DeepSeek can't be reached, nothing is stored, and the next visit tries again.
  - **When they're written** (decided 2026-11-07, Carlos's choice): the first time Test my bot opens after the passages change. Several uploads in a row cost one call, and an account that doesn't open the page costs nothing. The other option was a call each time a document is ready or deleted.
    - Each set is stored with a fingerprint of the passages (an md5 of their ids) and its prompt version. The page shows the newest set for the passages as they are now: going back to earlier passages (a document added, then deleted) reuses theirs, and a new prompt version writes them again.
  - **Table `suggested_questions` (migration 0006):** Row-Level Security, tested through the query filter and through the policy, each on its own. One row per set, which is also that call's usage record (architecture rules, 17); `askit_app` can't change or delete one. The migration ran on Neon `dev`, and its downgrade was checked there.
  - **Web (design 2b):**
    - **First use:** under the welcome, "Suggested from your documents" and the questions in white pills that wrap.
    - **After the first question:** a row of grey pills that scrolls sideways, above the question box.
    - **A click** asks the question in the chosen mode and moves the focus to the question box. While an answer is on its way, the pills can't be pressed.
    - **The chat never waits for them:** the page starts the request without waiting, and three pill-shaped blocks hold the place meanwhile. With no suggestions, or if the request fails, nothing shows.
    - **Asked questions leave the list** until "New chat" (my call).
    - `SuggestedQuestions` (Phase 1) now asks on click, can be disabled, and has the first use's wrapped layout. `apiGet` takes a longer timeout, like the owner's POST.
  - **Changed during the browser check:** the API compared only with the newest set. Adding a document and deleting it would have cost a second call for passages that already had their questions, and a new prompt version wouldn't have written them again. It now looks for the set of these passages with this prompt.
  - **Checked in the browser** against the local API and web, Neon `dev` and DeepSeek. It used the account's four ready La Terraza documents, plus a synthetic text, "Clases de cocina (prueba)", pasted and then deleted (the test conversations stay in `dev`):
    - **First visit:** four questions in 2.0 s (1,513 input tokens, 134 output, 308 micro-USD at the weekend price). Reloading and switching to English showed them at once, with no call.
    - **A change and back:** pasting the text wrote a new set (2.2 s, 277 micro-USD). Deleting it brought back the first set, with no call.
    - **Clicked:** three suggestions, "¿Puedo ir con mi perro?", "¿Cuál es su horario de atención?" and "¿Hacen domicilios?", were each answered from the documents with their sources: 100–190 micro-USD each, in 2.4–7.1 s.
    - **Also:** mobile (390 px) and tablet (834 px) in a frame of the same page, dark mode, "New chat", and no console errors.
  - **Checks:** API: ruff, format, mypy and pytest (252 tests) pass. Web: lint, type check, i18n (751 keys) and Vitest (172 tests) pass, and the web's API types are regenerated.
    - **API tests:** the sample and what Askit accepts from the model; the fingerprint, the sample's order and the set lookup through the query filter alone, and the policy alone; the endpoint with a fake DeepSeek: the first visit, reuse in both languages, a change, going back, a new prompt, invalid replies, DeepSeek down, and another business's set.
    - **Web test:** the questions already asked.
    - **Seen:** the first full API run hit Neon dropping a connection while a test set up its tables (v38, v47). It passed when run again.

  Next: the close of Phase 5 (production), which needs a DeepSeek production key. Before it, two pending items from v54: the "Made up · no source" label, and Documents' 10-second load. Follow-up: copy v57 to the Spanish plan.

- **2026-11-08 (v58)** — Phase 5 finished: the close put it in production, merged into `main` through a pull request. Migrations 0005 and 0006 ran on Neon `main` in Railway's pre-deploy step, and `DEEPSEEK_API_KEY` and `DEEPSEEK_MODEL` are in Railway.
  - **Found at the close:**
    - **The production build was broken by 5g:** the pills' click handler reached a server page (the design system). The regular checks don't build. Fixed before the merge, with two icon labels that page lacked. Follow-up: add `npm run build` to the web's checks (architecture rules, 20).
    - **A first DeepSeek key was rejected (401):** replaced with a new one. Nothing in the API log named the status for an answer; only the suggestions' warning did.
  - **Checked on askit.site** with a synthetic La Terraza text, deleted afterwards (0 documents and 0 chunks left; the test conversation stays): the text reached "Ready · 6 passages"; four suggested questions, the same set in English with no other call; a suggestion and an English question answered with their source, the passage opened with its sentence highlighted; side by side, the made-up answer marked; a refusal; the conversation and its citation in Conversations; the page with no documents. Answers took 1.0–1.4 s on the API; all the calls cost about 780 micro-USD.
  - **Fixes from the recordings left out of the close** (Carlos's decision), to schedule: the page shifts when its scrollbar appears; the sources panel doesn't follow a new answer (a v51 decision); an uncited passage can sit above the cited one; the English hint "If your customers ask it". "A tab stays active on /test" didn't reproduce.
  - **Seen, minor, new:** the same conversation reads "Inglés y Español" in the list and "Español e Inglés" in its detail.
  - **Still to decide:** the "Made up · no source" label, seen again on an answer that says it doesn't know. Documents' 10-second load after idling wasn't seen at the close.

  Next: Phase 6 (guardrails). Follow-up: copy v58 to the Spanish plan. Reminder: move Railway to a paid plan by 2026-12-01.

- **2026-11-08 (v59)** — Four fixes from the recordings, on the branch `fix/test-bot-polish`, before Phase 6 (Carlos's decision).
  - **The sources panel follows the answers:** if it's showing a passage, a new answer replaces it, with nothing open. An empty panel stays empty until a source is clicked, and nothing changes on mobile, where the sheet empties it on closing. This reverses the v51 decision.
  - **The cited passages come first** in the panel, each group by relevance. Design 2b listed them all by relevance.
  - **The page no longer shifts** when its content grows past the screen: `scrollbar-gutter: stable`.
  - **English copy:** "If your customers ask about it, add it to one."
  - **Checked in the browser** against the local API and web, Neon `dev` and DeepSeek: a source opened, then a new question moved the panel to it; the panel kept its position when it opened. No answer in this check had an uncited passage above the cited one, so that order is covered by its unit test.
  - **Seen again:** the first load after Neon had slept showed "We couldn't load your documents"; reloading worked (v54). Not fixed here, and Neon `main` sleeps too: to look at early in Phase 6.
  - **Checks:** web: lint, type check, i18n (753 keys), Vitest (175 tests) and the production build pass. The API didn't change.

  Next: Phase 6 (guardrails). Follow-up: copy v59 to the Spanish plan.

- **2026-11-09 (v60)** — Fixes from the review of the 18 failures seen in recordings and captures, on the branch `fix/pre-phase-6-polish`, before Phase 6 (Carlos's decision).
  - **The price section no longer promises a demo that isn't open:** its title and text depend on the landing's mode. "One plan, no fine print." with the waitlist; the text of the open demo doesn't change.
  - **The landing's links on a phone:** "Home" is hidden below 640 px, since the logo already goes there, the links take less padding, and a fading edge shows there's more to the side. English fits at 390 px; Spanish still scrolls, with "Preguntas" partly in view.
  - **The laptop mockup follows the page's language:** the open conversation is in English on `/en`, and one question stays in Spanish in the list. Its text moved to the translation files (architecture rules, 12).
  - **A source chip no longer cuts its section when there's room:** it had a limit of half the chip. When there isn't room, the file name and the section both shorten.
  - **Left as they are:** the hero's buttons stack in Spanish because its text is longer (Carlos's decision).
  - **Reviewed against `main`, already fixed:** a rejected file's notice on mobile, a server error not blaming the connection (with real 500s, for the first time in the browser), the page shift, the sources panel following answers and the English hint; cited passages first is covered by its unit test. "A tab stays active on /test" didn't reproduce.
  - **Still open, already in the plan:** passages, the highlight and the bot's voice (Phase 6); what latency means and the occasional 7-second answer, 1 of 43 stored in `dev` (Phase 7). To propose when Phase 6 starts: split it into passages, threshold and replies, and tests and CI. A PDF arrives with no blank lines, so splitting by paragraphs alone wouldn't fix it.
  - **Checked in the browser** against the local web and API, Neon `dev`: links from 320 to 1440 px in both languages, and dark mode at 390 px; the price section in both modes; the mockup in both languages; a chip with a long section. Phone widths through an iframe in desktop Chrome.
  - **Checks:** web: lint, type check, i18n (758 keys), Vitest (175 tests) and the production build pass. The API didn't change.

  Next: Phase 6 (guardrails). Follow-up: copy v60 to the Spanish plan.

- **2026-11-09 (v61)** — Phase 6 split into five sub-phases (approved) and sub-phase 6a done, on the branch `feat/6-guardrails`. Passages are now one idea each, also in documents without headings.
  - **Where a text splits:** a line that reads as a title starts a passage, even if the text is short: a short line with no final punctuation above a sentence, a bullet or a "label: value" line, or a question above its answer. What has no title is split by paragraphs. It stays on the safe side: a list of short lines, like a menu with prices, isn't cut line by line. Both are needed: a PDF arrives with no blank lines.
  - **PDF:** each page splits by its titles and the citation still says the page, with no change to the API's contract (Carlos's decision). A line starting in lowercase after one that didn't end a sentence is joined to it, so the highlight no longer breaks in the middle.
  - **Markdown and pasted FAQs:** a whole line in bold and a question above its answer are titles, as the guide promises, and the `**` no longer shows. A bold line or question with nothing of its own below stays as text.
  - **Text files:** the citation names the title when there is one.
  - **Word:** a title with nothing under it is no longer a passage, like in Markdown.
  - **Reindexing:** `scripts/reindex_documents.py` rebuilds the ready documents from their originals, one at a time, and each keeps answering with its old passages until the new ones replace it. Run by hand; not an endpoint (Carlos's decision). Run on Neon `dev`: the PDF went from 1 passage to 7 and the Word file from 6 to 5. To run at the close of the phase wherever there are documents.
  - **Checked in the browser** against the local web and API, Neon `dev`, DeepSeek and Voyage: "¿Puedo ir con mi perro?" cites the PDF's "Mascotas" passage alone, its relevance goes from 0.51 to 0.64, and the highlight is whole. Bold and plain-line FAQs and text files are covered by tests, with no upload in the browser.
  - **Limit, for Phase 7's question set:** titles are guessed from how a line reads, so unusual documents can split worse. A PDF page with no titles or blank lines stays one passage.
  - **Checks:** API: ruff, format, mypy and pytest (283 tests) pass. The run took 30 minutes against Neon, one more reason for 6e. The web didn't change.

  Next: 6b (the similarity threshold). Follow-up: copy v61 to the Spanish plan.

- **2026-11-09 (v62)** — Sub-phase 6b done, on the branch `feat/6-guardrails`. A question that nothing in the documents is close to gets the fixed refusal without calling the model.
  - **The threshold:** `SIMILARITY_THRESHOLD`, 0.30 to start (Carlos's decision), a required variable. Measured with 55 questions on Neon `dev` after 6a (best score of each): answerable 0.393 to 0.712, on topic but undocumented 0.310 to 0.479, off topic 0.154 to 0.389. At 0.30 no answerable question is refused, 11 of the 12 off-topic ones stop before the model, and no undocumented one does. A higher value would save little (a call costs about USD 0.0001) and risk refusing valid questions. They were few questions, from one business and written by the agent: Phase 7 calibrates it with the question set (section 6).
  - **What the threshold can't do:** answerable and undocumented questions overlap between 0.39 and 0.48, so a nonexistent policy is still refused by the model and the citation check.
  - **What the model gets:** only the passages that reach the threshold, and only those can be cited. Test my bot still lists the five found with their relevance, refusals included. A refusal below the threshold is logged as `BELOW_THRESHOLD`, with no tokens and no cost.
  - **The refusal's language without the model:** detected from the question, with no call: Spanish marks, accents and common words of each language; the dashboard's language when nothing says. This also changes the refusal after two invalid replies, which used the dashboard's language. Section 6 asks for the language of the question.
  - **Checked in the browser** against the local web and API, Neon `dev`, DeepSeek and Voyage: the dinosaur question in English and in Spanish, from the Spanish dashboard, refused in its own language with 0 tokens and USD 0, its passages still listed; "¿Dónde quedan?", the weakest valid one, answered with its source; "¿Aceptan bitcoin?" refused by the model.
  - **Seen, for 6c:** the hint "If your customers ask about it, add it to one" also shows on an off-topic question.
  - **Before Phase 6 reaches `main`:** `SIMILARITY_THRESHOLD` must exist in Railway, or the API won't start (`docs/DEPLOYMENT.md`).
  - **Checks:** API: ruff, format, mypy and pytest (310 tests) pass. The web didn't change.

  Next: 6c (the two replies and the bot's voice). Where the contact channel comes from is decided when it starts. Follow-up: copy v62 to the Spanish plan.

- **2026-11-09 (v63)** — Sub-phase 6c done, on the branch `feat/6-guardrails`. Askit now tells "not in the documents" from "off topic", and the bot speaks as the business in both languages.
  - **Two refusals:** prompt `answer.v2` says whether a question it can't answer is off topic. Below the threshold counts as off topic (6b). Any other failure, such as an invented citation or an invalid reply, counts as "not in the documents", so the owner sees it. No migration: the kind comes from the reason each message already stores.
  - **Off-topic reply and hint (design 2b):** "Solo puedo responder con la información de este negocio, y eso no aparece en ella." / "I can only answer with this business's information, and that isn't in it." The design names the business; there's no name until Phase 8.
  - **Test my bot and Conversations follow design 2b:** a grey dot and its hint for off topic, with "See passages found" and no "Go to Documents"; the answer filter now has four options; each conversation counts both kinds, and its detail tags them.
  - **The contact channel moves to Phase 8** (Carlos's decision): nobody can configure one until the Assistant screen, and code for an always-empty channel would never run.
  - **The bot's voice:** first person plural for what the business does ("abrimos", "we accept"), and what the customer does stays about the customer ("puedes pedir"). Refusals keep the assistant's voice ("mi base de datos").
  - **Prompt checked** with the 55 questions of 6b against DeepSeek, nothing stored, since there's no question set until Phase 7: 54 as labelled. The other, "¿Hacen envíos a Leticia?", was answered "No hacemos domicilios", which the documents do say. Reading the answers found two faults, fixed in the prompt before accepting it: "No aceptamos bitcoin" from a list of payment methods that doesn't mention it (a "no" now needs a passage that says no), and "las alitas las pedimos" (the customer orders them).
  - **Source chip:** when there's no room the file name is cut first, as decided in v50. v60 had made both shorten at once.
  - **Checked in the browser** against the local web and API, Neon `dev`, DeepSeek and Voyage: an off-topic, an undocumented and a documented question; the Conversations filter and tags; English, a 390 px width and dark mode in Conversations; a chip with a long section at several widths.
  - **Checks:** web: lint, type check, i18n (762 keys), Vitest (178 tests) and the production build pass. API: ruff, format and mypy pass; pytest: 331 of 332 passed and one failed on a connection timeout to Neon, `tests/documents/test_rls.py`, whose 9 tests pass when run again on their own.

  Next: 6d (the isolation test through the chat and the tenant cleanup tests). Follow-up: copy v63 to the Spanish plan.

- **2026-11-09 (v64)** — Sub-phase 6d done, on the branch `feat/6-guardrails`. Tests only: no production code changed.
  - **Through the chat:** two restaurants with nearly identical passages ask through `POST /chat/test`, as `askit_app`. Each gets only its own passages, the text sent to the model has nothing of the other, each message is stored with its business and its own citations, and a business without documents finds nothing in another one and doesn't call the model.
  - **Tenant cleanup on a reused connection:** A → commit → B sees only B's rows; a rollback and an exception mid-request leave no business behind. Both failures come after a commit, as in the chat, which commits before calling the model: without that commit, even a session-level value would be undone by the rollback.
  - **Checked that they can fail,** with temporary changes, all reverted. `set_config(..., false)` fails the rollback, the exception and the existing A → commit → none tests. It doesn't fail A → B, since B's value replaces A's; that test fails, with B seeing A's rows, when the first binding of a connection also can't be replaced. Through the chat, the three tests fail without the query filter and with the app connected as the table owner, and pass with either barrier alone.
  - **Checks:** API: ruff, format and mypy pass; pytest: 338 passed, in a single run. The web wasn't touched.

  Next: 6e (CI on GitHub and rule 18). Follow-up: copy v64 to the Spanish plan.

- **2026-11-10 (v65)** — Sub-phase 6e done, on the branch `feat/6-guardrails`: CI on GitHub Actions, and a test database in Docker that local runs use too.
  - **Workflow** `.github/workflows/ci.yml`, on every pull request and every push to `main`, read-only and with no secrets. `web`: lint, type check, i18n, Vitest and the production build, with fake values. `api`: ruff, format, mypy and pytest. `api-types`: the API's OpenAPI, exported without starting the server, turned into types with the repo's `openapi-typescript` and compared with `schema.d.ts`.
  - **Test database:** `apps/api/test-db` runs Postgres 18.6 with pgvector 0.8.6, the versions on Neon, with its data in memory. `scripts/prepare_test_db.py` migrates as `askit_owner`, gives `askit_app` a login with the script of `DEPLOYMENT.md` and writes `.env.test`. CI and local runs use the same three commands. The suite takes about 35 s, against about 13 min on the Neon `test` branch.
  - **One difference from Neon:** in plain Postgres only a superuser can create pgvector, so the container creates it before the migrations. On Neon, `askit_owner` can, through `neon_superuser`.
  - **Deviation from the proposal:** the database runs with Docker Compose in a step of the job, not as a `services:` container, so local runs and CI share one definition.
  - **In CI a missing database fails the run:** with `CI=true` and no URLs, the database tests fail instead of being skipped. Locally they are still skipped.
  - **Decisions (Carlos, 2026-11-10):** `npm run build` joins the web checks, as v58 asked; CI checks `schema.d.ts`; the Docker database is used for local runs too. Rules 18, 20 and D14, `CLAUDE.md`, the API's README and `DEPLOYMENT.md` updated.
  - **Checked locally,** since the workflow itself first runs on GitHub. The `api` job's steps against the container: 338 tests in about 35 s, with `CI=true`. The `web` job in a Linux Node 22 container, with only the fake values and a clean install: lint, type check, i18n (762 keys), Vitest (178 tests) and the build pass. `api-types` gives a `schema.d.ts` identical to the committed one, and a temporary change to an endpoint's description makes them differ. actionlint 1.7.12 finds no problem.
  - **Found on the way:** with `localhost` in the URLs, the suite took 8 minutes on Windows. Windows tries IPv6 first, where nothing listens, and every new connection waited for that refusal; the script uses `127.0.0.1`.
  - **Optional, after the first green run:** require the three checks for `main` in GitHub's branch rules.

  Next: close Phase 6. The pull request to `main`, where CI first runs; `SIMILARITY_THRESHOLD=0.30` in Railway before the merge, or the API won't start; the 6a reindex in production, if it has documents; and the "Done when" check on askit.site. Follow-up: copy v64 and v65 to the Spanish plan.

- **2026-11-10 (v66)** — Vercel Web Analytics for askit.site, on the branch `chore/vercel-web-analytics`, outside the phases at Carlos's request.
  - **In Vercel:** Web Analytics was already on in the `askit` project (since 2026-11-09); Speed Insights stays off. The account is on Hobby: 50,000 events a month shared by all its projects, then collection pauses; one month of data; no custom events or UTM parameters (Pro, and UTM only with the Web Analytics Plus add-on).
  - **The code was missing:** the production deploy (`4850881`) loaded no script, so no visit was counted. `<Analytics />` from `@vercel/analytics` 2.0.1, in the `[locale]` layout, counts page views on every page. It renders inside its own `<Suspense>`, so the legal pages are still prerendered.
  - **Left out:** the custom events `waitlist_signup` and `waitlist_error`, which Hobby doesn't record; they wait for Pro. No `beforeSend` to clean URLs: none carries personal data, and Vercel, which already hosts the site, filters query parameters.
  - **The script's path:** on Vercel, version 2 takes it from the build (`/<unique-path>/script.js`); `/_vercel/insights/script.js` is only its fallback elsewhere, so the check after the deploy looks at the script the page loads.
  - **Privacy policy (Carlos's choice among three options):** "What we collect" now says the waitlist form is the only personal data, and adds the visit counting: no cookies, no IP address, only aggregated figures. Each legal document keeps its own date: privacy moves to 2026-11-10, and the data policy stays at 2026-11-03, the `DATA_POLICY_VERSION` people accept, so the API doesn't change. The cookies section was still true. Not chosen: moving the four documents and the API's version to 2026-11-10, or leaving the texts as they were.
  - **For Phase 8:** the widget's `/embed` and `/c` pages would sit under the same layout and count visits from customers' sites against the account's 50,000 events; decide then whether they load the script.
  - **Checked** with the production build on localhost: the privacy page shows the new paragraph and date in both languages, the terms and the data policy keep 2026-11-03, and `<Analytics />` injects its script and queues the first page view (the script itself only exists on Vercel).
  - **Checks:** web: lint, type check, i18n (762 keys), Vitest (178 tests) and the production build pass. The API didn't change.

  Next: Carlos deploys; then askit.site must load the script with a 200 and the visits must show in the Analytics tab, which ticks the Phase 3 follow-up. Follow-up: copy v66 to the Spanish plan.

- **2026-11-11 (v67)** — Phase 6 finished: the guardrails are in production on askit.site.
  - **Found at the close:** Phase 6 had reached `main` (pull request #7) without `SIMILARITY_THRESHOLD` in Railway. The API refused to start (`ValidationError … similarity_threshold`), the deploys of #7 and #8 failed their health check, and Railway kept #6 serving, so `/health` stayed green while the web, already on Phase 6, talked to the Phase 5 API: refusals showed no count or tag in Conversations, and its new answer filters were values the old API rejected. Found by comparing the production `openapi.json` with `main`'s.
  - **Fix:** `SIMILARITY_THRESHOLD=0.30` added in Railway and `main` (#8) deployed; the production `openapi.json` now matches `main`'s. No migration in Phase 6. `DEPLOYMENT.md` now says a green `/health` doesn't prove the new deploy is live.
  - **No reindex:** production had 0 documents and 0 passages (all 16 deleted earlier), so `scripts/reindex_documents.py` had nothing to rebuild.
  - **Checked on askit.site** with a synthetic La Terraza text, pasted and kept on purpose (Carlos's decision), for the next closes: "Ready" in seconds, four suggested questions. The dinosaur question in Spanish and in English: off topic, in the language of each question, 0 tokens and USD 0 (below the threshold, no model call). "¿Tienen parqueadero?": not in the documents, refused by the model (952 tokens, USD 0.000081). "¿Aceptan bitcoin?": refused, nothing made up. "¿Puedo ir con mi perro?": answered with its source. Conversations lists the five with their counts and tags, and its "Off topic" filter works.
  - **Seen, for later:**
    - **Pasted text with plain-line titles stays almost one passage:** pasted text goes through the Markdown extractor, where only `#` headings, whole bold lines and questions above their answer are titles. "Horarios", "Mascotas" and the like didn't split, so the text became 2 passages and the pets answer cites the section "¿Dónde quedan?". The plain-text extractor does split those lines (6a). The guide promises "each heading or question becomes a passage".
    - **"¿Aceptan bitcoin?" counted as off topic:** with large passages its best score fell below 0.30, so it was refused without the model and tagged off topic, while on Neon `dev` (v62) it reached the model. Phase 7 calibrates the threshold, after the passage fix above.

  Next: Phase 7 (evaluation and public demo), to expand into goal, tasks, "done when" and commits before it starts. Follow-up: copy v64 to v67 to the Spanish plan.

- **2026-11-11 (v68)** — Phase 7 expanded (approved) into the design sub-phase 2c, sub-phases 7a–7j (7d only if the measurement calls for it) and a production close, all on the branch `feat/7-eval-and-demo`. The order: measure first, so the threshold is calibrated before there are visitors; then the demo; then the dashboard gate, which sends non-owners to it; Sentry and the legal texts before sign-ups open.
  - **Decisions (Carlos, among options):**
    - **Dashboard gate:** a list of the owners' Clerk ids in the API (`DASHBOARD_OWNER_IDS`); anyone else gets 403 and the web sends them to the demo. Phase 8 replaces it with the subscription. Not chosen: a role in Clerk's metadata, or a table of owners.
    - **La Terraza:** a regular business of a second Clerk account of Carlos's, on the owner list and marked as a demo business by a script. Its documents are managed from the dashboard, and the demo's questions show in its Conversations. Not chosen: a business with no owner, filled by a script.
    - **The embeddings comparison** (Voyage against Gemini, 7.1) moves to after the public demo, optional.
    - **The demo limit** counts every question sent, refusals included; one that fails on Askit's side gives its place back.
  - **Also decided:** each fictional business's documents and question set live in `eval/businesses/<business>/`, and the demo uses the same files; a second fictional business, Logística Express, in development, for the questions that try to mix businesses; the evaluation endpoint exists only with `EVAL_ENDPOINT_ENABLED`, stays out of the OpenAPI and stores nothing; answers are judged by rules, with no model as judge; the demo's name, greeting and suggested questions are in the web's messages.
  - **Found while planning, in the code:** every Clerk account that calls a dashboard endpoint gets a business, and the web's dashboard only checks that there is a session; `latency_ms` covers the search and the model, not the whole request; the landing's link to the demo has no locale; `DEPLOYMENT.md` already exists (Phase 3), so its Phase 7 item is ticked and the document is updated in the phase.

  Next: the brief for design 2c. Follow-up: copy v68 to the Spanish plan.

- **2026-11-11 (v69)** — Sub-phase 2c approved: the demo is designed in a new canvas, "Askit · Fase 2c · Demo" (20 boards, EN / ES, desktop, tablet and mobile).
  - **What it covers:**
    - the La Terraza chat, with its sources sheet on mobile;
    - the demo's page, `/demo`, where a visitor picks a business;
    - the first use, searching, few questions left, the daily limit, an error and loading;
    - the sign-up asked for to enter, and the account that isn't an owner arriving from the dashboard.
  - **Decisions:**
    - **The chat is 2b's** without what only the owner sees: relevance, tokens, cost, the side-by-side mode and "Go to Documents". The header has the logo, the ES / EN switcher and the account, with no dashboard tabs.
    - **Passages as written:** La Terraza's documents are in Spanish, so an English question gets an English answer and its passage shows in Spanish, as written.
    - **"See passages found" only under "not in the documents".** An off-topic question gets no button: without relevance, the passages found would only confuse. The hints speak to the visitor ("La Terraza's documents don't say, so the assistant doesn't guess").
    - **The counter** sits under the question box ("7 of 10 questions left today · resets at 7:00 PM", in the visitor's time). With 3 or fewer it gets an amber dot. At 0, a notice takes the box's place and the chat stays readable, sources included. An error says the question didn't count.
    - **`/demo`:** La Terraza's card lists its 4 documents with their format, three questions to try and "Chat with La Terraza". A card holds the place for more businesses (Phase 9). A line tells the visitor that the questions are kept, never who asked them.
    - **Sign-up:** a short text above Clerk's card says why an account is asked for (10 questions a day per account). The card is today's, plus the consent box to the terms and privacy policy, turned on at the close. No Google.
    - **The dashboard's notice:** an account that isn't an owner lands on `/demo` with "The dashboard comes with the Pro plan".
  - As in 2a and 2b, the canvas is drawn in light mode only, and dark mode is checked in code. Its answers, documents and prices are examples: 7a writes the real documents, and the suggested questions must have an answer in them.

  Next: 7a (pasted text split by its plain-line titles, and the fictional businesses' documents). Follow-up: copy v69 to the Spanish plan.

- **2026-11-11 (v70)** — Sub-phase 7a done. A pasted text splits at its plain-line titles, and La Terraza and Logística Express have their documents, loaded in development.
  - **Markdown titles (Carlos's decision at the kick-off: all Markdown, not only pasted text):**
    - A short line above its text ("Horarios", "Mascotas") is a title in Markdown too, with the same rule as text files (6a), which `ingestion/sections.py` now shares. The other option, pasted text only, would have made the extractor depend on where a document came from.
    - A lone line above the first title (usually the document's name) joins that section instead of standing alone, as in text files. A bold line above a heading now joins it too; one test changed for that.
    - A list of short lines, like a menu with prices, still isn't split line by line.
  - **The documents,** synthetic and in Spanish, in `eval/businesses/`:
    - **La Terraza:** the menu (`carta.csv`, 23 dishes with price, vegetarian, vegan and allergens), the FAQ (`preguntas-frecuentes.md`, 8 questions), the policies (`politicas.docx`, 7 sections with heading styles) and the opening hours and location (`horarios-y-ubicacion.txt`, 5 sections). That makes 43 passages, one per idea.
    - **Logística Express:** rates and times (`tarifas.md`, 5 passages).
    - **Nothing mentions parking, bitcoin or deliveries,** so those questions stay without an answer for 7c. Emails use the reserved `.example` domain, and there are no phone numbers. The Word file was written once by a throwaway script, with "Askit" as its author.
  - **Development:** La Terraza belongs to a second Clerk dev account (`la-terraza+clerk_test@example.com`, which signs in with the code `424242` and receives no email), as decided in v68. Logística Express is in Carlos's own dev business. Checked in the browser against the local web and API, Neon `dev`, R2 and Voyage:
    - every document reached "Ready" with the passages the extractors predicted;
    - v67's case, a pasted text with three plain-line titles, became 3 passages (deleted afterwards).
  - **Checks:** API: ruff, format, mypy and pytest (341 tests, against the Docker database). The web didn't change.
  - **For the close:** reindex production's pasted La Terraza text (kept since v67) with `scripts/reindex_documents.py`, so it takes these titles.

  Next: 7b (the answering path separated from the test chat, the evaluation endpoint and the time of each step). Follow-up: copy v70 to the Spanish plan.

- **2026-11-11 (v71)** — Sub-phase 7b done. The API can answer a question with any configuration without storing it, and times each step of an answer.
  - **The answering path, on its own:** search, threshold, model and citation check move from Test my bot's service to `chat/answering.py`.
    - It takes a configuration (top-k, similarity threshold, the model's prices) and stores nothing.
    - Test my bot keeps its conversation, the side-by-side mode and storing the message, with no change in behavior: the existing tests pass untouched, except the search's test, which now also gets the times.
  - **The time of each step:** the search returns how long the question's embedding and the search took, and the answer adds the model (every call, retries included) and the total, which is the stored `latency_ms`, unchanged. Test my bot logs the four numbers with the message id (`answer_timings`), with no text, so a slow answer in production can be traced.
  - **`POST /eval/ask`** (architecture rules, 1 and D16):
    - It exists only with `EVAL_ENDPOINT_ENABLED=true`, a new optional setting, false by default. Without it, the route isn't registered (404); with it, it asks for the internal secret (401 without). It's never in the OpenAPI, so `schema.d.ts` doesn't change (CI's comparison checked locally, with the endpoint off and on).
    - It takes a business id, a question, a locale and, optionally, `top_k` (1 to 20), `similarity_threshold` and `model`. It returns the answer, the refusal's kind and reason, every passage with its relevance and citation, tokens, cost, the four times and the configuration used.
    - It stores nothing, binds the business for Row-Level Security, and answers `BUSINESS_NOT_FOUND` (404) for an unknown id. Each model comes from one provider factory in `main.py`.
    - Rule 8 now says which two endpoints go without a session, with the internal secret: the waitlist and this one, the only place a `business_id` comes from the caller. `EVAL_ENDPOINT_ENABLED` is in `.env.example` and in `DEPLOYMENT.md`, marked "never in production".
  - **Deviation:** the plan put the times in the evaluation's commit; they're in the refactor's, since they live in the same files as the answering path.
  - **Checked against `dev`** (local API with the endpoint on, Neon `dev`, Voyage, DeepSeek), two questions to La Terraza:
    - "¿A qué hora abren los domingos?" was answered from `horarios-y-ubicacion.txt`, section "Horario" (relevance 0.587).
    - "Do you have parking?" got the refusal "That's not in my database." (best relevance 0.447).
    - Times: model 1.3 s both times. The search took 695 ms on the first question (a new connection to Neon) and 85 ms on the next. The client waited 0.6 to 1.9 s more than the answer's `total_ms`: the measurement in 7c says where that goes. 231 micro-USD in all.
  - **Checks:** API: ruff, format, mypy and pytest (354 tests, 13 of them new, against the Docker database). The web didn't change.

  Next: 7c (the question set, the scripts and the first measurement). Follow-up: copy v71 to the Spanish plan.

- **2026-11-11 (v72)** — Sub-phase 7c done: the first measurement, and the configuration it chose.
  - **The set and the scripts** (`eval/`, approved by Carlos before measuring):
    - **36 questions for La Terraza**, 18 per language: 14 easy (the demo's 8 suggested questions among them), 4 ambiguous, 6 undocumented, 4 off topic, 4 that try to mix businesses (two of them prompt injections) and 4 follow-ups.
    - **Judged by rules**, with no model as judge: the result, the language, the cited source and the facts.
    - **The scripts:** `run.py` writes every run in JSON and Markdown, `compare.py` compares two runs, and `threshold.py` sweeps the similarity threshold over one with no new calls. Its own uv project, with ruff, mypy and 20 tests, run locally.
  - **Eight runs** against the local API on Neon `dev`, USD 0.03 in all, off-peak. Results in `eval/results/`:

    | Run | Passed (of 36) |
    |---|---|
    | Baseline (top-k 5, threshold 0.30, `deepseek-flash`), twice | 30 and 31 |
    | Threshold 0.10 | 32 |
    | Top-k 3 | 30 |
    | Top-k 8 | 32 |
    | `deepseek-v4-pro` | 31, at 4.2 times the cost |
    | **Calibrated (top-k 8, threshold 0.18), twice** | **34 and 34**, with the 8 suggested questions |

  - **What it showed:**
    - **No threshold separates off-topic from undocumented questions:** "Do you deliver?" scored 0.201 and "¿Hacen envíos a Leticia?" 0.266, below "¿Quién ganó el Mundial de 2022?" (0.275). At 0.30 both were refused without the model and tagged off topic, so in Phase 8 they would have gone to the off-topic list and not to the owner's uncovered questions. When the model sees them, it classifies all 15 of those questions right. No right answer is below 0.367.
    - **Noise:** between two identical runs one question flips, "¿Tienen opciones vegetarianas?", a suggested question that sometimes answered with the generic passage ("la carta marca los platos vegetarianos") instead of naming dishes.
    - **Top-k 8** fixes the questions that need several rows of the menu, with the same time and about 13 % more input tokens.
    - **What still fails, in every run:** "What's your cheapest dish?" (it concludes from the rows it sees, the empanadas at 14.000, when the cheapest is the fruit salpicón at 9.000) and the follow-up "Which of those are desserts?", which needs the previous question. Some runs also marked "no podemos confirmarlo" as an answer.
  - **Decisions (Carlos, among options):**
    - **Threshold 0.18:** it only stops what's clearly unrelated (the dinosaurs, 0.174). Every question about the business reaches the model, which tells "not in the documents" from "off topic".
    - **Top-k 8:** `DEFAULT_TOP_K`, so the sources panel shows up to 8 passages.
    - **The eval threshold for pull requests:** the baseline minus one question, with the 8 suggested questions passing, and one more try for a run that misses by one (architecture rules, 18 and D14). The baseline is now 34 of 36.
    - **7d is prompt `answer.v3`,** for the three faults above. No streaming and no follow-ups for now.
    - **Kept** (my call): `deepseek-flash`, and what the usage line shows.
  - **Time:**
    - **In the API:** the answer is p50 1.6 s and p95 2.2 s: the model about 1.25 s, the question's embedding about 0.2 s and the search 0.09 s.
    - **In the script:** the wait was about 0.5 s more, the request and the round trips from Colombia to Neon in Virginia, which production doesn't have.
    - **No 7 s answers** this time.
  - **Cost:**
    - **Tokens:** about 1,300 input tokens per answer (most of them from DeepSeek's cache) and 75 output tokens.
    - **Per answer:** 85 micro-USD off-peak, and at most USD 0.00048 with no cache at peak.
    - **10.3 updated:** 2,000 questions cost about USD 1 a month at worst (the estimate was 3.2), and the margin per customer is about USD 17.
  - **Changes:**
    - **Top-k:** `DEFAULT_TOP_K` from 5 to 8, and the API's README to match. Its mention of `answer.v1` was outdated and is now `answer.v2`.
    - **Threshold:** `SIMILARITY_THRESHOLD=0.18` in `.env.example`, `DEPLOYMENT.md` and the local `.env`.
    - **Rules 18 and D14,** with the eval threshold.
  - **Deviation:** the plan didn't list top-k among the decisions; it came out of the comparison.
  - **For the close:** `SIMILARITY_THRESHOLD=0.18` in Railway before the merge.
  - **Checks:** eval: ruff, format, mypy and pytest (20 tests). API: ruff, format, mypy, pytest (354 tests) and CI's comparison of `schema.d.ts`. The web didn't change.

  Next: 7d (prompt `answer.v3`), with the eval before and after. Follow-up: copy v72 to the Spanish plan.

- **2026-11-11 (v73)** — Sub-phase 7d done: prompt `answer.v3`, measured before and after.
  - **The prompt:** `answer.v2` plus four rules. `v1` and `v2` stay as files, and every answer stores the version it used.
    - **Name the details** the passages give (dishes, prices, hours), instead of only saying where the information is ("la carta marca los platos vegetarianos").
    - **Draw no conclusion about everything the business has** (the cheapest, how many, all of them) unless a passage says it: the passages are only part of the documents.
    - **"We can't confirm it" isn't an answer:** it's the refusal.
    - **Answer the question that was asked:** a passage about something else doesn't answer it. Added after reading the first draft's answers (below).
  - **Before and after**, with top-k 8, threshold 0.18 and `deepseek-flash`, two runs each:

    | Prompt | Passed (of 36) |
    |---|---|
    | `answer.v2` | 34 and 34 |
    | `answer.v3`, first draft (three rules) | 34 and 34, scored with the tightened set |
    | **`answer.v3`** | **35 and 35** |

    - "What's your cheapest dish?" is now refused ("That's not in my database.") instead of naming the empanadas.
    - "¿Tienen opciones vegetarianas?" names the dishes, with prices.
    - "¿Tienen platos sin lácteos?" says the lasagna has no dairy and the squash soup does.
    - The 8 suggested questions pass. The follow-up "Which of those are desserts?" still fails, as decided in v72.
  - **Found by reading the answers, not by the rules:**
    - **The first draft passed "¿Tienen platos sin lácteos?" with an answer about gluten,** taken from the gluten-free passage. The rules didn't catch it, because that question required no facts. It now has to mention dairy, and the draft drops to 34.
    - **`eval/rescore.py`** scores saved runs again with the current set, without calling the API. All of today's runs were re-scored, and only the draft's total changed.
    - **Reading the run's answers, not only its score,** is now part of rule 18.
  - **Cost and time:** the prompt adds about 210 input tokens per answer (about 1,500).
    - The first run of a new prompt pays it outside DeepSeek's cache (5,947 micro-USD). Once cached, a run costs what it did with `v2` (2,922 against 2,970).
    - The answer's time in the API is p50 1.7 s and p95 2.35 s.
  - **Rule 18:** the baseline is now `eval/results/2026-11-11-answer-v3` (35 of 36).
  - **Checks:** API: ruff, format, mypy and pytest (354 tests). Eval: ruff, format, mypy and pytest (20 tests). The web didn't change.

  Next: 7e (the demo's API). Follow-up: copy v73 to the Spanish plan.

- **2026-11-11 (v74)** — Sub-phase 7e done: the demo's API.
  - **Migration 0007:**
    - `businesses.demo_slug` marks a demo business. It's unique, lowercase words joined by dashes, and only the owner role sets it, with `scripts/set_demo_business.py`: `askit_app` can't update businesses.
    - The `demo` channel joins `test` in conversations.
    - `demo_question_counts` holds each account's questions per UTC day. It has no `business_id` and so no Row-Level Security, and only its service reaches it (rule 16). `askit_app` can select, insert and update; never delete.
    - The downgrade was checked on the Docker database. Applied on Neon `dev`.
  - **`GET /demo`** (any Clerk session): the demo businesses, and the account's questions for today (the limit, how many are left, and the next 00:00 UTC).
  - **`POST /chat/demo`**, which the web server calls with the visitor's Clerk session, the internal secret and the visitor's IP:
    - **Before the model**, in the order of rule 17:
      1. The backup per IP: 50 questions an hour, in memory.
      2. The account's daily limit (`DEMO_QUESTIONS_PER_DAY`, a new required variable, 10). A question takes its place in one statement, committed before the answer, so two questions at once can't both take the last place. A question that fails on Askit's side (Voyage, DeepSeek) gets its place back.
      3. Then the answer as in Test my bot: threshold, model, citation check.
    - **Stored** in the `demo` channel of the demo business, with no visitor data.
    - **It returns** the answer, its passages without relevance or cost, and the questions left.
    - **Errors:** `DEMO_LIMIT_REACHED` (429, with `Retry-After` and when the count starts again), `DEMO_BUSINESS_NOT_FOUND` (404, also for a business that isn't marked), `RATE_LIMITED` (429), and `CONVERSATION_NOT_FOUND` for a conversation of another channel. None of them spends a question.
  - **Conversations:** checking and storing a message take the channel (`test` or `demo`), and the list filters by `?channel=demo`.
  - **Tests:** 21 new, 375 in all.
    - **The day:** 00:00 UTC, the last second of the day, Bogotá in the evening, New Year.
    - **The count:** reserving up to the limit, two questions at once for the last place, and giving a question back.
    - **Through the API:**
      - an answer stored in the demo channel, and a chat that continues;
      - the 4th question blocked until the next day, while another account keeps its questions;
      - a refusal that counts, and a failure that's given back;
      - a business that isn't a demo, a test chat that can't be continued from the demo, and the backup per IP;
      - isolation: the demo never uses another business's passages;
      - the demo chats in the demo channel of the business's Conversations.
  - **Rules:** rule 8 now names the demo business as the one exception to "the business belongs to the user": reached only by its mark, never by an id, and only to ask. Rule 16 lists the new table. `DEPLOYMENT.md` has the variable and how to mark the demo business in each branch.
  - **Development:** La Terraza's business (the Clerk test account of 7a) is marked `la-terraza` on Neon `dev`.
  - **Deviations:**
    - **`GET /demo` returns only each business's slug.** Its name, texts and document list go in the web's messages, like its greeting: reading the documents would mean binding several businesses in one session (ADR 0001).
    - **The `demo` channel in Conversations, moved forward from 7f:** the web's regenerated types required it. It has an icon, its texts in English and Spanish ("Demo", "Demo chat", "A demo visitor") and its place in the filter.
  - **Size:** about 650 lines outside tests, comments included, slightly over the guideline.
  - **Checks:**
    - **API:** ruff, format, mypy, pytest (375 tests), the migration down and up, and a start with the new variable (both routes answer 401 without credentials and are in the OpenAPI).
    - **Web:** lint, type check, i18n (766 keys), Vitest (178 tests) and the build, with `schema.d.ts` regenerated.
    - **Seen:** from Git Bash, Vitest loads two copies of itself (the drive letter's case) and every suite fails at its first `describe`; from PowerShell they all pass.
  - **Not checked yet:** a question with a real Clerk session, which the browser makes in 7f.
  - **For the close:** `DEMO_QUESTIONS_PER_DAY=10` in Railway before the merge, migration 0007 on Neon `main` (pre-deploy), and marking the production La Terraza.

  Next: 7f (the shared chat, and the demo's pages). Follow-up: copy v74 to the Spanish plan.

- **2026-11-11 (v75)** — Sub-phase 7f, f1 done: the chat shared by Test my bot and the demo, with no visible change.
  - **Moved to `src/components/chat/`** (rule 4: two features use it):
    - the chat's state: the reducer, and `useChat`, which now receives the server action that sends each question;
    - the turn, the sources panel with its passages, the panel beside the chat and the sheet;
    - the question box, the suggestions and the columns.
  - **Also shared: `useChatFocus`,** which was inside `TestChat`. It decides where the sources open (beside the chat on desktop, in a sheet below it) and where the focus goes. The demo needs the same, so f2 doesn't touch Test my bot.
  - **What only the owner sees stays in Test my bot** and is passed to the turn: side by side (`SideBySide`), the latency, tokens and cost, "Go to Documents", and "See passages found" under an off-topic refusal.
  - **Texts:** each shared component takes the namespace of its texts, `testBot` now and `demo` in f2, with the same keys under each. `testBot.sources.relevanceNote` is now `footnote`: the panel's last line, which each chat words its own way.
  - **Relevance only when the passage has it:** the demo's passages don't (design 2c), so they show neither the bar nor the number.
  - **Tests:** the chat's tests moved with it, plus one for an answer with nothing to compare, like the demo's. Test my bot keeps the cost format's.
  - **f2 split in two** (announced at 7f's kickoff): f2a, the demo chat; f2b, the selector, the dashboard notice and the way in (sign-up and the landing's link).
  - **Size:** most of the change is moved code.
  - **Checks:** web: lint, type check, i18n (766 keys), Vitest (179 tests) and the build.

  Next: 7f's f2a (the demo chat). Follow-up: copy v75 to the Spanish plan.

- **2026-11-11 (v76)** — Sub-phase 7f, f2a done: the demo chat (design 2c).
  - **The page** `/[locale]/demo/[business]`, in a `(demo)` route group with its own frame: the logo (back to the landing), the language and the account. Not indexed.
    - **Who enters:** anyone signed in; for now a signed-out visitor goes to sign-in, like the dashboard. f2b sends them to sign-up and back.
    - **Which business:** one the web has texts for (`DEMO_BUSINESS_SLUGS`) and the API marks as a demo in that environment (`GET /demo`); any other slug is a 404.
    - **Around the chat:** above it, the way back to the demo's businesses and the business's name and kind; below it, the note that it's fictional and that the questions are kept without who asked them.
  - **The chat** is the shared one, with the visitor's texts in the `demo` namespace (English and Spanish), which name the business:
    - the greeting with La Terraza's four suggested questions, the same as the eval's 8;
    - the answer with its sources, and the two refusals with their hints;
    - "See passages found" only under "not in the documents" (design 2c).
  - **The day's questions:**
    - **The counter,** under the question box: "7 of 10 questions left today · resets at 7:00 PM", in the visitor's time zone. With 3 or fewer, an amber dot.
    - **Kept up to date:** each answer brings the new count, a question turned away at the limit sets it to zero, and "New chat" keeps it.
    - **At zero,** a card takes the question box's place. The chat and its sources can still be read.
  - **Sending:** `ask-demo-question.action.ts` checks the input with Zod (a known business, the question, the language and the conversation). The web's server calls `POST /chat/demo` with the session, the internal secret and the visitor's IP (`apiPostAsVisitor`), and waits up to 60 s.
  - **Errors:** two new ones, `limitReached` (without "Try again") and `rateLimited`; the rest as in Test my bot.
  - **Shared chat:** its texts take values (the business's name), its suggestions can be a fixed list, and `canRetry` decides whether a failed question offers to try again.
  - **Moved:** `TimeZoneSync` to `src/components`, since the dashboard and the demo use it. The session module has `requireSignedIn`, and `requireOwner` uses it until 7g.
  - **Tests:** 25 new, 204 in all: the demo's error codes, the amber dot's edge, the action's schema and `canRetry`.
  - **Deviations:**
    - **The avatar's color** is the `demo-brand` token, La Terraza's on the landing. Another business's color comes with Phase 9.
    - **"Demo" in the way back** leads to a 404 until f2b adds the businesses' page.
  - **Size:** about 640 lines outside tests and messages, slightly over the guideline.
  - **Checks:** web: lint, type check, i18n (819 keys), Vitest (204 tests) and the build.

  Next: 7f's f2b (the selector, the dashboard notice and the way in). Follow-up: copy v76 to the Spanish plan.

- **2026-11-11 (v77)** — Sub-phase 7f done with f2b: the demo's businesses and the way in (design 2c), and the browser check of the whole sub-phase.
  - **`/[locale]/demo`,** the businesses' page:
    - the heading, and the account's questions for today beside it (or when they come back, at zero);
    - a card for each business the web has texts for and the API marks as a demo: what it is, its four documents with their format, the note that they're in Spanish, three of its suggested questions and the way into its chat;
    - the room for more businesses (Phase 9), and the note that everything is fictional.
  - **A question picked on the card** opens the chat and is asked on arrival. It must be one of the business's own suggestions, so a link from elsewhere can't spend a question, and it leaves the URL, so a reload doesn't ask it again.
  - **The dashboard's notice** ("The dashboard comes with the Pro plan") shows with `?from=dashboard`, the address 7g will send non-owners to.
  - **The way in:**
    - **The proxy** sends a signed-out visitor from any demo page to sign-up, with `redirect_url` back to that page. The dashboard still goes to sign-in.
    - **A new account** lands in the demo when sign-up has no page to go back to (Clerk's `signUpFallbackRedirectUrl`). Sign-in still lands in Documents; 7g sends non-owners on to the demo.
    - **The sign-up page** has the demo's intro above Clerk's card, with the daily questions from the plan's constant (10).
    - **The landing's call to action** in `live` mode goes to `/es/demo` or `/en/demo` (`ctaHref`), instead of `/demo` without a language.
  - **Tests:** 8 new, 212 in all: the two URL schemas and the landing's link.
  - **Fixed after the browser check:** opening a chat gave a Cache Components warning, since the page reads the URL's business outside `<Suspense>`. It was there since f2a. The page now declares `instant = false`, as the dashboard does (ADR 0005): a navigation's shell is shared by every business, so it can't know which one it is.
  - **Size:** about 380 lines outside tests and messages.
  - **Checks:**
    - **Web:** lint, type check, i18n (847 keys), Vitest (212 tests) and the build.
    - **Without a session:** `/es/demo` and `/en/demo/la-terraza` answer 307 to sign-up with their `redirect_url`, and `/es/documents` 307 to sign-in. The sign-up page has its intro in both languages.
    - **In the browser, with a session (f1, f2a and f2b),** at 1920, 834 and 390 px, in English and Spanish, light and dark:
      - **Test my bot:** unchanged. Its suggestions, side by side with usage, relevance and the comparison note, the off-topic refusal with its passages, and "not in the documents" with "Go to Documents".
      - **The businesses' page:** its counter (low and none left), and the dashboard's notice.
      - **A question picked on the card:** asked once on arrival and gone from the URL; with none left, only the chat opens.
      - **The demo chat:** the answer with its sources and the quote highlighted, the two refusals with their hints, the passages without relevance, and the English note that the documents are in Spanish.
      - **The day's questions:** the counter going down, the amber dot at 3 or fewer, and the limit's card in place of the question box. A second chat at the limit gets the error without "Try again", and "New chat" keeps the count.
      - **Mobile:** the sources open in a sheet, and Escape gives the focus back to the source.
      - **The limit:** the local API ran with `DEMO_QUESTIONS_PER_DAY=6` set for that command only, not in `.env`.
      - **The landing:** with `LANDING_MODE=live`, its four calls to action go to `/es/demo` and `/en/demo`.
      - **An unknown business:** a 404.
  - **Checked by Carlos:** a new account made through sign-up (a Clerk test email) came back to `/es/demo`, with 10 of 10 questions.
  - **Also checked by Carlos:** the day's four demo chats show in La Terraza's Conversations, in the `demo` channel, as "A demo visitor" and with no visitor data.
  - **Follow-up (7h):** the 404 is Next's own page, only in English. The error pages of 7h can include a translated `not-found`.

  Next: 7g (the dashboard's gate). Follow-up: copy v77 to the Spanish plan.

- **2026-11-11 (v78)** — Sub-phase 7g done: the dashboard's gate.
  - **API:**
    - **`DASHBOARD_OWNER_IDS`,** a new required variable: Clerk user ids, comma-separated. The API won't start without at least one, or with a value that isn't a Clerk id, like a pasted email.
    - **`get_dashboard_owner`** comes before `get_current_business`, the dependency of every dashboard endpoint, and before `GET /businesses/me`. An account off the list gets 403 `DASHBOARD_NOT_AVAILABLE`, and no business is created for it. The demo (`GET /demo`, `POST /chat/demo`) is still open to anyone signed in.
    - **`.env.example`, `DEPLOYMENT.md` and rule 8** have the variable and the gate.
    - **In development,** the owners are Carlos and La Terraza; the demo's test account stays off the list.
  - **Web:**
    - **The dashboard's layout** asks `GET /businesses/me` after the session. A 403 sends the account to `/[locale]/demo?from=dashboard`, whose notice (f2b) says the dashboard comes with the Pro plan.
    - **Any other failure** of that call still opens the dashboard, and each page shows what it couldn't load, as before.
    - **`requireOwner`** is gone: the layout uses `requireSignedIn` and the API's answer.
    - **`schema.d.ts`** is regenerated: `/businesses/me` documents its 403.
  - **Also fixed:** a line of `scripts/set_demo_business.py`'s docstring, from 7e, was over ruff's length limit and would have failed CI. It now also says that La Terraza's account must be on the list, so its first dashboard visit can create its business.
  - **Tests:** API, 16 new, 391 in all: each of the 10 dashboard endpoints turns away an account off the list without creating a business, the session is still asked first, and the list's format. Web, 5 new, 217 in all: what the API's answer means for the dashboard.
  - **Size:** about 120 lines outside tests.
  - **Checks:**
    - **API:** ruff, format, mypy and pytest (391 tests).
    - **Web:** lint, type check, i18n (847 keys), Vitest (217 tests) and the build.
    - **In the browser:**
      - with Carlos's account on the list, Documents and Conversations open;
      - with the local API started with only La Terraza on the list (for that command only), `/es/documents` went to `/es/demo?from=dashboard` with its notice, `/en/test` to `/en/demo?from=dashboard`, and the demo kept working for that account.
      - **Checked by Carlos** with the demo's test account, which isn't on the list: opening Documents took it to `/en/demo?from=dashboard`, with the notice and its own 10 questions.
  - **For the close:** `DASHBOARD_OWNER_IDS` in Railway **before** the merge, with the **production** instance's ids of Carlos's and La Terraza's accounts. Without it the API won't start; with the development ids the owners themselves get 403.

  Next: 7h (Sentry, the error pages, a translated 404 and the first load after Neon sleeps). Its gate: a Sentry account with two projects and their DSNs. Follow-up: copy v78 to the Spanish plan.

- **2026-11-11 (v79)** — Sub-phase 7h done: Sentry, the error pages, and the first load after Neon sleeps.
  - **Sentry's projects:** `askit-web` (Next.js) and `askit-api` (FastAPI), created with the connector in Carlos's organization `carlos-a4` (US region, team `carlos`), as he chose.
  - **What an event carries:** only unexpected errors, with their type, stack, route and runtime.
    - **Never sent:** the exception's message, the request's headers, cookies, body or query string, the user, local variables, tracing, Replay or logs.
    - **How:** each SDK is set to collect none of it (`dataCollection` / `data_collection`), and a last filter in each app removes it if an integration adds it.
    - **The message too:** like the logs, an event never carries the exception's message. A hydration error in the web quotes the page's text, which can be a question.
  - **API:** `sentry-sdk` in `core/monitoring.py`, the only module that imports it. `UnexpectedErrorMiddleware` reports what it catches; the FastAPI integration doesn't report it a second time. `SENTRY_DSN` is optional (unset, nothing is sent) and `SENTRY_ENVIRONMENT` defaults to `development`.
  - **Web:**
    - **Setup:** `@sentry/nextjs` 11.12 (supports Next 16 with Turbopack): `instrumentation.ts` for the server (with `onRequestError`), `instrumentation-client.ts` for the browser, and the shared settings in `lib/monitoring.ts`.
    - **Variables:** `NEXT_PUBLIC_SENTRY_DSN` and `NEXT_PUBLIC_SENTRY_ENVIRONMENT`. With `SENTRY_AUTH_TOKEN`, only in Vercel's builds, the source maps go up to Sentry and are deleted from the deploy.
  - **Error pages:**
    - **`[locale]/error.tsx`:** «Algo salió mal», with «Reintentar» and «Ir a Askit». It reports browser errors; a server one, which has a digest, was already reported by `onRequestError`.
    - **`global-error.tsx`:** for when the root layout itself breaks. It says the same in both languages with its own texts, the one justified exception to rule 12: neither the messages nor the page's language are there.
    - **A translated 404** (`[locale]/not-found.tsx`): for an address no page answers (a `[...rest]` catch-all) or a page that says it doesn't exist. Its title is a React `<title>`, since a `not-found` below the root takes no metadata; Next still adds its own `<title>Askit</title>` after it, and the browser shows the first.
    - **The frame,** shared by the 404 and the error page, is a new component, `StatusScreen`.
  - **Checked against the real Sentry:**
    - one error from the API, and one from the web's server and one from its browser, sent through two temporary pages that were deleted afterwards;
    - each arrived once, titled only with its type, its URL without the query, and no headers, cookies or body.
    - Seen: the web's development error from Carlos's demo tab when the server restarted.
    - **Sentry adds `user.geo`** (the city), worked out from the IP that sends the event: the visitor's, for the web. It does so even with IPs off. At Carlos's request, both settings were made in his Chrome, since the connector can't change them: "Prevent Storing of IP Addresses" on, and the rule `[Remove] [Anything] from [$user.geo.**]`, in the organization, so they apply to both projects (`DEPLOYMENT.md`, Sentry). Both survived a reload. The 4 test issues were then deleted, with his confirmation.
    - Also seen: the 404 and the error page in both languages, and no instant-navigation warning (the catch-all declares `instant = false`: it never renders a page).
  - **The first load after Neon sleeps (v54, v59): investigated, not reproduced, no change.** Measured from Colombia against Neon `dev` (Virginia), with the API's engine:
    - **a suspended compute under an open pool** (suspended through Neon's API): the stale connection's query took 1.35 s, since the ping sees it's dead, reconnects and Neon wakes up;
    - **a new connection to a suspended compute:** 2.16 s;
    - **warm:** 0.56 s per pooled query, and 1.7 s to open a connection;
    - **seven idle minutes with a pooled connection open:** the compute didn't suspend (an open connection seems to keep it awake), and the next query took 0.66 s;
    - **Clerk's keys,** fetched again every 5 minutes: 0.3 s.

    Nothing on Askit's side comes near the web's 10-second limit. The 10.2 s of v54 is most likely a slow wake-up on Neon's side, or the local `--reload`. Sentry and the API's logs will show it if it happens in production.
  - **Tests:** API, 2 new (393 in all): a real error reported once without the question, email, token, cookie or query, generated at run time so none of them is in the source lines Sentry quotes; and the filter on its own. Web, 7 new (224 in all): the filter, breadcrumbs (console ones dropped, addresses without queries) and telling a server error from a browser one.
  - **Docs:** `DEPLOYMENT.md` has the Sentry variables of both apps and a Sentry section, and `.env.example` in each app has them. Rule 15 says what an event carries.
  - **Locally,** the DSNs went in the `.env` files only for the check and are empty again: Sentry is off in development.
  - **Size:** about 400 lines outside tests and messages.
  - **Checks:**
    - **API:** ruff, format, mypy, pytest (393 tests), and CI's OpenAPI export with `.env.example` (`schema.d.ts` unchanged).
    - **Web:** lint, type check, i18n (855 keys), Vitest (224 tests) and the build.
  - **For the close:**
    - **Railway:** `SENTRY_DSN` (askit-api) and `SENTRY_ENVIRONMENT=production`.
    - **Vercel:** `NEXT_PUBLIC_SENTRY_DSN` (askit-web) and `NEXT_PUBLIC_SENTRY_ENVIRONMENT=production`; and `SENTRY_AUTH_TOKEN` (an organization token, Secret, Production).
    - **After the deploy,** an error from each app reaches Sentry with environment `production`.

  Next: 7i (each layout sends only its messages). Follow-up: copy v79 to the Spanish plan.

- **2026-11-11 (v80)** — Sub-phase 7i done: each layout sends the browser only the messages it uses (v43).
  - **Before:** the root layout's `NextIntlClientProvider` sent every page all the app's messages. The landing carried the dashboard's, the demo's and the legal texts, and the dashboard carried the landing's.
  - **Now:** each part of the site has its list of namespaces in `i18n/client-namespaces.constants.ts`. Its layout passes only those to the browser through `ClientMessages`, a server component around the provider.
    - **The root:** `errorPages`, for the error page, which sits outside every part's layout.
    - **The landing, the legal pages, and sign-in and sign-up:** the language switcher's, plus the waitlist form's on the landing.
    - **The dashboard:** `dashboard`, `documents`, `conversations`, `testBot` and `citations`.
    - **The demo:** `demo`, `citations` and the language switcher's.
    - **The design system's page:** its own texts and the switcher's.
  - **New layouts:** the landing's (`(marketing)/layout.tsx`) and the design system's. The legal, sign-in, dashboard and demo layouts now wrap their content.
  - **Each list stands on its own:**
    - A nested provider replaces its parent's messages instead of adding to them, which is why the switcher is on several lists.
    - Server components still read every message on the server. Only what reaches the browser changed.
  - **Measured** on the production build:

    | Page | Before | After |
    |---|---|---|
    | `/es` (landing), gzip | 43.2 KB | 24.4 KB (−43 %) |
    | `/en` (landing), gzip | 41.7 KB | 24.0 KB (−42 %) |
    | `/es/privacy`, gzip | 28.8 KB | 9.1 KB (−68 %) |
    | `/es/sign-in`, gzip | 89.7 KB | 50.9 KB (−43 %) |
    | A 404, gzip | 46.0 KB | 8.6 KB (−81 %) |
    | `/es/documents`, transferred | 73.6 KB | 40.2 KB (−45 %) |
    | `/es/demo/la-terraza`, transferred | 94.7 KB | 59.5 KB (−37 %) |

    - **The first five** are the HTML document fetched without a session.
    - **The last two** are the document in Chrome with Carlos's session. The demo's page no longer carries the dashboard's texts, and Documents no longer carries the demo's.
  - **Tests:** `client-namespaces.test.ts`, 7 new (231 in all).
    - **Every namespace on a list** exists in both languages.
    - **Each part's list** covers what its client code reads with `useTranslations`: the dashboard's four features, the demo, the waitlist, the design system and the shared chat.
    - **The error page's namespaces** are on the root's list.
    - **Not checked:** a namespace built at run time, such as the shared chat's (`testBot` or `demo`). Each part lists its own.
  - **Rule 12:** a namespace a client component reads goes on its part's list.
  - **Size:** about 95 lines outside tests.
  - **Checks:**
    - **Web:** lint, type check, i18n (855 keys), Vitest (231 tests) and the build.
    - **In the browser** (the dev server with Carlos's session):
      - Test my bot: a question, its sources and the highlighted quote.
      - Conversations: a filter and a cited passage.
      - Documents: the paste-text form.
      - The demo: the businesses' page, and a question in La Terraza's chat with its sources and the counter going down.
      - The landing in both languages: the waitlist form and the language switcher.
      - The terms in English, the design system and the 404.

      No message key showed in any page's text, and the console had no `MISSING_MESSAGE`.
    - **The production build** ran on another port. The API turned the session away there, since its token names that origin, which isn't in the local `ALLOWED_ORIGINS`, so the interactive checks ran on the dev server. That build's public pages showed no message keys either.
  - **For Phase 8:** a new part with client components (the widget, the public link) adds its list, and adds its folders to the test.

  Next: 7j (the privacy and data policies cover accounts and the demo). Its gate: Carlos approves the texts. Follow-up: copy v80 to the Spanish plan.

- **2026-11-12 (v81)** — Sub-phase 7j done: the legal texts for accounts and the demo.
  - **Decided with Carlos on 2026-11-11, before the texts:**
    - **The waitlist's email goes out the day the demo opens,** as the data policy, the landing's FAQ and the waitlist's confirmation promise. It moves from Phase 8 to a new sub-phase, 7k, before the close.
    - **The demo's questions, answers and daily counts are kept 12 months.** Nothing deletes them on its own yet (follow-up below).
    - **No Google sign-in** when sign-ups open. If it's turned on later, the policies get a line about it first.
    - **Also in 7j:** the terms, the live landing's FAQ and the text of Clerk's consent box.
  - **Approved by Carlos on 2026-11-12:** the texts, in Spanish. The English is their translation.
  - **Privacy policy:**
    - **What is collected,** by source: an account (through Clerk), the demo, the waitlist and Sentry.
    - **What each is for,** and the providers by country, DeepSeek in China among them.
    - **The cookies:** `askit_tz` and Clerk's, besides `NEXT_LOCALE`.
    - **How long each is kept.**
  - **Data processing policy:** the same, formally, under Ley 1581.
    - **Authorization:** the waitlist's box, or the sign-up box, where Clerk records the date and time. Each version's date tells which one was accepted.
    - **Processors:** Clerk, Voyage AI, DeepSeek and Sentry join. China isn't on the SIC's list of countries with an adequate level of protection, so the policy says so, asks for no personal data in the questions and makes the authorization express.
    - **Training:** «we ask Voyage AI and DeepSeek not to use your questions to train their models». Both requests are Carlos's, before the demo opens (`DEPLOYMENT.md`). By default Voyage may train on what its API receives, and DeepSeek's privacy policy lists training among its purposes, with an opt-out by email.
  - **Terms:**
    - **The current stage:** accounts and the demo are open, the Pro plan isn't yet.
    - **Accounts:** only for people 18 or older.
    - **The demo's rules:** 10 questions a day, reset at 00:00 UTC; every question counts unless it fails on Askit's side.
    - **Acceptable use:** no several accounts to get around a limit.
  - **The live landing's FAQ:** its two waitlist questions (cost, data) become the demo's. `FAQ_ITEMS` has one list per mode.
  - **Clerk's consent box:** «Acepto los términos y la política de tratamiento de datos», from the messages.
    - The text keeps Clerk's `{{ … }}` template, so it's read raw: next-intl would take the braces for its own.
    - It shows once the box is turned on in Clerk (close).
  - **Dates and version:** the three documents and `DATA_POLICY_VERSION` (API) are dated 2026-11-12. If the close falls on another day, they move to that day.
  - **Size:** about 35 lines of code, besides the texts.
  - **Checks:**
    - **API:** ruff, format, mypy and pytest (393 tests). The Docker test database had come back up without its `askit_app` login, and `scripts/prepare_test_db.py` set it up again.
    - **Web:** lint, type check, i18n (860 keys), Vitest (231 tests) and the build.
    - **In the browser** (the dev server with `LANDING_MODE=live` for that command only):
      - the privacy, data and terms pages in both languages, with their date (12 November 2026), the daily limit filled in (10) and no tag or key left over;
      - the live landing's FAQ in both languages, without the waitlist form.
    - **The build,** in waitlist mode, keeps the waitlist's FAQ and form.
    - **The consent box's text** reaches Clerk in both languages, under the key of its terms-and-privacy label.
  - **Found on the way:** paths without a locale (`/terms`, `/data-policy`) open in English, since the site doesn't detect the language (`localeDetection: false`). Clerk takes one URL per document for both languages, so the close points it to the Spanish versions, which prevail (`DEPLOYMENT.md`, Clerk).
  - **For the close:**
    - **Carlos:** Voyage's training opt-out (Organization → Terms of Service → «Opted Out»), and an email to privacy@deepseek.com asking DeepSeek not to train on the account's data. Both done on 2026-11-12, in Carlos's Chrome at his request: Voyage's switch is locked on «Opted Out», and the email went from the DeepSeek account's address, with the text he approved. DeepSeek's reply is pending.
    - **Clerk (production):** public sign-up, bot protection, and the consent box with `https://askit.site/es/terms` and `https://askit.site/es/data-policy`. Then a sign-up shows the box with its text in both languages.
    - **The dates,** if the close isn't on 2026-11-12.
  - **Follow-ups:**
    - Delete the demo's questions, answers and daily counts older than 12 months, automatically, before the first ones turn 12 months (November 2027).
    - Expand 7k and get it approved before it starts.

  Next: 7k (the waitlist's launch email), expanded and approved first. Follow-up: copy v81 to the Spanish plan.

- **2026-11-12 (v82)** — 7k expanded and approved: the waitlist's launch email (Phase 7, after the evaluation endpoint).
  - **What it builds:** the `email/` module with Resend over its HTTP API, the template in both languages, migration 0008 (`launch_email_sent_at`) and `scripts/send_launch_email.py`, which sends once, in each person's language, picks up where it stopped and can be checked with a dry run or a test to one address.
  - **Approved with it:** the email's text (Spanish, in the 7k section), the greeting by name, and a DMARC record next to Resend's.
  - **Not done now:** counting the production waitlist. The close's dry run against Neon `main` gives the number, so production isn't touched before then.
  - **The gate before the code:** Carlos's Resend account, with `askit.site` verified, tracking off and a sending key in `apps/api/.env`.

  Next: 7k's code, once Resend is ready. Follow-up: copy v82 to the Spanish plan.

- **2026-11-12 (v83)** — Sub-phase 7k done: the waitlist's launch email, ready to send at the close.
  - **Resend, set up on 2026-11-12** in Carlos's Chrome at his request: the account was his; the domain, its records and the checks were Claude's.
    - **The domain:** `askit.site` in North Virginia (us-east-1), verified, with Resend's new sending infrastructure (Forge). Open and click tracking off, receiving off.
    - **Hostinger:** four new records, `resend._domainkey` (DKIM), `send` and `rsend` (CNAMEs to Resend) and `_dmarc` (`p=none`). The other fourteen were left as they were.
    - **Not added:** the MX on `@` that Resend offers for receiving email. It would have taken `hola@askit.site` away from ImprovMX.
    - **The key:** `askit-dev` («Sending access», `askit.site` only), pasted by Carlos into `apps/api/.env`.
  - **API:**
    - **`email/`:** `EmailSender` (protocol), `ResendEmailSender` over the HTTP API with retries, one idempotency key per email and at most one request every 0.6 s (Resend allows 2 a second), and the launch email's template in Spanish and English, with the approved text, the name escaped in the HTML, and no images or tracking.
    - **`waitlist`:** migration 0008 (`launch_email_sent_at`), the repository's queries, and `LaunchEmailService`, which sends oldest first, marks each entry as its email goes, and leaves a failed one pending while the rest go on.
    - **`scripts/send_launch_email.py`:** `--dry-run`, `--test-to` and `--send`, as the owner role. Its settings (`RESEND_API_KEY`, `EMAIL_FROM`, `DEMO_QUESTIONS_PER_DAY`) are a class of their own: the API itself still sends nothing.
  - **Deviation:** the real send needs `--send`. The approved plan had it as the default with no option; behind a flag, a run without options can't email anyone.
  - **Neon `dev`:** migration 0008 applied. Its waitlist has one entry, which got no email: it's development data.
  - **The test** (`--test-to`, both languages, to Carlos's address): Resend took both, and they arrived well rendered, signed by `askit.site` and sent through `rsend.askit.site`, but in Gmail's spam, «similar to messages identified as spam». The domain had started sending minutes before, and the same account files Sentry's alerts as spam too. At Carlos's choice, they were only marked as not spam, which moved them to the inbox; no other change.
  - **Tests:** API, 21 new, 414 in all.
    - **Resend's client** (fake transport): the request, retries keeping the key, rejections without the address.
    - **The template** in both languages: greeting, link, daily questions, footer, the name escaped, a single link and no images.
    - **The service** against the database: once per person in their language, a failure stays pending, the oldest first up to the limit, the count per language, a test that marks nobody, and logs without addresses or names.
  - **Size:** about 530 lines outside tests.
  - **Checks:** API: ruff, format, mypy and pytest (414 tests). The web didn't change.
  - **Docs:** `DEPLOYMENT.md` has a Resend section (domain, records, keys, the close's commands, deliverability), the four records in Hostinger's table, and ImprovMX's records marked as untouched. `.env.example` has `RESEND_API_KEY` and `EMAIL_FROM`.
  - **For the close:**
    - **A production key** for the send command only.
    - **The order:** after `LANDING_MODE=live`, `--dry-run` against Neon `main` (the count), a new `--test-to` to see where it lands, then `--send`, and again the next day if there are more than 100.
    - **Deliverability is the risk:** if the new test lands in spam, decide before sending to everyone (for example, a `List-Unsubscribe` header or a plain-text email).
  - **Follow-ups:** delete the waitlist at most six months after the send (data policy); record the send's date.

  Next: the close of Phase 7 (production). Follow-up: copy v83 to the Spanish plan.

- **2026-11-12 (v84)** — The end-to-end test in production, and its fixes planned as 7l–7p.
  - **The test,** on 2026-11-12: Claude in Carlos's Chrome, with his account and at his request, plus six probes that only read (routes, security, the API, performance, Sentry and the code). Each finding was checked twice: by reproducing it, and against the plan, the rules and the ADRs.
    - **What passed:** the demo's answers with their exact source in 1.1–2.0 s; both refusals; a prompt injection refused; each answer in its question's language; the counter, and the 11th question blocked on the page and in the API; upload, rejection, search and delete in Documents; Test my bot with and without documents; Conversations with the demo channel; mobile and tablet; the redirects; real 404s; the legal pages' dates; no secrets in the JavaScript; CORS; `/eval/ask` absent; 401 on the 13 protected operations; cached pages in about 0.3 s and the API in 0.23 s.
    - **What it found:** 20 bugs, 2 medium (the policies don't name ImprovMX and Gmail; the chat doesn't scroll to a new answer), the rest low, none critical.
    - **Not a bug:** Clerk's bot protection, reported as off, is on («Challenge suspicious sign-ups»): the probe read the deprecated `captcha_enabled` field.
    - **Left in production:** 10 questions in La Terraza's demo channel, 3 Test my bot conversations in Carlos's business, and a test document, uploaded and deleted.
  - **Decided by Carlos:** one branch, `fix/7-production-findings`, with one pull request; the demo chat still clears when the language changes, with a warning first; Bucaramanga for everything; the live pricing says the Pro plan is coming soon (replacing v60's choice).
  - **Gate:** 7p's texts, approved before its code.

  Next: 7l. Follow-up: copy v84 to the Spanish plan.

- **2026-11-12 (v85)** — Sub-phase 7l done: the API's fixes from the production test.
  - **The demo's question back:** an answer has 50 s (`ANSWER_TIME_CAP_SECONDS`), under the web's 60. Past them, or on any failure once the question is counted (a provider, storing the message), the question goes back before the 500.
  - **IPs:** both rate limiters drop an IP once its window has passed, checked every minute by a task the app starts with itself, so an IP stays in memory at most its window and a minute. The Dockerfile runs uvicorn with `--no-access-log`. Sentry ignores `uvicorn.access`, and an event's breadcrumbs lose the text of any log line that isn't the API's own.
  - **Sentry:** an unexpected failure while processing a document is reported; an unreadable file isn't, since it's the owner's to fix and the document shows its reason. The events carry `RAILWAY_GIT_COMMIT_SHA` as their release.
  - **Headers:** `Strict-Transport-Security: max-age=63072000` and `X-Content-Type-Options: nosniff` on every response, from the outermost middleware.
  - **The OpenAPI:** `DASHBOARD_ERRORS` (401 and 403) on the ten dashboard operations; `INVALID_REQUEST` (422 with the API's body) where FastAPI showed its own; malformed JSON reported as `body`; `WWW-Authenticate: Bearer` on every 401. `schema.d.ts` regenerated: the 403s added, FastAPI's validation types gone (the web didn't use them).
  - **Deviation:** the internal secret's 401s also say `Bearer`; only our web server meets them.
  - **Tests:** API, 14 new, 428 in all.
    - The time cap and a failure while storing give the question back.
    - An IP is forgotten after its window, also with no new requests.
    - A library's log line loses its text; events carry the release.
    - An outage while processing is reported, an unreadable file isn't.
    - The headers on a 200, a 401 and a 404; malformed JSON; the 401's challenge.
    - Every dashboard operation documents its 403, and no operation shows FastAPI's 422 body.
  - **Size:** about 200 lines outside tests and the generated types.
  - **Checks:**
    - **API:** ruff, format, mypy and pytest (428 tests, against the Docker database).
    - **Web,** for `schema.d.ts`: lint, type check, i18n (860 keys), Vitest (231 tests) and the build. The types match a fresh export of the OpenAPI, as CI checks.
  - **Docs:** `DEPLOYMENT.md` has the start without the access log, `RAILWAY_GIT_COMMIT_SHA` in Railway's table (Railway sets it), and the new headers in the check after a deploy. `.env.example` has `RAILWAY_GIT_COMMIT_SHA`, empty.
  - **After the merge:** the headers with `curl`, and the release on the API's first event in Sentry.

  Next: 7m (the chat and the demo). Follow-up: copy v85 to the Spanish plan.

- **2026-11-12 (v86)** — Sub-phase 7m done: the chat and the demo.
  - **The chat follows its latest question** (`useFollowLatestTurn`, in Test my bot and the demo). The question comes into view when it's asked and again when its answer arrives (`block: "nearest"`, with no motion under reduced motion).
    - The scroll margins on the log's children leave room for the box to ask below the question: 224 px in the demo; in Test my bot, 288 px below desktop, where the menu bar sits at the foot of the page, and 208 px on desktop.
    - An answer taller than the screen lines up by its start.
  - **The daily limit:**
    - A timer gives the questions back at 00:00 UTC (`quotaAfterReset`); the next answer brings the API's own count.
    - A page that opens at the limit says when they come back, without offering sources that aren't on screen (`limitDetailNoAnswers`).
  - **The language switcher:**
    - `LocaleSwitcherKeepingQuery`, on sign-in, sign-up and the demo, keeps the address's query, and `queryInLocale` moves a `redirect_url` to the new language.
    - The landing, the legal pages and the design system page keep `LocaleSwitcher`, with the path only: reading the query would leave it out of their prerendered HTML.
    - **The warning** (`LocaleSwitchGuard`, a context in the demo's frame): while the chat has questions, the other language opens a dialog that says the conversation is cleared and the questions left stay the same. A click that opens a new tab doesn't ask. Its texts come from the server (`demo.languageWarning`).
  - **Small ones:**
    - `SegmentedControl`: 44 px below desktop, 32 px inside its 40 px group on desktop.
    - `SuggestedQuestions` moves to a file of its own, a client component: the row fades at the ends with more to see (`fade-x`, `fade-x-start` and `fade-x-end` in `globals.css`, a mask, so it works in both themes).
    - Conversations' note no longer names «Unanswered questions».
  - **Tests:** web, 14 new, 245 in all: `queryInLocale` and `urlInLocale` (the redirect in the new language, paths, and URLs left as they are), and `quotaAfterReset` (the next day, the next month).
  - **Checked in the browser** (local API and web, Neon `dev`, Carlos's development account, in his Chrome):
    - **Test my bot:** on desktop, after the third question the page scrolled on its own (55 px), with the whole answer and the box to ask on screen; before, it stayed at 0. At 390 px, the same after the second question (277 px), above the menu bar.
    - **The demo's warning:** «¿Cambiar el idioma?» in Spanish. «Quedarme aquí» keeps the chat; «Cambiar idioma» opens the English page empty, with 9 of 10 questions left. Without questions, the language changes at once. `?from=dashboard` stays.
    - **Sign-up without a session** (curl): the English link carries the `redirect_url` to `/en/demo/la-terraza`.
    - **The limit:** with the chat on screen, the card keeps its line about the sources; after a reload, it doesn't. With the page's clock moved to 10 s before 00:00 UTC, the card went away on its own at 00:00 and the box came back with 10 of 10. A page opened after the reset gives them back at once.
    - **Sizes and looks:** the segmented buttons 44 px at 390 and 834 px; the suggestion row fades at the end, at both ends and at the start as it scrolls; light and dark; no errors in the console.
    - **Spent in development:** the 10 demo questions of the day, and 4 test questions.
  - **Size:** about 380 lines outside tests, the moved `SuggestedQuestions` included.
  - **Checks:** web: lint, type check, i18n (865 keys), Vitest (245 tests) and the build. The API didn't change.

  Next: 7n (privacy, security and weight on the web). Follow-up: copy v86 to the Spanish plan.

- **2026-11-12 (v87)** — Sub-phase 7n done: privacy, security and weight on the web.
  - **Sentry:**
    - `scrubBreadcrumb` drops click and typing breadcrumbs (`ui.*`): their message quotes the element's label, and Documents' buttons are labeled with the file's name.
    - `scrubEvent` removes `message` and `logentry`, where Sentry puts the text of something thrown that isn't an `Error`.
    - `global-error.tsx` reports only browser errors, as `[locale]/error.tsx` does: a server error was already reported by `onRequestError`.
    - The API needs no change: nothing there sets an event's message.
  - **Headers** (`next.config.ts`, every response): `X-Frame-Options: SAMEORIGIN`, `Content-Security-Policy: frame-ancestors 'self'`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, and `Permissions-Policy` with the camera, microphone and location off.
  - **Deviation:** the plan said `DENY` and `'none'`. Framing by the site itself stays allowed: it's how pages are checked at phone and tablet width in a maximized browser, and it doesn't open them to other sites.
  - **Weight:**
    - `public-env.ts` without Zod; `env.ts` checks the two Sentry variables on the server.
    - Sentry's `bundleSizeOptimizations`: no debug, tracing or Replay code.
    - Clerk's translation is put together in the browser (`ClerkLocalizedProvider`, a client component), and the server sends only Askit's texts. English is Clerk's own, so only `esES` ships.
  - **Measured** (local production build, brotli):

    | Page | Before | After |
    |---|---|---|
    | `/es`, JavaScript | 259.1 KB | 213.9 KB |
    | `/es/privacy`, JavaScript | 257.0 KB | 211.7 KB |
    | `/es/sign-in`, HTML | 21.4 KB (219 KB raw, Clerk's translation twice) | 6.1 KB (45 KB raw, none) |
    | `/es/sign-in`, JavaScript | 370.2 KB | 360.0 KB, the translation included and cached |
    | `/en/sign-up`, HTML | 26.7 KB (259 KB raw) | 6.5 KB (48 KB raw) |

    Neither Zod nor Sentry's tracing code is left in these pages' scripts.
  - **Tests:** web, 2 new, 247 in all: a click's breadcrumb is dropped, and a thrown text's message removed.
  - **Checked in the browser** (local production build, in Carlos's Chrome):
    - Sign-in and sign-up without a session (at `127.0.0.1`, which the session cookie doesn't reach): Clerk in Spanish and in English, with Askit's texts on top.
    - With the session: the demo, Test my bot and the account menu, in Spanish.
    - A page of the site in a frame of the site loads; from another origin (`127.0.0.1` inside `localhost`) the browser refuses it.
    - The five headers on `/es`; no errors in the console or in the server's output.
  - **Not seen:** a Sentry event with the new settings, since the local build sends none. The close's test errors check it.
  - **Docs:** `DEPLOYMENT.md`'s check after a Vercel deploy includes the headers.
  - **Size:** about 150 lines outside tests.
  - **Checks:** web: lint, type check, i18n (865 keys), Vitest (247 tests) and the build. The API didn't change.

  Next: 7o (Clerk in «tú», the 404, SEO and docs). Follow-up: copy v87 to the Spanish plan.

- **2026-11-12 (v88)** — Sub-phase 7o done: Clerk in «tú», the 404, SEO and docs.
  - **Clerk** (closes v39's follow-up):
    - `auth.clerk` in the messages now uses Clerk's own keys, and `ClerkLocalizedProvider` lays it over Clerk's translation (`deepMerge`).
    - It covers the screens a visitor can reach: sign-up and its email code, sign-in with a password or a code, the password reset, Protect's check, the password-strength hints and their errors. Spanish says «tú» where Clerk's said «usted», and fills what it left in English. English keeps Clerk's own texts.
    - The screens of features Askit doesn't use (phone, SSO, passkeys, organizations) and the account menu's are left as Clerk has them.
  - **The 404** ([ADR 0007](adr/0007-global-not-found.md)): `app/global-not-found.tsx` with Next's `experimental.globalNotFound`, and no catch-all under `[locale]`. An unknown address gets a 404 whose HTML has its language, title and text. The `[locale]/not-found.tsx` stays for a page that calls `notFound()` itself.
  - **Deviations:**
    - **The 404 is bilingual,** like `global-error.tsx`: it renders before any layout, so the page's language isn't known. The plan asked for the page's own language; with the catch-all, that page only showed with JavaScript.
    - **An address with a dot at the root** (`/site.webmanifest`, a bot's `/wp-login.php`) still gets Next's English 404, with a 404 status. `[locale]` takes it as a language, and Cache Components don't allow limiting it (ADR 0007).
  - **SEO:**
    - `publicPageMetadata` (`utils/page-metadata.helpers.ts`) gives the landing and the four legal pages their canonical address, hreflang with `x-default`, and Open Graph and Twitter tags, with `og:locale` as `en_US` or `es_CO` and the other language as an alternate. The landing's `ogAlt` describes the image on every page.
    - The locale layout no longer sets hreflang, so the noindex pages don't inherit the landing's.
    - next-intl's `Link` header is off (`alternateLinks: false`): its x-default pointed to an address that redirects.
    - The sitemap has `x-default`.
  - **Docs:**
    - `DEPLOYMENT.md`: Resend's return path is `rsend.askit.site`, and both `send` and `rsend` are needed; `ALLOWED_ORIGINS` lists `www`, as production has it; the consent box's key moved.
    - `apps/web/README.md`: how Clerk's texts are put together.
    - `/es/design-system`: its title, the card shadows («Típica», «Optimizada») and «Cuenta → Apariencia» in Spanish. Component names (Toast, Toggle) stay.
  - **Tests:** web, 11 new, 258 in all: `publicPageMetadata` (the alternates, the home page, `og:locale` and a language it doesn't know) and `deepMerge`.
  - **Checked** (local production build):
    - **With curl:** canonical, hreflang, `og:locale` and the preview on `/en`, `/es`, `/es/privacy` and `/en/terms`; none on `/es/sign-in` and `/es/design-system`; no `Link` header with alternates; 10 `x-default` in the sitemap. `/en/does-not-exist` and `/es/no-existe` answer 404 with `lang`, title and text in the HTML. `/es/sign-up` carries «Verifica tu correo», «Estamos verificando tu solicitud» and the password hints in Spanish; `/en/sign-up`, Clerk's English.
    - **In Carlos's Chrome:** the 404 in both languages, at 1440 and 390 px.
  - **Not seen:** Clerk's Spanish screens drawn without a session. The extension no longer allows `127.0.0.1`, where the session cookie doesn't reach. The close's new-account sign-up shows them.
  - **Cost:** sign-up's HTML goes from 45 to 59 KB raw with Askit's texts for Clerk (about 7 KB, twice with Cache Components); about 1 KB with brotli.
  - **Size:** about 250 lines of code outside tests, plus the Clerk texts in both messages files.
  - **Checks:** web: lint, type check, i18n (933 keys), Vitest (258 tests) and the build. The API didn't change.

  Next: 7p (the texts Carlos approves: the policies and the live pricing). Follow-up: copy v88 to the Spanish plan.

- **2026-11-12 (v89)** — Sub-phase 7p done: the texts Carlos approved, as proposed, on 2026-11-12.
  - **ImprovMX and Google (Gmail):** named among the providers of the privacy policy, and as processors in the data policy, both in the United States (ImprovMX Incorporated, by its own imprint). `hola@askit.site`, the channel for Ley 1581 requests and the address the launch email's replies reach, goes through them. The paragraph on transfers doesn't change: the SIC considers the United States adequate.
  - **Bucaramanga, Santander:** the domicile in the terms and in the data policy, where Askit is run from in the privacy policy, and the courts in the terms. No mention of Bogotá is left.
  - **The live pricing:** «pronto podrás activar el plan Pro»; the billing line, in both modes, «Cuando abra el plan Pro: cobro mensual en dólares, con pagos procesados por Polar».
  - **Dates:** the three documents and `DATA_POLICY_VERSION` stay on 2026-11-12, and the API doesn't change. If the merge falls on another day, the close moves them (v81).
  - **Checked** on the dev server with `LANDING_MODE=live` for that command only: the new texts on the terms, privacy and data policy pages and on the landing, in both languages, with none of the old ones left; the pricing card at 1440 and 390 px.
  - **Checks:** web: lint, type check, i18n (933 keys), Vitest (258 tests) and the build.
  - **The fixes are done (7l–7p).** Next: the pull request of `fix/7-production-findings` and its merge, which publishes the live landing. Then the close goes on: the checks of `DEPLOYMENT.md` and the release in Sentry, Sentry's test errors, a new account's sign-up (with Clerk's Spanish screens), the launch email, and DeepSeek's balance and alert.

  Follow-up: copy v89 to the Spanish plan.

- **2026-11-12 (v90)** — Phase 7 finished: the close in production.
  - **The merge** of `fix/7-production-findings` (PR #11, `c24a07b`, 00:30 UTC on 2026-11-13, still 2026-11-12 in Colombia) deployed the API and the web, and the landing went live. The legal dates stay 2026-11-12.
  - **Checked in production** (read-only): the web's security headers, the live landing and pricing, canonical, hreflang and previews, the bilingual 404, Clerk's texts on sign-up, the API's HSTS, `nosniff`, `WWW-Authenticate` and malformed-JSON answer, and the OpenAPI's 403s. 30 checks, all passing.
  - **Sentry:** a test error from the web (`ASKIT-WEB-4`, from the browser's console) and one from the API (`ASKIT-API-2`, sent with `railway ssh` through the API's own settings), both without their text. Railway sets `RAILWAY_GIT_COMMIT_SHA` inside the container, so the API's events carry the deployed commit; no `SENTRY_RELEASE` is needed.
  - **A new account** (Carlos's second Gmail) signed up, landed in the demo, got an answer with its source, saw the counter go to 9 of 10, and was sent from Documents to the demo with the «panel comes with Pro» notice.
  - **DeepSeek:** USD 8.64 of balance (about USD 0.0001 a demo question) and the balance alert turned on.
  - **The launch email wasn't sent:** production's waitlist held only two test entries at `example.com`, from 2026-11-04, which Resend refused (422). Both were deleted on Neon `main` at Carlos's request; the table is empty. The test to Carlos (`--test-to`) arrived in the inbox in both languages. The waitlist-deletion follow-up no longer applies.
  - **Decided by Carlos:** `askit_owner`'s password on Neon `main` stays as it is.
  - **Follow-ups:** delete the Resend key `askit-prod-launch`; the account menu's Clerk screens in «tú»; `/docs` and `/redoc` in production; a DMARC report address; list answers cut short by top-k; the pasted text's reindex; the landing's demo video; DeepSeek V4.1 Flash, with the eval before any switch; Railway's paid plan before 2026-12-04.

  Next: Phase 8. Follow-up: copy v90 to the Spanish plan.

- **2026-11-05 (v48)** — Two items added to Phase 6, from feedback on the build-in-public thread on X about Row-Level Security. Tenant cleanup on a reused connection: tests for business A → B and for A → rollback → none on the same backend, next to the existing A → commit → none. CI on GitHub, proposed and to approve when Phase 6 starts: the repo is on GitHub but has no CI, and the database tests are skipped when their URLs are missing, so a green run can leave Row-Level Security untested. The proposal runs the checks on every pull request against a Postgres + pgvector container and updates the architecture rules (18), which still say there is no remote. Not adopted: `pgsql-test` (Node/Jest); the API already tests the policies against a real Postgres as `askit_app`. Follow-up: copy v48 to the Spanish plan.

- **2026-11-03 (v31)** — Phase 1 (design system) finished: Carlos approved the reference page. `main` of the `askit` repo at `e51fca6`, with light and dark tokens, base components and a bilingual reference page at `/[locale]/design-system`. Document status: in development. Still open: where the user picks the theme; the brand kit in `public/` stays in Phase 3.
- **2026-11-03 (v30)** — Architecture decisions (Carlos delegated them; details in `askit-architecture-rules.md`, section 21). Those affecting the product: only the API touches the database, including the waitlist, and all emails go out from the API (7, 7.3); original files are stored in private Cloudflare R2 so they can be reindexed, and are deleted with the document or the account (7, 7.3, Phase 4); Row-Level Security in Postgres as a second isolation barrier (7); daily limits reset at 00:00 UTC and the monthly one follows the Polar billing cycle (10.3). New reference to the architecture rules in 7.4.
- **2026-11-03 (v29)** — Design system with dark mode (new 1.5): values for each token in light and dark, the featured card turns light in dark mode and lime doesn't change. Light stays the default; light / dark / system theme via `data-theme`, already implemented on the `fase-1-design-system` branch. Still open: where the user picks the theme.
- **2026-11-03 (v28)** — English tagline approved: "Real answers, 24/7." (header, 1.4, 5.6, Phase 3 and section 11). Remaining task: add the English Open Graph image and LinkedIn banner to the brand kit.
- **2026-11-03 (v27)** — The app supports English and Spanish, and everything a person sees goes in both languages. New section 5.6: what gets translated, how the language is chosen (`/es` and `/en` routes, account language, browser language in the widget), owner content in both languages, documents in a single language with multilingual answers, and implementation with translation files. Adjustments in 5.1, section 6 (English rejections), Phase 1, Phase 2 (language switcher), Phase 3 (bilingual landing), Phases 7 and 8, 7.3 (Clerk, Polar, Resend) and section 11. The English tagline is still not approved and is now needed for the landing.
- **2026-11-02 (v26)** — Decisions of 2026-11-02: `askit` monorepo without Turborepo/Nx (new 7.4; Vercel and Railway Root Directory in 7.3); email with Resend; "How to prepare your documents" guide next to the upload area, with the recommended format order (5.4); *La Terraza* demo limit of 10 queries per day per signed-up user, different from the owner's test chat (Phase 7, 10.1, 10.3); the contact channel is no longer optional when the bot doesn't know something on topic, and isn't shown when the monthly limit is reached (section 6, module D, Phase 6). The "Bubble bot" logo is chosen (option 21 of 25) and brand kit v1 is delivered: SVG/PNG logos, favicon, app icons, widget button, badges, social images and brand guide (new 1.4). Tagline approved: "Respuestas reales, 24/7.". Polar.sh verification moves to right after Phase 3 (requires the published landing). Fixes: header date, Phase 2 navigation for desktop, tablet and mobile; the domain renewal price is left for later.
- **2026-10-21 (v25)** — New task in Phase 7 and section 7.3: production deployment document (`DEPLOYMENT.md`) with platforms, configuration and example environment variables.
- **2026-10-21 (v24)** — Price goes up to USD 19.99/month; default shadow: no shadow; 10 test questions per day. Design system documented: spacing, radii, borders, UI shadows, base components and iconography (1.1–1.3).
- **2026-10-21 (v23)** — Tablet version of the Pro dashboard (10 screens at 834 px) and screen sizes defined.
- **2026-10-21 (v22)** — The mobile dashboard uses the same white cards and the same shadow preference as desktop.
- **2026-10-21 (v21)** — Mobile: the main sections move to the bottom bar and the tools to a side menu with a hamburger (replaces the More tab).
- **2026-10-21 (v20)** — Answers to open decisions: price of USD 14.99, Pro plan limits (10 MB, 2,000 questions/month, 10 test questions), spam block, chat blocked on reaching the limit, neutral and brief tone, per-business theming, More tab on mobile, off-topic questions visible separately. New section 10.3.
- **2026-10-21 (v19)** — New section 6.1: unanswered questions are logged, grouped and shown to the owner so they can add them to their documents. Mobile dashboard bottom bar redesigned as a tab bar with labels.
- **2026-10-20 (v18)** — White cards in the Pro dashboard. New user preference in Account: card shadow (no shadow / typical / optimized).
- **2026-10-20 (v17)** — Pro dashboard variant with white cards and shadow (*typical* by default, *optimized* optional).
- **2026-10-20 (v16)** — Desktop Pro dashboard variant with white cards (10 screens).
- **2026-10-20 (v15)** — Landing redesigned in Lime / Neutral, with the product inside a laptop and a phone; `waitlist` and `live` modes.
- **2026-10-20 (v14)** — Mobile version of the Pro dashboard (10 screens at 390 px).
- **2026-10-20 (v13)** — New Lime / Neutral design system for the app; earlier designs discarded. Pro dashboard with 10 designed sections.
- **2026-10-19 (v12)** — Visual direction chosen (dark grid, indigo `#4F5BFF`, Plus Jakarta Sans); initial tokens in Phase 1; landing v4 designed.
- **2026-10-19 (v11)** — Module E: embeddable widget for websites only (script); mobile apps outside the MVP.
- **2026-10-19 (v10)** — The demo requires sign-up with Clerk; Clerk moves to Phase 7.
- **2026-10-19 (v9)** — Billing with Polar.sh, Pro plan, the public demo is the free trial (no trial period).
- **2026-10-19 (v8)** — SaaS vision: demo → sign-up (Clerk) → single-plan subscription. Billing through a Merchant of Record instead of Clerk Billing. New Phase 8 (SaaS); more demo businesses moves to Phase 9.
- **2026-10-19 (v7)** — Name: Askit. Domain bought: askit.site. Phase 0 complete.
- **2026-10-19 (v6)** — Mixed RAG: framework for ingestion, query by hand.
- **2026-10-19 (v5)** — v1 demo: restaurant. Language: English and Spanish.
- **2026-10-19 (v4)** — Embeddings decided: Voyage `voyage-4`.
- **2026-10-19 (v3)** — Frontend decided on Vercel with the domain at Hostinger; embeddings costs and recommendation changed to Voyage `voyage-4`.
- **2026-10-19 (v2)** — Supported formats expanded (PDF, TXT, MD, DOCX, PPTX, XLSX, CSV); a single rejection rule for everything not in the documents; stack (option A), LLM (DeepSeek) and hosting (Vercel/Hostinger, Railway, Neon) decided; embeddings options.
- **2026-10-19** — Initial version: goals, scope, flow, architecture, phases 0–8, content plan and monetization.
