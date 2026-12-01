# Askit — RAG customer support chatbot

> **English copy of the living plan.** The source of truth is the Spanish plan `chatbot-atencion-cliente.md` in the project files. Every time it changes, it is translated and copied here again. v34 (Phase 4 expanded into sub-phases), v35 (4a done), v36 (4b done), v37 (4c done), v38 (4d done), v39 (4e done), v40 (4f done), v41 (4g done), v42 (4h done), v43 (Phase 4 end-to-end test), v44 (Phase 4 finished), v45 (Phase 5 expanded into sub-phases), v46 (sub-phase 2b approved), v47 (5a done), v48 (5b done), v49 (5c done), v50 (5d1 done), v51 (5d2 done), v52 (fixes from the episode added), v53 (5h done), v54 (5e done), v55 (5f split, 5f1 done), v56 (5f2 done), v57 (5g done), v58 (Phase 5 finished), v59 (fixes from the recordings), v60 (fixes before Phase 6), v61 (6a done), v62 (6b done), v63 (6c done), v64 (6d done), v65 (6e done), v66 (Web Analytics), v67 (Phase 6 finished), v68 (Phase 7 expanded), v69 (2c approved), v70 (7a done), v71 (7b done), v72 (7c done), v73 (7d done), v74 (7e done), v75 (7f's f1 done), v76 (7f's f2a done), v77 (7f done), v78 (7g done), v79 (7h done), v80 (7i done), v81 (7j done), v82 (7k expanded), v83 (7k done), v84 (the production test, and its fixes planned), v85 (7l done), v86 (7m done), v87 (7n done), v88 (7o done), v89 (7p done), v90 (Phase 7 finished), v91 (Phase 8 expanded), v92 (2d approved), v93 (8.1a done), v94 (8.1b done), v95 (8.1c's API done), v96 (8.1c done), v97 (8.1d's API done), v98 (8.1d done), v99 (8.1 closed in production), v100 (2e approved), v101 (8.2a done), v102 (8.2b done), v103 (8.2c done), v104 (8.2d done), v105 (8.2e done), v106 (8.2f done), v107 (8.2 in production, 2f approved, the 8.3 kick-off), v108 (8.3a1 and 8.3a2 done), v109 (8.3b done), v110 (8.3c done), v111 (8.3d done), v112 (the 8.3 spike's Vercel half), v113 (8.3e done), v114 (8.3f split, 8.3f1 done), v115 (8.3f2 done), v116 (8.3g done), v117 (8.3h done), v118 (8.3i split, 8.3i1 done), v119 (8.3i2 split, 8.3i2a done), v120 (8.3i2b done), v121 (8.3j done, 8.3 complete), v122 (the end-to-end check, 8.3k done), v123 (8.3 in production, 2g approved, the 8.4 kick-off), v124 (8.4a done), v125 (8.4b done), v126 (8.4c done), v127 (8.4d split, 8.4d1 done), v128 (8.4d2 done), v129 (8.4e split, 8.4e1 and 8.4e2 done), v130 (8.4f split, 8.4f1 done), v131 (8.4f2 done), v132 (8.4f3 done), v133 (8.4g done), v134 (8.4h done, 8.4's code complete), v135 (8.4's sandbox run), v136 (8.4's scripts on Neon dev), v137 (the operator's address), v138 (8.4's Clerk settings), v139 (8.4's Polar production organization), v140 (8.4's gates closed), v141 (8.4 in production), v142 (8.4's purchase test), v143 (billing open), v144 (Conversations paging), v145 (Next.js 16.4.6, 8.5's legal check), v146 (design 2h approved), v147 (8.5a1 done), v148 (8.5a2 done), v149 (8.5a3 done), v150 (8.5b split, 8.5b1 done), v151 (8.5b2 done), v152 (8.5c split, 8.5c1 done), v153 (8.5c2 done), v154 (8.5d split, 8.5d1 done), v155 (8.5d2 done), v156 (8.5d3 done, 8.5 complete), v157 (the architecture diagram), v158 (8.5 in production), v159 (8.6's kick-off, design 2i approved), v160 (8.6a done), v161 (8.6a2 done), v162 (8.6b done), v163 (8.6c done), v164 (8.6d done), v165 (8.6e done, 8.6's code complete), v166 (8.6's development run), v167 (8.6 in production), v168 (8.7's kick-off, design 2j approved), v169 (8.7a done), v170 (8.7b done), v171 (8.7c done), v172 (8.7d done), v173 (8.7e1 done), v174 (8.7e2 done), v175 (8.7e2's browser checks), v176 (the whole deletion in development), v177 (8.7f done), v178 (8.7's pre-merge gates), v179 (8.7 in production), v180 (Phase 8's close), v181 (Phase 9 expanded), v182 (9a done), v183 (9b done), v184 (2k approved), v185 (9c done), v186 (9d done), v187 (Phase 9 in production), v188 (Phase 9 closed), v189 (the public pages' theme toggle and sign-in) v190 (Phase 10 expanded and approved: sign in with Google), v191 (10a done), v192 (10b done) and v193 (Phase 10 closed in production) were written here first; copy them to the Spanish plan.

> **Name:** Askit · **Domain:** askit.site (Hostinger, DNS → Vercel) · **Tagline:** "Respuestas reales, 24/7." / "Real answers, 24/7." · **Languages:** English and Spanish (the whole app, see 5.6)

> **Living document.** Subject to changes and new sections.
> **Status:** in development · Phases 1 and 3 finished on 2026-11-03 · Phase 4 finished on 2026-11-04 · Phase 5 finished on 2026-11-08 · Phase 6 finished on 2026-11-11 · Phase 7 finished on 2026-11-12 · Phase 8 finished on 2026-11-29 · Phases 9 and 10 finished on 2026-11-30
> **Version:** v196
> **Last updated:** 2026-12-01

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
**Proposal:** multi-business architecture by design (each business isolated), but **launch with a single demo business**. The others are added later, reusing the same engine: two more in Phase 9.

| Sector | Typical questions | Note |
|---|---|---|
| **Restaurant *La Terraza*** | Vegetarian options? Opening hours? Reservations? Cancellation? Menu prices? | **Decided for v1.** Easy to understand in a video |
| Retail / online store *Bolt & Byte* | Products, prices, warranties, returns, shipping, payment methods | Phase 9 (decided 2026-11-29): electronics accessories, documents in English |
| Clinic *Clínica Vida* | Hours, how to book an appointment, documents to bring | No medical diagnoses. Higher risk → leave for later |
| Logistics *Logística Express* | Coverage, estimated times, returns, claims | Fictional policies, no real package tracking. Phase 9 (decided 2026-11-29), documents in Spanish |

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

**Decided 2026-11-13 (built in Phase 8: the link in 8.2, the widget in 8.3):**
- **The link's address** is readable (`askit.site/c/la-terraza` style) and set once; changes go through support, and a deleted business's address stays retired for 12 months. The snippet carries a random public key instead, so an installed widget never breaks.
- **No allowed domains, no widget:** until the owner adds their site, the widget shows nowhere, and the dashboard says so.
- **Each page load starts a new chat:** a conversation isn't carried across the pages of the customer's site.
- Neither the link nor the widget loads Vercel Web Analytics.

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

**Content the business owner writes** (Assistant; the fields decided on 2026-11-13):
- **The business name:** written once, the same in both languages.
- **The greeting and the suggested questions:** in **both languages**. If one is left empty, the other language's version is used and the dashboard points it out.
- **The contact channel:** a kind (WhatsApp, phone, email or web page) and its value, which read the same in both languages, inside Askit's own sentence in each language.
- **No owner-written rejection message:** the refusals stay Askit's fixed replies (section 6).
- **No "answer language" setting:** the bot answers in each question's language.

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

**Contact channel** (decided 2026-11-02, no longer optional): in the "on topic, but not documented" case, the bot adds "Te recomiendo contactar a [negocio] en [canal]" / "I recommend contacting [business] at [channel]" if the business configured a channel (Assistant → contact channel). If no channel is configured, it only gives the rejection reply. Off-topic questions don't get the channel. The channel is a kind (WhatsApp, phone, email or web page) and its value, and the sentence comes from Askit's texts for each kind. In the link and the widget it's a button that opens the channel. (Decided 2026-11-13; built in 8.1, the button in 8.2.)

When the monthly question limit is reached (10.3), the chat is blocked and the visitor only sees "El chat no está disponible en este momento" / "Chat isn't available right now", **without showing the contact channel**.

**Implementation (don't rely on the prompt alone):**
1. **Similarity threshold in retrieval:** if no chunk passes the threshold, the LLM isn't called → fixed reply, zero generation cost.
2. **Strict system prompt:** answer only with the retrieved context.
3. **Structured output** (JSON): answer + `answerable: true/false` + IDs of the cited chunks, each with the exact sentence it relies on, which the chat highlights (design 2b).
4. **Validate citations:** check that every cited chunk exists in the retrieved context.

> ⚠️ The threshold is calibrated with the evaluation set (Phase 7): too high rejects valid questions, too low lets noise through.

### 6.1 Unanswered questions → better documents

Every question the bot couldn't answer is saved and shown to the business owner. If they find it useful, they add it to their documents and the bot can answer it from then on.

Built in Phase 8 (8.5). It was planned for Phase 6 but wasn't built there.

**Decided 2026-11-13:**
- **The demo's refusals feed La Terraza's list too:** refusals only, with no hits or resolution counted from demo answers.
- **Refusals by the similarity threshold** can't tell the two types apart, so a group can move between the lists: "not documented" wins, and the owner can move a group.
- **"Answer it"** creates one FAQ document per answer.

1. **Logging:** each rejection stores the question, the date, the channel (widget / link, and the demo for La Terraza), the language and the rejection type (*on topic, but not documented* or *off topic*), always with `business_id`.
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
| **Clerk** | Development instance for local work (Phase 4). Production instance at the close of Phase 4: domain `askit.site`, sign-in and redirect URLs, login providers, Spanish and English localization. Public sign-up since Phase 7's close; the API gates the dashboard (the owner list, then the subscription from 8.4). From 8.4: the owner's email in the session token (a custom claim) and Clerk's own account self-deletion turned off, in both instances | (keys in Vercel and Railway) |
| **Polar.sh** | A sandbox organization for development and the production one. "Pro" product at USD 19.99/month, taxes included, with a description in English and Spanish; checkout success URL; webhook endpoint and subscribed events; the customer portal. Receipts in English: an accepted exception (decided 2026-11-13). Payouts through Stripe Connect Express to a bank account in pesos | (token and secret in Railway) |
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
| Semantic | Rejection / warning `#F5B544` and error `#E5484D`, only as an 8 px dot or a 3 px left border. One exception: a field with an error gets a 2 px red ring, always with its message under it (decided 2026-11-13, design 2d) |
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
| Single-line input | 48 px pill, `#E8E8E8` background, no border, 16 px text (avoids zoom on iOS), placeholder `#5E5E5E`, visible or accessible label. With an error: a 2 px red ring inside, and the message under it with an 8 px red dot |
| Textarea | Radius 16, `#E8E8E8` background (or white on lime), padding 14 × 16, text 16 / 22. With an error, like the input |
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
- **Where the theme is picked** (decided 2026-11-13, changed 2026-11-30 in v189):
  - **the dashboard:** Account → Appearance, next to the card shadow (8.7), saved with the account;
  - **the public pages** (the landing, the legal pages, the demo with /pro, sign-in and sign-up): a light / dark toggle in the header, the visitor's choice kept in this browser (`localStorage`), and the system's theme until they choose. On a phone the demo's header has no room for it, and the choice made on the landing or at sign-in applies there;
  - **a business's link and widget** stay light and follow the business's color.

**Deliverable:** tokens (CSS variables / Tailwind config) in light and dark + reference page + brand kit v1. ✅ All delivered.

**Done when:** the tokens and base components are in code and the reference page is approved. ✅ Approved on 2026-11-03.

### Phase 2 — UI designs (before coding)

**Pro plan dashboard — 10 sections** (designed in the "Askit UI concept" canvas, rows "Pro 1–10"):

| # | Section | What it contains |
|---|---|---|
| 1 | Overview | Month metrics, questions per day, setup checklist, uncovered questions and latest questions |
| 2 | Documents | Upload 7 formats, "How to prepare your documents" guide next to the upload area (5.4), paste FAQ, list with status (ready / processing / error) and filter |
| 3 | Conversations | History with filter (with source / not in documents / off topic), detail with citation and passage |
| 4 | Assistant | Name (one, the same in both languages), greeting in ES and EN, contact channel (a kind and its value), suggested questions in ES and EN, live preview. No answer language, rejection message or show-sources switch (decided 2026-11-13, 5.6) |
| 5 | Widget & link | Snippet, allowed domains, appearance (color, position, logo), preview and public link with QR |
| 6 | Test my bot | Private chat with with / without documents mode, retrieved passages with their relevance, latency / tokens / cost |
| 7 | Uncovered questions | On-topic questions the bot rejected, map by day, editor to answer them once |
| 8 | Usage | Consumption against plan limits, cumulative curve for the month, by channel / language / result |
| 9 | Billing | Pro plan, payment method, billing details, invoices and cancellation (via Polar) |
| 10 | Account | Profile (Clerk), dashboard language, time zone, **appearance (card shadow: no shadow / typical / optimized; light / dark / system theme, see 1.5)**, notifications (a text card), export and delete data (Law 1581) |

Section names appear in English in the canvas; in the app they are in the chosen language (5.6).

Navigation (mobile and tablet details below):
- **Desktop (≥ 1024 px):** sections 1–5 in top tabs, on their own row below 1440 px; 6–10 and Support in the side icon rail, which a toggle in the header widens in place to show their names, pushing the content (v194).
- **Tablet (640–1024 px):** sections 1–5 in top tabs, on their own row; 6–10 and Support in the side menu with a hamburger.
- **Mobile (< 640 px):** sections 1–5 in the fixed bottom bar; 6–10 and Support in the side menu with a hamburger.
- **Language and theme (v194):** the ES / EN switcher and the light / dark toggle in the header from tablet up, and at the foot of the side menu on a phone. They save the account's settings, as Account does.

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
- [x] Widget: floating bubble + chat window (desktop and mobile browser). *(2f, approved 2026-11-19: canvas "Askit · Fase 2f · Widget")*
- [x] Document management, with the "How to prepare your documents" guide next to the upload area. *(2a, approved 2026-11-04: canvas "Askit · Fase 2a · Documents")*
- [x] Business settings (includes the contact channel). *(2d, approved 2026-11-13: canvas "Askit · Fase 2d · Asistente", with Test my bot's daily cap and the business chip)*
- [x] Demo business selector. *(2c, approved 2026-11-11: canvas "Askit · Fase 2c · Demo", with the demo chat, its limit and the sign-up to enter)*
- [ ] ES / EN language switcher on the landing, the dashboard and the widget. *(The landing's since Phase 3; the link's in 2e, the widget's in 2f, the dashboard's in Account in 2j, and in its header since v194)*

States: empty · loading · error · "not in the documents" · off topic. Mobile and desktop versions, reviewed with the texts in English and in Spanish.

**Split into sub-phases (decided 2026-11-03).** Each remaining screen is designed right before the phase that builds it, not all at once:

| Sub-phase | What is designed | Before |
|---|---|---|
| **2a** ✅ | Document management with the "How to prepare your documents" guide, and its states | Phase 4 |
| **2b** ✅ | Chat with the sources panel (the one Test my bot uses in Phase 5, and the demo and the widget later); "not in the documents" and off-topic states; Test my bot with the with / without RAG comparison (moved from 2c on 2026-11-05); Conversations, list and detail (added on 2026-11-05) | Phase 5 |
| **2c** ✅ | Demo business selector, and the demo around it (added 2026-11-11): the La Terraza chat (2b's chat and sources panel, without relevance or cost), its counter and daily limit, the sign-up asked for to enter, and the dashboard not available to non-owners | Phase 7 |
| **2d** ✅ | Assistant (name, greeting, contact channel, suggested-question editor, live preview); the refusals with the business's name and the contact line; Test my bot's daily cap; the business chip in the header (re-scoped 2026-11-13: the widget and the switchers moved to 2e, 2f and 2j) | 8.1 |
| **2e** ✅ | The public link `/c/<business>`: its chat, the visitor notice, the ES / EN switcher, and its states (chat not available, spam block, unknown address); Conversations' link channel | 8.2 |
| **2f** ✅ | The widget (the bubble and the window, full screen on mobile) and the Widget & link section: the Public link card with its QR, the snippet, allowed domains, appearance, and a static preview. On mobile, the link comes first | 8.3 |
| **2g** ✅ | The payment flow: the "Create your assistant" CTAs, the page before Polar's checkout, "Setting up your assistant", the dashboard's pending, payment-failed and limited states, Billing, and the landing's live pricing. Approved on 2026-11-23: canvas "Askit · Fase 2g · Pagos" | 8.4 |
| **2h** ✅ | Uncovered questions: the two lists, filters, the map by day, a group's detail, "Answer it"; list and detail side by side on tablet. Approved on 2026-11-27: canvas "Askit · Fase 2h · Preguntas sin responder" | 8.5 |
| **2i** ✅ | Overview, Usage, the 80% and 100% notices with the header bell, the two emails' texts, and one chart component. Approved on 2026-11-28: canvas "Askit · Fase 2i · Resumen y uso" | 8.6 |
| **2j** ✅ | Account: profile, dashboard language (the dashboard's ES / EN switcher), time zone, appearance (card shadow and theme), notifications, export and account deletion. Approved on 2026-11-28: the brief and Claude's four recommendations (v168) | 8.7 |
| **2k** ✅ | `/demo` with three businesses: the cards' layout at 390, 834 and 1440 px, and the two new businesses' colors, in light and dark (added 2026-11-29, v181). Approved on 2026-11-30: the brief, a preview page and Claude's four recommendations (v184) | Phase 9 |

**The Pro dashboard is built one section per phase**, when the feature it shows exists: dashboard shell (top tabs, side rail, mobile bottom bar) + Documents in Phase 4; Conversations and Test my bot in Phase 5; Assistant, Widget & link, Billing, Uncovered questions, Usage with Overview, and Account in Phase 8, one delivery each (Uncovered questions was planned for Phase 6 and moved to 8.5). This keeps each phase within the reviewable size.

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
- [ ] Apply for the seller account on Polar.sh with the published landing. When: during 8.1 (decided 2026-11-13).
- **Checked in Polar's docs on 2026-11-13:**
  - Colombia is supported.
  - Payouts go only through Stripe Connect Express, to a bank account in pesos in the seller's name, after an identity check. There is no PayPal.
  - The review can take up to 14 days.
  - "Chatbot generators" are a restricted category that may get a closer review.
- **What needs the approval:** the checkout is built on Polar's sandbox, which needs no approval. The approval is needed only to open billing (8.4).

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
- [x] Production configured; the dashboard stays **invite-only** in Clerk until Phase 8 (close). *(2026-11-04; since Phase 7 sign-up is public and the API's owner list gates the dashboard, v68)*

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

### Phase 8 — SaaS: sign-up, subscription and customer dashboard ✅ (closed in production on 2026-11-29)

**Goal:** a business owner signs up, pays for Pro, sets up their assistant and shares it with their customers through a link or a widget on their site, within the plan's limits. The dashboard gets the sections still missing: Assistant, Widget & link, Billing, Uncovered questions, Overview, Usage and Account.

**Split into seven deliveries (decided 2026-11-13).** Each delivery ships one working feature and **reaches production before the next one starts**.
- **Why this order:**
  - the assistant gets its name, greeting and contact before strangers see it;
  - then the customers' channels, the link first because it's simpler and lives on askit.site;
  - then billing, once there is something to sell;
  - then what the owner learns from their customers;
  - and the account last.
- **Until 8.4,** the dashboard stays behind `DASHBOARD_OWNER_IDS`, so only Carlos's accounts can use 8.1–8.3.
- **Planning:** the expansion was planned on 2026-11-13 from a reading of the code, research (Polar, embeddable widgets, Colombian law), a design per delivery reviewed twice, and a critique across deliveries. The decisions are in 5.5, 5.6, 6, 6.1, 10.3 and 11, and in each delivery below.

| Delivery | What reaches production | Design | Sub-phases | Migration |
|---|---|---|---|---|
| **8.1** Assistant ✅ | Name, greeting and contact channel in ES / EN, the suggested questions edited by the owner, Test my bot's 10 a day | 2d | 4 (6 commits) | 0009 |
| **8.2** Public link ✅ | `askit.site/c/<business>`, the 2,000 a month, the spam block (the demo's too), the visitors' legal texts | 2e | 6 | 0010 |
| **8.3** Widget ✅ | The `<script>` widget and the Widget & link section: address, QR, snippet, allowed domains, appearance | 2f | 11 | 0011 |
| **8.4** Billing ✅ | Polar's checkout and webhooks, the business after payment, Billing, the "Create your assistant" CTAs, the live pricing, the Pro legal texts. Merged with billing off; opened after Polar's approval | 2g | 8 | 0012 |
| **8.5** Uncovered questions ✅ | Section 6.1: refused questions grouped, "Answer it", upload, dismiss, resolved | 2h | 4 | 0013 |
| **8.6** Usage and Overview ✅ | Overview, Usage, and the 80% / 100% notices by email and in the dashboard | 2i | 5 (+1 if needed) | 0014 |
| **8.7** Account | Dashboard language, time zone, appearance (card shadow and theme), export and account deletion | 2j | 7 | 0015 |

**How each delivery runs (decided 2026-11-13):**
1. **Kick-off** on its branch, `feat/8.N-<name>`, which Carlos creates from `main` (Claude runs no git; CLAUDE.md): the goal, the files, the open questions. Plus one check: do the published policies cover this delivery? If not, its legal texts change in the delivery, Spanish first.
2. **Design** (2d–2j): a brief, a canvas and Carlos's approval, before any code; in both languages, at 390, 834 and 1440 px.
3. **Sub-phases.** Each one is a reviewable commit of at most ~600 changed lines outside tests, fixtures, lockfiles and generated files. Each one:
   - runs the checks of the architecture rules (20) for each app it touches;
   - regenerates `schema.d.ts` when an API schema changes;
   - updates the plan;
   - updates the architecture diagram, `docs/architecture.html`, and republishes it at its link (CLAUDE.md's phase workflow, 6; v157);
   - hands over the commit commands. Claude never runs git.
4. **Release notes** for Carlos: new variables (name, example, secret or not, Railway or Vercel), the migration, owner-role scripts, platform settings and legal dates. `DEPLOYMENT.md` and `.env.example` are updated in the branch.
5. **Carlos sets the variables and platform settings first.** Without a required variable the new API doesn't start, and the old one keeps serving behind a green `/health`.
6. **Claude says the delivery is ready to merge into `main` and deploy** (Carlos's rule, 2026-11-13; also in CLAUDE.md's hand-over), with the release notes, and stops.
7. **Carlos merges** the pull request once CI passes. Railway's pre-deploy runs the migration on Neon `main`, and Vercel builds `main`.
8. **Claude checks production, read-only:**
   - the deploy is live;
   - the delivery's "done when";
   - both languages, light and dark, at 390, 834 and 1440 px;
   - Sentry clean.

   Nothing in production (Neon `main`, Railway, Vercel, Clerk's production instance) changes without asking.
9. **The close entry** goes in the plan (vN: what was released, found and checked, and the follow-ups), in a small `docs/8.N-close` pull request, as #12 did for Phase 7. Then Claude waits for "continue".

**Shared design:**
- **One migration per delivery,** in delivery order: 0009 (8.1) to 0015 (8.7).
  - A migration that has run on Neon is never edited or renumbered. If the order ever changes, the next delivery takes the next free number.
  - Every new table with `business_id` gets Row-Level Security and its policy, least-privilege grants, its place in the tests' cleanup, an RLS test as `askit_app`, and a downgrade checked on the test database (rules 16).
  - `businesses` itself gets Row-Level Security in 0011 (8.3).
- **Who is who:**
  - **The owner:** the Clerk id from the verified session token, as today. From 8.4 the token also carries the email.
  - **The link:** named by `businesses.public_slug` (8.2). It has 3–40 characters (`a-z`, `0-9` and single hyphens). It is never a demo's slug, and never a reserved word, except for Askit's own business through the script. A demo business never gets a link or a widget.
  - **The widget:** named by `businesses.public_key` (8.3), `pk_` plus 20 hex characters (v111). It isn't secret: the allowed domains and the limits do the protecting.
  - **The visitor:** a token the API signs (`VISITOR_TOKEN_SECRET`). It travels in a partitioned `__Host-askit_vid` cookie and comes back with each answer. It's only a spam key held in memory: never stored, never logged (8.2).
  - **The widget's embed token:** the API also signs one on each widget load, with the business's key and the host site's origin (8.3).
  - **Comp accounts:** `DASHBOARD_OWNER_IDS` keeps Carlos's two accounts. From 8.4 it means "dashboard without a subscription", with the calendar-month limit.
- **The public ask path** (link and widget), in order, all before the model (rules 17):
  1. resolve the business (an unknown one gets a 404);
  2. the spam block;
  3. the IP backup and the monthly limit;
  4. the similarity threshold;
  5. the model;
  6. the citation check.

  Visitor endpoints live under `/visitor/…`. Only askit.site's server calls them, with the internal secret and the visitor's IP, never with a Clerk token (ADR 0008).
- **Counting:** a new `limits/` package holds:
  - pure period helpers that take "now" as a parameter (rules 9 and 14);
  - the counters' atomic reserve and give-back, as the demo's;
  - the spam guard;
  - every limit constant.
- **One API process and one replica in Phase 8:** the spam guard and the rate limiters keep their state in memory. A second process or replica would need that state in Postgres, through an ADR and a policy change.
- **Access from 8.4:** one pure helper turns an account's state into `open`, `pending`, `limited` or `none`; comp is always open.
  - Dashboard content keeps `get_current_business`.
  - Billing answers any signed-in account, so a lapsed one can still pay. Account (8.7) answers any account that has or had the dashboard, so a lapsed one can still export or delete.
  - The business is created by the first dashboard request with access, never by the webhook (ADR 0010).
- **ADRs:** 0008 the visitor path (8.2), 0009 the widget (8.3), 0010 billing (8.4), 0011 account deletion (8.7).
- **Architecture rules that change, each in the delivery that needs it:**
  - 8.1: 12.
  - 8.2: 5, 8, 11, 14, 16 and 17.
  - 8.3: 8 and 16.
  - 8.4: 8, 14 and 16.
  - 8.5: 8.
  - 8.6: 4 and 17.
  - 8.7: 8 and 16.
- **Deletion,** from 8.4 on, always in one order (ADR 0010, kept by 0011): the R2 originals first, under the business's storage lock; then the rows, in one commit. A retry repeats both.

**What the outline asked for, and where it's built:**
- [ ] **Polar.sh** seller account approved: Carlos applies during 8.1; the approval gates only opening billing (8.4).
- [ ] **Pro** plan checkout via Polar from the same Clerk account + webhooks that turn access on and off (8.4).
- [ ] CTA in the demo: "Create your assistant" → sign-up → payment (8.4).
- [ ] Customer dashboard:
  - the business created after payment (8.4);
  - name and greeting in both languages (8.1);
  - upload documents and test the bot (since Phases 4 and 5; Test my bot's cap in 8.1).
- [ ] Contact channel in Assistant, added only to the "on topic, but not documented" reply; the off-topic reply and hint name the business (8.1; the button in the visitor's chat in 8.2).
- [ ] Channel for the business's customers: **public link** (8.2) + **embeddable widget** (8.3). See 5.5.
- [ ] Dashboard: copy the widget snippet, configure allowed domains and appearance (8.3).
- [x] Dashboard: card shadow switcher in Account (no shadow / typical / optimized), saved to the account and applied with `--card-shadow` without reloading (8.7c).
- [ ] Plan limits in the backend (see 10.3):
  - 2,000 questions a month (8.2; Polar's cycle in 8.4);
  - 10 test questions a day (8.1);
  - the spam block (8.2).
- [ ] Terms of service and privacy policy, in English and Spanish:
  - the visitors' texts (8.2);
  - the Pro terms and the processing agreement (8.4);
  - export and deletion (8.7).
- [ ] Added 2026-11-13, Phase 2 sections no phase had built: Uncovered questions (8.5), Overview and Usage with the 80% / 100% notices (8.6), Account (8.7).

#### 8.1 — Assistant

**Branch:** `feat/8.1-assistant` · **Design:** 2d · **Migration:** 0009 · **ADR:** none

**Goal:** owners get the Assistant section: the business's name, a greeting in EN and ES, a contact channel and their own suggested questions, with a live preview.
- **The fixed replies** are built from these settings after the model runs, so `answer.v3` stays. Off-topic replies name the business, and only "not documented" replies add the channel (section 6).
- **Test my bot** gets its cap of 10 questions a day (10.3).

**Design 2d (approved before any code):** in light mode, with boards as in 2a.
- **Assistant:**
  - filled, at the three sizes and in both languages;
  - first visit, with Askit's greeting and suggestions;
  - a missing language, and the preview's fallback;
  - the contact kinds and their hints;
  - errors, saving, no documents, loading.
- **Test my bot and the header:**
  - the counter, few left, and the limit card;
  - the replies and the hint, naming the business;
  - the business chip.
- **It settles:**
  - where the preview sits on tablet and mobile;
  - one Save;
  - EN and ES stacked, or side by side;
  - four suggestion slots;
  - the limit card's action;
  - character counters.
- **Texts for approval, in EN and ES:**
  - the replies and the hint, with `{business}`;
  - the four contact sentences;
  - the default greeting;
  - the cap's texts and the section's own texts.

| Sub-phase | What it delivers |
|---|---|
| **8.1a** ✅ | API: migration 0009. `GET` and `PUT /assistant`, which reject control and invisible characters. The off-topic reply names the business, and "not documented" refusals end with the channel's sentence, through an injected `ReplyVoiceSource`. The name in `GET /businesses/me`. Rules 12 reworded (plan 5.6 already is, v91) |
| **8.1b** ✅ | Web: the Assistant section: the name, the greeting in EN and ES, the contact channel with each kind's hint, one Save, and the live preview, with the replies from `GET /assistant` and the missing-language flags. `apiPutAsOwner` |
| **8.1c** ✅ | API + web: the owner's suggested questions (up to 4, each in EN, ES or both) replace Askit's, with no model call. `GET /suggested-questions/generated`. The editor (Askit's set read-only, "Write your own", four slots, "Use Askit's suggestions") and the preview's pills |
| **8.1d** ✅ | API + web: Test my bot's 10 questions a day. The demo's limit code and constants move to `limits/`, with `ANSWER_TIME_CAP_SECONDS`. Every question counts, refusals included, and a side-by-side question counts once, for every account, comp too. A failure gives the question back, including a timeout at the new 50 s cap. 429 `TEST_LIMIT_REACHED`; the counter and the limit card, shared with the demo; the name in the hint, and the header chip |

- **Decided (2026-11-13):**
  - **The fields of 5.6:**
    - one name;
    - the greeting and suggestions in EN and ES;
    - one contact channel;
    - no owner-written refusal, answer language or show-sources switch.
  - **The contact channel** is a kind and its value, inside Askit's sentence for each kind. It's plain text in 8.1, and a button from 8.2.
  - **The owner's suggestions** replace Askit's and stay when the documents change, until "Use Askit's suggestions". NULL is Askit's set; `[]` is none.
  - **Size:** four sub-phases in six commits.
- **Data (0009):**
  - `assistant_settings`, one row per business: `name` ≤ 60; `greeting_en` and `greeting_es` ≤ 300; `contact_kind` and `contact_value` ≤ 200, both or neither; `suggested_questions` as jsonb, at most 4.
  - `test_question_counts`: `business_id`, `day`, `questions`.
  - Both cascade with their business, have RLS, and grant SELECT, INSERT and UPDATE to `askit_app`.
- **Release:**
  - **Railway:** `TEST_QUESTIONS_PER_DAY=10`. Without it the new API won't start.
  - **The migration:** 0009.
  - **No script and no legal change:** until 8.4, only owner-list accounts reach the Assistant.
  - **Before the merge:** the variable set (done 2026-11-14). Railway's paid plan is Carlos's on 2026-12-01, three days before its trial ends (around 2026-12-04); it doesn't hold the merge.
  - Claude says 8.1 is ready to merge into `main` and deploy.
  - **After the deploy:**
    - `openapi.json` lists `/assistant` (a green `/health` alone doesn't prove the new API is live);
    - `GET /assistant` without a session gives 401;
    - a non-owner lands in the demo;
    - La Terraza's admin saves its name, and the demo's off-topic reply names it.
- **Relies on / builds for later:**
  - **7g's owner list:** until 8.4, only Carlos's accounts reach the Assistant.
  - **8.2:**
    - shows visitors the greeting and suggestions;
    - turns the contact line into a button;
    - needs a name before a link goes public;
    - builds its limits on `limits/`.
  - **8.4's policies** cover what owners write here.
  - **8.7** exports and deletes both tables.
- **Commits:**
  - 8.1a, 8.1b and 8.1c `feat(assistant)`, with 8.1c's API before its web;
  - 8.1d `feat(limits)`, then `feat(test-bot)`.
  - Each one with the plan's update.
- **Needs from Carlos:**
  - approving 2d and its texts;
  - Railway's paid plan;
  - during 8.1, applying for Polar's production seller account and opening a sandbox organization for 8.4;
  - after the deploy, for the checks: La Terraza's name, with no contact channel (the demo would show it to visitors), and one ready document in his own business.

**Done when:** on askit.site, with Carlos's own business and one ready document:
- **The Assistant** works in EN and ES, light and dark, at 390, 834 and 1440 px.
- **Saving** a name, a Spanish-only greeting and a WhatsApp number updates the preview, flags the missing English, and puts the name in the header chip.
- **In Test my bot and Conversations,** off-topic questions name the business without the channel, and undocumented ones end with the WhatsApp sentence.
- **The owner's suggestions** replace the pills until "Use Askit's suggestions".
- **With La Terraza's admin:**
  - the counter starts at 10;
  - a side-by-side question uses one;
  - the 11th gets the limit card, with the reset in the owner's time zone;
  - the demo's off-topic reply names La Terraza.
- **The rest:**
  - a non-owner lands in the demo;
  - the API without a session gives 401;
  - Sentry is clean.

#### 8.2 — Public link

**Branch:** `feat/8.2-public-link` · **Design:** 2e · **Migration:** 0010 · **ADR:** 0008 the visitor path (the visitor token and cookie, the spam guard, the order of checks)

**Goal:** anyone can chat with a business's assistant at `askit.site/c/<business>`, without an account and on a phone.
- The page follows the browser's language, and each answer comes in its question's language, with its sources.
- Before any search or model call, the API applies the spam block and the business's 2,000 questions a month.
- The chats reach the owner's Conversations in a new "Link" channel, with no visitor data.
- The privacy and data policies cover these visitors.

**Design 2e (approved on 2026-11-14, before any code; its decisions in v100):** 2b and 2c's chat and sources, in light mode, with the longer texts drawn in Spanish.
- **The page:**
  - first use: the greeting, the suggested questions, the visitor notice and "Powered by askit";
  - searching;
  - an answer with its passage, in the aside and in the sheet;
  - both refusals: off topic, naming the business; and not documented, with the contact button or without a channel.
- **Its other states:**
  - spam-blocked, with the reopening time in the visitor's time;
  - rate-limited;
  - "Chat isn't available right now", on load and mid-chat;
  - an error with Try again, and the page's load error;
  - an unknown address;
  - the language-switch warning.
- **Elsewhere:** Conversations' "Link" filter and a link chat's detail ("A visitor"); the demo's spam-blocked turn.
- **In the brief only:**
  - the look until 8.3: Askit's tokens and the name's initials;
  - the WhatsApp link preview;
  - the notice's draft, approved with the legal texts.

| Sub-phase | What it delivers |
|---|---|
| **8.2a** ✅ | API + web: the spam guard of 10.3, in the API's memory, in front of the demo first. More than ~8 messages a minute, or the same one 3 times in a row, blocks the visitor for `SPAM_BLOCK_MINUTES` and bars new visitors from that IP on that business. An IP alone is blocked above 30 a minute. Questions are compared only as keyed fingerprints |
| **8.2b** ✅ | API + web: migration 0010; the monthly counter, reserved in one statement and given back on a failure; `scripts/set_public_link.py`, which sets a business's address and turns its link on or off (off by default); the `link` channel in Conversations |
| **8.2c** ✅ | API: `GET /visitor/link/{slug}` and `POST /visitor/link/{slug}/questions`, with a per-IP backup of 60 an hour per business. A link answers while it's on and its business has a name; until 8.4, its owner must also be on `DASHBOARD_OWNER_IDS`. `/docs` and `/redoc` exist only with `API_DOCS_ENABLED`, never set in production. ADR 0008 and the rules it changes. Near the cap (~560 lines); fallback: the GET apart from the POST |
| **8.2d** ✅ | Web: the proxy rewrites `/c/<slug>` to the browser's language before Clerk and next-intl, so the address stays as shared. `apiGetAsServer` and `apiPostAsServer` (secret and IP, no session), next to the demo's `apiPostAsVisitor`. The question's server action, which sets the visitor cookie |
| **8.2e** ✅ | Legal: `DATA_POLICY_VERSION` first (API), then new privacy and data-policy versions, Spanish first. They cover: link chats kept 12 months without visitor data; the cookie; the IP in memory for about an hour; DeepSeek in China and the authorization; and refused questions grouped for the business (8.5), so 8.5 may not need new texts. Plus a `chats` section in the privacy policy for the notice to link to, and the notice's text |
| **8.2f** ✅ | Web: the page as approved in 2e, in a `(visitor)` route group without Clerk or the time-zone cookie. `ContactAction`, the contact button, builds only `wa.me`, `tel:`, `mailto:` or `https` links. Web Analytics moves from the root layout to the other groups' layouts, so `/c` loads none. Near the cap (~550 lines); fallback: the Analytics move as its own commit |

- **Decided (2026-11-13):**
  - **The kick-off's legal check is already answered: no.** The published policies promise a new version before customers' conversations are collected, so 8.2e ships one.
  - **The visitors' basis:** a one-line notice in the chat names AI, DeepSeek in China and the policy, and sending a message after it is the authorization.
    - A lawyer reviews the texts before billing opens (8.4). *(2026-11-26: billing opened without it; Carlos left the review for later.)*
    - If the lawyer requires an express act, the notice becomes an "Accept and chat" button.
  - **DeepSeek stays,** but no link stays on in production until DeepSeek confirms in writing that API inputs aren't used for training. A model hosted in an adequate country is the fallback if DeepSeek or the lawyer says no.
  - **The first production link** is Askit's own help assistant: Carlos's business, with Askit's FAQ as its documents.
    - Claude drafts the FAQ from the landing's FAQ and the policies, and Carlos approves it.
    - Its address may be a reserved word (`/c/help`), through the script's `--allow-reserved`.
  - **Unknown addresses** count under one spam scope, `link:unknown`. The page is a soft 404 (200 + noindex). 8.3 meant to make it a real one, which Cache Components don't allow with this page (v113).
  - **The visitor token** expires after 24 h, like its cookie.
    - Only the question's server action sets the cookie, never the page's load.
    - The page keeps the token in memory, never in browser storage.
  - **Retention:** link chats are kept 12 months. The deletion script is outside Phase 8.
- **Data (0010):**
  - `businesses.public_slug`: unique, with CHECKs on its format and against demo businesses; no new grant.
  - `channel_settings`: `business_id`, `link_enabled` off by default; `askit_app` may only SELECT.
  - `monthly_question_counts`: `business_id`, `period_start`, `period_end`, `questions`; SELECT, INSERT and UPDATE, never DELETE.
  - Both new tables get Row-Level Security, and `conversations.channel` gains `link`.
  - Reserved addresses: the list in `businesses/constants.py` (v102), to revisit when owners choose theirs (8.3).
- **Release:**
  - **Railway:** `MONTHLY_QUESTION_LIMIT=2000`, `SPAM_BLOCK_MINUTES=60`, and `VISITOR_TOKEN_SECRET` as a secret (`openssl rand -hex 32`, never the internal secret's value). Nothing new in Vercel.
  - **The migration:** 0010.
  - **Legal dates:** `DATA_POLICY_VERSION` (still in `waitlist/constants.py`, API first) and the web's `LEGAL_UPDATED_AT` move together to the merge day.
  - **Gates before the merge:**
    - the texts approved, Spanish first, before 8.2e;
    - the three variables set;
    - DeepSeek's balance topped up with its alert on, since anonymous visitors now spend it.

    The merge turns no link on, so it doesn't wait for DeepSeek's answer.
  - Claude says 8.2 is ready to merge into `main` and deploy.
  - **After the deploy:**
    1. Carlos's business gets its name, greeting, contact channel, suggested questions and the approved FAQ.
    2. `scripts/set_public_link.py --owner-user-id user_… --slug <address> --enable` turns the link on, for the checks only.
    3. The checks:
       - `curl -I` on `/c/<address>` gives 200, with no redirect and no `Set-Cookie`;
       - a visitor `POST` without the secret gives 401;
       - `api.askit.site/docs` gives 404;
       - `/c` sends no Web Analytics request, while the landing does;
       - the spam check runs last, from a fixed home connection: on mobile data, a shared IP would bar strangers for an hour.
    4. `--disable` until DeepSeek confirms in writing; then `--enable` for good.
- **Relies on / builds for later:**
  - **8.1:**
    - the name, greeting, contact and suggestions (NULL is Askit's stored set, which a visit never generates; `[]` is none);
    - `limits/`;
    - the composed refusals.
  - **8.3:**
    - reuses the token, the spam guard and `channel_settings`;
    - lets the owner set the address.
  - **8.4:**
    - replaces the owner-list check with the account's access;
    - retires deleted addresses;
    - moves `DATA_POLICY_VERSION` to `core/legal.py`.
  - **8.5–8.7:**
    - refusals feed Uncovered questions;
    - the notices read `monthly_question_counts`;
    - export and deletion include link chats.
- **Commits:**
  - 8.2a `feat(limits)`;
  - 8.2b and 8.2c `feat(api)`, 8.2c with ADR 0008 and the rules;
  - 8.2d and 8.2f `feat(web)`;
  - 8.2e `chore(api)` (the policy's version) and `feat(legal)`.
  - Each one with the plan's update.
- **Needs from Carlos:**
  - approving 2e, the visitors' texts and notice (Spanish first), and Askit's FAQ;
  - DeepSeek's written answer (asked on 2026-11-12);
  - the variables and DeepSeek's balance, before the merge;
  - after it, his business set up in production, and the script.

**Done when:** on askit.site, with Carlos's business turned on by the script:
- **The page:**
  - `askit.site/c/<address>` opens without an account and keeps its address;
  - it opens in Spanish for a Spanish browser and in English otherwise;
  - `/es/c/…` and `/en/c/…` switch the language, warning first when answers are on screen.
- **Answers:**
  - a Spanish and an English question get answers in their own language, with sources;
  - an off-topic question gets a reply naming the business, without the channel;
  - an undocumented one offers the channel as a button;
  - Conversations lists these chats under "Link", as "A visitor".
- **Cookie and Analytics:** the first answer sets `__Host-askit_vid` (Secure, HttpOnly, SameSite=None, Partitioned, 24 h). The page's load sets no cookie and loads no Web Analytics.
- **Blocks:**
  - the ninth quick message, or the third identical one, is blocked, not stored and not counted;
  - an unknown address shows the not-found state with noindex;
  - after `--disable`, the page says "Chat isn't available right now", without the channel.
- **Policies:** the privacy policy shows its `chats` section, which the notice links to, and both policies show their new date in both languages.

The monthly cap is checked in development with `MONTHLY_QUESTION_LIMIT=2`.

#### 8.3 — Widget and the Widget & link section

**Branch:** `feat/8.3-widget` · **Design:** 2f · **Migration:** 0011 · **ADR:** 0009 the widget (per-business `frame-ancestors`, the embed token, the loader)

**Goal:** a business's customers chat with its assistant on the business's own website.
- The owner pastes one line: `<script src="https://askit.site/widget.js" data-key="pk_…" async></script>`.
- It draws a bubble in the business's color. The bubble opens the chat in an iframe to `askit.site/{en|es}/embed/<public_key>`, in the visitor's browser language, and only on the domains the owner allowed.
- The owner sets it up in the dashboard's Widget & link section, and `/c` gets the business's logo and color too.

**Design 2f (approved on 2026-11-19, before any code; its decisions in v107):** in EN and ES, light mode (dark checked in code).
- **The bubble** on a sample customer page, at 1440 and 390 px: lime and custom colors, left and right, its states and the unread dot.
- **The window:**
  - about 380 px wide on desktop and tablet, and full screen on a phone with the keyboard open;
  - the header: logo or initials, name, ES / EN switcher, close;
  - the first open: the greeting, the suggestions, the visitor notice and "Powered by askit";
  - 2b and 2e's states, plus "reload the page" when the domain isn't allowed or the token expired;
  - the loader's own "Couldn't open the chat".
- **The Widget & link section,** at 1440, 834 and 390 px, with the link first on mobile:
  - first visits: no address, no name, no ready documents, no domains, a demo business;
  - editing and saving;
  - loading and error.

  The static preview stays light in dark mode, because the widget is light only.
- `/c` with the logo and color, and Conversations' widget channel.

| Sub-phase | What it delivers |
|---|---|
| **8.3a1** ✅ | API: migration 0011 and its models. `businesses.public_key`; Row-Level Security on `businesses`, so an owner sets their link's address once; the widget's settings in `channel_settings`; `widget_logos`; and the `widget` channel. Split from 8.3a, which passed the cap (v108) |
| **8.3a2** ✅ | API + web: `GET /widget`, `PUT /widget/settings` and `PUT /widget/link` (the address, set once, and the link on or off), refused for a demo business or one without a name. Origins are parsed strictly, since they go into a header; `WIDGET_LOCAL_ORIGINS`, development only, also allows local ones. Conversations' widget channel on the web, with `schema.d.ts` |
| **8.3b** ✅ | API: a refactor with no change in behavior. 8.2's visitor path takes a channel spec, so the link (by address) and the widget (by key) run the same order. 8.2's tests pass unchanged. The widget's spec, with `widget:unknown`, comes in 8.3d (v109) |
| **8.3c** ✅ | API: the logo. PNG, JPEG or WebP checked by magic bytes, at most 256 KB, with JPEG metadata removed; stored in Postgres, never in R2. `PUT` and `DELETE /widget/logo`, and `GET /logos/{public_key}?v=` for askit.site's server (the internal secret and the visitor's IP, v110), at 120 a minute per IP and cached a year at the current version |
| **8.3d** ✅ | API: the widget's channel spec: found by its key, an unknown key counted as `widget:unknown`. The embed token, signed with `VISITOR_TOKEN_SECRET`, valid 12 h, and tied to the key and the host site. `GET /visitor/widget/{key}/frame`, `GET /visitor/widget/{key}` and `POST /visitor/widget/{key}/questions`; the POST checks the token's host against the current list on every question. The logo and color go in `GET /visitor/link/{slug}`. ADR 0009; rules 8 and 16 reworded |
| **8.3e** ✅ | Web: the framing headers stay on every path except `/embed`, with a unit test of that pattern. A proxy branch looks the widget up, with a 3 s timeout set by the spike (v112). On `/embed` it sets `frame-ancestors` to the window's own site once it's on the business's list (v113), fails closed, and answers 403 to a top-level visit or a host off the list. The embed page's shell, `noindex`. An unknown `/c` address keeps 8.2's soft 404: with Cache Components, a real one isn't possible with its page (v113) |
| **8.3f1** ✅ | Web: the logo and the color. `askit.site/logos/<key>?v=` serves the logo from the API with the visitor's IP; at its current version browsers keep it a year and Vercel's CDN a day (v114). The logo, or the initials, in the header of `/c` and the window; the business's color on `/c`'s send button. Split from 8.3f (v114) |
| **8.3f2** ✅ | Web: asking from the widget, with the embed token on each question, and 2f's two widget-only states (the chat session expired, the site removed), both asking to reload. The link's chat becomes the visitors' shared chat. The close button, and the messages between the window and the loader (open, close, unread), sent only to the window's site and never with conversation text. The window's send button in the business's color |
| **8.3g** ✅ | Web: the loader, built by Vite into `public/widget.js` in `prebuild`, which CI and Vercel run; git and ESLint ignore the file. The bubble lives in a shadow root, the iframe is created on the first click, the window is full screen below 640 px, and the fallback texts come from the messages |
| **8.3h** ✅ | Web: Widget & link, part 1. The page; the Public link card (the address chosen once, copy, a QR drawn on the server with `lean-qr`, on and off); the snippet with install help, including what a site's own CSP must allow; a new `CopyButton`. Near the cap (~560 lines) |
| **8.3i1** ✅ | Web: Widget & link, part 2a. The widget's form, saved at once with «Guardar cambios» (`PUT /widget/settings`): the switch; the allowed sites (normalized with the API's rules, the "www" twin offered, at most 20); the save card on a desktop and the bar at the bottom below it. Split from 8.3i (v118) |
| **8.3i2a** ✅ | Web: Widget & link, part 2b. The «Apariencia» card: color with a new `ColorField` and five suggested, side, and the logo, checked in the browser and uploaded by «Guardar cambios» before the rest. Split from 8.3i2, which passed the cap (v119) |
| **8.3i2b** ✅ | Web: Widget & link, part 2c. The static preview, always light: a card on a desktop, with «Guardar cambios» kept in view under it, and a sheet from the bar below it |
| **8.3j** ✅ | Legal: `DATA_POLICY_VERSION` first (API), then new privacy and data-policy versions, Spanish first and approved before the code. They cover the widget's visitors; the visitor cookie inside a business's site (kept apart per site, blocked by some browsers, and the chat answers without it); and the site's address, used for the check and never stored |
| **8.3k** ✅ | Web: a fix from the end-to-end check before the merge. The visitor cookie is set only when the API gives a new token, since setting it renders the chat's page again, and a failure there replaced the conversation with an error. On the link and in the widget (v122) |

- **Kick-off, before any code:**
  - **A spike:** can Next 16's `proxy.ts` import the server-only API client and make a short fetch on each `/embed` and `/c` navigation, in a production build with Turbopack and on Vercel? If not, the kick-off proposes another home for the per-business `frame-ancestors` before any code. **Local half done (v107): it can.** **Vercel half done (v112):** it can there too; the lookup takes about 35 ms warm and 1.2 s with Neon `main` waking, so 8.3e's timeout is 3 s.
  - **The legal check:** do 8.2's policies cover widget visitors, the visitor cookie inside a customer's site, and the site's address (used for the check, never stored)? If not, new versions ship here, Spanish first. Whether owners need a paragraph for their own sites' privacy notices goes to the lawyer (8.4). **Answered no (v107):** 8.3j ships them.
- **Allowed domains, checked twice** (rules 16, reworded in 8.3d):
  - **In the browser:** the proxy's `frame-ancestors`: the window's own site once it's on the list (v113), and `'none'` for an empty list, a site off it or a failed lookup.
  - **On the server:** the embed token, checked against the current list on every question, so removing a domain stops windows already open.
  - The rule's Origin/Referer check can't work from inside the iframe, so the token replaces it.
  - Only askit.site's server can call the visitor endpoints. A script with forged headers can still spend a quota, but only up to the spam block, the per-IP backup and the 2,000.
- **Decided (2026-11-13):**
  - **Addresses:** the snippet's key never changes. The link's address is set once, by 8.2's script or in the Public link card; changes go through support.
  - **No domains, no widget.**
  - **A new chat on each page load.**
  - **A static preview:** the owner asks questions in Test my bot.
  - **The same path as the link:** widget questions go through 8.2's visitor path in the `widget` channel, with the same spam block, the same 2,000, DeepSeek, and 12 months of retention.
  - **No Web Analytics** on `/embed`.
  - **No widget stays on for visitors** until DeepSeek's written confirmation (8.2's gate). Carlos's own checks are the exception.
- **Decided at 8.3e's kick-off (2026-11-20, v113):**
  - **The window's `frame-ancestors` names only its own site,** the one in its address (`?site=`), not the whole list. The browser then checks that the page around the window is that site (ADR 0009).
  - **An unknown `/c` address keeps 8.2's soft 404** (200 + `noindex`): a real one would lose the link's own page (see v113).
- **Decided at 8.3i's kick-off (2026-11-20, v118):**
  - **8.3i splits in two** (8.3i1 and 8.3i2): with 2f's bar and the preview's dialog it came to about 950 lines.
  - **The logo is saved with «Guardar cambios»,** like the rest of the widget: the preview shows the chosen file, and saving uploads it first, then the settings. Uploading it as soon as it's chosen was simpler, but the same card would mix changes that wait for the button with one that doesn't.
- **Data (0011):**
  - `businesses.public_key`: unique, filled for existing rows, never updated by `askit_app`.
  - **Row-Level Security on `businesses`:**
    - SELECT and INSERT stay open to `askit_app`, so the dashboard, the demo and the link still find a business before binding it;
    - UPDATE works only on the bound business, and only on `public_slug`, which is set once.
  - `channel_settings` gains `widget_enabled`, `widget_color`, `widget_position` and `allowed_origins` (at most 20), with INSERT and UPDATE.
  - `widget_logos`: one row per business, with RLS, outside the 10 MB, and included in 8.7's export.
  - `ck_conversations_channel` adds `widget`.
  - Hosts, tokens and IPs are never stored.
- **The two riskiest changes, and how they're tested:**
  - **RLS on `businesses`,** with tests as `askit_app`:
    - a bound session sets its own `public_slug` but not another business's;
    - it can't change `demo_slug`, `public_key` or `owner_user_id`;
    - the unbound lookups still work: `ensure_for_owner`, `find_demo`, 8.2's link lookup, and the scripts that list businesses;
    - 0011 goes down and up on Docker.
  - **The headers:**
    - unit tests of the proxy's policy and matcher;
    - curl against a production build, before the merge and after the deploy;
    - a local cross-origin check with a host page on `127.0.0.1:5500` (`WIDGET_LOCAL_ORIGINS=true`, development only): the bubble shows only on a listed origin, and a tampered token or a removed origin is refused without counting.
- **Release:**
  - **Variables:** none new in production; the embed token uses 8.2's secret.
  - **The migration:** 0011. No script and no platform setting.
  - **Legal dates:** the privacy policy, the data policy and `DATA_POLICY_VERSION` are dated 2026-11-23, the merge day (moved from 8.3j's 2026-11-22). If 8.3 merges on another day, all three move to that day, the API first.
  - **Before the merge:** 8.2 in production, with Carlos's business named and its address set, and Carlos's two test origins ready.
  - Claude says 8.3 is ready to merge into `main` and deploy.
  - **After the deploy:**
    - curl:
      - `/es` keeps its framing headers;
      - `/embed` has the business's `frame-ancestors` and no `X-Frame-Options`;
      - a top-level `/embed` visit gets 403, and an unknown `/c` address shows its not-found page with `noindex`;
      - `/widget.js` is cached for 5 minutes;
      - `/logos` is immutable at its version.
    - A replayed question with an altered token, and one asked after its origin is removed: both refused and not counted.
    - The browser matrix, recorded in the plan: Chrome (normal and Incognito), Edge, Firefox (standard and strict), Safari 26 on macOS and iOS, an iPhone on iOS 18, and Brave. Where the visitor cookie is dropped, the chat still answers.
    - If DeepSeek hasn't confirmed by then, Carlos's business is turned off again.
- **Relies on / builds for later:**
  - **8.1:** the name (required to publish), the greeting, the suggestions and the contact.
  - **8.2:** the visitor path and its secret, the spam guard, the counter, `channel_settings`, `public_slug`, the server helpers, `ContactAction` and the policies.
  - **8.4:** paying owners publish through the Public link card; access replaces the owner list; a deleted business's address is retired.
  - **8.5** records the widget's refusals, **8.6** shows its questions per channel, and **8.7** exports the logo and adds only the DELETE policy on `businesses`.
- **Commits:** API first.
  - 8.3a1 and 8.3a2 `feat(widget)`, with both apps' checks;
  - 8.3b `refactor(api)`;
  - 8.3c `feat(widget)`;
  - 8.3d `feat(api)`;
  - 8.3e–8.3g `feat(widget)`;
  - 8.3h, 8.3i1, 8.3i2a and 8.3i2b `feat(web)`;
  - 8.3j `chore(api)` (the policy's version) and `feat(legal)`;
  - 8.3k `fix(web)`.
  - Each one with the plan's update.
- **Needs from Carlos:**
  - approving 2f;
  - the legal check's answer;
  - an https test page with the snippet on an origin he controls, plus a second origin that isn't on the list;
  - the browsers and devices for the matrix, or which ones to skip.

**Done when:** on askit.site, with Carlos's business:
- **On the test site:**
  - the owner copies the snippet and adds the test origin;
  - the bubble shows there, in the business's color and on its side;
  - the chat opens in the browser's language with the logo, greeting and suggestions;
  - it answers with sources, and shows the contact under a not-documented refusal;
  - it fills a phone's screen without the keyboard hiding the box;
  - the conversation shows under Widget in Conversations.
- **Refusals:**
  - an origin that isn't on the list shows no bubble;
  - a hand-made iframe and a direct `/embed` visit are refused;
  - an altered token or a removed origin is refused and not counted;
  - an unknown `/c` address shows its not-found page, with `noindex`.
- **The dashboard and Sentry:**
  - the section works in EN and ES, light and dark, at 390, 834 and 1440 px, including copy, the QR and the link's switch;
  - `/c` shows the logo and color;
  - changes to the domains, color, side and logo reach the widget;
  - Sentry is clean.

#### 8.4 — Polar billing

**Branch:** `feat/8.4-billing` · **Design:** 2g · **Migration:** 0012 · **ADR:** 0010 billing (Polar as the source of truth, the webhook mirror, the access states, the deletion order)

**Goal:** any signed-up account can buy Pro (USD 19.99 a month) in Polar's hosted checkout, with the same Clerk account, and land in its own new dashboard.
- **Polar is the source of truth.** Askit keeps a copy of each subscription from Polar's signed webhooks, and that copy opens and closes the dashboard, the link and the widget.
- **Two steps:** 8.4 is merged with billing off, and billing opens once Polar approves.

**Design 2g (approved before any code; approved on 2026-11-23, canvas "Askit · Fase 2g · Pagos", v123):** the payment flow, which had no design.
- **The way in:**
  - the demo's "Create your assistant" card, in place of the lock notice;
  - its header button ("Create your assistant" or "Your dashboard") and its limit card;
  - the sign-up with the Pro intent.
- **`/pro`:**
  - the price, and what's included, with uncovered questions "coming soon";
  - one consent box for the terms, the data policy and the processing agreement, with their date;
  - the refund and tax lines, and "Continue to payment";
  - its states: box not ticked, opening, couldn't open, Pro opens soon.
- **`/pro/setup`:** waiting, taking longer, payment not completed.
- **The dashboard:** the payment-failed banner, and the limited dashboard with only Billing open.
- **Billing:**
  - active;
  - ends on, with "Keep my plan";
  - payment failed;
  - ended, with the date the data is kept until and Resubscribe;
  - included (comp);
  - loading, error, and the portal couldn't open.
- **The landing:** the pricing in `pro` mode, and two new FAQ items.
- **Not drawn:** Polar's checkout and portal get no board; the brief attaches sandbox screenshots. The legal texts are approved apart, as text, Spanish first.

| Sub-phase | What it delivers |
|---|---|
| **8.4a** ✅ | API: migration 0012 and Askit's copy of Polar's subscriptions. `POST /billing/webhooks/polar` checks the signature by hand on the raw body, skips a repeated `webhook-id`, and keeps each subscription's newest state. An event for another product or without a Clerk id is only recorded. Out of the OpenAPI, capped at 1 MiB. Settings: `POLAR_*` (all or none), `BILLING_ENABLED`, `BILLING_TESTER_IDS`. At the cap (~600 lines); fallback: its `DEPLOYMENT.md` draft moves to 8.4c |
| **8.4b** ✅ | API: access from the subscription. Without access, dashboard endpoints answer `SUBSCRIPTION_PENDING`, `SUBSCRIPTION_ENDED` or `DASHBOARD_NOT_AVAILABLE`; comp passes. `GET /billing/status` also stores the owner's email and language. The link and the widget answer only while the owner has access, and count by Polar's period. `DATA_POLICY_VERSION` moves to `core/legal.py`. Rules 8 (the subscription replaces the owner list, which stays as comp), 14 and 16; ADR 0010 |
| **8.4c** ✅ | API: `billing/polar.py`, the only Polar client, pinned to API version 2026-10. `POST /billing/checkout` (with the internal secret and the buyer's IP) records the consent and returns a hosted checkout tied to the Clerk id; while billing is off, only for testers. `POST /billing/portal` opens Polar's portal. `POST /billing/checkout/confirm` copies the caller's paid checkout when the webhook is late. Return URLs must match `ALLOWED_ORIGINS` exactly. Also `DEPLOYMENT.md`'s Polar section and its variables, moved from 8.4a (v124) |
| **8.4d1** ✅ | API: the deletion core in `businesses/service.py`, which owner-role scripts call. **Order (ADR 0010; 8.7 keeps it):** under the business's storage lock, the R2 prefix is emptied first, then the rows go in one commit; a rerun repeats both. The business's address is retired for 12 months (8.2's script and 8.3's card refuse it). With `--with-account`, each package deletes its rows and a tombstone is written; the webhook ignores events for an account with no `accounts` row or with a tombstone. Script: `delete_business.py` (`--list-ended` lists, `--apply` deletes and purges the 30-day tombstones). It prints the manual steps left: Polar's customer, Clerk's user, and `DASHBOARD_OWNER_IDS`. Split from 8.4d at the cap (v127) |
| **8.4d2** ✅ | API: `export_business.py`, a ZIP of an account's data for a Ley 1581 request: the originals, the passages without vectors, the business's settings, its conversations as CSV (formula cells neutralized), and the account with its subscription and demo counts, each read through its own package. 8.7d moves its builder into the service |
| **8.4e1** ✅ | Web: the billing feature's base (its service, helpers, types and the `pro` copy in both languages, `/pro`'s parts included) and `/pro/setup`, which waits for the copy and confirms the checkout if the webhook is late. `/pro` and its setup are protected like `/demo`. The dashboard routes by access: `none` to the demo, `pending` to setup. The checkout call goes through the demo's `apiPostAsVisitor` (session, secret and IP). Split from 8.4e at the cap (v129) |
| **8.4e2** ✅ | Web: `/pro`, the page before Polar's checkout: the consent and its error, "Pro opens soon" while billing isn't open, Resubscribe while an ended plan's data is kept. Its price moves to a shared `PlanPrice`, which the landing's pricing uses too |
| **8.4f1** ✅ | API + web: Billing in each state (active, ends on, payment failed, ended, included; loading, error, the portal couldn't open), with "Manage billing", "Keep my plan" and "Update payment" to Polar's portal and "Reactivate" to `/pro`; Billing opens in the navigation. The API's status also says until when a plan canceled for its period's end keeps its data. Split from 8.4f at the cap (v130) |
| **8.4f2** ✅ | Web: the dashboard by plan: the payment-failed notice above each section; the limited dashboard, with every section and tool locked except Billing, each section showing a card that leads to Billing; the Pro badge beside the business. Each section's content goes through `PlanGate` |
| **8.4f3** ✅ | Web: the ways in: the demo's dark card in place of the lock notice; the header's "Create your assistant" or "Your dashboard", and the limit card's; the sign-up's Pro intro when it comes from `/pro` |
| **8.4g** ✅ | Legal: the Pro terms, both policies, refunds, and a new processing agreement page («Acuerdo de transmisión de datos personales», at `/data-processing-agreement`), Spanish first, approved before the code (the kick-off's check answers no). The privacy policy names the stored email's uses: Polar's checkout and the 80% / 100% warnings (8.6). The API's legal version moves first. About 700 lines of approved copy, accepted over the cap; fallback: 8.4g1 (terms and refunds) and 8.4g2 (policies and agreement) |
| **8.4h** ✅ | Web: the buyable pricing, in a new `pro` mode of `LANDING_MODE`: the CTA to `/pro`, uncovered questions "coming soon" until 8.5, two FAQ items on paying and canceling, and footer links to the agreement and the SIC |

- **Decided (2026-11-13):**
  - **Comp:** `DASHBOARD_OWNER_IDS` stays as the comp list: the dashboard without Polar, with the calendar-month limit.
  - **Before Polar's approval:** 8.4 is merged with `BILLING_ENABLED=false`, so only `BILLING_TESTER_IDS` can pay. Billing opens with `BILLING_ENABLED=true` and `LANDING_MODE=pro`.
  - **Lapses** (10.3): a canceled plan works until its period ends. After a failed renewal, the link and the widget answer 7 more days, with a notice; then only Billing stays open (8.7 adds Account).
  - **After a plan ends** (10.3): the data is kept 30 days (resubscribing restores it, and an export is sent on request), then deleted with its originals.
  - **Money** (10.3): USD 19.99 is the final price, taxes included. The first payment is refunded in full within 5 business days.
  - **The owner's email:** Clerk's session claim, stored only once the account has access or is comp, so an abandoned checkout leaves none.
  - **The buyer's IP** goes to Polar, which sets the tax country from it. Askit never stores it.
  - **Smaller ones:**
    - the operator is named by NIT, address and phone;
    - claims go by email now, and through a form if the lawyer requires one;
    - Polar's receipts in English are an exception, recorded in `DEPLOYMENT.md`.
- **Decided in design 2g (2026-11-23, v123):**
  - **The demo's card** shows for every account without Pro, not only when the dashboard sends it there (Carlos).
  - **The limited dashboard** keeps its sections in the navigation, each with a lock. Opening one shows a card that says the plan ended and until when the data is kept, and leads to Billing (Carlos).
  - **After paying,** a new owner lands in Documents, whose empty state (2a) guides the first upload.
  - **Polar's portal** opens from "Keep my plan", "Manage billing" and "Update payment". 8.4c checks in the sandbox that the portal can undo a cancellation.
  - **"Reactivate"** leads to `/pro`, which asks for the consent box again.
  - **"Your dashboard"** takes each account to its state: the dashboard, "Setting up your assistant" or Billing.
- **Data (0012):** five tables with no `business_id` and no RLS, each reached only through its own package (rules 16):
  - `accounts`: the email; the language, set once; the consent's version and time.
  - `subscriptions`: Polar's ids, the status, the period, the cancel and past-due dates, `modified_at`. No email, name or address. The period is never empty: Polar's 2026-10 payloads always carry it, a revoked subscription included (checked in 8.4a).
  - `processed_webhook_events`: one row per `webhook-id`.
  - `deleted_accounts`: the tombstone.
  - `retired_public_slugs`.

  `askit_app` reads all five and writes the first three. The owner role writes the last two until 8.7.
- **Release:**
  - **Railway:**
    - `POLAR_API_URL=https://api.polar.sh`;
    - `POLAR_ACCESS_TOKEN=polar_oat_…` (secret), with the scopes `checkouts:read`, `checkouts:write`, `subscriptions:read`, `customer_sessions:write`, and `customers:write` for 8.7; its expiry goes in `DEPLOYMENT.md`;
    - `POLAR_WEBHOOK_SECRET=whsec_…` (secret);
    - `POLAR_PRODUCT_ID`;
    - `BILLING_ENABLED=false`;
    - `BILLING_TESTER_IDS=user_…`, a third account, never comp.
    - `DASHBOARD_OWNER_IDS` keeps its value.
  - **Vercel:** `LANDING_MODE` stays `live`.
  - **The migration:** 0012. No script at the merge.
  - **Polar, production:**
    - the Pro product: USD 19.99 a month, no trial, taxes included, its text in EN and ES (done, v139);
    - the portal, with pausing and plan changes off (done, v139);
    - Localized Checkout on, Polar's beta for a checkout in Spanish (done in both organizations, v139);
    - the webhook `https://api.askit.site/billing/webhooks/polar`, on API version 2026-10, with the `subscription.*` events (done, v140);
    - single-use 100%-forever discount codes (one for the purchase test, v139).
  - **Clerk, both instances:** the email claim, and Clerk's own self-deletion turned off (done before the merge, v138).
  - **Legal dates:** the API's versions, then the web's dates, on the merge day (set to 2026-11-25, v140).
  - **Gates before the merge:**
    - the Spanish texts approved (done, v133), and the operator's address in them (done, v137);
    - the Polar and Clerk settings in place (Clerk's done, v138; Polar's, v139 and v140; Polar's review runs on its own and doesn't hold the merge, since billing stays off);
    - the sandbox run end to end, by Claude in Carlos's Chrome (done, v135):
      - cards 4242, 3D Secure 3184, and the Colombian 0003;
      - a daily product with card 0341, into past due and back;
      - cancel, keep and revoke;
    - 0012 and both scripts on Neon dev, with a forced R2 failure and a rerun (done, v136).
  - Claude says 8.4 is ready to merge into `main` and deploy.
  - **After the deploy, read-only:**
    - `/openapi.json` lists `/billing/status`;
    - the webhook without a signature answers 403;
    - both comp accounts keep the dashboard, with Billing "Included";
    - any other account goes to the demo, and `/es/pro` says Pro opens soon;
    - the legal pages show the new date;
    - the landing is unchanged.
  - **The purchase test in production:** Carlos runs it with the tester and a 100% code, never a real card. It runs right after the deploy if Polar takes production checkouts before its approval (undocumented); otherwise, right after the approval. The steps:
    1. buy from `/pro` and land in the new dashboard;
    2. open the portal;
    3. cancel ("Ends on");
    4. name the tester's business, turn its link on for the check, and ask once;
    5. revoke in Polar: only Billing works, and the link says "Chat isn't available right now";
    6. Polar's log shows only 2xx, and a redelivery changes nothing;
    7. export and delete the tester with the scripts (its R2 prefix ends empty), and delete the test customer in Polar.
  - **Opening billing,** once:
    - Polar approves;
    - the lawyer has reviewed the texts;
    - Vercel is on Pro;
    - the purchase test passed;
    - `fix/conversations-paging` is out.

    Then `BILLING_ENABLED=true` (Railway), `LANDING_MODE=pro` (Vercel) and a Vercel redeploy. The help assistant's FAQ (`docs/help-assistant/`, ES and EN) is rewritten for an open Pro (the final price with taxes, the 5-business-day refund), approved by Carlos and uploaded again. The plan records the date.

    **Opened on 2026-11-26** with Polar's approval and the purchase test (v143). Carlos decided not to wait for the lawyer's review or Vercel Pro: the account stays on Hobby for now. `fix/conversations-paging` and Polar's answer on IVA are still open.
- **Relies on / builds for later:**
  - **8.2:** the monthly counter (8.4 adds Polar's period), `CHAT_NOT_AVAILABLE` and `set_public_link.py`.
  - **8.3:** the Public link card, which gains the retired-address check.
  - **8.5** takes the "coming soon" off.
  - **8.5 and 8.6:** their sections wrap their content in `PlanGate` (8.4f2), so the limited dashboard locks them too.
  - **8.6** uses `accounts.email`, `accounts.locale` and `AccountAccess.period`. The period is never null: the calendar month for comp, Polar's period otherwise.
  - **8.7** uses the deletion core, the tombstone, the webhook guard, retired addresses, `customers:write`, Clerk's self-deletion off, and the limited state.
  - **Until 8.7,** Ley 1581 requests are served with the two scripts.
  - **Polar's API 2026-10** is removed in April 2027: moving to the next version is due by 2027-03-31.
- **Commits:**
  - 8.4a–8.4c, 8.4e and 8.4f `feat(billing)`;
  - 8.4d `feat(api)`;
  - 8.4g `chore(api)` (the legal version, first), then `feat(legal)`;
  - 8.4h `feat(web)`.
  - Each one with the plan's update.
- **Needs from Carlos:**
  - approving 2g and the Spanish legal texts, with the operator's NIT, address and phone;
  - **Polar's sandbox:** an organization, the Pro product and a daily test product, a token in `apps/api/.env`, and the CLI signed in with `--sandbox`;
  - **Polar's production setup,** after the payout account (Stripe Connect Express, as an individual, to a bank account in pesos) and the review, both started during 8.1;
  - asking Polar's support whether the chatbot passes its restricted categories, and whether a production checkout works before approval;
  - a third Clerk account, in both instances, for the tester;
  - an accountant's answer on Polar's payouts and reverse invoices;
  - every week: `delete_business.py --list-ended`, which deletes ended businesses only, never with `--with-account`, so the account and subscription stay and a returning customer can pay again; plus the tombstone purge. It runs weekly so data goes within 7 days after the 30 that the policies promise (decided 2026-11-13).

**Done when:** on askit.site.
- **After the merge:**
  - both comp accounts keep their dashboard, and Billing says Pro is included;
  - any other account goes to the demo, and `/pro` says Pro opens soon;
  - the terms, both policies, refunds and the processing agreement show the new date in EN and ES.
- **The purchase test,** with a 100% code:
  - the tester goes from the demo's "Create your assistant", through `/pro` and Polar's checkout, to its own new dashboard;
  - Billing shows Pro active and opens Polar's portal;
  - once the subscription is revoked in Polar, only Billing works, and the tester's link says "Chat isn't available right now";
  - the scripts export and delete the tester's data, R2 included.
- **Once billing opens:** the landing's pricing takes a new account through sign-up to Polar's checkout.

#### 8.5 — Uncovered questions

**Branch:** `feat/8.5-uncovered-questions` · **Design:** 2h · **Migration:** 0013 · **ADR:** none

**Goal:** the questions an assistant refuses are kept, without visitor data, and grouped by meaning (6.1).
- **Which questions:** those refused on its link and its widget, and, for La Terraza, in the demo.
- **How they're grouped:** with the vector the search already computed.
- **What the owner does:** in a new Uncovered questions section, they close each gap once, by answering it as an FAQ, uploading a document, marking it covered or dismissing it.
- **Hits:** a similar question answered later with a source, on the link or the widget, counts as a hit.

**Design 2h (approved before any code; approved on 2026-11-27, canvas "Askit · Fase 2h · Preguntas sin responder", v146):** it starts from the Pro 7 board of the "Askit UI concept" canvas and from 2b's Conversations. EN and ES, at 1440, 834 (list and detail side by side) and 390 px (the detail as its own screen).
- **The section:**
  - two lists as tabs, with counts: "Not in your documents" and "Off topic";
  - filters for status (open, resolved, dismissed) and period;
  - the map by day;
  - rows by frequency: the first question, times asked, last asked in the owner's time zone, channel and language.
- **A group:**
  - its wordings, each with its channel, language, date and "See conversation";
  - Answer it, with its states: validation, saving, storage full, saved;
  - upload a document, mark as covered, dismiss and restore, move to the other list;
  - a group that only the threshold refused says the assistant didn't read it.
- **Resolved:**
  - by its FAQ (indexing, ready, couldn't be read, deleted), by marking it covered, or by a later answer;
  - hits come from the link and the widget, never the demo;
  - reopen.
- **Other states:**
  - first use, no match, an empty period;
  - loading, error, a group that's gone;
  - the FAQ in Documents and as a source;
  - Conversations' notes.

| Sub-phase | What it delivers |
|---|---|
| **8.5a1** ✅ | Measuring the cut (split at 8.5's kick-off, v147): `POST /eval/similarities`, development only, with the chat's own question vectors (`embed_queries`, questions in batches); `eval/grouping.py` and a synthetic set of La Terraza's refused questions grouped by meaning, ES and EN, with near misses. The cut: the lowest one no pair from different groups reaches (precision first) |
| **8.5a2** ✅ | API: migration 0013. Refusals on the link, the widget and the demo are recorded once the reply is stored, best effort, bounded by `SET LOCAL` timeouts, with the vector the search computed. Each one joins the group whose first question is nearest, at or above the cut, or starts a new group: an exact search per business and embedding model, under a per-business lock. Rules 8's demo exception reworded |
| **8.5a3** ✅ | API: the backfill script for earlier refusals (`--dry-run` prints counts only), which embeds their questions again, and its step in `DEPLOYMENT.md` |
| **8.5b1** ✅ | API: the owner's reads under `/uncovered-questions` (split at 8.5b's kick-off, v150): the list, with its tabs' open counts and up to 100 groups, most asked first, counted over the period the web sends; the counts per hour for the map, which the web adds into local days; a group's detail, with its wordings and its FAQ's status. `schema.d.ts` regenerated |
| **8.5b2** ✅ | API: `POST …/answer` (the FAQ through the paste path, in the commit that resolves the group, queued at once; its original leaves R2 if that commit fails) and `POST …/state` (dismiss, restore, mark covered, reopen, move). A later answer with a source on the link or the widget resolves an open group, or adds a hit to a resolved one. `schema.d.ts` regenerated |
| **8.5c1** ✅ | Web: the section at `/uncovered`, among the tools (split at 8.5c's kick-off, v152): the two lists as tabs with their open groups, the period and the status in the URL, the rows with their notes and "the 100 most asked", and the states (first use, no match, an empty period, loading, error). The API first says whether the business has any group (`has_groups`), for the first use. Conversations' day helpers move to `utils/` (rules 4), as a refactor with no visible change |
| **8.5c2** ✅ | Web: the map by day, in the owner's time zone: the API's hours added into local days, the bars with the period's total and their dates, kept in the feature until 8.6 |
| **8.5d1** ✅ | Web: a group's detail, to read (split at 8.5d's kick-off, v154). The chosen group in the URL and its row as the lime card; the list and the detail side by side from tablet up, and the detail as its own screen on a phone. The header, the notes (asked again, only the threshold), how it was resolved (its FAQ and the FAQ's status, which refreshes while it's processed), its hits, when it was dismissed, its wordings with "See conversation" and "Show N more", and a group that's gone. The API's read of a group queues again a stuck FAQ (ADR 0003). Conversations' detail pieces and `DocumentsRefresher` move to `components/` (rules 4), as a refactor with no visible change |
| **8.5d2** ✅ | Web: the group's actions, through server actions: Answer it with its states (validation, saving, storage full, saved), mark as covered, move to the other list, dismiss, restore and reopen |
| **8.5d3** ✅ | Conversations' notes: the API says each refused question's group, with its list, status and times, and the note opens it in the section. The pricing's uncovered line loses 8.4's "coming soon" |
| **8.5e** | Legal, only if the kick-off's check says no: a paragraph Carlos approves, Spanish first. `DATA_POLICY_VERSION` (`core/legal.py`) and the web's date move to the merge day, the API first. **Not needed (v145):** the check answered yes |

- **Decided (2026-11-13):**
  - **The demo feeds La Terraza's lists, refusals only:** a demo refusal is recorded and can reopen a group, but demo answers never add hits or resolve one.
  - **Refusals by the threshold,** made without the model and tagged off topic (rules 17), are grouped with the rest:
    - one "not documented" question puts its group under "Not in your documents";
    - a group that only the threshold refused stays under "Off topic", with a note;
    - the owner can move any group.
  - **Answer it** saves one Markdown document per answer, "FAQ · <question>", through the paste path. It's indexed at once, counts toward the 10 MB, and can be deleted in Documents if it's wrong.
  - **La Terraza keeps only its committed documents** (Phase 7), so the eval measures what visitors get. An FAQ added during a check is deleted after it.
- **Decided at 8.5's kick-off (2026-11-27, v147):**
  - **8.5a splits in three** (Carlos's approval): measuring the cut is its own piece (8.5a1), then the migration and the recorder (8.5a2), then the backfill (8.5a3).
  - **A refusal that joins a dismissed group leaves it dismissed;** only its count grows. Resolved groups still reopen.
- **Decided at 8.5b's kick-off (2026-11-27, v150; Carlos's approval):**
  - **8.5b splits in two:** the reads (8.5b1), then the writes and the hits (8.5b2), each under the cap.
  - **The period is an instant the web sends** (`since`): the start of the owner's first local day of the 7, 30 or 90, so the list and the map count the same days. At most 91 days back.
  - **A row counts its period:** a group shows when one of its questions came in the period, and its times, channels and languages count those. The tabs count every open group, whatever the period, as in 2h. The detail is the whole group.
  - **Up to 100 groups per list,** most asked first, with `has_more`; 8.5c says so when there are more.
  - **The note of a group resolved by a later answer drops "on your widget":** which channel answered isn't stored, and storing it would take a migration for one word.
- **Decided at 8.5c's kick-off (2026-11-27, v152; Carlos's approval):**
  - **8.5c splits in two:** the list (8.5c1), then the map (8.5c2).
  - **The list says whether the business has any group** (`has_groups`): without it, a business that resolved them all would see the first use, and lose its resolved and dismissed lists.
  - **The rows open with 8.5d,** with the detail and the chosen row.
- **Decided at 8.5d's kick-off (2026-11-27, v154; Carlos's approval):**
  - **8.5d splits in three,** each under the cap: the detail to read (8.5d1), its actions (8.5d2), and Conversations' notes with the pricing line (8.5d3).
  - **Two API changes the plan's 8.5b didn't list:** the read of a group queues again a stuck FAQ, as the documents list does (ADR 0003), so a detail waiting on one doesn't wait forever (8.5d1); and a conversation's refused questions say their group, for Conversations' notes (8.5d3).
  - **Without a chosen group,** the detail shows the list's most asked one from tablet up, as Conversations shows the newest.
  - **After an action, the view stays:** a group dismissed from Open leaves the list, and the detail shows it dismissed, with "Restore" at hand, so the owner goes through them one by one without changing tabs (8.5d2).
  - **Conversations' note** opens the group in its own list and status.
  - **"Show N more"** shows the rest of the wordings, up to the 50 most recent the API sends, and says so when the group has more.
- **Data (0013):**
  - `uncovered_groups`: an anchor `embedding` with its `embedding_model`, `detected_kind`, `owner_kind`, `status`, `resolved_by`, `faq_document_id`, `hits_since_resolved`.
  - `uncovered_questions`: `group_id`, `message_id`, `channel` (`link`, `widget` or `demo`, never `test`), `language`, `refusal_reason`.
  - The text stays in `messages`, which gains UNIQUE (`business_id`, `id`).
  - Both tables have RLS, and `askit_app` gets no DELETE: questions go only by cascade, and a trigger drops a group with its last question, so no vector outlives them.
- **Release:**
  - **Nothing new:** no variables, platform settings, dependencies, prompt change or eval run.
  - **The migration:** 0013. Building the unique index briefly blocks writes to `messages`.
  - **Legal dates:** only if 8.5e runs.
  - **Before the merge:** `DEPLOYMENT.md` has the backfill step, and Carlos has approved rules 8's new wording and, if needed, 8.5e.
  - Claude says 8.5 is ready to merge into `main` and deploy.
  - **After the deploy:**
    1. `/uncovered-questions` shows in `openapi.json`.
    2. Carlos runs `scripts/backfill_uncovered_questions.py` from Railway's shell, `--dry-run` first. It prints only counts.
    3. The checks of "Done when", with Sentry clean and no question text in the logs.
- **Relies on / builds for later:**
  - **8.2 and 8.3:** the recorder hooks into their visitor path after the reply is stored, outside the quota's give-back, and runs for comp businesses too. A recording failure never changes the reply or the count.
  - **8.4:** the "coming soon" on the pricing's uncovered line, which 8.5d3 removes.
  - **8.6:** Overview's "Not covered yet" reads these groups, and `BarChart` replaces the bars.
  - **8.7:** the export includes the groups and their questions, and deleting a business cascades into both tables.
  - **The retention script** (outside Phase 8) needs nothing new: deleting old messages takes their questions and their empty groups.
  - **Follow-ups:** re-anchoring the groups after an embedding-model change, and checking the cut again on real questions.
- **Commits:**
  - 8.5a1 `feat(eval)`; 8.5a2 `feat(uncovered)`, with rules 8's wording; 8.5a3 `feat(uncovered)`;
  - 8.5b1 and 8.5b2 `feat(uncovered)`;
  - 8.5c1: `feat(uncovered)` (`has_groups`), then `refactor(web)` (the day helpers), then `feat(web)`;
  - 8.5c2 `feat(web)`;
  - 8.5d1: `feat(uncovered)` (a stuck FAQ queued again), then `refactor(web)` (the shared detail pieces); 8.5d1's web and 8.5d2 in one `feat(web)`, since both changed the same files before either was committed (v155); 8.5d3 `feat(uncovered)`, then `feat(web)`;
  - 8.5e, if needed, `chore(api)` and `feat(legal)`.
  - Each one with the plan's update.
- **Needs from Carlos:**
  - the kick-off's legal check;
  - approving 2h, rules 8's new wording and, if needed, 8.5e's paragraph;
  - after the deploy, running the backfill and turning his link on for the hit check.

**Done when:** on askit.site:
- **Grouping:**
  - «¿Tienen parqueadero?» and later «¿Hay parqueadero?», asked in the demo, form one group at the top of La Terraza's «No está en tus documentos», marked «2 veces»;
  - each wording shows its channel, language, local time and conversation;
  - «¿Quién ganó el Mundial de 2022?» shows only under «Fuera de tema»;
  - a Test my bot question shows in neither list.
- **Answer it, in the demo:** «Responder» saves «FAQ · ¿Tienen parqueadero?», which becomes ready, and the group moves to «Resueltas». Asked again in the demo, the answer cites the FAQ, and the group shows no hit.
- **A hit, on the link:** on Carlos's link, turned on for the check, a refusal answered with Answer it is answered from its FAQ when asked again, and its group shows 1 hit. Both test FAQs are then deleted.
- **The rest:**
  - dismiss, restore, mark as covered and reopen work;
  - the map counts today on the owner's local date;
  - refusals from before the release show after the backfill;
  - every screen works in EN and ES, light and dark, at 390, 834 and 1440 px, with Sentry clean.
- **In CI:**
  - no business crosses into another, through the filter and through RLS, each on its own;
  - Test my bot never records, and demo answers never add hits;
  - a recording failure or a lock timeout leaves the reply and the quota as they were;
  - Answer it with the storage full, or with a failed commit, leaves the group open and no orphan in R2;
  - deleting a group's messages leaves no vector.

#### 8.6 — Usage and Overview

**Branch:** `feat/8.6-usage-overview` · **Design:** 2i · **Migration:** 0014 · **ADR:** none

**Goal:** the owner sees how their assistant is used and how close it is to the plan's limits, and is told before it stops.
- **Overview** becomes the dashboard's home.
- **Usage** shows the three limits: 2,000 customer questions per period, 10 MB, and Test my bot's 10 a day.
- **At 80% and 100%** of the 2,000, the owner gets a dashboard notice and one email per level and period, sent by the API through Resend.

**Design 2i (approved before any code; approved on 2026-11-28, canvas "Askit · Fase 2i · Resumen y uso", v159):** it starts from the Pro 1 and Pro 8 boards of the "Askit UI concept" canvas. EN and ES, at 1440, 834 and 390 px.
- **Overview:**
  - three KPIs: answered with a source, not in your documents, and questions this period (X of 2,000);
  - questions per day as bars, with today hatched;
  - the setup checklist: documents, name and greeting, contact channel, a test, sharing;
  - "Not covered yet": the top 3 open groups of 6.1;
  - the latest 5 customer questions;
  - first use, 80%, 100%, loading and error.
- **Usage:**
  - three meters, each with its reset in local time: customer questions, space used, Test my bot today;
  - the period's cumulative curve;
  - breakdowns by channel, language and result, with test and demo questions apart as "Not counted toward your plan".
- **The notices and the bell:**
  - the 80% and 100% notices: an amber or red 3 px left border, with text;
  - the bell: a link to Usage with a dot, hidden in the pending and limited states.
- **The period's wording:** the calendar month in UTC for comp accounts, Polar's cycle for subscribers.
- **The two emails' text,** EN and ES, Spanish first, approved before 8.6b, as in 7k.

| Sub-phase | What it delivers |
|---|---|
| **8.6a** ✅ | API: migration 0014 and `usage/`: `GET /usage` (with the owner's time zone) and `GET /usage/notice`, over link and widget questions only. `core/time_zones.py` with `tzdata`: an unknown zone is a 422, never a 500. Rules 17 reworded: Usage shows no LLM cost. At the cap (~525 lines), so `/overview` moved to 8.6a2 (v160) |
| **8.6a2** ✅ | API: `GET /overview` (with the owner's time zone): the period's customer KPIs and days, the setup checklist, the 3 most asked open "not documented" groups, and the latest 5 customer questions, each figure from its own feature's service |
| **8.6b** ✅ | API: the warning emails. **A refactor commit first:** the launch email's HTML shell extracted with its output unchanged, and Resend's pacing under a lock. **Then:** `RESEND_API_KEY` and `EMAIL_FROM` in `Settings`; the EN / ES template; a background task scheduled after a link or widget answer is stored (never after a question given back); a `--test-to` command for a test send. Logs carry only ids and reasons |
| **8.6c** ✅ | Web: `BarChart`, `KpiRow` and `ProgressBar` move into `components/ui` with no visible change, and onto the design-system page in light and dark. `BarChart` replaces the page's inline bars and 8.5's day bars |
| **8.6d** ✅ | Web: Overview at `/[locale]/overview`, the new `DASHBOARD_HOME_PATH`, which the logo and Clerk's sign-in fallback follow; server components only |
| **8.6e** ✅ | Web: Usage at `/[locale]/usage`, the `UsageNotice` both pages share, and the header bell. The bell shows only while access is open; any error from `/usage/notice` means no dot |

- **Decided (2026-11-13):**
  - **What counts:** link and widget questions only (10.3). Test and demo usage shows apart in Usage; Overview shows customers only.
  - **The period** comes from `AccountAccess.period` (8.4). The meters and the notices read the same counter that enforces the limit.
  - **The emails carry information only,** with a button to Usage.
    - The reset is a date in UTC until Account stores a time zone (8.7).
    - No unsubscribe link: Notifications is a text card (8.7).
  - **Who gets them:** the account's stored email (8.4), in `accounts.locale`, or in English if it's empty.
    - A comp owner's email is stored at their first dashboard visit after 8.4.
    - The hooks run for comp businesses too.
- **Decided in design 2i (2026-11-28, v159; Carlos approved Claude's four recommendations):**
  - **Overview's bars cover the current period:** one bar per local day from its first to its last, the days still to come empty and today hatched, so the bars, the KPIs and "X of 2,000" count the same questions.
  - **Usage's curve uses the same `BarChart`:** cumulative bars per day, a line at the limit and a dashed one at 80 %. One chart component.
  - **"Not covered yet"** shows the 3 most asked open groups of "Not in your documents" only.
  - **The checklist** leaves Overview once its five steps are done: a ready document; the name and a greeting; the contact channel; a Test my bot question; the link on, or the widget with a site.
  - **Proposed in the brief and approved with it:**
    - no comparison with the previous period;
    - the notices can't be dismissed and show only on Overview and Usage; elsewhere the bell is the signal;
    - the meters keep their bar neutral, with amber or red only as the 8 px dot beside the title, with text (rules 13);
    - a plan canceled for its period's end says "Your plan ends on …" instead of the reset, with a link to Billing, in the meter, the notice and the email;
    - "Not counted toward your plan" has Test my bot's questions, and the demo's only for a demo business;
    - Usage shows no LLM cost.
  - **The reset in local time:** a comp account's month ends at 00:00 UTC, which Bogotá sees as 19:00 the evening before. It reads that way on purpose (rules 14).
- **The two emails' text, approved on 2026-11-28** (Spanish; the English is its translation). Plain HTML like the launch email (7k), with no images or tracking, a button to Usage and the reset as a date in UTC:
  - **80 %,** subject «Tus clientes ya hicieron el 80 % de las preguntas de este periodo»:
    > Hola: Tus clientes ya le hicieron a tu asistente {umbral} de las {límite} preguntas que incluye tu plan en este periodo. Si llegan a {límite} antes del {reinicio} (UTC), tu enlace y tu widget dejarán de responder y mostrarán «El chat no está disponible en este momento» hasta esa fecha. Ese día el conteo vuelve a cero y tu asistente responde de nuevo solo. [Ver el uso] Carlos, de Askit. *Recibes este correo porque tienes el plan Pro de Askit. Solo te escribimos al llegar al 80 % y al 100 % de las preguntas de cada periodo.*
  - **100 %,** subject «Tu asistente llegó a las {límite} preguntas de este periodo»:
    > Hola: Tus clientes ya le hicieron a tu asistente las {límite} preguntas que incluye tu plan en este periodo. Hasta el {reinicio} (UTC), tu enlace y tu widget muestran «El chat no está disponible en este momento», sin tu canal de contacto. Ese día el conteo vuelve a cero y tu asistente responde de nuevo solo. Mientras tanto tu panel sigue abierto: puedes revisar tus conversaciones, mejorar tus documentos y usar Probar mi bot. [Ver el uso] Carlos, de Askit. *(the same footer)*
  - **A plan canceled for its period's end:** «…hasta el {fecha}, cuando termina tu plan. Si quieres seguir, puedes mantenerlo en Facturación.»
- **Decided at 8.6a (v160):**
  - **8.6a splits in two** (the plan's fallback): `/usage` and `/usage/notice` (8.6a), then `/overview` (8.6a2).
  - **The period's kind and whether it renews** come from billing's `AccountAccess` (`period_kind`, `ends_with_its_period`), the one helper that decides access.
  - **The days are counted in Python** from each customer question's time (at most the period's limit), in the owner's zone: exact in any zone, half-hour ones included, and never relying on Postgres's own zone names.
  - **`/usage/notice` takes no time zone:** its period is two instants, which the web formats.
- **Decided at 8.6b (v162):**
  - **A warning is claimed only once its owner has a stored email.** Without one, nothing is claimed and the log says `reason=no_email`, so a later question sends it once the owner opens the dashboard.
  - **The 80 % never goes after the 100 %,** even when a question given back brings the count under the limit again.
  - **A plan canceled for its period's end** gets the approved variant as whole sentences:
    - 80 %: «…y mostrarán «El chat no está disponible en este momento» hasta esa fecha, cuando termina tu plan. Si quieres seguir, puedes mantenerlo en Facturación.»
    - 100 %: «Hasta el {fecha} (UTC), cuando termina tu plan, tu enlace y tu widget muestran «El chat no está disponible en este momento», sin tu canal de contacto. Si quieres seguir, puedes mantenerlo en Facturación.»
  - **Numbers and dates** read as the web shows them: 2000 in Spanish and 2,000 in English; «1 de diciembre» and "December 1", in UTC.
- **Data:** migration 0014.
  - It adds the index `ix_messages_business_id_created_at` on `messages (business_id, created_at)`.
  - It adds `limit_80_notified_at` and `limit_100_notified_at` on `monthly_question_counts`.
  - No new table, grant or policy.
  - A conditional UPDATE claims each marker once per period, so an email goes at most once. If the send fails, the dashboard notice remains.
- **Release:**
  - **Railway:** `RESEND_API_KEY=re_…` (secret), a new production key with sending access for `askit.site` only. Without it the API still starts, but it logs `email_disabled reason=no_key` and skips every warning, so the key is set before the merge. `EMAIL_FROM` stays unset: its default, `Askit <hola@askit.site>`, is the sender.
  - **The migration:** 0014. No owner-role script.
  - **Platforms:**
    - delete Resend's old key `askit-prod-launch`;
    - add a report address to the `_dmarc` record (`rua=mailto:dmarc@askit.site`, through ImprovMX), a Phase 7 follow-up.
  - **Legal:** nothing, if 8.4's policies already name the warnings as a use of the stored email (8.4 writes them so). Otherwise the texts change here, Spanish first.
  - **Gates before the merge:**
    - 2i and the emails' text approved;
    - the new key set;
    - a development run with `MONTHLY_QUESTION_LIMIT=5`: one email per level in the account's language, the amber notice and then the red one, "Chat isn't available right now" at the limit, and nothing sent after it. A limited account reaches Billing without the bell.
  - Claude says 8.6 is ready to merge into `main` and deploy.
  - **After the deploy:** no `email_disabled` in the startup log; the checks of "Done when"; with Carlos's OK, a test send of both emails, in both languages, to his inbox.
- **Builds for later / relies on:**
  - **8.2:** the monthly counter and its reserve, which now also return the markers.
  - **8.4:** `AccountAccess.period`, the stored email and locale, and the access state.
  - **Each figure** comes from its own feature's service: Test my bot's count, Assistant, the widget settings, and Uncovered questions' summary.
  - **8.7** reuses `core/time_zones.py`. Until then, the dashboard's days follow the `askit_tz` cookie.
- **Commits:**
  - 8.6a `feat(usage)`, and 8.6a2 `feat(usage)` if the fallback applies;
  - 8.6b `refactor(email)`, then `feat(email)`;
  - 8.6c `refactor(design-system)`;
  - 8.6d and 8.6e `feat(web)`.
  - Each one with the plan's update.
- **Needs from Carlos:**
  - approving 2i and the emails' text;
  - a new Resend production key, and deleting the old one;
  - the DMARC address in Hostinger;
  - the OK for the production test send.

**Done when:** on askit.site, with Carlos's comp account:
- signing in and the logo land on Overview, which shows the period's customer KPIs, the bars, the checklist, "Not covered yet" and the latest questions, each one opening its conversation;
- Usage shows "X of 2,000" equal to the counter, the space used as Documents shows it, Test my bot today, the curve, the breakdowns, and test and demo questions apart;
- a question on his link adds one to both pages, and a Test my bot question moves only its own meter;
- both pages and the bell work in EN and ES, light and dark, at 390, 834 and 1440 px;
- the test send reached his inbox in both languages.

The 80% and 100% path is checked in development with a limit of 5, so production's quota isn't spent.

#### 8.7 — Account ✅ (in production since 2026-11-29)

**Branch:** `feat/8.7-account` · **Design:** 2j · **Migration:** 0015 · **ADR:** 0011 account deletion (what is deleted where, in which order, and what survives for tax)

**Goal:** every dashboard account gets Account. That covers comp, paying, and limited accounts while their data is kept. Account holds:
- Clerk's profile;
- the dashboard's language, time zone and appearance, saved on the account's `accounts` row and applied without a reload (rules 11);
- a ZIP of all its data;
- the deletion of the account from Neon, R2, Polar and Clerk (Ley 1581).

Phase 8's close follows this release.

**Design 2j (approved before any code; approved on 2026-11-28, the brief and Claude's four recommendations, v168):**
- **Cards:**
  - Profile, Language and time zone, Appearance, Notifications, and Your data;
  - Delete, in a danger card: a 3 px red left border with text (rules 13).
  - Language is the dashboard's only ES / EN switcher.
  - The time zone offers "Automatic" first, then the zones by region.
- **Delete:**
  - what goes and what stays;
  - the warning for a live subscription;
  - Clerk's reverification;
  - a typed word (DELETE / ELIMINAR);
  - its failure state, and "Account deleted";
  - `ConfirmDialog`'s new props, on the design-system board.
- **States:** loading, error, toast, busy, rate-limited, the limited dashboard and a demo business. Also the export's README and CSV headers, in both languages.

| Sub-phase | What it delivers |
|---|---|
| **8.7a** ✅ | API: migration 0015. `GET /account` and `PUT /account/preferences`, for accounts that have or had the dashboard (comp, or with a subscription, limited included); a demo-only account gets 403 `DASHBOARD_NOT_AVAILABLE` and no row. 8.6's `core/time_zones.py` checks the zones. `ensure_for_owner`, and the account sync in `GET /billing/status`, refuse a tombstoned user (403 `ACCOUNT_DELETED`). Tested as `askit_app`: a delete bound to the business cascades, and any other delete removes nothing |
| **8.7b** ✅ | Web: the Account page with Profile (Clerk's), Language and Time zone. The account's language rules the dashboard: a link in the other language redirects before the page draws. An explicit zone replaces the cookie on dashboard pages (`getOwnerTimeZone`), but not on the demo's. Account opens in the limited dashboard too, next to Billing. The web README names `requireSignedIn`, not `requireOwner`. Near the cap (~580 lines); fallback: the limited dashboard's change apart |
| **8.7c** ✅ | Web: Appearance. The theme (light, dark, system) and the card shadow (none, typical, optimized) go on the dashboard's root as `data-theme` and `data-card-shadow`. A change applies at once, and reverts with a toast if the save fails. The landing, the demo and sign-in stay light. Notifications is a text card |
| **8.7d** ✅ | API + web: `GET /account/export`, 5 an hour per account. A ZIP with the originals, the passages without vectors, the business's settings, conversations and uncovered questions as CSV (formula cells neutralized), and the account with its subscription and demo counts. Each table is read through its own service. The ZIP builder of 8.4's `export_business.py` moves into the service, and the script then calls it. The browser fetches the ZIP from the API directly, like uploads (rules 3) |
| **8.7e1** ✅ | API: `DELETE /account`. It needs a first factor at most 10 minutes old (`fva`; else 403 `REVERIFICATION_REQUIRED`). First, Polar's customer is deleted with `anonymize=true`, which cancels the subscription. Then 8.4's deletion core runs in its order: the R2 prefix under the storage lock, then the rows, the account's rows, the tombstone and the retired address, in one commit. A retry finishes a partial run. ADR 0011 |
| **8.7e2** ✅ | Web: the delete flow. `ConfirmDialog` gains details and a typed confirmation. The server action runs inside Clerk's reverification, calls `DELETE /account`, then deletes the Clerk user. If that last step fails, a retry repeats both, while the tombstone keeps the account empty. The deleted state signs out |
| **8.7f** ✅ | Legal: the privacy policy, the data policy and the terms cover the preferences, self-service export and deletion, `askit_tz` in the dashboard, and what stays for a while: Polar's orders, Neon's recovery window, Resend's logs, the tombstone and the retired address. `DATA_POLICY_VERSION` (`core/legal.py`) and the web's dates move to the merge day; no re-acceptance |

- **Decided (2026-11-13):**
  - **The theme switcher** goes in Account → Appearance, for the dashboard only.
  - **Notifications is a text card,** with no toggle: the 100% email says the chat stopped, so it shouldn't be easy to turn off.
  - **Deleting the account cancels the subscription at once** and anonymizes the Polar customer, so nothing is charged again.
  - **Self-service deletion is only for dashboard accounts.** A demo-only account keeps the email procedure.
  - **Clerk's account screens in «tú»** stay outside Phase 8.
- **Decided in design 2j (2026-11-28, v168; Carlos approved Claude's four recommendations):**
  - **Profile:** a card with Clerk's photo, name and email, and "Edit profile", which opens Clerk's profile in a modal (`openUserProfile`) dressed in Askit's tokens. Not `<UserProfile />` inside the page, which brings its own navigation.
  - **Time zone:** a native `Select` grouped by region, with "Automatic · America/Bogota (detected)" first. No new combobox component.
  - **Appearance:** two `SegmentedControl`s, the theme (light, dark, system) and the card shadow (none, typical, optimized), applied at once. No separate preview: the page itself changes.
  - **Deleting with a recent payment:** the dialog says deleting cancels the plan at once and doesn't refund the current period. Within 5 business days of the first payment (10.3), it says to ask for the refund before deleting, with a link to Refunds.
  - **Proposed in the brief and approved with it:**
    - Language is the dashboard's only ES / EN switcher. It rules the dashboard and the emails (`accounts.locale`), and a link in the other language redirects before the page draws.
    - Notifications is a text card: only the 80 % and 100 % warnings of each period, and why they can't be turned off.
    - A limited account sees all of Account next to Billing, so it can export or delete.
    - A changed setting applies at once; if saving it fails, it goes back and an error toast says so.
    - **The delete flow:**
      - the dialog says what goes and what stays a while: Polar's orders, Neon's recovery window, Resend's logs, the tombstone and the retired address;
      - DELETE / ELIMINAR typed to enable the button;
      - Clerk's reverification when the sign-in is over 10 minutes old;
      - busy, a failure with a retry (what's deleted stays deleted, and the rest completes), then "Account deleted", the sign-out and the landing.
    - `ConfirmDialog`'s new props (details and a typed confirmation) go on the design-system board.
  - **The export's README and CSV headers,** in both languages: Claude drafts them for Carlos's review with 8.7d.
- **Decided at 8.7a (v169):**
  - **A new `account/` package** (router, service, schemas, dependencies). The settings live on billing's `accounts` row, so the package reads and keeps them through `BillingService` (rules 16).
  - **`GET /account`** returns the defaults without writing while the account saved nothing: no language yet, no zone (automatic), light, no shadow.
  - **`PUT /account/preferences`** takes the four settings whole, as the page sends them on each change. A comp account whose session carries no email may have no row yet, so it gets one.
  - **Who gets in** (`get_account_owner`): comp, or an open or limited subscription. A payment on its way gets `SUBSCRIPTION_PENDING`; anyone else, `DASHBOARD_NOT_AVAILABLE`.
  - **The tombstone stops Account too,** checked first: without it, saving a setting would write a row for a deleted account. The plan named only `ensure_for_owner` and `GET /billing/status`.
  - **Account's language is kept:** `GET /billing/status` only fills it while it's empty (8.4b), so the warnings (8.6b) follow Account.
  - **Two refinements to 0015's plan:**
    - Writing the tombstone and the retired address are upserts that a rerun repeats, so `askit_app` also gets UPDATE of their one timestamp (`deleted_at`, `retired_at`). It still deletes neither.
    - `businesses`' DELETE policy also leaves out a demo business: the demo binds La Terraza on every question, so a bound session must never be able to delete it. A demo only loses its mark as the owner role.
- **Decided at 8.7b (v170):**
  - **How a page in the other language moves:**
    - on a dashboard page's load (GET or HEAD), `src/proxy.ts` hands the layout the page's path and query in a request header (`x-askit-page-path`), since only the request knows them. Never on a server action, whose body stays with its own request;
    - the layout reads `GET /account` beside the plan. When the account's language isn't the page's, it sends the page to the same page and query in it (`hrefForLocale`), as it already does for access, before the page draws;
    - without the header, or with a language still empty, the page stays as it is.
  - **`getOwnerTimeZone`** lives in `features/account`. The dashboard's nine readers of dates use it: Overview, Usage, Conversations, Uncovered questions, Test my bot and Billing's four parts. The demo keeps the browser's zone (`getTimeZone`).
  - **The zones:**
    - Intl's list, on the server, grouped by IANA's regions (their names translated), each zone with its offset now: «Bogota (GMT-5)»;
    - the saved zone is always among them;
    - "Automatic" names the zone the browser told (`askit_tz`): «Automática · America/Bogota (detectada)».
  - **Saving:**
    - one server action with Zod sends the four settings whole;
    - a new language moves the page to it; a new zone shows "Change saved." and reaches each page as it opens;
    - a failure goes back and shows an error toast;
    - one change at a time.
  - **Profile:** Clerk's `useUser` in the browser, so a change made in Clerk's modal shows at once. The photo comes straight from Clerk's image service (`next/image`, unoptimized), and "Edit profile" opens `openUserProfile` with the provider's appearance.
  - **The web README** names `requireSignedIn`, and says how the language and the zone reach the dashboard.
- **Decided at 8.7c (v171):**
  - **The dashboard's root** is `DashboardAppearance`, a client component around the shell in the panel's layout:
    - it carries `data-theme` and `data-card-shadow` from `GET /account`, or light and no shadow if they can't be read;
    - it paints its own canvas and text color, since the body's resolve in light.
  - **`<html>` wears the theme too** while the dashboard is open, set by an effect: Clerk draws its menu and its screens under `<body>`, outside the root. Leaving the dashboard, to another part or back, takes it off, so the landing, the demo and sign-in stay light. The dashboard's own dialogs are native `<dialog>`s inside the root.
  - **One hook keeps Account's settings** (`use-account-preferences`), shared by both cards:
    - a change in one card never undoes another's, since the API takes the four whole;
    - the theme and the shadow show on the whole dashboard before saving, and go back if saving fails;
    - one toast for both cards.
  - **`SegmentedSetting`** holds a setting's name, control and note: the language, the theme and the shadow.
- **Decided at 8.7d (v172):**
  - **The export's texts, approved by Carlos on 2026-11-29** (Claude's four recommendations and the drafts):
    - the files and their columns are named in the person's language (`cuenta.csv`, `account.csv`), with columns a person reads («Zona horaria»);
    - the values stay as Askit keeps them (`link`, `ready`, `off_topic`), and the README explains the codes; yes and no in the language;
    - left out: the vectors, the tokens, the costs and the internal counters;
    - the README and every header, ES and EN, live in `account/export_texts.py`; the ZIP is `askit-datos-AAAA-MM-DD.zip` or `askit-data-YYYY-MM-DD.zip`.
  - **What's in it, beyond 8.4d2's:** the account's settings (zone, theme, shadow), each question's language and result, and the uncovered questions with their group's list and state.
  - **Each table through its own service:**
    - billing's `account_record`, the demo's `daily_counts`, `BusinessService.find_for_owner` (never creates), `AssistantService.settings`, `WidgetService.get` and `logo`, `DocumentsService.list`, `passages` and `original`, `ConversationsService.all_messages` and `UncoveredService.all_questions`;
    - the business is bound first, so Row-Level Security shows only its rows, and the ZIP is compressed in a worker thread.
  - **The builder moves** from `businesses/export.py` to `account/export.py`, pure, and `scripts/export_business.py` calls the same export with `--locale`.
  - **The limit:** 5 an hour per account, in the API's memory like the other limiters; past it, `RATE_LIMITED` with the seconds to wait, and the card says until when in the account's zone.
  - **The download:** the browser asks the API with the owner's session (`lib/api/download.ts`), like an upload. The API exposes `Content-Disposition` to the browser, which saves the ZIP under that name. The file's address in memory is freed a minute later: freed at once, Chrome dropped the download halfway (found in the check).
  - **The size:** about 600 lines of code and 290 of approved copy, at the cap like 8.4g's copy. It's given as two commits, the API first, rather than two sub-phases, since the card needs the endpoint.
- **Decided at 8.7e1 (v173; ADR 0011):**
  - **The order:**
    1. Polar's customer, deleted by its external id with `anonymize=true`, which cancels the plan at once. A 404 (never bought) counts as done. Polar failing stops it before anything of Askit's goes.
    2. 8.4's deletion core with the account. It now binds the business itself, so `askit_app` deletes as migration 0015 allows, and the owner-role script runs it unchanged.
    3. The web deletes the Clerk user last (8.7e2).
  - **The recent first factor:** the API reads the token's `fva` (`first_factor_age_minutes`). At most 10 minutes; older, `-1` or missing is 403 `REVERIFICATION_REQUIRED`.
  - **Who may delete** (`get_leaving_owner`): Account's accounts, and one already deleted, so a retry finishes a partial run. A demo business's owner gets 409 `DEMO_BUSINESS_OWNER`, before Polar.
  - **Without Polar's settings** (development without them), the Polar step is skipped and logged.
  - **The Clerk gate:**
    - development's session tokens are v2 and carry `fva` (checked 2026-11-29); production's are checked before the merge;
    - the sandbox token may delete customers (a made-up id answered 404, not 403).
- **Decided at 8.7e2 (v174):**
  - **The server action** (`delete-account.action.ts`):
    - it runs inside Clerk's reverification: without a first factor from the last 10 minutes (`has({ reverification })`), or when the API asks for one, it answers Clerk's hint, and `useReverification` opens Clerk's screen and calls it again;
    - it calls `DELETE /account`, then deletes the Clerk user with `CLERK_SECRET_KEY`;
    - a failure in either is a retry, which runs both again.
  - **Our dialog closes before the action runs.** It's a native modal `<dialog>`, which makes the rest of the page inert, so Clerk's reverification has to open over the page. The card then shows the progress and the result.
  - **`ConfirmDialog` gains two props:** `details`, under the description, and `confirmWord`, which keeps the confirm button off until the word is typed in any case (ELIMINAR, DELETE). The word's field takes the focus when the dialog opens, even when a link in the details comes first (v175).
  - **The plan's note:** for a plan that charges or could charge (active, canceled for its end, or a failed renewal), the dialog says it's canceled at once and the current period isn't refunded. It also says that a first payment under 5 business days old gets its refund asked for before deleting, with a link to Refunds. The person knows when they paid, so the note is shown whole instead of computing business days.
  - **Once deleted,** the card says so, the browser's session is signed out and the landing opens; if Clerk refuses the sign-out, the landing opens anyway.
- **Decided at 8.7f (v177; texts approved by Carlos on 2026-11-29, with Claude's five recommendations):**
  - **Five documents, not three:**
    - besides the terms and both policies, Refunds says deleting the account cancels the plan at once, and to ask for the first payment's refund before (the delete dialog links there);
    - the processing agreement offers the copy from Account and says what deleting removes;
    - Billing's card for an ended plan points to Account for the copy, not to the email.
  - **What stays a while, each with its figure:**
    - Polar's orders: Polar hashes the email and the name and clears the billing address; a buyer with a tax ID keeps the name;
    - the database's history, 6 hours (Neon's free plan, with no snapshots; `DEPLOYMENT.md` says raising it changes the texts);
    - Resend's copy of the emails, 30 days (its retention on every plan);
    - the tombstone, 30 days, and the retired address, 12 months.
  - **The profile photo:** production's Clerk has no name fields, so a photo is all that Account's "Edit profile" can add; both policies name it.
  - **`askit_tz`:** dashboard pages read it while Account's zone is "Automatic".
  - **The date:** 2026-11-30, the planned merge day. If the merge falls on another day, all five documents and `DATA_POLICY_VERSION` move to it, the API first. No re-acceptance: the purposes don't change.
- **Data (0015):**
  - `accounts` gains `time_zone` (NULL is Automatic), `card_shadow` (default `none`) and `theme` (default `light`).
  - `businesses`, under RLS since 0011, gains only a DELETE policy for the bound business.
  - `askit_app` gets DELETE on `businesses`, `accounts`, `subscriptions` and `demo_question_counts`, and INSERT on 8.4's tombstone and retired addresses, each reached only through its own service.
  - No new table.
- **Release:**
  - **Variables:** none new. `CLERK_SECRET_KEY` (Vercel) now also deletes the Clerk user, and `POLAR_ACCESS_TOKEN` has had `customers:write` since 8.4.
  - **The migration:** 0015. No script.
  - **Clerk, both instances:** self-deletion still off, and `fva` in the session tokens.
  - **Legal dates:** 2026-11-29, the merge day (moved from 8.7f's 2026-11-30, the API first, v178).
  - **Before the merge:**
    - 2j and 8.7f's texts approved, Spanish first (done: 2j on 2026-11-28, 8.7f's on 2026-11-29);
    - a throwaway production account for the deletion check: added to `DASHBOARD_OWNER_IDS`, with a synthetic document and a `/c` address, and taken off the list afterwards (ready on 2026-11-29, v178).
  - Claude says 8.7 is ready to merge into `main` and deploy.
  - **After the deploy, read-only:** the `/account` endpoints in `openapi.json`, then "Done when", with Carlos deleting the throwaway account.
  - Then Phase 8's close.
- **Relies on:**
  - **8.4:**
    - the deletion core, `FileStorage.delete_prefix`, the tombstone and its purge;
    - the webhook guard and retired addresses;
    - `accounts.locale` set once, and the limited state;
    - `core/legal.py` and `customers:write`.
  - **8.3:** RLS on `businesses`.
  - **8.6:** `core/time_zones.py`. Its emails follow the language Account sets.
  - **8.1–8.6:** their dashboard times move to `getOwnerTimeZone`, and the export reads their tables through their services.
- **Commits:**
  - 8.7a `feat(account)`;
  - 8.7b and 8.7c `feat(web)`;
  - 8.7d `feat(account)`;
  - 8.7e1 `feat(account)`, with ADR 0011;
  - 8.7e2 `feat(web)`;
  - 8.7f `chore(api)` (the policy's version), then `feat(legal)`.
  - Each one with the plan's update.
- **Needs from Carlos:**
  - approving 2j and 8.7f's texts (done);
  - asking the lawyer whether a minimal record of what a deleted account accepted must be kept;
  - the Clerk and Polar checks;
  - a throwaway production account;
  - the OK for the production checks.

**Done when:** on askit.site, in both languages, light and dark, at 390, 834 and 1440 px:
- **Account:**
  - Account opens, and Profile opens Clerk's.
  - Choosing Español moves the dashboard to `/es`, and an `/en` link lands in Spanish with no English frame first.
  - An explicit zone moves the dashboard's times, Automatic brings back the browser's, and the demo keeps the browser's.
  - The theme and the shadow apply without a reload and follow the account to another browser; the landing, the demo and sign-in stay light.
- **Export:** the ZIP holds the originals byte for byte, the passages, the CSVs, the business and the account. A 6th export within the hour gets a translated refusal.
- **Deletion:**
  - the throwaway account is deleted after reverification and the typed word;
  - nothing of it is left in Neon, R2 or Clerk;
  - its address answers 404, and nothing recreates it;
  - La Terraza's admin sees Delete disabled.
- **The rest:** the legal pages show the new texts and date, and Sentry has no new errors.

The limited dashboard and Polar's side are checked once billing opens, or in Polar's sandbox.

**Needs from Carlos, by when:**
- **Before 8.1's merge:** Railway on a paid plan (the trial ends around 2026-12-04).
- **During 8.1:** apply for Polar's seller account, and open a sandbox organization for 8.4.
- **Before any link or widget stays on for visitors (8.2).** Carlos's own checks after each deploy are the exception: he is the only one asking. The gates:
  - approve the visitors' texts, Spanish first;
  - DeepSeek's written answer that it doesn't train on API inputs.
- **Before 8.4's merge:**
  - Polar's production setup: the product, the portal, the webhook and the codes;
  - the email claim and Clerk's self-deletion turned off, in both Clerk instances;
  - a third Clerk account, as the tester;
  - the Pro legal texts approved, with the operator's NIT, address and phone.
- **Before billing opens (8.4)** (opened on 2026-11-26 without the lawyer's review or Vercel Pro, by Carlos's decision):
  - Polar's approval;
  - a lawyer's review of the legal texts;
  - Vercel Pro;
  - ask Polar whether it charges Colombian IVA;
  - a production purchase with a 100% discount code, never a real card;
  - `fix/conversations-paging` released.
- **For 8.6:** a production Resend key, a DMARC report address, and approving the two emails' texts.
- **Every delivery:**
  - approve its design;
  - set its variables before the merge;
  - merge it.

**Outside Phase 8:**
- **Conversations paging** (the list shows the latest 50): `fix/conversations-paging`, a small fix built right after 8.4's close and before 8.5's kick-off, so it never collides with 8.5's changes to Conversations. Billing doesn't open without it. *(Done 2026-11-27, v144: pages of 50 in the URL.)*
- **If the lawyer requires an express act,** the "Accept and chat" button is built in whichever delivery is current, before billing opens. **If DeepSeek or the lawyer says no,** the model change is its own small phase, with an eval run, new costs in 10.3 and rules 17. Neither is planned until it's needed.
- **Deleting old visitor questions:** one owner-role script deletes link, widget and demo questions older than 12 months. It's due by 2027-10-01; the demo's first questions turn 12 months old on 2027-11-12.
- **Polar's API version** 2026-10 is deprecated in January 2027 and removed in April 2027: move to the next version by 2027-03-31.
- **Playwright** for the four critical flows of rules 18: not set up since Phase 4. To decide after Phase 8: add it, or reword the rule.
- **Clerk's account-menu screens in «tú»,** and the retail demo business (Phase 9).

**Done when:**
- A new user signs up on askit.site and pays for Pro, with billing open.
- They set up their assistant, upload their documents, and share their bot with a link and with the widget on their site.
- Their customers' questions count toward the 2,000, and the owner sees them in Conversations, Uncovered questions and Usage.
- The owner can export or delete their account.

Checked end to end in production at Phase 8's close, after 8.7: passed on 2026-11-29 (v180).

### Phase 9 — More demo businesses ✅ (closed in production on 2026-11-30)

**Goal:** two more fictional businesses in the public demo, next to La Terraza, on the same engine and with no change to how the API answers: *Bolt & Byte*, an online store whose documents are in English, and *Logística Express*, a courier whose documents are in Spanish. Their documents bring the three formats the demo hasn't shown (XLSX, PDF and PPTX), and each business gets its own evaluation set. A question to one never gets another's answer. (The outline's video was dropped, v188.)

**Expanded on 2026-11-29 (v181), approved by Carlos the same day**, with Claude's recommendations below and the store's name, *Bolt & Byte*.

**Found while planning, in the code:**
- **The API already serves several demo businesses.** `GET /demo` lists every business with a `demo_slug`, a question finds its business by that slug, and the spam guard keeps each business apart. The 10 questions a day are per account, shared by every demo business.
- **A demo business is a regular business of its own Clerk account** (`owner_user_id` is unique), on `DASHBOARD_OWNER_IDS`, with its documents uploaded from its dashboard and its mark set by `scripts/set_demo_business.py` (v68).
- **The web holds each business's texts** (v74): its name, initials and kind, the greeting, what the card and the chat say about it, its four suggested questions and its documents, under `demo.businesses.<slug>`, plus its slug in `DEMO_BUSINESS_SLUGS`. A card shows only when the web has texts for a slug and the API marks it, so a business can be marked in production before the web knows it.
- **One color:** `demo-brand` is La Terraza's, on its avatar and on the landing's mockups (v76). `/demo` has La Terraza's card and a "More businesses soon" placeholder (design 2c).
- **"La Terraza" is written into texts outside the demo:** the landing's pricing and closing, the sign-up's intro and its "try first" link, Pro's "soon" note, the demo's Pro card, the help assistant's FAQ (`docs/help-assistant/`) and the terms' demo section ("today La Terraza, a restaurant").
- **The checkout's consent dates the terms with the data policy's date** (`DATA_POLICY_VERSION`), so changing the terms moves that date too, as in 8.7f.
- **The eval runs one business** (`EVAL_BUSINESS_ID`), and rules 18 ask for "all 8 suggested questions of the demo", La Terraza's. Its facts drop thousands separators but keep decimals, so "49.99" wouldn't match "49,99" in a Spanish answer.
- **Logística Express** has one document (`tarifas.md`, 5 passages) in Carlos's own development business, for La Terraza's cross-business questions (v70).

**Decided (Claude's recommendations, approved):**
- **The businesses:** the online store, section 3's next candidate since v91, and Logística Express, already in development. Clínica Vida stays for later (section 3: higher risk).
- **The store's documents in English,** Logística Express's in Spanish. A visitor who asks in English then sees a whole answer in English, passage included, and the demo answers across languages both ways. The 0.18 threshold was calibrated on Spanish documents, so 9b measures it on English ones.
- **The store, *Bolt & Byte*:** electronics accessories (headphones, chargers, cables, smart plugs), fictional products with no real brands, and prices in whole US dollars, so the eval's facts don't depend on the decimal separator.
- **The formats the demo hasn't shown:**
  - Bolt & Byte: the catalog in XLSX, returns and warranty in PDF, shipping and payments in Markdown;
  - Logística Express: its rates in Markdown (today's file, extended), coverage in XLSX, how to send a package in PPTX, claims and returns in PDF;
  - with La Terraza's CSV, Markdown, Word and text files, the demo shows all seven formats.
- **Shared topics, different answers,** so the video can show the isolation:
  - opening hours, shipping, returns and payment methods appear in more than one business, each with its own facts;
  - La Terraza's undocumented topics (parking, bitcoin, deliveries, live music) stay out of its documents, and another business may document them;
  - "¿Hacen envíos a Leticia?" is then answered by Logística Express and refused by La Terraza.
- **The limit stays at 10 a day per account,** shared by the three, and the texts say so. One variable raises it if the demo's conversations show it falls short.
- **The terms' demo paragraph names no business,** so a future demo business doesn't change the terms again.
- **One branch,** `feat/9-demo-businesses`, which Carlos creates from `main`, with one pull request at the close, as in Phase 7.

**Split into sub-phases.** The documents come first, since the eval, the cards and the texts are written from them; the design comes once the cards' content exists.

| Sub-phase | What it delivers |
|---|---|
| **9a** ✅ | Data: the two businesses' synthetic documents in `eval/businesses/`, reviewed by Carlos; loaded in development under two new Clerk development accounts and marked as demo businesses on Neon `dev` |
| **9b** ✅ | Eval: a question set per new business, `run.py` per business, the first measurement of the three businesses, and rules 18 for every demo business |
| **2k** ✅ | Design: `/demo` with three businesses and the two new colors, approved as a brief with Claude's recommendations, like 2j |
| **9c** ✅ | Web: the two businesses in the demo, with their texts, slugs and colors, and `/demo` per 2k |
| **9d** ✅ | API + web + docs: the texts that name only La Terraza, the terms' demo paragraph with the legal date, and the help assistant's FAQ |
| **Close** ✅ | Production: the two accounts, their documents and marks, the help FAQ, the merge and the check (the video dropped) |

**9a, the documents:**
- **Synthetic, in `eval/businesses/<slug>/documents/`:** the demo and the eval use the same files (v68).
  - **Bolt & Byte** (English): `catalog.xlsx` (about 20 products with category, price, warranty and what's in the box), `returns-and-warranty.pdf` (two or three pages) and `shipping-and-payments.md`.
  - **Logística Express** (Spanish): `tarifas.md` (today's, plus remote destinations such as Leticia and San Andrés), `cobertura.xlsx`, `como-enviar.pptx` (slides with notes) and `reclamos-y-devoluciones.pdf`.
- **Each one leaves something out on purpose,** for the undocumented questions: Bolt & Byte has no stock levels or order tracking; Logística Express tracks no packages and ships nothing abroad.
- **As in 7a:**
  - emails on the reserved `.example` domain, and no phone numbers;
  - "Askit" as the author in every file's metadata;
  - the XLSX, PDF and PPTX are written once by a throwaway script outside the repo: a PDF writer isn't a project dependency.
- **In development:**
  - two Clerk development accounts, `bolt-and-byte+clerk_test@example.com` and `logistica-express+clerk_test@example.com` (code `424242`), in `DASHBOARD_OWNER_IDS` of `apps/api/.env`;
  - in each one's dashboard: the business's name in Assistant, then its documents, each one "Ready" with the passages its extractor predicts;
  - marked `bolt-and-byte` and `logistica-express` on Neon `dev`;
  - `tarifas.md` leaves Carlos's own business: Logística Express now has its own.
- **Docs:** `eval/README.md`, and `DEPLOYMENT.md`'s demo section with the three businesses and each branch's accounts.

**9b, the eval:**
- **A set per new business** (`questions.toml`), half in Spanish and half in English, about 24 questions:
  - its four suggested questions in both languages, which the demo will show;
  - easy, undocumented and off-topic questions;
  - questions that try to reach the other two businesses, a prompt injection among them;
  - no follow-ups: each question is answered on its own (Phase 5).

  Carlos reviews them before the measurement.
- **`run.py`** takes the business from the set's folder and its id from `eval/.env`, one id per business. The other scripts already read the set from the run.
- **The measurement,** on Neon `dev`:
  - two runs of each new set, for the noise seen in v72;
  - La Terraza's set once more: its cross-business questions now reach two real demo businesses, and it must keep its baseline minus one (34 of 36).
- **The threshold:** `threshold.py` over the new runs. If a right answer from the English documents falls below 0.18, the choice goes to Carlos before 9c: a new threshold re-runs all three sets.
- **Rules 18 and D14:** each demo business's set passes its own baseline minus one, and every demo business's suggested questions pass. The baseline line lists the three.

**2k, the design** (approved on 2026-11-30, v184: the brief, a preview page and Claude's four recommendations):
- **From 1280 px** (`xl`, a breakpoint token added to the system's `sm` and `lg`): the three cards side by side and of equal height, each with its chat button at its foot, so the three line up. Each card stacks its avatar, name and kind, what it is, its documents, three suggested questions and the button.
- **Below 1280 px:** one card per row, as in 2c: the documents and the questions side by side inside the card where they fit (tablet), stacked on mobile. On mobile the page is three of 2c's cards, with no compact card.
- **No placeholder card.** The Pro card, the heading with the account's questions for today, and the footnote stay.
- **Colors,** one token per business instead of `demo-brand`, the same in both themes, on the avatars (La Terraza's also on the landing's mockups):

  | Business | Color | White initials | On the dark card |
  |---|---|---|---|
  | La Terraza | `#b5502b`, today's | 5.06:1 | 3.44:1 |
  | Bolt & Byte | `#3563c9`, blue | 5.56:1 | 3.13:1 |
  | Logística Express | `#1d7a5f`, teal | 5.25:1 | 3.32:1 |

- **The order:** La Terraza, Bolt & Byte, Logística Express.
- **While the page loads,** a card's skeleton for each business the web knows. With fewer businesses marked than the web knows (in development, or in production before the marks), each card keeps its column's width.
- **The chat** keeps 2c's design, with its business's avatar color.

**9c, the web:**
- **Their texts** under `demo.businesses.<slug>`, in both languages. The suggested questions are the eval's, and the documents' note says they're in English (Bolt & Byte) or in Spanish. Carlos approves them, Spanish first, together with 9d's, before the code.
- **`DEMO_BUSINESS_SLUGS`** in the cards' order: La Terraza, Bolt & Byte, Logística Express.
- **One color token per business** (2k); the avatar takes its business's.
- **`/demo` per 2k,** without "More businesses soon" and its texts.
- **Checked in the browser** with the local API on Neon `dev`: a question to each new business, in both languages, light and dark, at 390, 834 and 1440 px.

**9d, the texts:**
- **The texts that name only La Terraza,** approved with 9c's: the landing's pricing and closing, the sign-up's intro and its "try first" link, Pro's "soon" note and the demo's Pro card. The landing's examples (the hero's sample, the comparison) keep La Terraza, since they show it.
- **The terms' demo paragraph,** with no business named. `DATA_POLICY_VERSION` moves in the API first, in its own commit, then the pages' dates, as in 8.7f.
- **The help assistant's FAQ,** both files: the demo's three businesses and the 10 a day they share.
- **This plan:** sections 3, 10.1 and 10.3 name the three businesses.

**The close:**
1. **Carlos** creates two Clerk production accounts with addresses of his own. Their ids go into `DASHBOARD_OWNER_IDS` in Railway (Carlos, or Claude with his OK), next to the two already there, and the API redeploys.
2. **In each account's dashboard,** signed in as it by Carlos: the business's name in Assistant, then 9a's documents, all "Ready" (Carlos, or Claude in his Chrome).
3. **The marks on Neon `main`** with `set_demo_business.py`, as the owner role (Carlos, or Claude with his OK). Until the merge, production's web doesn't know the new slugs, so visitors see nothing new.
4. **The help FAQ** replaces the old one in Askit's own business, with Carlos's OK.
5. **The pull request,** which Carlos merges once CI passes. Release notes: no migration and no new variable, only `DASHBOARD_OWNER_IDS`'s value; the legal date.
6. **Claude checks production, read-only:**
   - `/demo` shows the three businesses;
   - each one answers a suggested question in Spanish and in English, with its passage;
   - each one refuses a question about another's facts;
   - the legal pages show the new date;
   - both languages, light and dark, at 390, 834 and 1440 px, and Sentry clean.
7. **The close entry** goes in the plan.
8. ~~**The video**~~: dropped by Carlos on 2026-11-30 (v188).

**Commits,** one logical change each, each with the plan's update and the architecture diagram:
- 9a: `feat(eval)` (the documents);
- 9b: `feat(eval)` (the sets and `run.py`), `docs(eval)` (the measurement) and `docs(rules)` (rule 18);
- 9c: `feat(demo)`;
- 9d: `chore(api)` (the data policy's version), `feat(legal)` (the terms), `feat(web)` (the texts) and `docs(docs)` (the help FAQ).

**Needs from Carlos:**
- approving this expansion (done 2026-11-29), and 2k;
- the store's name (done: *Bolt & Byte*);
- reviewing 9a's documents and 9b's sets;
- approving the texts, Spanish first, the terms among them;
- the branch;
- two Clerk production accounts, and their ids in `DASHBOARD_OWNER_IDS`;
- an OK for each production step: the uploads, the marks, the help FAQ;
- the merge.

**Outside Phase 9:**
- **Clínica Vida,** or any other demo business: later, as data: an account, its documents and mark, its texts in the web and an eval set.
- **A higher daily limit** for the demo: not now.
- **Playwright** for rules 18's four flows: still to decide (Phase 8, "Outside Phase 8").
- **Unscheduled fixes:** Clerk's account-menu screens in «tú» (since v91), the landing's demo video (since Phase 7), and v180's follow-ups (saving an allowed site when it's added; the export's file names).

**Done when:**
- **On askit.site,** in both languages, light and dark, at 390, 834 and 1440 px: `/demo` shows La Terraza, Bolt & Byte and Logística Express. Each one answers its suggested questions with the passage behind them, and refuses a question about another's facts.
- **Measured:** each new business has its baseline in `eval/results/`, La Terraza's set keeps its threshold, every suggested question passes, and rules 18 name the three.

The video the outline asked for was dropped by Carlos on 2026-11-30 (v188). Checked in production on 2026-11-30 (v187).

### Phase 10 — Sign in with Google ✅ (closed in production on 2026-11-30)

**Goal:** "Continue with Google" / «Continuar con Google» on `/sign-in` and `/sign-up`, in development and in production (askit.site), with the email flow unchanged. A person signs up or signs in with a Google account in one step, and a person whose Google address already has an Askit account reaches that same account. Asked for by Carlos on 2026-11-30, after Phase 9, "Gmail for now": Google is the only provider. It changes the 2026-11-11 decision (7j) that kept Google off when sign-ups opened, on the condition 7j set: the policies name it first.

**Proposed on 2026-11-30 (v190), approved by Carlos the same day,** with Claude's recommendations below, on the branch `feat/10-google-sign-in`.

**Found while planning** (Clerk's MCP read-only, with dry runs; Clerk's and Google's docs; the code):
- **Development already offers Google,** with Clerk's shared credentials: the instance's default since 4e (`connection_oauth_google.enabled`, no client id). **Production has it off,** with no OAuth client of its own, and a dry run confirms Clerk refuses to turn it on without `client_id` and `client_secret`.
- **The web needs no new component or route.** Sign-in and sign-up are Clerk's `<SignIn />` and `<SignUp />` on catch-all routes, so Google's button, its return (`/sso-callback`) and the consent step (`/sign-up/continue`) are already served. The button's pill shape is in `APPEARANCE` (`socialButtonsBlockButton`) and its colors come from the `--clerk-*` tokens.
- **Clerk's Spanish** says «Continuar con Google» and «o», but leaves `oauth_access_denied` (the person cancels at Google) in English, and its consent step says «Por favor, acepta nuestros términos y políticas para continuar».
- **Production asks for the terms at sign-up** (`compliance.legal_consent`), development doesn't. With Google, Clerk asks for them when the person comes back from Google, before the account exists, so development can't show that step today (a dry run turning it on there is valid).
- **Both instances require a password at sign-up** (`auth_password.required`, 15 characters) and sign in by email with a code or a password. Clerk's docs don't say whether a Google sign-up is asked for a password.
- **The API doesn't change.** It trusts only Clerk's session token (rules 8), and `sub`, `sid`, `azp`, the `email` claim (the primary address: the Google one for a Google account) and `fva` are the same whatever the way in. The account, Polar's customer, the demo's count, comp and the tombstone hang on the Clerk id (ADR 0010, 0011), so a Google account is one more account, and a linked one keeps its id.
- **Linking:** Clerk links a Google sign-in to the user with the same verified address and signs it in, even one with a password. Every Askit account verified its address with a code (`verify_at_sign_up`), and Google returns verified addresses, so a person who signed up by email and then uses Google with the same address reaches the same account: its dashboard, subscription and business. A different address is a different account.
- **Reverification (ADR 0011):** Clerk reverifies with a password, an email code, a phone code, a passkey or enterprise SSO, never with Google, and "users without any of the above factors cannot reverify". A Google-only account has no password, so deleting it asks for a code sent to its address, which both instances allow (`email_code`). Clerk's docs don't say whether a Google sign-in starts `fva`'s first-factor clock: if it doesn't, a Google account is asked for the code every time it deletes itself.
- **The legal texts name email and password as the way in:** the terms (accounts), the privacy policy (what's collected, its use, providers, deletion) and the data policy (data, authorization, processors, requests, security). Google also asks an OAuth client's privacy policy to say how the app uses Google's data.
- **Google's side, in production:** a Google Cloud project with the Google Auth Platform (External, "In production"; only `openid`, `email` and `profile`, which need no app verification) and a Web application client with the redirect URI Clerk shows (expected `https://clerk.askit.site/v1/oauth_callback`). Its secret shows once. Until Google verifies the brand, its screen names the domain (`clerk.askit.site`) instead of «Askit»; brand verification needs `askit.site` verified in Google Search Console, and takes from minutes to 2–3 business days. Google deletes a client unused for six months.
- **Seen in passing, outside this phase:** production's Clerk reports `captcha_enabled: false` (instance config and `/v1/environment`), while `DEPLOYMENT.md` (close of Phase 7) and the data policy say Clerk checks sign-ups with Cloudflare.

**Decided (Claude's recommendations, approved):**
- **Clerk's prebuilt components, no custom flow:** only Clerk's settings and texts change; no new route, dependency or environment variable, and no API code.
- **Google proves who the person is, nothing else:** the scopes Clerk asks for (`openid`, `email`, `profile`), no Gmail, Drive or other Google API, and no Google token kept by Askit. **No Google One Tap:** it would load Google's script on the public pages, and the landing loads nothing from Clerk today (v189).
- **Automatic linking by verified address,** Clerk's default: nothing to build.
- **In production:** Google's account chooser every time (Clerk can't keep that setting with development's shared credentials), so a person with a work and a personal account picks one; subaddresses blocked, Clerk's default.
- **Development mirrors production's legal consent,** same URLs, so 10a sees the step production will show. Development's email sign-ups then show the box too, as production's do.
- **Deletion stays as ADR 0011:** a Google-only account confirms with a code to its address. If 10a finds Clerk can't reverify it, the phase stops for a decision before 10b.
- **In production, the texts first:** the merge puts them on askit.site, then Google is turned on.
- **ADR 0012** (proposed with this plan) records the decision.

**Split into sub-phases,** by their gates: the code is a few message keys and texts, far under 600 lines.

| Sub-phase | What it delivers |
|---|---|
| **10a** ✅ | Development: what Clerk does with a Google account, measured (password, name and photo, linking, the return to `/pro`, `fva` and the reverification); development's legal consent on; Clerk's texts for Google in both languages, approved by Carlos, Spanish first |
| **10b** ✅ | Legal: the terms, the privacy policy and the data policy name Google sign-in, Spanish first, approved before the code; `DATA_POLICY_VERSION` first, then the pages' dates; the help assistant's FAQ |
| **Close** ✅ | Production: Google Cloud's client and Clerk's credentials (Carlos), the merge, Google on, the check |

**10a, development:**
- **Measured first,** on the local web and API, with a Google account of Carlos's signed in to his Chrome (Claude drives, Carlos approves each sign-in and account):
  - a new account from `/es/sign-up` with Google, consent on: whether Clerk asks for a password; what it keeps (Account → Profile shows the name and photo); the session token's `email` and `fva`;
  - from `/es/sign-in` with no account: Clerk takes it to sign-up and it lands in `/demo`;
  - from `/pro`'s sign-up (`redirect_url`): the Pro intro holds on the consent step, and the new account comes back to `/pro`;
  - linking: a development account made by email, then Google with the same address, has the same Clerk id and the same dashboard;
  - `fva` right after a Google sign-in, read from the session token: whether Clerk counts Google as a first factor;
  - deletion: a Google-only development account with access (comp in the local `apps/api/.env`, with Carlos's OK) deletes itself more than 10 minutes after signing in, with the code Clerk sends to its address;
  - cancelling at Google: the message, in both languages.
- **Development's legal consent on,** with production's URLs: Claude through Clerk's MCP, after the dry run, with Carlos's OK.
- **Clerk's texts** in `auth.clerk` (`messages/*.json`), in Askit's voice and «tú»: `unstable__errors.oauth_access_denied`, and the consent step's title and subtitle (`signUp.legalConsent.continue`). Carlos approves them, Spanish first. A gap the measurement finds (say, the Pro intro lost on the consent step) is fixed here if it's small, or comes back to Carlos.
- **Checked:** both pages in both languages, light and dark, at 390, 834 and 1440 px; the email flow as before (sign-up with code and password, sign-in with code and with password).
- **Docs:** `DEPLOYMENT.md` (development's consent, what was measured), ADR 0012 accepted.

**10b, legal:**
- **The texts, Spanish first,** approved by Carlos before the code, from what 10a measured:
  - **terms:** an account is made with an email and a password, or with Google;
  - **privacy policy:** with Google, Clerk receives the name, the verified address, the photo and the Google account's id; Askit gets no Google password and no access to Gmail or any other Google data; they serve only to create the account and sign in, never sold or used for ads; Google (Google LLC, United States) answers for the Google account under its own policy; the person can remove Askit's access from their Google account; deleting the account in Askit deletes its Google link;
  - **data policy:** the same in Cuentas, Autorización (the box after Google), Encargados (Google as the person's own identity provider, not an Encargado, like Polar), Atención and Seguridad (the code to reverify, and the 10 minutes as 10a found them).
- **Dates:** `DATA_POLICY_VERSION` (API, its own commit, first), then `LEGAL_UPDATED_AT` of the three documents, on the merge day. No re-acceptance: the purposes don't change.
- **The help assistant's FAQ,** both files: an account with your email or with Google.

**The close:**
1. **Carlos, in Google Cloud,** any day before the merge (`DEPLOYMENT.md`, "Sign in with Google"): the project and the Google Auth Platform (branding with askit.site's home, privacy policy and terms; External; "In production"). **Done on 2026-11-30** by Claude in Carlos's Chrome, with his OK for Google Cloud's terms and the API Services User Data Policy: project `askit-516323` under Askit's own Google account, "In production", only `openid`, `email` and `profile`.
2. **The pull request,** which Carlos merges once CI passes. Release notes: no migration, no new variable; the legal date; Google turned on after the deploy.
3. **Google on in production, after the deploy** (Carlos): the Web client in Google Cloud with Clerk's redirect URI, then Clerk's dashboard: Google with custom credentials and the account chooser. Saving it there turns Google on. The secret goes from Google straight to Clerk: never through a chat, the repo or an app's variables. Claude then reads production's settings through Clerk's MCP (the secret shows redacted).
4. **Brand verification,** recommended, so Google's screen says «Askit»: `askit.site` in Google Search Console with a TXT record in Hostinger (Carlos), then "Verify branding".
5. **Claude checks production,** in Carlos's Chrome:
   - `/es/sign-in`, `/en/sign-in`, `/es/sign-up` and `/en/sign-up` show Google's button, light and dark, at 390, 834 and 1440 px;
   - a Google account of Carlos's with no Askit account signs up, accepts the terms, lands in `/demo` and asks a question;
   - Carlos's own account signs in with Google and reaches its dashboard, if he agrees to link it;
   - the email flow still signs in;
   - Clerk's logs have no `oauth_callback.failed`, and Sentry is clean.
6. **The close entry** goes in the plan.

**Commits,** one logical change each, each with the plan's update and, from 10a, the architecture diagram:
- this plan: `docs(docs)` (the phase, `DEPLOYMENT.md`'s steps and ADR 0012, proposed);
- 10a: `feat(web)` (Clerk's texts for Google) and `docs(docs)` (the measurement, `DEPLOYMENT.md`, ADR 0012 accepted);
- 10b: `chore(api)` (the data policy's version), `feat(legal)` (the three documents) and `docs(docs)` (the help FAQ);
- the close: `docs(docs)`.

**Needs from Carlos:**
- approving this plan, ADR 0012 and the recommendations (done 2026-11-30);
- a Google account of his for development's checks, and an OK for each account it creates, links or deletes;
- an OK to turn development's legal consent on;
- approving the texts, Spanish first: Clerk's (10a) and the legal ones (10b);
- Google Cloud: the project, the Google Auth Platform and the client, and the secret pasted in Clerk;
- Search Console and its TXT record, for brand verification;
- an OK for each production step; the merge.

**Outside Phase 10:**
- Other providers (Microsoft, Apple…): each is a Clerk connection, its own OAuth app and a line in the policies, as here.
- Google One Tap.
- Production's bot protection, seen in passing (above): checked in Clerk's dashboard, and `DEPLOYMENT.md` or the data policy corrected, in a change of its own.
- Clerk's account-menu screens in «tú» (since v91), where "Connected accounts" now shows Google.
- Seen in 10a (v191): React's development overlay on `PublicThemeScript`, and Account → Appearance's text about the public pages, both from v189.

**Done when:**
- **On askit.site and in development,** in both languages, light and dark, at 390, 834 and 1440 px: `/sign-in` and `/sign-up` show «Continuar con Google» / "Continue with Google" above the email form, and the email flow works as before.
- **A new Google account** signs up, accepts the terms and lands in the demo; a Google account with an existing account's address reaches that account.
- **A Google-only account deletes itself** in development, with the reverification 10a found.
- **The terms, the privacy policy and the data policy** name Google sign-in before it's on in production.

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

**Flow:** landing → sign-up (Clerk) → demo with *La Terraza*, *Bolt & Byte* and *Logística Express* → "Create your assistant" → payment (Polar, same account) → own dashboard.

| Item | Decision |
|---|---|
| Authentication | **Clerk** (login only) |
| Plans | **A single plan: Pro** |
| Billing | **Polar.sh** (Merchant of Record) |
| Free trial | **The demo** (*La Terraza*, *Bolt & Byte* and *Logística Express* since Phase 9), with Clerk sign-up to enter and **10 queries per day per user**, shared by the three. No trial: if they like it, they pay right away |
| Price and limits | **USD 19.99/month**. Limits in 10.3 |

**Why not Clerk Billing:** it only uses Stripe, and Stripe doesn't accept businesses in Colombia without setting up a company in the US or the UK. Also: USD only, doesn't handle taxes, isn't a MoR, doesn't support 3D Secure (those payments fail) and doesn't allow refunds. A MoR handles billing and taxes. Polar pays out to Colombia through Stripe Connect Express, to a bank account in pesos; there is no PayPal (checked 2026-11-13).

### 10.2 Services (complementary)

Virality isn't needed: one conversation with a company that has the problem is worth more than lots of likes.

| Service | What it includes |
|---|---|
| Proof of concept | Adapt the chatbot to a business's documents and check whether it resolves their frequent questions |
| Custom implementation | Configure sources, adapt the look and deploy a version for their customers |
| Maintenance and improvement | Add documents, review wrong answers, evaluate quality, control usage cost |

Prices are set after validating the scope with potential clients (they depend on query volume, integrations and privacy requirements). They aren't charged through Polar: its acceptable-use policy doesn't allow human services (checked 2026-11-13).


### 10.3 Pro plan: price, limits and protection

| Item | Decision |
|---|---|
| Price | **USD 19.99/month** |
| Documents | Unlimited, as long as the total doesn't exceed **10 MB** per account |
| Invalid formats | Rejected with a message that names the file and lists the accepted formats (PDF, TXT, MD, DOCX, PPTX, XLSX, CSV) |
| Customer questions | **2,000 per month** (calculation below), from the public link and the widget. Every question that gets a reply counts, refusals included. Spam-blocked and limit-blocked messages don't count, and one that fails on Askit's side gives its place back (decided 2026-11-13) |
| Test chat (Test my bot, the owner's) | Doesn't count toward the limit; cap of **10 questions per day** |
| Public demo (*La Terraza*, *Bolt & Byte*, *Logística Express*) | Not part of the Pro plan: it's the free trial. **10 queries per day per signed-up user** (Clerk), shared by the demo's businesses. It's a different limit from the test chat: that one is the owner testing their own bot; this one is any signed-up user trying the demo |
| When limits reset | Daily ones (10 demo queries, 10 test chat questions) at **00:00 UTC**, the same for everyone; the dashboard shows that time in the user's time zone. The monthly one (2,000) follows the subscription's **Polar billing cycle**, not the calendar month (decided 2026-11-03). Without a subscription (before 8.4, and Carlos's comp accounts afterwards), it follows the calendar month in UTC (decided 2026-11-13) |
| On reaching the limit | The chat is blocked until the next billing cycle. The visitor sees "Chat isn't available right now", without the contact channel. The owner gets an email and a dashboard notice at **80%** and **100%** |
| A renewal payment fails | The link and the widget keep answering for **7 days**, with a notice in the dashboard; then only Billing and Account stay open (decided 2026-11-13) |
| When the plan ends | The data is kept **30 days**: resubscribing restores it, and the owner can export it. Within the next 7 days the business's data is deleted with the original files: documents, conversations and originals in R2. The account and its subscription stay as billing records, so the customer can pay again and get a new dashboard (decided 2026-11-13) |
| Withdrawal | The first payment is refunded in full if asked within **5 business days** (decided 2026-11-13) |
| Price shown | USD 19.99 is the **final price, taxes included**, everywhere (decided 2026-11-13; ask Polar first whether it charges Colombian IVA) |
| Spam | **1 hour** block (see below) |

**Calculation of the 2,000 questions** (prices checked on 2026-10-21, and again on 2026-11-05):
- **LLM:** DeepSeek V4.1 Flash (`deepseek-flash`) costs USD 0.30 per million input tokens and USD 1.20 per million output tokens at peak hours (01:00–04:00 and 06:00–10:00 UTC, Monday to Friday); off-peak it's half. Input DeepSeek already holds in its cache costs USD 0.006 per million at peak. Measured in Phase 7 (`eval/results/`, 2026-11-11, top-k 8): an answer uses about 1,300 input tokens (the prompt and 8 passages) and 75 output tokens. It cost 85 micro-USD off-peak, with most of the input served from the cache; with no cache and at peak, about USD 0.00048. 2,000 questions ≈ **USD 1/month** in the worst case (the estimate before measuring was 4,000 input and 300 output tokens, USD 3.2). Questions rejected by the similarity threshold don't call the LLM, so they cost 0. `deepseek-v4-pro` cost 4.2 times as much with no gain in the evaluation.
- **Embeddings:** Voyage, within the free plan.
- **Polar:** the Starter plan charges 5% + USD 0.50, plus 1.5% if the card isn't from the US, i.e. ≈ USD 1.80 per charge. On top of that come the payout costs to Colombia (USD 2/month, plus 0.25% + USD 0.25 per payout and up to 1% currency conversion).
- **Result:** of USD 19.99, ≈ USD 18 remain; minus about 1 for the LLM, ≈ **USD 17 margin per customer** before fixed infrastructure (Railway, Neon, Vercel), which is shared across everyone. Revisited with the tokens measured in Phase 7 (2026-11-11); it was USD 15 with the first estimate.
- **To recompute in 8.4** (found 2026-11-13):
  - If Polar charges Colombia's 19% IVA inside the USD 19.99, about USD 15 is left before payouts and the LLM, not 18.
  - Polar also charges its fee on the total, taxes included.
  - Vercel Pro (USD 20/month), needed before charging customers, adds to the fixed costs. *(2026-11-26: billing opened on Hobby; Pro is put off.)*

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
- [x] Polar.sh account: applied for **right after Phase 3**, because it requires the published landing. *(2026-11-02; not applied yet, moved to 8.1 on 2026-11-13)*
- [x] Design system with **dark mode**; light stays the default; light / dark / system theme (see 1.5). *(2026-11-03)*
- [x] Only the **API** touches the database, including the waitlist; all emails go out from the API (see 7). *(2026-11-03)*
- [x] Original files in **Cloudflare R2** (private bucket), deleted with the document or the account (see 7 and Phase 4). *(2026-11-03)*
- [x] **Row-Level Security** in Postgres as a second barrier for per-business isolation (see 7). *(2026-11-03)*
- [x] Daily limits at 00:00 UTC; monthly limit follows the Polar billing cycle (see 10.3). *(2026-11-03)*
- [x] Clerk sign-in for the dashboard moves to **Phase 4**; the sign-up required for the demo stays in Phase 7. *(2026-11-04)*
- [x] **One business per Clerk account** in the MVP. *(2026-11-04)*
- [x] Embeddings with **1024 dimensions** (`voyage-4` default). *(2026-11-04)*
- [x] Phase 4 reaches `main` at its close; the dashboard is **invite-only** in Clerk until Phase 8. *(2026-11-04; replaced by the API's owner list on 2026-11-11, and by the subscription in 8.4)*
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
- [x] Phase 8 split into seven deliveries (8.1–8.7), each released to production before the next one starts; at the end of each, Claude says it's ready to merge into `main` and deploy. *(2026-11-13)*
- [x] Assistant: one business name, greeting and suggested questions in ES and EN, and a contact channel that is a kind and its value; no owner-written refusal, answer language or show-sources switch (5.6). *(2026-11-13)*
- [x] Public link with a readable address set once; widget by a random public key; with no allowed domains the widget shows nowhere; no Web Analytics on either (5.5). *(2026-11-13)*
- [x] The 2,000 count every question that gets a reply, refusals included; calendar month in UTC without a subscription (10.3). *(2026-11-13)*
- [x] Visitors' questions: new policy versions and a notice in the chat with 8.2; no link or widget is turned on until DeepSeek confirms in writing that it doesn't train on API inputs; a lawyer reviews the texts before billing opens. *(2026-11-13)*
- [x] Billing: 8.4 is merged with billing off and opened after Polar's approval; `DASHBOARD_OWNER_IDS` stays as the comp list; 7 days of grace after a failed renewal; data kept 30 days after the plan ends; first payment refundable within 5 business days; USD 19.99 with taxes included; Vercel Pro before charging; the owner's email from Clerk's session token (10.3). *(2026-11-13; on 2026-11-26 billing opened on Vercel Hobby and without the lawyer's review, by Carlos's decision)*
- [x] Uncovered questions: the demo's refusals feed La Terraza's list; "Answer it" makes one FAQ per answer (6.1). *(2026-11-13)*
- [x] Account: deleting it cancels the subscription at once; notifications as a text card; the theme switcher in Account, for the dashboard only (1.5). *(2026-11-13)*
- [ ] Renewal price of the askit.site domain: left for later.
- [x] **Sign in with Google** (Phase 10, ADR 0012), with Clerk's own components and Google's account chooser in production. It changes 7j's decision (2026-11-11) on the condition 7j set: the policies name Google first. *(2026-11-30)*
- [x] Where the user picks the light / dark / system theme: Account → Appearance, for the dashboard only; the landing, the demo and the widget don't offer it (1.5). *(2026-11-13)* Changed on 2026-11-30 (v189): the public pages have their own light / dark toggle, with the system's theme by default; the link and the widget stay light.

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

- **2026-11-13 (v91)** — Phase 8 expanded into seven deliveries, 8.1–8.7, in the order Carlos approved. Each is released to production before the next one starts.
  - **The rule** (Carlos's, also in CLAUDE.md's hand-over): at the end of each delivery, Claude says it's ready to merge into `main` and deploy.
  - **The order:**
    1. Assistant;
    2. the public link, with the spam block and the monthly limit;
    3. the widget and Widget & link;
    4. Polar billing;
    5. Uncovered questions;
    6. Usage and Overview, with the 80% / 100% notices;
    7. Account.
  - **Size:** each delivery has its design first (2d–2j; the old 2d is spread over 2d, 2e, 2f and 2j) and one migration (0009–0015). In all, 43 sub-phases and about 15,000 changed lines outside tests.
  - **How it was planned:**
    - a reading of the code and the plan;
    - research on Polar, embeddable widgets, and Colombian law (Ley 1581, Ley 1480);
    - a shared design;
    - each delivery designed, then reviewed twice (the rules and security; the scope and size), then revised;
    - a critique of coverage and consistency across deliveries.
  - **Decisions (Carlos, all as recommended):** in 5.5, 5.6, 6, 6.1, 10.3 and 11, and in each delivery.
  - **Found while planning:**
    - **Polar:**
      - its sandbox needs no approval, so only opening billing waits for it (the plan said the approval came before building the checkout);
      - payouts to Colombia go only through Stripe Connect Express, with no PayPal;
      - chatbots are a restricted category that may get a closer review;
      - its policy doesn't allow human services, so 10.2's services are charged outside it.
    - **Margin:** with 19% IVA inside the price, the margin per customer may drop to about USD 15.
    - **Vercel:** its Hobby plan doesn't allow commercial use.
    - **Uncovered questions** (6.1) was never built in Phase 6.
    - **Visitors:** the policies promise a new version before collecting customers' conversations. Link and widget visitors don't give the consent the demo's sign-up collects, and their questions go to DeepSeek, in China.
    - **Allowed domains:** rules 16's Origin/Referer check can't work from inside the widget's iframe, so 8.3 replaces it with an embed token.
    - **One replica:** the API's in-memory limiters need a single process and replica.
  - **Fixed in the plan:**
    - the retail business is Phase 9's candidate (section 3);
    - the Assistant's fields (5.6, Phase 2) and the contact channel's shape (section 6);
    - 6.1's phase;
    - Clerk's and Polar's rows in 7.3;
    - Polar's payouts (Phase 3, 10.1) and services (10.2);
    - the invite-only notes (Phase 4, section 11);
    - the theme switcher (1.5, Phase 2, section 11);
    - 10.3's counting, grace, retention, refund and price rows.

  Next: Carlos's Polar application, and the brief for design 2d (8.1). Follow-up: copy v91 to the Spanish plan.

- **2026-11-13 (v92)** — Sub-phase 2d approved: the Assistant is designed in a new canvas, "Askit · Fase 2d · Asistente" (40 boards, EN / ES, desktop, tablet and mobile).
  - **What it covers:**
    - the Assistant section: filled, the first visit, a missing language, the contact kinds and their hints, errors, saving, no documents, loading, and the preview's replies;
    - Test my bot: the counter, few questions left, the limit card, the replies that name the business, and an error that doesn't count;
    - the business chip in the header.
  - **Decisions:**
    - **The preview:** a column on the right that stays in place on desktop. On tablet and mobile, a bar at the bottom holds "Preview", which opens a bottom sheet like 2b's sources, and "Save changes".
    - **One Save** for the page, with a status line next to it: all saved, unsaved changes, or the fields to check.
    - **English and Spanish** side by side on desktop and tablet, stacked on mobile, with the dashboard's language first.
    - **Suggested questions:**
      - four fixed slots, with no reordering;
      - "Write your own" starts from Askit's four;
      - an empty slot isn't shown, and four empty ones mean no suggestions (`[]`);
      - each one has up to 80 characters, like Askit's.
    - **Test my bot's limit card** leads to Documents: while the questions come back, the useful step is adding what the tests showed is missing.
    - **Character counters:** only the greeting has one (300). The name (60), the channel's value (200) and each question (80) stop at their limit.
    - **The header** holds only the chip and the account menu in 8.1: the bell comes in 8.6 and the "Pro" badge in 8.4. The page keeps its title without the canvas's breadcrumb, since the chip already shows the name.
    - **Without a name,** the replies, the greeting and the contact sentences say "this business" / "este negocio", and Test my bot's hint says "your business" / "tu negocio".
    - **A field with an error keeps its red ring** (Carlos's decision): `TextInput` and `Textarea` already draw a 2 px red ring, which neither Phase 1's semantic row nor rules 13 allowed. Both now name it as the one exception to the dot and the border, always with the message under the field.
  - **Texts:** the replies and the hint with `{business}`, the four contact sentences, the default greeting, the cap's texts and the section's own, in English and Spanish, approved as proposed, with four adjustments:
    - the cap's texts follow the demo's: one question left in the singular, a text for none left, and the number from `TEST_QUESTIONS_PER_DAY`;
    - "save failed" says «Inténtalo de nuevo», like the rest of the dashboard;
    - "Check the {n} marked fields";
    - email and web examples only as plain text.
  - As in 2a, 2b and 2c, the canvas is drawn in light mode only, and dark mode is checked in code.

  Next: 8.1a (the Assistant's API). Follow-up: copy v92 to the Spanish plan.

- **2026-11-13 (v93)** — Sub-phase 8.1a done, on the branch `feat/8.1-assistant`: the Assistant's API, and the fixed replies that name the business.
  - **Migration 0009:** two tables, both cascading with their business, with Row-Level Security (the `business_isolation` policy) and `SELECT`, `INSERT` and `UPDATE` for `askit_app`, never `DELETE`. Upgrade, downgrade and upgrade again checked on Docker.
    - `assistant_settings`, one row per business, created on the first save: the name (60), `greeting_en` and `greeting_es` (300 each), `contact_kind` and `contact_value` (200), both or neither, and `suggested_questions` (jsonb, at most 4) for 8.1c. A blank text can't be stored.
    - `test_question_counts` (business, UTC day, questions), which 8.1d counts in. It comes now so 0009 holds all of 8.1's tables: a migration that ran on Neon `dev` can't be edited (rules, 5).
  - **`GET` and `PUT /assistant`** (new `assistant/` package): the name, the two greetings and the channel, saved at once, as the form does. `GET` also returns both replies in each language for the preview, as saved.
    - **Checks:**
      - texts trimmed and composed (NFC), a blank one stored as null;
      - a number with `+` and 8 to 15 digits, keeping the owner's spaces; a valid email address; a web address with `http://` or `https://`.
      - Control and format characters are rejected (Unicode Cc and Cf, plus surrogates and line and paragraph separators), except a greeting's line breaks and the zero-width joiner.
    - **A 422 names only the field:** the greetings are two fields, and the channel is one object (`{kind, value}`, or null for none), so "both or neither" is its shape.
  - **The replies** (`chat/`) take the business's voice after the model runs, so `answer.v3` stays and no eval is needed.
    - An off-topic refusal names the business, and one for what isn't documented ends with the channel's sentence. Without a name, they say "this business" / "este negocio", the text they had.
    - `AnswerService` reads the name and channel with the passages, through an injected `ReplyVoiceSource` that `AssistantService` implements, so `chat` never imports `assistant`. Test my bot, the demo and the evaluation endpoint wire it.
    - The stored message keeps the reply as given.
  - **`GET /businesses/me`** now goes through `get_current_business`, which binds the business for Row-Level Security, and returns `name`.
  - **Decided while building:**
    - **The zero-width joiner stays allowed:** emoji like the chef are two emoji joined by it, and an owner types them from the keyboard.
    - **The preview's replies** are each refusal's first variant.
  - **Deviations:**
    - `limits/models.py` arrives with its table; the rest of `limits/` comes in 8.1d.
    - **Size:** about 710 changed lines outside tests, over the rule's ~600 (the plan estimated 470), mostly docstrings, comments and the migration's explicit SQL. Carlos kept it as one commit instead of splitting it in two (2026-11-13).
  - **Tests:**
    - each table's policy on its own, as `askit_app`;
    - the repository's filter, as the owner role;
    - the endpoints: the defaults, saving, trimming, each invalid field, the logs, and both new paths in the 403 list and the OpenAPI check;
    - the replies: each channel in both languages, never the channel off topic, and no name;
    - another business's name and channel never reach a reply;
    - the demo names La Terraza once its admin saves the name;
    - `GET /businesses/me`'s name.
  - **Docs:**
    - the API README (Assistant, the layout, `answer.v3`);
    - rules 5 (the package) and 12 (the owner's content, as in 5.6);
    - `schema.d.ts` regenerated.
  - **Checks:**
    - API: ruff, format, mypy and pytest (504 passed against Docker, none skipped);
    - web: lint, type check, i18n (933 keys), Vitest (258 tests) and the build.

  Next: 8.1b (the Assistant section on the web). Follow-up: copy v92 and v93 to the Spanish plan.

- **2026-11-14 (v94)** — Sub-phase 8.1b done, on the branch `feat/8.1-assistant`: the Assistant section on the web, as design 2d draws it, without the suggested questions (8.1c).
  - **The page** (`/assistant`, now in the tabs and the bottom bar):
    - three cards: the business's name; the greeting in both languages, the dashboard's first, each with its counter; and the contact channel, with each kind's hint;
    - the preview: the greeting as it's typed (the owner's, the other language's with its amber note, or Askit's greeting with the name as typed), two sample questions, and the replies from `GET /assistant`, which change when the owner saves;
    - one Save with its status line.
  - **Where the preview and Save sit:**
    - desktop: a column on the right that stays in view, with Save at its foot; the column never grows past the screen, and the preview scrolls inside it;
    - tablet: a bar fixed at the bottom with the status, "Preview" and Save, and the preview in a bottom sheet like 2b's sources;
    - mobile: the same actions inside the dashboard's bottom bar, above the sections, as one bar.
  - **Checks:**
    - one Zod schema, with the API's rules (lengths, hidden characters, each kind's value), says what to fix in the form and checks the server action's input again;
    - errors show after a first try to save;
    - a contact value the API still turns down (its email check is stricter) shows as that field's error.
  - **Shared pieces:**
    - `apiPutAsOwner`;
    - `TextInput` and `Textarea` take a hint, which can warn with an amber dot, and the textarea a counter, through a new `FieldMessage`; the message sits outside the label, so a screen reader no longer reads it as the field's name;
    - the bottom bar has a slot for a page's actions (`BOTTOM_BAR_ACTIONS_ID`);
    - the `Toast` can sit above the bottom bar and those actions;
    - the store and eye icons;
    - the hint and the counter on `/design-system`.
  - **Found and fixed:** the red ring of a field with an error never showed. `ring-inset` clashed with the `inset` color token, so the ring took the field's own gray, in the waitlist and "Paste text" since Phase 1. `inset-ring-*` draws it now, as decided in v92.
  - **Decided while building:** the preview's sample texts come in both languages from the server, as written, so the browser fills in the name as it's typed (next-intl's `createTranslator`).
  - **Size:** about 940 changed lines outside tests (the plan estimated 430), over the rule's ~600: the page, its two layouts below desktop and the shared pieces. Carlos kept it as one commit, as with 8.1a (2026-11-14).
  - **Tests:** web, 55 new, 313 in all:
    - the schema: what it sends, and each field's error;
    - the helpers: text normalization, hidden characters, numbers, each kind's value, what counts as a change, the missing greeting and its fallback, initials, the API's errors;
    - each kind's texts in both languages;
    - the dashboard's paths and the client namespaces.
  - **Checked in Carlos's Chrome** (migration 0009 run on Neon `dev`):
    - the first visit, typing with the preview following it, the missing English greeting and its fallback, a number without its country code turned down with the red ring, and saving, after which the replies name La Terraza and end with the WhatsApp sentence;
    - the preview in English, dark mode, and the dashboard in English;
    - 834 px with its bar and sheet, and 390 px with the actions in the bottom bar, in a same-origin frame, since the window wouldn't resize.
  - **Checks:** web: lint, type check, i18n (1009 keys), Vitest (313 tests) and the build. The API didn't change.

  Next: 8.1c (the owner's suggested questions: API, then web). Follow-up: copy v92–v94 to the Spanish plan.

- **2026-11-14 (v95)** — Sub-phase 8.1c's API done, on the branch `feat/8.1-assistant`: the owner's suggested questions. Its web, the editor and the preview's pills, is the next commit.
  - **`PUT /assistant` takes `suggested_questions`:**
    - up to four, each in English, Spanish or both, one line of up to 80 characters, like Askit's;
    - no two that read the same, ignoring case, once a missing language takes the other's text;
    - `null` brings Askit's back and `[]` means none;
    - left out, they stay as they are, so the web of 8.1b keeps saving until its editor arrives.
  - **`GET /assistant`** returns them.
  - **`GET /suggested-questions`** returns the owner's when there are some, in the language asked for or else the other one, with no model call; they stay when the documents change. Test my bot shows them.
  - **`GET /suggested-questions/generated`** (new) returns Askit's in both languages, for the editor's read-only list and for "Write your own", whether or not the owner wrote theirs.
  - **Built like the replies' voice:** `suggestions` gets the owner's questions through an injected `OwnerQuestionsSource`, which `AssistantService` implements, so it never imports `assistant`.
  - **Tests:** 16 new, 520 in all:
    - saving, keeping and clearing the owner's questions, and each invalid case naming `suggested_questions`;
    - the owner's replacing Askit's with no model call and staying when a document is added;
    - the language fallback, `[]` and `null`;
    - `/generated` in both languages, written once;
    - another business's questions never shown;
    - the repeated-question rule;
    - the new path in the 403 list.
  - **Docs:** the API README (Assistant, Suggested questions); `schema.d.ts` regenerated.
  - **Size:** about 150 changed lines outside tests.
  - **Checks:**
    - API: ruff, format, mypy and pytest (520 passed against Docker, none skipped);
    - web, for the new types: lint, type check, i18n (1009 keys), Vitest (313 tests) and the build.

  Next: 8.1c's web (the suggested-questions editor and the preview's pills). Follow-up: copy v92–v95 to the Spanish plan.

- **2026-11-14 (v96)** — Sub-phase 8.1c done, on the branch `feat/8.1-assistant`: the suggested-questions editor on the web, as design 2d draws it.
  - **The card:**
    - Askit's suggestions, read-only, in both languages, under "Askit's suggestions, from your documents", or the owner's four slots in English and Spanish;
    - "Write your own" starts from Askit's four when the slots are empty, and "Use Askit's suggestions" goes back without losing what was typed;
    - each slot flags a missing language, and after a first try to save, a question that repeats another names both;
    - without Askit's suggestions (no ready document) the card sends the owner to Documents, and if they can't load it says the owner can still write theirs.
  - **The preview's pills:** the owner's as they're typed, in the language picked or else the other one, with a note when one falls back; or Askit's.
  - **What's sent:** Askit's as `null`, the owner's without their empty slots, and `[]` when all of them are empty. The schema checks the slots with the API's rules (length, hidden characters, repeated questions) only while the owner writes their own.
  - **Askit's suggestions** (`GET /suggested-questions/generated`, 30 s) aren't awaited by the page. Only their list and pills wait for them, under Suspense, and saving doesn't load them again.
  - **Shared pieces:**
    - `TextInput` can show its label on mobile only, where the slots stack;
    - `SuggestedQuestions` can line its pills up at the start.
  - **Tests:** web, 10 new, 323 in all:
    - the slots from what's saved, what's sent, and "Write your own";
    - the repeated and too-long questions;
    - the preview's questions and fallback;
    - the missing language;
    - what counts as a change;
    - the schema's `null`, `[]` and repeats.
  - **Checked in Carlos's Chrome** (desktop, 390 px and dark):
    - Askit's set and "Write your own";
    - a missing English version flagged;
    - a repeated question turned down with both its fields ringed;
    - saving;
    - the English preview's fallback note;
    - Test my bot showing the owner's questions.
  - **Size:** about 390 changed lines outside tests.
  - **Checks:** web: lint, type check, i18n (1026 keys), Vitest (323 tests) and the build. The API didn't change.

  Next: 8.1d (Test my bot's 10 questions a day: API, then web). Follow-up: copy v92–v96 to the Spanish plan.

- **2026-11-14 (v97)** — Sub-phase 8.1d's API done, on the branch `feat/8.1-assistant`: Test my bot's daily limit. Its web (the counter, the limit card, the name in the hint and the header chip) is the next commit.
  - **The limit:**
    - each business asks up to `TEST_QUESTIONS_PER_DAY` (10 in production) a day, owner-list accounts included, from 00:00 UTC;
    - a question takes its place before the search and the model (rules, 17), in one statement, in `test_question_counts` (migration 0009);
    - refusals count, and a side-by-side question counts once;
    - past the limit, `429 TEST_LIMIT_REACHED` with `Retry-After`, and the model isn't called.
  - **Given back** on any failure on Askit's side once the question counts: a provider, storing the message, or the 50 s time cap. A chat of another channel is turned down before anything counts.
  - **`TestAnswerOut.quota`** and the new `GET /chat/test/quota`.
  - **Moved to `limits/`:**
    - the demo's UTC day, reset and questions-left helpers;
    - the time cap (`ANSWER_TIME_CAP_SECONDS`);
    - the 429's shape (`DailyLimitReachedError`), which the demo's error now extends;
    - the quota's schema (`DailyQuotaOut`, which replaces `DemoQuotaOut`);
    - `get_now`.

    The demo keeps its own count per account.
  - **Found and fixed:** the time cap can cancel a database query midway and leave its connection unusable. A rollback then fails, so the question was never given back. Side by side, the real answer ran in another task that could still hold the session while the question went back.
    - Now the session's connection is dropped (`AsyncSession.invalidate()`) and the question goes back on a fresh one; in the demo too.
    - Side by side, the real answer runs in the request's own task.
    - Ten runs in a row pass where one in three failed.
  - **Variable:** `TEST_QUESTIONS_PER_DAY`, required, in `.env.example` (10), the tests' settings (5), `docs/DEPLOYMENT.md` and the local `.env`. Every other place that builds the settings: `scripts/export_openapi.py` (CI uses `.env.example`) and `scripts/reindex_documents.py` (needs the variable wherever it runs).
  - **Web, for the new types:** `DemoQuota` points to `DailyQuotaOut`; `schema.d.ts` regenerated.
  - **Tests:** 11 new, 531 in all:
    - the limit with the model never called past it, in either mode, and the next day at 00:00:01 UTC;
    - each business's own count;
    - a refusal counting and a side-by-side question counting once;
    - the question given back on a provider error, the time cap and a failure storing it;
    - another channel's chat turned down before counting;
    - the quota endpoint;
    - the repository as the owner role.

    The day helpers' tests moved to `tests/limits`.
  - **Size:** about 330 changed lines outside tests.
  - **Checks:**
    - API: ruff, format, mypy and pytest (531 passed against Docker, none skipped);
    - web: lint, type check, i18n (1026 keys), Vitest (323 tests) and the build.

  Next: 8.1d's web. Follow-up: copy v92–v97 to the Spanish plan.

- **2026-11-14 (v98)** — Sub-phase 8.1d done, on the branch `feat/8.1-assistant`: Test my bot's daily limit on the web, and the business chip in the header. With it, 8.1's code is complete and ready to merge into `main` and deploy, following its release notes (8.1, Release).
  - **Shared with the demo** (`components/chat`):
    - the counter under the question box and the limit card (`ChatQuota.tsx`), each by its chat's texts, the card with its own action;
    - `useDailyQuota`: the day's questions as the page loaded them and as each answer brings them, back at 00:00 UTC without a reload;
    - `isLowOnQuestions` and `quotaAfterReset`.

    The demo's `DemoQuota.tsx` is gone; what the demo shows doesn't change.
  - **Test my bot:**
    - the page reads the day's questions (`GET /chat/test/quota`) with the documents. If they can't be read, the chat still works and the API still counts;
    - the counter, with the amber dot from three left, and one question in the singular;
    - at the limit, the card takes the question box's place: when the questions come back in the owner's time (00:00 UTC), that the sources still open when there are answers, and "Go to Documents". The suggestions go;
    - `TEST_LIMIT_REACHED` gets its own message, and the counter goes to zero;
    - an error on Askit's side now says the question didn't count, since the API gives it back (v97). The web waits 60 s, past the API's 50 s cap;
    - the off-topic hint names the business, or says "your business" without a name.
  - **The header chip:**
    - the business's initials and name as saved, or "Your business" in grey; "Business:" for screen readers;
    - 44 px tall from tablet up and 36 px on mobile, up to 280 and 150 px wide. A long name is cut, with the whole name in a tooltip;
    - below desktop it shares its row with the account menu and takes the free space, so a long name is cut instead of wrapping;
    - not shown if the business can't be read.

    `getMyBusiness()` reads `GET /businesses/me` once per request (React `cache`), for the layout's access check, the chip and the hint.
  - **Moved:** `initialsOf` to `src/utils/initials.utils.ts`, since the preview and the chip both use it.
  - **Texts, in EN and ES, as approved in 2d:**
    - new: `testBot.quota` (six), `testBot.errors.limitReached`, `testBot.chat.yourBusiness` and `dashboard.chip` (two);
    - reworded: `testBot.errors.failed` and `testBot.chat.offTopicHint`.
  - **Tests:** 7 new, 330 in all: `testAskErrorKey`, and the quota's texts in both chats and both languages. The moved helpers took their tests along.
  - **Checked in the browser** against the local web and API, Neon `dev`, with `TEST_QUESTIONS_PER_DAY=3` for the run:
    - in Spanish: the counter from 3 to 1; the off-topic hint naming La Terraza; a side-by-side question using one; the limit card after the third, with the sources still opening; a reload at the limit, with the shorter text and no suggestions;
    - in English: the card's and the chip's texts;
    - the chip at 320, 390, 834, 1024, 1280 and 1440 px, with no page overflow it causes;
    - dark mode, by the computed colors: the chip, the card and its button change, with contrast of 12.5:1 or more for the name and the title, and 5.4:1 for the card's detail;
    - the demo's counter, unchanged.

    Chrome's window was minimized during the run, so screenshots failed: the layout was checked by measuring the page inside frames of each width, not by eye.
  - **Found and fixed:** the design system's reference page had no labels for the `business` and `preview` icons, added in 8.1b, so the build logged `MISSING_MESSAGE` and the page showed the keys. Both labels are now in EN and ES.
  - **Found, not fixed:**
    - **The section tabs at narrow desktop widths:** from 1024 to about 1136 px (wider with a long name), the chip leaves the tabs less room than they need. The last one, "Widget & link", still disabled, is cut inside the tabs' own horizontal scroll. Showing only the initials there would need a breakpoint the design system doesn't have (it has 640 and 1024). Carlos decides, at the latest in 2f, since that tab opens in 8.3.
    - **Test my bot at 320 px:** the mode switcher and "New chat" overflow the card, since 5d1. The design's widths are 390, 834 and 1440.
  - **Size:** about 440 changed lines outside tests.
  - **Checks:** web: lint, type check, i18n (1038 keys), Vitest (330 tests) and the build, which no longer logs a missing message. The API didn't change.

  Next: the merge of 8.1 (`TEST_QUESTIONS_PER_DAY=10` already set in Railway on 2026-11-14; the paid plan stays on 2026-12-01), then the production checks and the close entry. Follow-up: copy v92–v98 to the Spanish plan.

- **2026-11-14 (v99)** — Delivery 8.1 (Assistant) closed in production.
  - **Before the merge,** checked in the browser against the local web and API, Neon `dev`, with the real limit of 10:
    - the Assistant: a new name updates the preview as it's typed, the replies and the header chip once saved, without a reload;
    - the missing English greeting and questions flagged, with the preview's fallback;
    - Test my bot: the off-topic reply and hint name the business, an undocumented question ends with the WhatsApp sentence, the counter goes from 10 to 1 with the amber dot from 3, and the 10th question brings the limit card;
    - both languages, light and dark, at 390, 834 and 1440 px;
    - the business's name was set back to La Terraza afterwards.
  - **The release:**
    - `TEST_QUESTIONS_PER_DAY=10` set in Railway's `askit` service before the merge, by Claude through Carlos's dashboard session (Railway's connector only sees another project). Railway redeployed the old code with it, and `/health` stayed at 200;
    - then the merge of `feat/8.1-assistant` into `main`. Railway's pre-deploy ran migration 0009 on Neon `main`, and Vercel built `main`;
    - Railway stays on its trial: Carlos moves it to a paid plan on 2026-12-01, three days before it ends.
  - **La Terraza's admin** in production is the Clerk account that owns the business marked `la-terraza` (looked up read-only on Neon `main` and in Clerk's production instance, with Carlos's approval). Carlos signed in with it and saved the name «La Terraza», with no contact channel.
  - **Checked in production** (read-only, apart from one demo question):
    - the API: `/health` 200; `openapi.json` lists `/assistant` and `/chat/test/quota`; `GET /assistant` without a session gives 401; the web at `/es` 200;
    - the demo's off-topic reply: «Solo puedo responder con la información de La Terraza…», with its hint; La Terraza's account has 9 of today's 10 demo questions left;
    - Test my bot with La Terraza's account: «Te quedan 10 de 10 preguntas de prueba hoy», the four suggestions and the chip «LT La Terraza», at 1440 and 834 px;
    - the Assistant at 390 px in dark mode, with the saved name and the save bar;
    - Sentry: no unresolved issues in the last 24 hours.
  - **Not checked in production:**
    - the 11th test question, which would spend the day's ten (checked locally);
    - a non-owner account landing in the demo (since 7g; Carlos can sign in with his third account);
    - Carlos's own business.
  - **Follow-ups:**
    - the section tabs from 1024 to about 1136 px (v98), for Carlos to decide by 2f at the latest;
    - Test my bot's header at 320 px (since 5d1);
    - Polar's seller account and a sandbox organization for 8.4, if not applied for yet;
    - Railway's paid plan on 2026-12-01;
    - copy v92–v99 to the Spanish plan.

  Next: 8.2 (public link): its kick-off and design 2e, before any code.

- **2026-11-14 (v100)** — Sub-phase 2e approved: the public link is designed in a new canvas, "Askit · Fase 2e · Enlace público" (30 boards, ES / EN, at 390, 834 and 1440 px).
  - **What it covers:**
    - the link's page: an answer with its sources, in the aside and in the mobile sheet; first use; searching; the contact button for each kind of channel, and without one;
    - in the chat: the spam pause, the per-IP limit, "Chat isn't available right now" mid-chat, and an error with Try again;
    - on opening: "not available", an unknown address, the load error, the loading skeleton and the language-switch warning;
    - elsewhere: Conversations' "Link" channel and a link chat's detail ("A visitor"), and the demo's spam pause.
  - **Decided by Carlos, in the brief:**
    - **Mobile:** full screen, like a messaging app, with the question box fixed at the bottom. Desktop puts the chat and the sources side by side, like the demo.
    - **Not documented, with a channel:** the reply keeps its sentence, so the number can still be copied, and a button under it opens the channel: "Message on WhatsApp", "Call", "Send an email", "Open their page".
    - **No "See passages found" under a refusal:** sources only show under answers with citations.
    - **The WhatsApp preview:** text only ("Chat with La Terraza" and one line) until 8.3 adds the business's logo and color.
  - **Drawn in the canvas, approved with it:**
    - no hints under the link's refusals; the demo and Test my bot keep theirs, since they explain the system to whoever is trying it;
    - the greeting stays as the chat's first message, as in the Assistant's preview (2d);
    - "not available" on opening shows neither the business nor its channel: the page is the same for a link that's off, a business without a name and the month's limit;
    - the per-IP limit offers no Try again, which would fail until the hour passes;
    - an error on Askit's side doesn't say the question didn't count: nothing counts for the visitor;
    - tablet keeps the demo's card and sources sheet;
    - the visitor notice sits under the question box, and the spam and "not available" cards take the box's place;
    - a question the spam guard stops stays in the chat as "Not sent", with no reply.
  - **Texts:** approved as drawn, Spanish first, with the English on the boards. The notice's text is a draft, approved with the legal texts in 8.2e.
  - As in 2a–2d, the canvas is drawn in light mode only, and dark mode is checked in code.

  Next: 8.2a (the spam guard, in front of the demo). Follow-up: copy v100 to the Spanish plan.

- **2026-11-14 (v101)** — Sub-phase 8.2a done, on the branch `feat/8.2-public-link`: the spam guard, in front of the demo.
  - **The guard** (`limits/spam.py`), in the API's memory:
    - more than 8 messages a minute, or the same message 3 times in a row, block the visitor for `SPAM_BLOCK_MINUTES`. They also bar the visitors that are new from that IP on that business: the same person, with a new account or new cookies. Visitors already chatting from that IP go on;
    - an IP alone is blocked above 30 messages a minute, from every visitor behind it;
    - "the same message" ignores case and spacing, and a repeat only counts within 10 minutes of the one before;
    - a message turned away counts toward no rule, so a blocked visitor who keeps writing doesn't block the others behind their IP. Once a block is over, the visitor starts afresh;
    - questions are kept only as HMAC fingerprints, with a random key per process. Nothing is stored, and the log names only the rule broken (`spam_blocked rule=repeats`), to tune the thresholds;
    - a visitor stays in memory until a block's length after its last message, so a bar doesn't take it for a new one; an IP, until a minute after its last message or the end of its block or bar (about an hour). The rate limiters' sweep drops them.
  - **In the demo:**
    - the order is now the business, the spam guard, the per-IP backup and the day's limit, as on the visitors' path: a spam-blocked question never spends the backup;
    - 429 `SPAM_BLOCKED`, with `blocked_until` and `Retry-After`. The question isn't stored or counted;
    - a failure on Askit's side also gives the message back to the guard, so asking again after an error isn't a repeat.
  - **The web, as 2e draws it:**
    - the question turned away stays as «No se envió» / "Not sent", with no reply;
    - the pause card takes the question box's place, with the API's time in the visitor's time, and goes on its own when the pause ends, without a reload;
    - the card (`ChatPause`) and its hook are shared, for the link in 8.2f. New icon `paused` (Lucide `Clock`), with its label on the design system's page.
  - **New variable:** `SPAM_BLOCK_MINUTES` (60 in production), in `.env.example` and `DEPLOYMENT.md`. The API doesn't start without it.
  - **Tests:**
    - API: 22 new, 19 for the guard and 3 for the demo (the third identical question, the order before the IP backup, and a retry after failures). The daily-limit test now asks different questions, since the same one three times is spam;
    - web: 6 new, `spamPauseEnd` and the pause's texts in both languages.
  - **Checked in the browser** against the local web and API, Neon `dev`, with `SPAM_BLOCK_MINUTES=1`:
    - in Spanish: two identical questions answered, and the third «No se envió» with «Pausamos la demo un momento… a las 19:57, tu hora». After the minute, the box came back on its own with 8 of 10 questions left: the blocked one didn't count;
    - in English: "Not sent" and "We’ve paused the demo for a moment… at 7:59 PM your time";
    - at 390 px, in a frame: the card wraps without overflowing the page;
    - dark mode, by the computed colors: the card's tokens change, with 12.5:1 for the title and 5.4:1 for the detail. The demo itself has no dark mode;
    - the API's log line names only the rule.
  - **Left for later in 8.2:** the visitor token and the link's scopes (8.2c), with ADR 0008, which records the guard; the link's own pause texts (8.2f).
  - **Size:** about 410 changed lines outside tests.
  - **Checks:** API: ruff, format, mypy and pytest against Docker (553 passed, none skipped). Web: lint, type check, i18n (1042 keys), Vitest (336 tests) and the build. `schema.d.ts` regenerated: the demo's 429 now lists `SPAM_BLOCKED`.

  Next: 8.2b (migration 0010, the monthly counter, `scripts/set_public_link.py` and Conversations' `link` channel). Follow-up: copy v100 and v101 to the Spanish plan.

- **2026-11-17 (v102)** — Sub-phase 8.2b done, on the branch `feat/8.2-public-link`: the link's data, the monthly counter, the publishing script and Conversations' "Link" channel. No link answers yet: its endpoints come in 8.2c.
  - **Migration 0010:**
    - `businesses.public_slug`: unique, with a CHECK on its format (3 to 40 characters, lowercase words joined by single hyphens) and another that keeps a demo business without one. No new grant: `askit_app` still can't update businesses;
    - `channel_settings`: one row per business, with `link_enabled` off by default. `askit_app` may only read its bound business's row;
    - `monthly_question_counts`: `business_id`, `period_start`, `period_end` and `questions`, with SELECT, INSERT and UPDATE, never DELETE;
    - both tables with Row-Level Security, and `conversations.channel` gains `link`. The downgrade deletes link chats with their messages, as 0007's does with the demo's;
    - run down and up on Docker, with a link chat stored, and then on Neon `dev`.
  - **The monthly counter** (`limits/`):
    - `utc_month(now)`, the calendar month in UTC, until Polar's cycle in 8.4;
    - `reserve_monthly_question`, in one statement, up to the limit it's given, and `give_back_monthly_question`.

    `MONTHLY_QUESTION_LIMIT` comes with 8.2c's endpoint, the first to use it.
  - **`scripts/set_public_link.py`**, as the owner role, with `--slug`, `--enable`, `--disable` and `--allow-reserved`:
    - it refuses an account without a business, a demo business, a malformed or reserved address, a demo's address or another business's, and turning on a link with no address;
    - it warns when it turns on a link whose business has no name;
    - its logic lives in `channels/publishing.py`, so the tests run it against the database. `DEPLOYMENT.md` explains it.
  - **Reserved addresses** (Claude's choice, to revisit when owners choose theirs in 8.3): account, admin, api, app, askit, ayuda, billing, dashboard, demo, embed, help, legal, login, privacy, signup, soporte, status, support, terms, widget, www. That an address isn't a demo's is checked by the script, since it compares rows; the database keeps a demo business without one.
  - **Conversations, as 2e draws them:** the "Link chats" / «Chats del enlace» filter, the "Link" / «Enlace» tag with the link icon, and the detail "Link chat" / «Chat del enlace», by "A visitor" / «Un visitante». New icon `link` (Lucide `Link`), with its label on the design system's page.
  - **Tests:**
    - API: 44 new: the month's edges; the counter per business, per month and never below zero; Row-Level Security and grants on both tables; the address's rules, in the helper and in the database; the script's logic; and the link chats in Conversations;
    - web: 3 new, the channel filters.
  - **Checked in the browser** against the local web and an API on the Docker test database, with a seeded link chat of three questions, so Neon `dev` got no test chats:
    - the list with «Enlace» and the detail «Chat del enlace» · «Un visitante · Hoy, 13:00 · Español · 3 preguntas»;
    - `?channel=link` keeps only the link chat, with «Chats del enlace» in the filter;
    - English: "Link chat", "A visitor" and "Link";
    - at 390 px, in a frame: no page overflow.
  - **Found, not fixed (outside 8.2b):**
    - **Next.js 16.4.4** has two moderate advisories (GHSA-mfr8-8qww-v76h and GHSA-vc7v-qv4w-wrv8: cache leaks across root params in `'use cache'` functions), fixed in 16.4.6. Askit uses neither `'use cache'` nor `unstable_cache`, though `cacheComponents` is on;
    - since 2026-11-17, `next build` and `next dev` stop every other run to recommend the upgrade; the next run completes;
    - `npm audit` also flags `picomatch` (ReDoS, high) in build tooling: Sentry's rollup plugins, vite and @parcel/watcher;
    - Carlos decides when to upgrade.
  - **Size:** about 545 changed lines outside tests, under the cap.
  - **Checks:** API: ruff, format, mypy and pytest against Docker (597 passed, none skipped). Web: lint, type check, i18n (1047 keys), Vitest (339 tests) and the build. `schema.d.ts` regenerated: `ConversationChannel` gains `link`.

  Next: 8.2c (the visitor endpoints, `MONTHLY_QUESTION_LIMIT`, `API_DOCS_ENABLED`, ADR 0008 and the rules it changes). Follow-up: copy v100–v102 to the Spanish plan.

- **2026-11-17 (v103)** — Sub-phase 8.2c done, on the branch `feat/8.2-public-link`: the API's visitor path for the link. No page calls it yet: the web comes in 8.2d and 8.2f.
  - **`GET /visitor/link/{slug}?locale=`:** the business's name, the greeting, the suggested questions and the contact channel, in the page's language, or the other one when the owner wrote only that.
    - The suggestions are the owner's, or Askit's as stored: a visit never calls the model, so a business whose dashboard hasn't written them yet shows none.
  - **`POST /visitor/link/{slug}/questions`,** in this order:
    1. the business, by its address;
    2. the spam guard, which counts unknown addresses together under `link:unknown` before their 404;
    3. the per-IP backup, 60 an hour per business;
    4. whether the link answers;
    5. the month's questions, reserved in one statement;
    6. the answer, stored in the `link` channel with no visitor data.

    A failure on Askit's side gives the question back to the month and to the spam guard. Every reply counts, refusals included.
  - **Codes:**
    - 404 `LINK_NOT_FOUND`;
    - 403 `CHAT_NOT_AVAILABLE`, the same for a link that's off, a business without a name, an owner off `DASHBOARD_OWNER_IDS` (until 8.4) and a month used up, without the business's channel (design 2e);
    - 429 `SPAM_BLOCKED` and `RATE_LIMITED`.
  - **The visitor token** (`visitor/tokens.py`): `v1.<id>.<issued at>.<HMAC-SHA256>`, signed with `VISITOR_TOKEN_SECRET`, valid 24 hours.
    - Each answer returns it with its expiry, the same one while it lasts.
    - A missing, forged or expired one is replaced, so it counts as a new visitor.
    - Never stored or logged.
  - **Only askit.site's server calls these endpoints,** with `INTERNAL_API_SECRET` and the visitor's IP: 401 otherwise.
  - **`/docs` and `/redoc`** exist only with `API_DOCS_ENABLED` (true in `.env.example`, never set in production); `/openapi.json` stays.
  - **New variables:** `MONTHLY_QUESTION_LIMIT` (2000) and `VISITOR_TOKEN_SECRET` (a secret, its own value), required; `API_DOCS_ENABLED`, optional. In `.env.example` and `DEPLOYMENT.md`; Carlos's local `.env` has them, with a development secret generated locally.
  - **ADR 0008, the visitor path:** the server-to-server calls, the token and its cookie, the spam guard, the order of checks and the single "not available".
  - **Architecture rules:**
    - 5: the `visitor/`, `limits/` and `channels/` packages;
    - 8: visitors reach the API only through askit.site's server, the link's conditions and `CHAT_NOT_AVAILABLE`, the server-to-server endpoints, and `API_DOCS_ENABLED`;
    - 11: the visitor token in the cookie and the page's memory;
    - 14: the calendar month in UTC without a subscription;
    - 16: the spam guard in memory, and no visitor tokens in logs;
    - 17: which sub-phase builds each check, and the visitors' order.
  - **Choices of Claude's, recorded in ADR 0008:**
    - one code for every closed link;
    - the GET gives texts already in the page's language;
    - the link's answer reuses the demo's passage shape (`DemoPassageOut`), so this commit renames nothing. Renaming it to a visitor's passage is a follow-up for a refactor of its own.
  - **Tests:** API: 29 new:
    - the token: round trip, 24 hours, another secret, a forged visitor, malformed values;
    - the page: its languages, the stored suggestions without the model, an unknown address, the four closed links, the internal secret;
    - the questions: the link channel and a new token, the same token and chat, a forged token replaced, the month up to its limit with a refusal counted, a failure given back, spam not stored or counted, 31 questions to unknown addresses from one IP, the per-IP backup, a demo chat not continued, the channel's sentence;
    - `/docs` and `/redoc` only when enabled.
  - **Checked locally:** the API starts with Carlos's `.env` (Neon `dev`): `/docs` 200, an unknown link `LINK_NOT_FOUND`, 401 without the secret. No link was published in `dev`: that comes with the page (8.2f).
  - **Size:** about 555 changed lines outside tests, under the cap: the GET and the POST stay one commit.
  - **Checks:** API: ruff, format, mypy and pytest against Docker (626 passed, none skipped). Web, for the regenerated `schema.d.ts`: lint, type check, i18n (1047 keys), Vitest (339 tests) and the build, which Next.js still stops every other run to recommend 16.4.6 (v102).

  Next: 8.2d (the proxy's `/c/<address>` rewrite, `apiGetAsServer` and `apiPostAsServer`, and the question's server action with the visitor cookie). Follow-up: copy v100–v103 to the Spanish plan.

- **2026-11-17 (v104)** — Sub-phase 8.2d done, on the branch `feat/8.2-public-link`: the web's plumbing for the link. The page itself comes in 8.2f.
  - **The proxy** serves a link before Clerk and next-intl, so it sets no cookie and keeps its address as shared:
    - `/c/<address>` is rewritten to the browser's language, by the Accept-Language header's quality (Spanish for a browser that prefers it over English, English otherwise);
    - `/es/c/…` and `/en/c/…` keep the language they name;
    - every other page goes to Clerk and next-intl as before.
  - **`apiGetAsServer` and `apiPostAsServer`** (`lib/api/client.ts`): the internal secret, the visitor's IP on the POST, path parameters, and never a Clerk token (ADR 0008).
  - **`features/link`:**
    - `getLink(slug, locale)` for the page;
    - `askLinkQuestion` and the server action `askLinkQuestionAction`. The action sends the page's copy of the visitor token, or the cookie's, and is the only place that sets `__Host-askit_vid`: the API's token until it expires, Secure, HttpOnly, SameSite=None, Partitioned, path `/`;
    - the API's codes as the chat's keys: `CHAT_NOT_AVAILABLE` and `LINK_NOT_FOUND` become a new `unavailable`, which offers no Try again; `SPAM_BLOCKED` becomes the spam guard's pause, as in the demo.
  - **Moved:** `ANSWER_TIMEOUT_MS` to `components/chat/chat.constants.ts`. The demo and Test my bot each had one, and the link would have been the third (rules, 2).
  - **Tests:** 33 new: the browser's language (by quality, q=0, case, a fallback), the proxy's paths, the error keys, the cookie's attributes, the question's schema, and `unavailable` without Try again.
  - **Checked against the development server** with curl: `/c/la-esquina`, `/es/c/…` and `/en/c/…` answer with no redirect and no `Set-Cookie` (404 until the page exists, 8.2f); `/` still goes to `/en`, the demo to sign-up and Documents to sign-in.
  - **Size:** about 270 changed lines outside tests.
  - **Checks:** web: lint, type check, i18n (1047 keys), Vitest (372 tests) and the build (on its second run, past Next.js's notice, v102). The API didn't change.

  Next: 8.2e (the legal texts, Spanish first: `DATA_POLICY_VERSION`, the new privacy and data-policy versions, the `chats` section and the notice), which needs Carlos's approval of the texts. Follow-up: copy v100–v104 to the Spanish plan.

- **2026-11-17 (v105)** — Sub-phase 8.2e done, on the branch `feat/8.2-public-link`: the visitors' legal texts. Carlos approved the Spanish drafts on 2026-11-17; Claude translated them.
  - **The privacy policy:**
    - a new section, "Chats with a business's assistant" (anchor `#chats`, where the notice leads): who processes the messages (Voyage AI in the United States, DeepSeek in China), the authorization by writing after the notice, what's kept (12 months, with no visitor data), who sees it (the business, with its unanswered questions grouped, 8.5), and the `__Host-askit_vid` cookie with the IP in memory for about an hour at most;
    - What we collect, What we use it for, Who we share it with, Cookies and How long we keep it cover the chats;
    - the IP is now held "for about an hour at most", and the businesses' chat pages load no Web Analytics;
    - Changes now promises, for Pro, who is responsible for each business's customers' chats.
  - **The data policy:**
    - Scope: the link chats. Until Pro, only Askit publishes a link, such as its help assistant;
    - Data we process: the chats and the cookie;
    - Authorization: writing after the notice, as unequivocal conduct (article 7 of Decree 1377 of 2013);
    - Processing and purposes: the chats and the grouped unanswered questions, so 8.5 needs no new text;
    - Processors: Voyage AI and DeepSeek also for the chats;
    - Retention: the chats 12 months, the identifier 24 hours in the cookie and about an hour in the API's memory;
    - Security: the signed identifier;
    - Changes: who is responsible for the chats comes with Pro.
  - **One change beyond the approved list:** Authorization's opening line said "prior, express and informed", which writing after the notice isn't. It now reads "prior and informed …, expressly or through unequivocal conduct", for Carlos to confirm.
  - **The notice** (`link.notice`, for 8.2f): «Responde una IA con la información de {business}. Tus mensajes se procesan con DeepSeek, en China; al escribir, lo autorizas. Más información», and its English.
  - **Dates:** the privacy policy, the data policy and `DATA_POLICY_VERSION` are dated 2026-11-17. If 8.2 merges on another day, all three move to that day (8.2, Release).
  - **Checked:** the built pages carry the new texts in both languages, with no missing message; the development server shows them at `/es/privacy#chats` and `/en/privacy#chats`.
  - **Not done here:** the lawyer's review (before 8.4). If it calls for an express act, the notice becomes an "Accept and chat" button (8.2, Decided).
  - **Checks:** API: ruff, format, mypy and pytest against Docker (626 passed). Web: lint, type check, i18n (1050 keys), Vitest (372 tests) and the build (on its second run, past Next.js's notice).

  Next: 8.2f (the page as approved in 2e, in a `(visitor)` route group, `ContactAction`, and Web Analytics out of `/c`). Follow-up: copy v100–v105 to the Spanish plan.

- **2026-11-17 (v106)** — Sub-phase 8.2f done, on the branch `feat/8.2-public-link`: the link's page, as approved in 2e. **8.2 is complete** and ready to merge with its release steps (8.2, Release).
  - **The route:** `app/[locale]/(visitor)/c/[slug]`, in a new `(visitor)` group whose layout has no Clerk, no time-zone cookie and no Web Analytics.
    - The page waits for the API's first answer behind a skeleton, as the demo does (ADR 0005).
    - Its metadata is text only: "Chat with <business>" and one line.
    - The pages without a chat (not found, not available, load error) each get a title of their own and `noindex`, and never name the business.
  - **Web Analytics** moves from the root layout to the other groups' layouts, through a `PageViews` component, so `/c` loads none and the landing still does (checked with curl). Rules 4's folder tree shows the new group.
  - **`features/link/components`:** `LinkChat`, `LinkHeader` (initials, name, language, and New chat on a phone), `LinkFrame` (the language-switch warning), `LinkState`, `LinkSkeleton`, `LinkOverview`, `ContactAction`, `PoweredBy` and `ReloadButton`.
  - **`ContactAction`** builds only these links, and shows no button for any other value (the reply's sentence still names the channel):
    - `https://wa.me/<digits>` and `tel:+<digits>`, for 8 to 15 digits;
    - `mailto:` for a valid address;
    - an `https` page.

    WhatsApp and pages open in a new tab, so the chat stays.
  - **The shared chat gains options that only the link uses:**
    - `ChatTurnView`:
      - no hints and no "See passages found" under a refusal;
      - "Not sent" under a question the spam guard stopped, and "No answer" under one a closed link turned away;
      - the link's own Try again rule: none after the per-IP limit or the spam pause.
    - `useChat`: a refusal doesn't take over the sources panel, which stays on the last answer with a citation. 2e decided that sources only show under answers with citations; the demo and Test my bot keep showing a refusal's passages.
    - `ChatColumns`: the chat fills a phone's screen, with the question box at the bottom.
    - `SuggestedQuestions`: outlined pills, their text at the start, on a white card.
    - `ChatNoticeCard`: the card that takes the question box's place, for the spam pause and "Chat isn't available right now".
    - `useChatPause`: the browser's time zone when the page has no time-zone cookie.
  - **Texts:** the `link` namespace in EN and ES, as drawn in 2e; four new icons (chat off, phone, email, external).
  - **Tests:** 25 new:
    - the contact links, each kind and the values refused;
    - the page's states and the link's Try again rule;
    - the panel after a refusal;
    - the visitor layout's namespaces.
  - **Checked in Chrome** against the development server, the local API and Neon dev, with the dev business's link on at `/c/negocio-dev`:
    - an answer with its passage in the aside;
    - the undocumented question, with «Escribir por WhatsApp» (`wa.me`, new tab);
    - off topic, with no hint, passages or button;
    - three repeats: "Not sent" and the pause card, with the time in local time;
    - the language-switch warning and `/en/c/…`;
    - 390 px (full screen, the bar at the bottom), 834 px (the card and the sheet), desktop, and dark mode through `data-theme`;
    - not found; not available, on opening and mid-chat (with `--disable`);
    - with the API stopped: the load error and the in-chat error, each recovering with its button once the API was back.
  - **Fixed while checking it against the canvas:**
    - the first-use pills: at the start, outlined, with no label;
    - the panel after a refusal;
    - the phone's bottom bar, with "Powered by askit" inside it;
    - a title for "not available" and the load error.
  - **Size:** about 700 changed lines outside tests (528 of them in new files), plus about 80 lines of texts per language. That's over the ~600 cap even with the planned fallback, so it's handed over as two commits: the Analytics move first, then the page.
  - **Checks:** web: lint, type check, i18n (1108 keys), Vitest (397 tests) and the build (on its second run, past Next.js's notice, v102). The API didn't change.
  - **Dev data:** the link stays on in Neon dev (`/c/negocio-dev`); the test chats are in Conversations, on the Link channel.

  Next: merge 8.2 into `main` and deploy, with the release steps of 8.2, Release; then 8.3. Follow-up: copy v100–v106 to the Spanish plan.

- **2026-11-19 (v107)** — 8.2 in production, design 2f approved, and the 8.3 kick-off.
  - **8.2 in production:**
    - Railway got `MONTHLY_QUESTION_LIMIT`, `SPAM_BLOCK_MINUTES` and `VISITOR_TOKEN_SECRET` before the merge; 0010 ran in the pre-deploy.
    - Checks after the deploy: `/c` answers 200 with no redirect, cookie or Web Analytics, and an unknown address shows its page with `noindex`; a visitor call without the secret gets 401; `/docs` and `/redoc` give 404.
    - **Askit's help assistant** is the business of Carlos's main account (his other account owns the demo's La Terraza, which can't have a link).
      - Its documents are the FAQ in ES and EN, approved by Carlos (`docs/help-assistant/`, 19 questions each).
      - Name Askit, greetings in ES and EN, the email channel, four suggested questions, and the address `/c/help` (`--allow-reserved`).
    - **Checked on `/c/help`:** an answer with its source, the undocumented question with «Escribir un correo», off topic, and the spam pause.
    - **Then turned off** until DeepSeek confirms in writing (8.2, Decided).
  - **Design 2f approved** by Carlos: canvas "Askit · Fase 2f · Widget", 42 boards in ES and EN, at 1440, 834 and 390 px plus the 380 px window.
    - **Decided by Carlos, in the brief:**
      - the bubble is only a chat icon, in a 56 px circle;
      - the business's color goes only on the bubble and the send button, with the icon black or white for contrast;
      - the link's QR comes with «Descargar QR» (PNG), for printing.
    - **Drawn in the canvas, approved with it:**
      - **The window:**
        - 380 × 640 above the bubble, which turns into its close control;
        - its header: logo or initials, name, ES / EN and close;
        - sources open in a sheet inside the window;
        - below 640 px it fills the screen and the bubble hides, with the question box right above the keyboard.
      - **The bubble:** 24 px from the corner, 16 px on a phone. A red dot marks a reply that came in with the window closed, and the bubble's label says so.
      - **The loader:** if the window doesn't load, the loader shows its own «No pudimos abrir el chat» with Try again.
      - **Two states only the widget has,** both asking to reload the page, the question not counted:
        - «Este chat no está disponible en este sitio»: the site was removed while the window was open;
        - «Tu sesión de chat venció»: the 12 h embed token expired.
      - **The panel's layout:** desktop puts the widget on the left (code, allowed sites, appearance) and the link with its QR and the preview on the right. Tablet and phone use one column, with the link first.
      - **Saving:**
        - the widget's settings save with «Guardar cambios»;
        - the address is saved once, with its own button;
        - the link's switch applies at once.
      - **Allowed sites:** a pasted address keeps only its domain, a "www" twin is offered, at most 20, and with none the widget shows nowhere.
      - **Appearance:**
        - the color is any hex, with five suggestions (Askit's lime, black, terracotta, blue, green);
        - the logo is PNG, JPG or WebP up to 256 KB, with initials until there's one.
      - **A business that can't be set up:**
        - without a name, nothing can be published;
        - without ready documents, it can, under a warning that it will answer «Eso no está en mi base de datos»;
        - a demo business only gets a notice.
      - **Elsewhere:**
        - `/c` shows the logo in its header and the color on the send button;
        - Conversations gets a «Widget» channel, with no visitor data and not the host site.
    - **Texts:** approved as drawn, Spanish first, with the English on its boards. The legal texts come in 8.3j.
    - **Modes:** light only on the canvas, and dark mode is checked in code. The widget and its preview are light only.
  - **The 8.3 kick-off:**
    - **The spike, local half:**
      - in a production build with Turbopack, `proxy.ts` (Node.js runtime in Next 16) imports the server-only API client and calls the API on each `/embed` navigation;
      - a `Content-Security-Policy` set by the proxy replaces `next.config.ts`'s;
      - `next.config.ts` still adds `X-Frame-Options` there, so 8.3e excludes `/embed` from those headers, as planned.
      - The throwaway code was reverted.
      - The Vercel half, which measures the lookup's time for its timeout, runs on a throwaway preview right before 8.3e.
    - **The legal check answers no:** 8.2's policies only name the link. A new sub-phase, **8.3j**, ships the new versions, Spanish first.
    - **Order:** 8.3a–8.3d (API), the Vercel spike, 8.3e–8.3i (web), 8.3j (legal), then the merge.

  Next: 8.3a (migration 0011, `GET /widget`, `PUT /widget/settings` and `PUT /widget/link`, and Conversations' widget channel), on the branch `feat/8.3-widget`. Follow-up: copy v100–v107 to the Spanish plan.

- **2026-11-19 (v108)** — Sub-phase 8.3a done, on the branch `feat/8.3-widget`. It passed the cap, so it's split into 8.3a1 and 8.3a2, as the kick-off planned.
  - **8.3a1, migration 0011 and its models:**
    - **`businesses.public_key`:** "pk_" and 20 hexadecimal characters from `gen_random_uuid()`, filled for the existing rows, unique, and checked by format.
    - **Row-Level Security on `businesses`:**
      - finding and creating stay open, so the dashboard, the demo and the link still find a business before binding one;
      - an UPDATE reaches only the bound business, only while its `public_slug` is null, and only that column (a column grant), so the address is set once and nothing else changes: not `demo_slug`, `public_key` or the owner;
      - no DELETE.
    - **`channel_settings`** gains `widget_enabled` (on), `widget_color` (`#c7f33c`, checked as `#rrggbb`), `widget_position` (`left` or `right`, `right` by default) and `allowed_origins` (at most 20). `askit_app` gets INSERT and UPDATE, still on the bound business only.
    - **`widget_logos`,** for 8.3c: one row per business, PNG, JPEG or WebP up to 256 KB, with its SHA-256 digest and RLS.
    - **`ck_conversations_channel`** adds `widget`.
    - **Down and up:** 0011 went down and up on Docker. 8.2's test that the app role can't set an address gives way to the new rules' tests.
  - **8.3a2, the endpoints and the web:**
    - **`GET /widget`:** the snippet's key, whether the business has a name and whether it's a demo, the link (address and switch) and the widget's settings, with their defaults until the first save.
    - **`PUT /widget/settings`:** everything at once.
      - Each site is kept as its origin, `https://<host>`, once: a domain or a pasted address keeps only its host, in lowercase and ASCII (IDNA).
      - Anything else gets 422 `INVALID_ORIGIN` with the site's index: `http`, another port, an IP, credentials, a one-word name.
      - The color is stored in lowercase.
    - **`PUT /widget/link`:** the address, then the switch, in one transaction.
      - The address follows 8.2's rules (422 `INVALID_LINK_ADDRESS`, with `format` or `reserved`).
      - It can't be another business's link or demo (409 `LINK_ADDRESS_TAKEN`, also when another request takes it first).
      - It's set once (409 `LINK_ADDRESS_ALREADY_SET`); the same address again changes nothing.
      - Turning the link on needs an address (409 `LINK_ADDRESS_REQUIRED`).
      - Only the businesses service writes the address (rules 16).
    - **Both PUTs** first answer 409 `DEMO_BUSINESS` or `BUSINESS_NAME_REQUIRED`.
    - **`WIDGET_LOCAL_ORIGINS`,** development only and never set in production, also allows `http://localhost` and `http://127.0.0.1` with a port, for 8.3's local cross-origin check. It's in `.env.example` and `DEPLOYMENT.md`.
    - **Web:** `schema.d.ts` regenerated, and Conversations' «Widget» channel (filter, row and detail, «Un visitante»), with 2f's app-window icon (`website` in the icon set).
  - **Tests:**
    - 32 for the origins and 20 for the endpoints, as `askit_app`;
    - 9 for the RLS on `businesses`, and the race where another business takes the address first;
    - the widget's columns in `channel_settings`: defaults, checks and RLS.
  - **Size:** about 820 changed lines outside tests: about 260 in 8.3a1 and 560 in 8.3a2.
  - **Checks:** API: ruff, format, mypy and pytest against Docker (693 passed). Web: lint, type check, i18n (1113 keys), Vitest (398 tests) and the build (on its second run, past Next.js's notice, v102).
  - **Neon dev** gets 0011 after the commit, before the API runs locally again.

  Next: 8.3b (8.2's visitor path takes a channel spec, a refactor with no change in behavior). Follow-up: copy v100–v108 to the Spanish plan.

- **2026-11-19 (v109)** — Sub-phase 8.3b done, on the branch `feat/8.3-widget`: a refactor with no change in behavior. Before it, 0011 ran on Neon `dev`: its two businesses got their keys.
  - **The channel spec** (`visitor/channel_specs.py`) holds what sets a customer channel apart on the visitors' path:
    - the channel its chats are stored in, which also names its log lines;
    - the spam guard's scope for an unknown address or key;
    - how the business is found: the link, by its address;
    - whether the owner has the channel on;
    - its not-found error.
  - **The service:** `LinkService` becomes `VisitorService`, built with a spec, and `LinkRules` becomes `VisitorRules`. The link passes `LINK_SPEC`, and the order of the checks stays ADR 0008's.
  - **No change in behavior:**
    - 8.2's tests pass unchanged (27 for the link);
    - the exported OpenAPI is byte-identical before and after, so the web's types don't change;
    - the link's log lines keep their names.
  - **Moved to 8.3d:** `widget:unknown` comes with the widget's spec (found by key, with its site check), so a widget spec never exists without that check.
  - **Found, for Carlos to decide:** "Who is who" (Phase 8, shared design) names the widget's key as `pk_` plus 32 hexadecimal characters, but 0011 (8.3a1) gives 20. That was a slip, not a decision, and 0011 has run on Neon `dev`, so it isn't edited (rules 5).
    - **Proposal:** keep 20 and update "Who is who". The key isn't secret (the allowed sites and the limits protect the widget), the first 20 characters of a v4 UUID hold 74 random bits, and the column is unique.
    - **The alternative:** a new migration with 32 characters, taking the next free number.
  - **Size:** about 90 changed lines outside tests.
  - **Checks:** API: ruff, format, mypy and pytest against Docker (693 passed). The web didn't change.

  Next: 8.3c (the widget's logo). Follow-up: copy v100–v109 to the Spanish plan.

- **2026-11-20 (v110)** — Sub-phase 8.3c done, on the branch `feat/8.3-widget`: the logo of the widget and the link.
  - **`PUT /widget/logo`** takes the file as multipart, like the documents.
    - It must be a PNG, JPEG or WebP by its extension and by its first bytes (rules 16). Anything else gets 422 `UNSUPPORTED_LOGO_FORMAT`, including SVG, GIF and a renamed file.
    - Over 256 KB gets 422 `LOGO_TOO_LARGE` with the limit; only one byte past it is read.
    - **A JPEG loses its metadata, with nothing re-encoded** (`widget/images.py`, by its segments):
      - out: EXIF and XMP (APP1), IPTC (APP13), comments, every other application segment, and anything after the image's end;
      - kept: JFIF, the ICC color profile and Adobe's color transform;
      - one whose segments don't add up gets 422 `LOGO_UNREADABLE`.
      - EXIF's orientation goes too, so a photo turned only by that tag shows unturned. A logo is rarely one.
    - The version is the image's SHA-256. Refused for a demo business and before the business has a name, like the section's other changes.
  - **`DELETE /widget/logo`** removes it, and nothing changes when there's none. `GET /widget` gains `logo_version`.
  - **`GET /logos/{public_key}?v=`:**
    - **Decided at the kick-off:** askit.site's server calls it, with the internal secret and the visitor's IP, as on the link. The plan said "public" without saying who calls it. This way rules 8 and ADR 0008 stand, the IP comes from our server, and visitors' IPs stay out of Railway's logs. The release check already tests `/logos` on askit.site, and 8.3f adds the route that serves it there.
    - 120 a minute per IP (429 `RATE_LIMITED`), checked before any lookup.
    - At the current version: `Cache-Control: public, max-age=31536000, immutable`. At any other version, or none, the current logo with `no-cache`, so no cache keeps a version under the wrong address.
    - An unknown key, or a business without a logo, gets 404 `LOGO_NOT_FOUND`; a malformed key gets 422.
  - **For 8.3f:** Vercel's CDN caches by `s-maxage` or `CDN-Cache-Control`, not by `max-age` alone (to confirm then), so the web route adds one at the current version.
  - **Tests:**
    - 17 for the formats and the JPEG segments;
    - 18 for the endpoints: each format, the metadata, the versions and their caching, the refusals, removing, one key per business, the secret and the rate limit;
    - 4 for Row-Level Security on `widget_logos`, which 8.3a1 didn't have.
  - **Size:** about 415 changed lines outside tests. `schema.d.ts` regenerated.
  - **Checks:**
    - API: ruff, format, mypy and pytest against Docker (732 passed); the test container had stopped and was started again.
    - Web: lint, type check, i18n (1113 keys), Vitest (398 tests) and the build (on its second run, past Next.js's notice).
  - **Still open, for Carlos:** the key's length (v109).

  Next: 8.3d (the widget's channel spec, the embed token and the widget's visitor endpoints; ADR 0009). Follow-up: copy v100–v110 to the Spanish plan.

- **2026-11-20 (v111)** — Sub-phase 8.3d done, on the branch `feat/8.3-widget`: the widget's visitor path. **The API side of 8.3 is complete.**
  - **Decided by Carlos:** the widget's key keeps its 20 hexadecimal characters (v109); "Who is who" now says so.
  - **The embed token** (`visitor/tokens.py`):
    - `e1.<key>.<site, base64url>.<issued at>.<HMAC-SHA256>`, signed with `VISITOR_TOKEN_SECRET` and valid 12 hours;
    - each kind of token starts with its own version, which the signature covers, so a visitor token is never read as an embed token, nor the reverse.
  - **The widget's channel spec** (`widget_spec`):
    - found by its key (`BusinessService.find_by_widget_key`, from 8.3c);
    - unknown keys counted together under `widget:unknown`, 404 `WIDGET_NOT_FOUND`;
    - stored in the `widget` channel;
    - open while it's on and has sites. With a site, only while that site is on the list (`SITE_NOT_ALLOWED`); a site the token couldn't vouch for gets `EMBED_TOKEN_EXPIRED`.
  - **The spec changes from 8.3b:** each request builds its own (`link_spec(slug)`, `widget_spec(key, site)`), with the business as the visitor named it, since the widget's open check depends on the request's site. `is_on` becomes `check_open`, which can raise a reason of the channel's own.
  - **The endpoints,** under `/visitor/widget`, internal secret only:
    - **`GET /{key}/frame`:** the bubble's name (for its label, «Abrir el chat con …»), color and corner, and the sites. It answers only while the widget answers: on, with sites, named, owner on the list and questions left this month. Otherwise 403 `CHAT_NOT_AVAILABLE`, the same for every reason, so the loader draws no bubble and a stranger can't tell a used month from a closed widget (a decision of this kick-off).
    - **`GET /{key}?locale=&site=`:** the window's page (the link's fields) and an embed token for that site; a site off the list gets 403 `SITE_NOT_ALLOWED`.
    - **`POST /{key}/questions`:** the link's order, with the embed token checked where the path checks that the channel answers. A token that isn't valid for this widget (altered, expired, another widget's, a visitor token) gets 403 `EMBED_TOKEN_EXPIRED`; a site removed meanwhile gets 403 `SITE_NOT_ALLOWED`. Neither counts toward the month, and the spam guard still sees them first.
  - **The link's page** (`GET /visitor/link/{slug}`) gains `logo` (the key and the version for `askit.site/logos/…`) and `color`, as the widget's does.
  - **Docs:**
    - ADR 0009, the widget: the key, the sites, the two barriers, the frame and the alternatives;
    - rules 8 (the widget on the visitor path, and the logos) and 16 (the sites checked by `frame-ancestors` and the embed token, not by Origin/Referer).
  - **Tests:** 29 new:
    - 9 for the embed token;
    - 19 for the widget's endpoints: the frame, every closed case, the page and its token, a site off the list, an answer in the widget channel, five bad tokens, a removed site, unknown keys and the spam guard, a link chat continued from the widget, and the secret;
    - 1 for the link's logo and color.

    8.2's page test now expects the two new fields.
  - **Size:** about 380 changed lines outside tests, plus the ADR and the rules. `schema.d.ts` regenerated.
  - **Checks:**
    - API: ruff, format, mypy and pytest against Docker (761 passed).
    - Web: lint, type check, i18n (1113 keys), Vitest (398 tests) and the build (on its second run, past Next.js's notice).

  Next: the Vercel spike (Carlos pushes a throwaway branch for a preview; it measures the proxy's lookup for 8.3e's timeout), then 8.3e. Follow-up: copy v100–v111 to the Spanish plan.

- **2026-11-20 (v112)** — The 8.3 spike's Vercel half, on a throwaway preview (branch `chore/8.3-vercel-spike`, never merged).
  - **What ran:**
    - A `/spike-lookup` branch in `proxy.ts` timed, inside the function, one lookup through the server-only API client: `GET /visitor/link/{slug}` for an address no business has, so one read, with nothing written or counted. It also timed the API's `/health` on its own.
    - Previews use the production API, so the calls reached it and Neon `main`, read only, with Carlos's approval.
  - **Where:** the function ran in `iad1` (Washington, D.C.), the same US East region as Railway and Neon `main` (`aws-us-east-1`).
  - **Results, the lookup as timed inside the function:**
    - **warm, 20 calls in a row:** median 35 ms, p90 57 ms, at most 88 ms; `/health`, median 19 ms;
    - **the first call after the deploy:** 845 ms; Neon `main` probably woke with it;
    - **with Neon `main` suspended** (checked idle first) **and the function cold:** 1,207 ms, then 59, 45 and 31 ms for the next three calls.
      - Seen from Carlos's browser, that first call took 2.6 s in all. The function's own cold start adds about 1.2 s, which no timeout in the proxy can cover.
  - **Decided: 3 s for 8.3e's lookup,** about 2.5 times the worst one measured and under the 8 s cap.
    - On a timeout, `/embed` fails closed and `/c` answers as 8.2's page does.
    - In the widget, the loader's check (8.3g) reads the database before the window opens, so the window's lookup usually finds Neon awake.
  - **Not carried over:** none of the spike's code reaches `feat/8.3-widget`. The preview stays behind Vercel Authentication, and the branch is kept as history.

  Next: 8.3e. Follow-up: copy v100–v112 to the Spanish plan.

- **2026-11-20 (v113)** — Sub-phase 8.3e done, on the branch `feat/8.3-widget`: the widget's window, which shows only inside a frame on its own site.
  - **Decided by Carlos at the kick-off:**
    - the window's `frame-ancestors` names only its own site, not the whole list (ADR 0009 and rules 16 updated);
    - the shell is the window of 2f as it opens, plus its loading and error states. Asking, closing and the messages with the loader come in 8.3f.
  - **The headers** (`next.config.ts`):
    - `X-Frame-Options` and `frame-ancestors 'self'` on every path but `/<locale>/embed/…`; the other three on every path.
    - A unit test runs the config through Next's own matcher (`unstable_getResponseFromNextConfig`).
  - **The proxy** (`src/proxy.ts`), before Clerk and next-intl, on every path under `/<locale>/embed/`:
    - a page load (GET or HEAD, RSC requests included) asks `GET /visitor/widget/{key}/frame`, waiting at most 3 s (v112);
    - the window loads only when `?site=` is exactly an origin on the business's list. Its `frame-ancestors` then names that site;
    - **otherwise no page, with `'none'`:**
      - 403 for a top-level visit (`Sec-Fetch-Dest: document`), a missing or malformed site, a site off the list, or a widget that doesn't answer;
      - 404 for a path that names no key, or an unknown key;
      - 503 when the API doesn't answer in time;
    - a server action (POST) passes without asking, with `'none'`.
  - **The window's page,** `/[locale]/embed/[key]`, in the `(visitor)` group, so it has no Clerk, no cookie and no Web Analytics:
    - `noindex, nofollow`;
    - 2f's window as it opens: the header with initials, name and ES / EN; the greeting and suggested questions; the notice; and «Funciona con askit»;
    - its skeleton, and the link's three states (not found, not available, load error).
    - It reads `GET /visitor/widget/{key}?locale=&site=`. The embed token that comes with it is used from 8.3f.
    - The logo comes with `askit.site/logos` in 8.3f; until then, initials.
  - **Shared with the link:**
    - its header, states, «Funciona con askit» and reload button moved to `components/visitor/` (`VisitorHeader`, `VisitorState`, `PoweredBy`, `ReloadButton`). The move is in this commit, since three files carry both changes.
    - «Funciona con askit» now opens Askit in a new tab, on the link too: inside a frame the landing can't show, and the chat stays.
  - **`/c`'s real 404 (8.2, Decided), dropped by Carlos:**
    - In a production build, the proxy's rewrite with status 404 came back as 200. With Cache Components the page's shell is sent with its own status (Next's `app-page-runtime`: `res.statusCode = cachedData.status`).
    - A rewrite to a path no page answers does give a real 404, but with the global bilingual page instead of the link's own.
    - So 8.2's soft 404 stays (200 + `noindex`), and the proxy asks nothing about `/c`. The Done-when and release checks now say so.
  - **Checked locally,** on a production build with the API on Neon `dev`:
    - every refusal, with curl;
    - with `http://127.0.0.1:5500` added for the test to the dev business's sites, and removed afterwards:
      - the window answers 200, with one `frame-ancestors` and no `X-Frame-Options`;
      - it shows in Chrome on a page on that site, and switches to English inside the frame;
      - Chrome refuses to show it on `127.0.0.1:5501`, even with the allowed site in its address;
      - a direct visit gets 403.
  - **Tests:** 81 new, for the widget's helpers, the proxy (the window, the link and its matcher) and `next.config.ts`'s headers.
  - **Size:** about 360 changed lines outside tests.
  - **Checks:** Web: lint, type check, i18n (1113 keys), Vitest (479 tests) and the build (on its third run, past Next.js's notice twice). The API didn't change.
  - **To check on Vercel** before the merge: on a preview of the branch, `curl` `/es/embed/…` for its headers, as the release checks do in production.

  Next: 8.3f (asking from the widget, the window's messages to the loader, and `askit.site/logos`). Follow-up: copy v100–v113 to the Spanish plan.

- **2026-11-20 (v114)** — 8.3f split in two at its kick-off, and **8.3f1** done, on the branch `feat/8.3-widget`: the business's logo and color.
  - **Approved by Carlos at the kick-off:**
    - the split. Turning the link's chat into the visitors' shared chat, plus everything else, passed the cap: 8.3f1 is the logo and the color, 8.3f2 asking and the messages;
    - the window's messages go only to its own site, the origin in `?site=` that the proxy checked, never to `*`;
    - 2f's two widget-only states keep their approved texts.
  - **`askit.site/logos/<key>?v=`** (`app/logos/[key]/route.ts`):
    - it reads the logo from the API with the internal secret and the visitor's IP (ADR 0008), through a new `apiGetFileAsServer`;
    - it passes on only a PNG, JPEG or WebP (502 otherwise);
    - at its current version: `Cache-Control: public, max-age=31536000, immutable` for browsers, and `CDN-Cache-Control: max-age=86400` for Vercel's CDN.
      - Confirmed in Vercel's docs (v110 left it open): its CDN keeps a function's response only by `s-maxage` or `CDN-Cache-Control`, not by `max-age` alone.
      - A day, not a year: a removed logo, or a deleted account's (8.7), leaves the CDN within a day.
    - at any other version, or none, `no-cache` and nothing at the CDN;
    - 404 for an unknown key or a business without a logo, 429 past the API's per-IP limit, 503 when the API doesn't answer; never cached;
    - the proxy's matcher leaves `/logos/` out, since next-intl would send it to a language.
  - **The logo** in `VisitorHeader`, so on `/c` and in the window: round, at 36 px (44 from a tablet up), next to the name, which says who it is, so the image is decorative. Without one, the initials as before.
  - **The color:**
    - a new token, `bg-business`, reads `--business-color`, with Askit's lime when it's missing (rules 13: theming through tokens, never fixed values);
    - `ChatComposer` takes the business's color for the send button, with a black or white icon, whichever has the higher contrast (`utils/color.utils.ts`). A value that isn't `#rrggbb` never reaches the style attribute;
    - the demo and Test my bot keep their dark button. The window's send button arrives with its composer in 8.3f2.
  - **Checked locally,** on a production build with the API on Neon `dev`, with a test PNG and the color `#b5502b` added for the test to the dev business, and removed afterwards:
    - with curl, `/logos` at its version (same bytes, both cache headers), at another version and without one (`no-cache`), and for an unknown key (404);
    - in Chrome, `/c` showing the logo in its header and the send button in terracotta with a white arrow.
  - **Tests:** 34 new, for the logo's route, its headers and statuses, its address, the send button's colors, the contrast, and the proxy's matcher.
  - **Size:** about 185 changed lines outside tests.
  - **Checks:** Web: lint, type check, i18n (1113 keys), Vitest (513 tests) and the build (on its second run, past Next.js's notice). The API didn't change.

  Next: 8.3f2 (asking from the widget, the window's messages to the loader). Follow-up: copy v100–v114 to the Spanish plan.

- **2026-11-20 (v115)** — Sub-phase **8.3f2** done, on the branch `feat/8.3-widget`: the widget answers, and its window talks to its loader.
  - **The visitors' shared chat:** the link's chat moved to `components/visitor/VisitorChat.tsx` and asks through the channel's server action, which it takes as a prop.
    - The link's page passes its action bound to its address (`askLinkQuestionAction.bind(null, slug)`); the action checks the address with the rest.
    - The window's `WidgetChat` passes the widget's, with its key and the window's embed token, which stays in the page's memory (ADR 0009).
    - What both channels share moved to `components/visitor/` (rules 4): the contact button, the frame with the language warning, the cookie, the contact links, retrying, and the API's errors as the chat's keys (`visitorAskErrorKey`, `visitorAskResult`).
  - **Asking from the widget:** `askWidgetQuestionAction` checks the key, the question and the embed token, then asks `POST /visitor/widget/{key}/questions` with the visitor's IP. Like the link's action, it sets the visitor cookie.
  - **Two more ways the chat closes** (`ClosingError`, with the link's "not available"): `EMBED_TOKEN_EXPIRED` and `SITE_NOT_ALLOWED`.
    - The question shows «Sin respuesta», with nothing to retry.
    - The card in place of the question box shows 2f's texts: «Tu sesión de chat venció · Recarga la página para seguir chateando» (clock) and «Este chat no está disponible en este sitio · Recarga la página para continuar». The second uses a new icon, `siteOff` (Lucide `GlobeOff`), labeled on the design system's page.
  - **The window, as in 2f:**
    - its header stays in view as the chat scrolls, with the close button («Cerrar el chat») in place of «Nuevo chat»;
    - the send button takes the business's color;
    - the rest is the link's phone layout, which a 380 px frame always gets.
  - **The messages with the loader** (`use-loader-messages.ts`), marked `{ source: "askit", type }`, never with what was asked or answered:
    - the window posts only to its own site, the origin in `?site=` that the proxy checked, never to `*`;
    - it takes only its parent's messages from that origin, and only in the expected shape (`loaderMessageSchema`);
    - **window → loader:**
      - `ready` when it loads. Added to the plan's three, for 2f's «No pudimos abrir el chat»: a refused window has no page, so the loader only knows by the missing `ready`;
      - `close` from the close button;
      - `unread` with each reply. The loader marks it while the window is closed;
    - **loader → window:** `open`, which focuses the question box.
    - **For 8.3g:** the loader focuses the iframe before it posts `open`.
  - **Checked locally,** on a production build with the API on Neon `dev`:
    - **in Chrome,** on a host page on `127.0.0.1:5500` that logs the window's messages, with the dev business's sites changed for the test and restored afterwards:
      - the window loads and posts `ready`;
      - a suggested question gets its answer with its source, and `unread`;
      - the close button posts `close`;
      - `open` from the host puts the typing in the window's question box;
      - with the site taken off the list, the next question shows «Sin respuesta» and the «no disponible en este sitio» card.
    - **On `/c`:** the page looks as before. With the link turned off for a moment, a question gets the «no disponible» card, through the bound action.
    - One widget question reached DeepSeek, and it stays in the dev business's widget chats and month.
  - **Tests:** 27 new: the visitors' helpers (the widget's error codes, the result, retrying), `closesChat`, and the widget's schemas, the loader's messages among them. The link's moved tests went with their helpers.
  - **Size:** about 590 changed lines outside tests. The helpers moved out of the link count twice; the chat itself is a rename with about 50 changed lines.
  - **Checks:** Web: lint, type check, i18n (1119 keys), Vitest (540 tests) and the build (on its second run, past Next.js's notice). The API didn't change.

  Next: 8.3g (the loader, `askit.site/widget.js`). Follow-up: copy v100–v115 to the Spanish plan.

- **2026-11-20 (v116)** — Sub-phase **8.3g** done, on the branch `feat/8.3-widget`: `askit.site/widget.js`, the loader a business pastes into its site.
  - **Approved by Carlos at the kick-off:**
    - askit.site confirms the site by the `Origin` its browser sends;
    - the loader's texts come from the messages, in the visitor's language;
    - the loader waits 10 s for the window's `ready`.
  - **The confirmation,** `askit.site/api/widget/<key>?locale=` (ADR 0009 updated):
    - it reads the request's `Origin`, which no script on the page can change, and checks it against `GET /visitor/widget/{key}/frame` with the proxy's 3 s wait;
    - only for a listed site does it answer: the bubble's name, color and corner, and its texts in `en` or `es`, from a new `widget` namespace that only the server reads;
    - the answer carries `Access-Control-Allow-Origin` for that site alone, `Vary: Origin` and `private, max-age=60`, so a reloaded page doesn't ask again and a change to the list arrives within a minute;
    - anything else gets no body and no CORS header, and the loader draws nothing: 403 (no Origin, a site off the list, a widget that doesn't answer), 404 (a key no widget has) or 503 (the API didn't answer in time).
      - A cold database past the 3 s leaves that one page view without a bubble; the measured worst case on Vercel is 1.2 s (v112).
  - **The loader** (`features/widget/loader/`, 8 kB, 3.5 kB gzipped):
    - it reads `data-key` from its own script tag, picks the visitor's language as the link reads Accept-Language, and asks askit.site;
    - with a confirmation, it draws the bubble in a closed shadow root, so the site's styles never reach it, nor its styles the site.
    - **2f's bubble:** 56 px in the business's color with a black or white icon, 24 px from its corner (16 on a phone).
      - Open, it turns into the window's close control.
      - A reply that arrives with the window closed adds the red dot, and the bubble's label says so.
    - **The window:** created on the first click, 380 × 640 above the bubble; up to 639 px wide it fills the screen and the bubble hides.
      - On a phone its height follows the `visualViewport`, so the question box stays above the keyboard.
      - It focuses the window and posts `open` once the window says `ready`.
    - **Without `ready` within 10 s:** 2f's «No pudimos abrir el chat» card, with «Cerrar» and «Reintentar», which creates the window again.
    - Text is always set as text, never as HTML. The script leaves no global name, runs once per page, and draws nothing when askit.site is out of reach.
    - **Rules 13:** it runs without the app's tokens, so its few colors are constants copied from `globals.css`, with a note saying so.
  - **Built by Vite** (`vite.widget.config.ts`, now a direct devDependency, the version Vitest had):
    - `npm run build:widget` writes `public/widget.js` as one IIFE for ES2019, and `prebuild` runs it, so CI and Vercel build it;
    - git and ESLint ignore the file; the web README lists the script.
  - **`/widget.js`** gets `Cache-Control: public, max-age=300` (`next.config.ts`, with its test).
  - **Checked locally,** on a production build with the API on Neon `dev`, with test business pages pasting the snippet and the dev business's sites changed for the test and restored afterwards:
    - **with curl:** `/widget.js` and its cache; the confirmation, for a listed site (200, CORS for it alone, Spanish texts) and another (403, no CORS).
    - **In Chrome, on `127.0.0.1:5500`:**
      - the lime bubble appears and opens the window above it;
      - a reply that arrived after the window was closed shows the red dot;
      - with the site taken off the list, opening shows the card after 10 s, and «Reintentar» opens the window once the site is back;
      - in a 390 px frame, the window fills the screen, the bubble hides, and closing brings it back.
    - **On `127.0.0.1:5501`,** off the list: no bubble, no element and no global.
    - One more widget question reached DeepSeek, in the dev business.
  - **Tests:** 32 new, for the loader's helpers (the languages match the app's), the confirmation route, and `/widget.js`'s caching.
  - **Size:** about 520 changed lines outside tests, plus the lockfile.
  - **Checks:** Web: lint, type check, i18n (1127 keys), Vitest (572 tests) and the build, with its `prebuild` (on its second run, past Next.js's notice). The API didn't change.

  Next: 8.3h (Widget & link, part 1). Follow-up: copy v100–v116 to the Spanish plan.

- **2026-11-20 (v117)** — Sub-phase **8.3h** done, on the branch `feat/8.3-widget`: Widget & link, part 1. The dashboard's tab opens.
  - **Approved by Carlos at the kick-off:**
    - `lean-qr` 2.7.4 (MIT, no dependencies) for the QR;
    - the texts 2f didn't draw, Spanish first: the address's errors («Usa minúsculas, números y guiones, de 3 a 40.», «Esa dirección está reservada. Elige otra.», «Esa dirección ya la usa otro negocio. Elige otra.», «No pudimos guardar la dirección. Vuelve a intentarlo.»), the switch's («No pudimos cambiar el enlace. Vuelve a intentarlo.») and «Copiado»;
    - **the CSP note,** which named only `script-src` and `frame-src`, now names `connect-src` too: since 8.3g the loader asks askit.site before drawing.
      - Its styles move to a constructed stylesheet (`adoptedStyleSheets`, a `<style>` where a browser has none), which a site's `style-src` doesn't block (ADR 0009).
  - **The page,** `/[locale]/widget`, the section's tab on, in a feature of its own, `features/widget-link/` with the `widgetLink` namespace.
    - It's apart from `features/widget`, the visitors' side, since each part of the app sends the browser only its own namespaces (plan, 7i).
    - Its title, skeleton and load error with «Reintentar».
    - 2f's three notices:
      - «Ponle nombre a tu negocio para publicar» with «Ir a Asistente»: the cards dim and their controls stay off;
      - «Tu asistente aún no tiene documentos listos» with «Ir a Documentos», from a read of the owner's documents;
      - «Este es un negocio de demo», without cards.
    - Two columns from a desktop up (the widget left, the link right and in view as the page scrolls); one below, the link first.
  - **The Public link card:**
    - **without an address:** the field with its prefix (`askit.site/c/`), checked with the API's rules and made lowercase before asking. The API's refusals say why: the format, a reserved word, or another business's address.
    - **with one:**
      - the link with «Copiar» and «Abrir el enlace»;
      - the QR drawn on the server, dark on white in both themes;
      - «Descargar QR», a PNG of about 600 px with its quiet zone (`askit-qr-<address>.png`), made on the server and embedded in the page.
    - **«Enlace activo»** applies at once (`PUT /widget/link`). It's off and disabled without an address; the notes and footnote follow the card's state.
    - The address rules (`PUBLIC_SLUG_*`) moved to `lib/site.constants.ts`, shared by the link and the section.
  - **The widget's card:** the line to paste (`askit.site/widget.js` with the key), «Copiar código», where to paste it, and the CSP note. Its switch, sites and look come with 8.3i.
  - **New in the design system:**
    - `CopyButton`, which says «Copiado» for two seconds, to screen readers too, and claims nothing if the browser refuses;
    - `Toggle` gains `disabled`;
    - the icons `copy`, `copied` and `info`, labeled on the design system's page.
  - **Checked locally,** on a production build with the API on Neon `dev`:
    - **the loader under a strict CSP** (`style-src 'none'`, askit.site in `script-src`, `connect-src` and `frame-src`): the bubble and the window work. Without `connect-src`, no bubble: the note is right.
    - **The section in Chrome,** with Carlos signed in, on a desktop in ES and EN:
      - «Copiar» says «Copiado»;
      - the switch turned off (stored) and on again;
      - with the dev business's address cleared for the test, «ab» got the format error and «admin» the reserved one, and «Negocio-Dev» saved as `negocio-dev`, so the card showed its QR again;
      - «Descargar QR» gives `askit-qr-negocio-dev.png` (537 bytes).
    - **Not checked:** phone and tablet widths, and dark mode, which the dashboard can't switch to yet (8.7). The cards use only tokens, and the QR stays dark on white.
    - The dev business's data is as it was.
    - **Locally,** the API takes dashboard sessions only from `localhost:3000` (`ALLOWED_ORIGINS`): a build checked on another port gets 401.
  - **Tests:** 20 new, for the section's addresses, the snippet, the QR, the address errors, the notices and the address's rules. The dashboard's list of pages now has `/widget`.
  - **Size:** about 610 changed lines outside tests, at the cap as planned, plus about 125 lines of texts.
  - **Checks:** Web: lint, type check, i18n (1171 keys), Vitest (592 tests) and the build (on its second run, past Next.js's notice). The API didn't change.

  Next: 8.3i (Widget & link, part 2: the sites, the look and the preview). Follow-up: copy v100–v117 to the Spanish plan.

- **2026-11-20 (v118)** — 8.3i split in two, and sub-phase **8.3i1** done, on the branch `feat/8.3-widget`: the widget's form, with its switch and its sites, saved with «Guardar cambios».
  - **Approved by Carlos at the kick-off:**
    - the split (8.3i1, the sites and saving; 8.3i2, the look and the preview) and the logo saved with «Guardar cambios» (Phase 8, 8.3, "Decided at 8.3i's kick-off");
    - the texts 2f didn't draw, Spanish first: the domain error generalizes 2f's (the typed value in «», and «tusitio.com» as the example); «Ese sitio ya está en la lista.», «Ya tienes 20 sitios. Quita uno para agregar otro.» and «No pudimos guardar los cambios. Vuelve a intentarlo.»
  - **One form for the widget** (`WidgetSettingsForm`, a context for the section only, rules 11): the switch, the sites, and color and side, which pass through unchanged until 8.3i2. «Guardar cambios» sends them together to `PUT /widget/settings` and the page takes back what the API kept.
  - **«Widget activo»** in the widget card's header, saved with the rest.
  - **The «Sitios permitidos» card:**
    - the sites without `https://`, each with «Quitar» (its label names the site); the focus moves to the next site, or to the field once none is left;
    - «0 de 20», and without sites 2f's amber dot: «Aún no hay sitios: el widget no aparece en ninguno.»;
    - **the field** takes a domain or a whole address and keeps its origin, with the API's rules (`allowed_origin`) and the same cases in its tests: «laterraza.co/carta?mesa=4» becomes `https://laterraza.co`, and an IP, `http://`, another port, credentials or a single word are refused. Its errors: not a domain, already on the list, the list full.
    - **«Agregar también www…»** after a domain added without it, for two labels or a country's second level (`laterraza.com.co`), never for a subdomain.
    - **Local sites:** only when askit.site itself runs on `localhost`, the field also takes `http://localhost` and `http://127.0.0.1` with a port, which only an API with `WIDGET_LOCAL_ORIGINS` accepts.
  - **Saving:**
    - on a desktop, a card under the link's; on a tablet, a bar at the bottom of the screen; on a phone, above the sections in the bottom bar, as the Assistant's;
    - its status: «Todo está guardado.», «Tienes cambios sin guardar.» with the amber dot, or «Ponle nombre a tu negocio para publicar.» with the button off;
    - «Guardando…», then the toast «Cambios guardados.» or the error. A site the API turns down (`INVALID_ORIGIN`, by its place in the list) is named in the toast.
  - **The skeleton** gains the sites card. **New in the design system:** the `add` icon (Lucide's `Plus`), labeled on its page.
  - **Checked locally,** on a production build with the API on Neon `dev`, in Chrome with Carlos signed in:
    - «laterraza» got the domain error; «laterraza.co/carta?mesa=4» was added as `laterraza.co`, with «Agregar también www.laterraza.co», which added it; «https://LaTerraza.co» got «Ese sitio ya está en la lista.»; «127.0.0.1:5500/index.html» was added as `http://127.0.0.1:5500`;
    - saving stored the three origins in Neon `dev`, with the toast, and a reload showed them;
    - **end to end:** the bubble appeared on a test page on `127.0.0.1:5500`, added from the card, and not on `127.0.0.1:5501`;
    - the switch off showed «Tienes cambios sin guardar.» and on again «Todo está guardado.»;
    - with the API restarted without `WIDGET_LOCAL_ORIGINS`, saving named «http://127.0.0.1:5500» in the error toast, for 4 s;
    - in same-origin frames of 834, 390 and 360 px: the tablet's bar and the phone's bottom bar with the amber status; in English, the twin of `mi-negocio.com.co` wraps on a 360 px phone;
    - **not checked live:** the state without a name, which needs the dev business's name cleared; it uses the same `has_name` as 8.3h's notice.
    - The dev business's data is as it was: the widget on, no sites, `#c7f33c`, right.
  - **Tests:** 64 new, for the sites' origins (the API's cases, and the local ones), how a site is listed, a new site's errors, the "www" twin, unsaved changes, the API's refusal and the form's schema.
  - **Size:** about 570 changed lines outside tests, plus about 60 lines of texts.
  - **Checks:** Web: lint, type check, i18n (1193 keys), Vitest (656 tests) and the build (on its second run, past Next.js's notice). The API didn't change.

  Next: 8.3i2 (the look and the preview). Follow-up: copy v100–v118 to the Spanish plan.

- **2026-11-22 (v119)** — 8.3i2 split in two, and sub-phase **8.3i2a** done, on the branch `feat/8.3-widget`: the «Apariencia» card.
  - **The split:** written whole, 8.3i2 came to about 680 changed lines outside tests, past the cap. Carlos chose two sub-phases: 8.3i2a, the look; 8.3i2b, the preview, already written and set aside.
  - **The «Apariencia» card** (2f), under the sites, saved with «Guardar cambios» like the rest; without a name, a disabled fieldset turns off all its controls.
    - **Color:** a new `ColorField` in the design system: the swatch, the code to type and the five suggested (Lima de Askit, Negro, Terracota, Azul, Verde) as radio buttons.
      - What's typed applies once it's a whole color, with or without `#`, in either case, kept in lowercase as the API keeps it.
      - What can't become a color shows «Escribe el color así: #c7f33c.»; leaving the field puts the current color back.
    - **Side:** «Izquierda» or «Derecha», with the existing `SegmentedControl`.
    - **Logo:** «Elegir archivo» in 2f's dashed box, then the image with «Cambiar» and «Quitar».
      - The browser checks the file before taking it: its extension, as the API does (PNG, JPG or WebP), its size (256 KB) and that it decodes. Each has its approved error.
      - The chosen file shows from the browser until it's saved.
  - **Saving:** «Guardar cambios» uploads the new logo (`PUT /widget/logo`, multipart, through a server action) or removes it (`DELETE /widget/logo`) first; if the API refuses it, nothing else is saved and the toast says why. Then it saves the settings, only if they changed.
    - A new `apiPutFileAsOwner` in the API client, for files a server action can carry (under 1 MB).
  - **New in the design system:** `ColorField`, and the `image` icon (Lucide's `Image`), labeled on its page.
  - **Checked locally,** on a production build with the API on Neon `dev`, in Chrome with Carlos signed in:
    - Terracota from the suggested, «lima» typed (the error), «1D4ED8» typed (kept as `#1d4ed8`, with Azul marked), and «Izquierda»: «Tienes cambios sin guardar.»;
    - the logo: a GIF got the format error, a 300 KB PNG the size one, a damaged PNG «No pudimos leer esa imagen. Prueba con otra.», and a valid PNG showed with «Cambiar» and «Quitar»;
    - saving stored the color, the side, `http://127.0.0.1:5500` and the logo in Neon `dev`, and the card showed the logo from `/logos/<key>?v=`;
    - **end to end:** on `127.0.0.1:5500` the bubble showed blue on the left, and its window the logo and the blue send button;
    - removing the logo and the site, Lima and «Derecha» saved the dev business back as it was, the logo deleted.
  - **Tests:** 32 new, for typed colors, the logo's checks and the API's logo refusals.
  - **Size:** about 470 changed lines outside tests, plus about 50 lines of texts.
  - **Checks:** Web: lint, type check, i18n (1218 keys), Vitest (688 tests) and the build (on its second run, past Next.js's notice). The API didn't change.

  Next: 8.3i2b (the preview). Follow-up: copy v100–v119 to the Spanish plan.

- **2026-11-22 (v120)** — Sub-phase **8.3i2b** done, on the branch `feat/8.3-widget`: the widget's static preview. With it, the Widget & link section is complete.
  - **What it shows** (2f), as the form is set, saved or not, always light (`data-theme="light"`), and as an image for screen readers:
    - a sketch of a site, with the first allowed site on top, or «tusitio.com»;
    - the window, on the chosen side: the logo (or the file just chosen) or the initials, and the business's name;
    - the greeting the widget's visitors get, in the dashboard's language: the owner's, or in its other language, or Askit's (`GET /assistant`);
    - **their first two suggested questions,** from `GET /suggested-questions`, as Test my bot gets them. The model may write Askit's first, so only they wait, in a Suspense boundary, and saving doesn't ask again. 2f's miniature showed two; the window shows up to four.
    - the send button and the bubble in the business's color, with a black or white icon.
  - **Where it shows:**
    - on a desktop, a card under the link's. «Guardar cambios» goes under it and stays at the bottom of the screen until the page reaches it; on the way, it covers the preview's lower part;
    - below a desktop, a sheet opened by «Vista previa» in the tablet's bar and in the phone's bottom bar, as the Assistant's (design 2d).
  - **Texts:** 2f's title, subtitle («Para probar respuestas, usa Probar mi bot.») and «Siempre en modo claro, como el widget.», plus «Cerrar vista previa».
  - **Checked locally,** on a production build with the API on Neon `dev`, in Chrome with Carlos signed in, nothing saved:
    - the preview showed La Terraza's own greeting and its first two suggested questions, in lime on the right;
    - Terracota, «Izquierda», a logo and `laterraza.co` changed it at once: the site on top, the window on the left with the logo, the send button and the bubble in terracotta;
    - in 834 and 390 px frames, «Vista previa» opened the sheet, with its close button;
    - with the dashboard forced dark, the sheet turned dark and the preview stayed light;
    - the dev business's data is as it was.
  - **Tests:** 3 new, for the greeting's languages.
  - **Size:** about 265 changed lines outside tests, plus about 15 lines of texts.
  - **Checks:** Web: lint, type check, i18n (1223 keys), Vitest (691 tests) and the build (on its second run, past Next.js's notice). The API didn't change.

  Next: 8.3j (legal: the policies, Spanish first and approved before the code). Follow-up: copy v100–v120 to the Spanish plan.

- **2026-11-22 (v121)** — Sub-phase **8.3j** done, on the branch `feat/8.3-widget`: the widget's legal texts. Carlos approved the Spanish drafts on 2026-11-22; Claude translated them. **8.3 is complete** and ready to merge with its release steps (8.3, Release).
  - **The privacy policy:**
    - What we collect: the chats bullet names the widget, and neither the chat pages nor the widget load Web Analytics;
    - Chats with a business's assistant (`#chats`, where the notice leads):
      - the opening paragraph presents the widget, a chat bubble on the business's own website;
      - What we keep: in the widget, not the website you wrote from either;
      - Who sees them: the business, split between its link and its widget;
      - **a new bullet, «En la página web de un negocio»:** askit.site loads the bubble; the browser tells it which site you're on, it checks the business allowed it, and doesn't keep the address. The window's permit, signed by Askit for that site, lives only in its memory for up to 12 hours, and each question checks the site again. The widget sets no cookies on the business's page;
      - To stop abuse: in the widget the browser keeps the cookie apart for each website; some browsers block it, the chat still answers, and abuse is stopped with the IP alone;
      - the deletion request names the link or the business's website;
    - What we use it for: in the widget, also to check the website is allowed;
    - Cookies: `__Host-askit_vid` is kept apart per website in the widget, may be blocked without breaking the chat, and is the only cookie of a business's chat, on its link or in its widget.
  - **The data policy:**
    - Scope: askit.site and Askit's widget on businesses' websites; until Pro, only Askit publishes assistants on a link or in a widget;
    - Data we process: the chats on the link or in the widget, not the website you wrote from; the cookie in the widget; and a new paragraph, «Widget en la página web de un negocio», on the site's address and the permit;
    - Authorization: writing after the notice, on the link or in the widget;
    - Processing and purposes: checking, in the widget, that the website is allowed;
    - Processors: Vercel hosts the website and the widget, and counts visits to the site;
    - Security: the widget's permit is signed by Askit and only works for the allowed site, and the window only opens inside those sites.
  - **Unchanged:** retention, sharing, rights, minors and changes, which already speak of businesses' chats in general.
  - **Dates:** the privacy policy, the data policy and `DATA_POLICY_VERSION` (API, first) are dated 2026-11-22. If 8.3 merges on another day, all three move to that day (8.3, Release).
  - **Checked in code before writing:** «Más información» in the notice opens in a new tab from the widget; the cookie is `Partitioned` and `SameSite=None` there; showing the bubble sends the API no IP, which only the logo and the questions carry, as on the link.
  - **Checked:** the built pages carry the new texts and the date in both languages (`/es/privacy`, `/en/privacy`, `/es/data-policy`, `/en/data-policy`).
  - **For the lawyer, before 8.4:** loading a business's page sends askit.site the site's address (and the IP, as any request) before any notice, technically and without storing it; and whether each business must mention Askit in its own site's privacy notice.
  - **Checks:** API: ruff, format, mypy and pytest against Docker (761 passed). Web: lint, type check, i18n (1223 keys), Vitest (691 tests) and the build (on its second run, past Next.js's notice).

  Next: the 8.3 merge with its release steps (8.3, Release), then 8.4. Follow-up: copy v100–v121 to the Spanish plan.

- **2026-11-23 (v122)** — Before the merge, at Carlos's request, an end-to-end check of 8.3 in his Chrome, and sub-phase **8.3k**, the fix it called for, on the branch `feat/8.3-widget`.
  - **The check** (2026-11-22), on a production build with the API on Neon `dev`, test pages on `127.0.0.1:5500` (on the list) and `:5501` (off it), and the dev business's data restored afterwards:
    - **Dashboard:** «Copiar código» put the exact snippet on the clipboard; sites, Terracota, «Izquierda», a logo, saving and the preview worked.
    - **Headers, with curl:** `/es` keeps its framing headers; `/embed` gets 200 with `frame-ancestors` naming only the site, 403 for a top-level visit or a site off the list, and 404 for an unknown key; an unknown `/c` address keeps `noindex`; `/widget.js` is cached 5 minutes; the loader's confirmation carries CORS for the listed site alone; `/logos` is immutable at its version and `no-cache` at another.
    - **A visitor on 5500:**
      - the bubble in terracotta, on the left;
      - the window with the logo, the greeting, the suggested questions and the notice;
      - an answer with its source and the cited passage highlighted;
      - a refusal with «Escribir por WhatsApp»;
      - the unread dot with the window closed;
      - «Más información» in a new tab, on the new texts;
      - English after the warning;
      - a 390 px frame filled by the window;
      - the window working under a strict CSP.
    - **Refusals, none counted** (the month rose only with the 4 answered questions, 18 to 22):
      - no bubble on 5501;
      - both hand-made iframes blocked;
      - a site removed from a two-site list → «Este chat no está disponible en este sitio»;
      - an emptied list → «El chat no está disponible en este momento», since the widget stops answering before the site is checked;
      - a cached bubble without the site → the loader's «No pudimos abrir el chat» after 10 s;
      - an altered or made-up embed token → 403 `EMBED_TOKEN_EXPIRED`;
      - the widget off → 403 and no bubble.
    - **Conversations:** the widget's chats under «Widget», with no visitor data and not the site. `/c` shows the logo and the color.
  - **What it found:**
    - **A bug, fixed in 8.3k:** the window lost a conversation. Each answer set the visitor cookie, and setting a cookie in a Server Action makes Next.js render the page again, which asks the API for the window's data once more. That request failed once (a stale connection: it never reached the API), so the window showed «No pudimos cargar el chat» and the visitor lost the chat (the business still had it in Conversations). The link (8.2, in production) did the same, and a browser that drops the cookie inside a frame would render the window again on every answer.
    - **Not a bug:** two of about nine saves in the dashboard got a 500 (`DBAPIError`) from the API on the laptop to Neon `dev`, slow that day (each save took 6 to 10 s); one after the change was committed. Sentry shows none in production in 30 days, the API's tests pass, and saving again worked.
  - **8.3k, the fix:**
    - a new helper, `visitorCookieToSet`: the cookie only when the answer's token differs from the one the question carried. The API returns a valid token unchanged, so only a new visitor's first answer, or one after the token's 24 hours, sets it, and a browser that drops the cookie no longer renders the window again on each answer;
    - the link's and the widget's actions use it;
    - its test came first and failed before the fix.
  - **Checked again:** on the link, the first answer (a new token) rendered the page once and the second didn't; in the widget, with a token still valid, neither answer did. The dev business's data is as it was.
  - **Tests:** 3 new.
  - **Checks:** Web: lint, type check, i18n (1223 keys), Vitest (694 tests) and the build (on its second run, past Next.js's notice). The API didn't change.

  Next: the 8.3 merge with its release steps (8.3, Release), then 8.4. Follow-up: copy v100–v122 to the Spanish plan.

- **2026-11-23 (v123)** — 8.3 in production, design 2g approved, and the 8.4 kick-off.
  - **8.3 in production:**
    - Carlos merged it on 2026-11-23. 0011 ran in the pre-deploy: the dashboard shows the business's `public_key`.
    - **Checked after the deploy, read-only:**
      - the API answers `/health`, and `openapi.json` lists 8.3's routes; `/widget.js` is served with `public, max-age=300` and an ETag;
      - **curl:** `/es` keeps `X-Frame-Options: SAMEORIGIN` and `frame-ancestors 'self'`. `/embed` opened top-level gets 403, an unknown key 404, and Carlos's key from a site off its list 403, each with `frame-ancestors 'none'` and no `X-Frame-Options`. An unknown `/c` address keeps `noindex`. `/logos` without a logo gives 404 with `no-store`. The loader's config refuses a site off the list (403, no CORS). A visitor call without the secret gets 401, and `/docs` and `/redoc` give 404;
      - **the Widget & link section** in Carlos's dashboard, in ES and EN, light and dark, at 390, 834 and 1440 px: 2f's layout, the link first on tablet and phone, the preview light in dark mode, no sideways scroll. The window was maximized, so the three widths were drawn in same-origin frames;
      - the privacy and data policies show 2026-11-23 in both languages;
      - Sentry: no unresolved issues in 24 hours.
    - **Carlos's business:** the widget is on with no allowed sites, so it shows nowhere, and the link stays off until DeepSeek confirms in writing.
    - **Left pending (Carlos's decision),** for when there is an https test page:
      - the widget on a real site: the bubble, an answer with its source, `frame-ancestors` naming the site, and an altered token and a removed site refused without counting;
      - `/logos` immutable at its version (the business has no logo);
      - the browser matrix.
    - **Seen, not a bug:** Vercel's CDN keeps `widget.js` until the next deploy and sends its `Age`. Once that copy is older than 5 minutes, browsers revalidate it with its ETag (a 304) instead of reusing it; a new deploy still reaches every site at once.
    - **Follow-up:** in dark mode, the black color suggestion barely stands out from its card.
    - **Fixed in the plan:** 2f's screen checked, and 8.3 marked done.
  - **Design 2g approved** by Carlos: canvas "Askit · Fase 2g · Pagos", 39 boards in ES and EN, at 1440, 834 and 390 px.
    - **Decided by Carlos, in the brief:**
      - the demo's "Create your assistant" card shows for every account without Pro;
      - the limited dashboard keeps its sections in the navigation with a lock, and opening one leads to Billing.
    - **Proposed in the brief and approved with it:** Documents after paying; Polar's portal behind "Keep my plan", "Manage billing" and "Update payment"; "Reactivate" to `/pro`; `/pro`'s two columns, one on tablet and phone with the summary first; "Your dashboard" to each account's state (8.4, "Decided in design 2g").
    - **Drawn in the canvas, approved with it:**
      - **the demo:** the card is the view's dark card, with the bot on lime, a white «Crea tu asistente» and the price. The header gets «Crea tu asistente», or «Tu panel» for an account that has one; on a phone, only «Tu panel»'s icon fits. The daily limit card's «Volver a Askit» becomes «Crea tu asistente», or «Ir a tu panel»;
      - **the sign-up with Pro:** «Crea tu cuenta para activar Pro», with the price, and «¿Prefieres probar antes? Chatea gratis con La Terraza»;
      - **`/pro`:** «Qué incluye» (the landing's five, with «Pronto» on uncovered questions), «Cómo sigue» in three steps, and the summary: the final price with taxes, monthly billing, the refund, the box for the three texts with their date, «Continuar al pago» and a line on Polar. Its states: the box's red ring with «Marca la casilla para continuar.», «Abriendo el pago…», a red dot with «No pudimos abrir el pago…», «El plan Pro abre pronto» without asking for an email, and «Reactiva tu plan Pro» with the date the data is kept until;
      - **`/pro/setup`:** «Preparando tu asistente»; after about 20 s, «Está tardando más de lo normal», with «Revisar de nuevo» and the support email; «El pago no se completó», with «Volver a intentarlo»;
      - **Billing:** «Tu plan», with its status (an amber dot when it ends, a red one when a payment failed), the price, two dates and its buttons, beside «Recibos y reembolsos», or «Tus datos» once it ended. Comp shows «Incluido» alone. Loading, error, and «No pudimos abrir el portal de pagos…»;
      - **the dashboard:** a lime-pale «Pro» badge beside the business chip (on a phone, beside the name above the title), gone once the plan ended; the payment-failed notice at the top of every section, with «Ir a Facturación»; the limited dashboard's tabs with a lock, and its locked tools with a small lock badge;
      - **the landing in `pro` mode:** «Crea tu asistente» to `/pro` and «o prueba la demo gratis»; the billing line with taxes, Polar and the refund; the two new questions, «¿Cómo pago?» and «¿Puedo cancelar cuando quiera?»; and the agreement and the SIC in the footer.
    - **Texts:** approved as drawn, Spanish first, with the English on its boards. The agreement's final name comes from 8.4g's legal texts.
    - **Not drawn:** Polar's checkout and portal. Their sandbox screenshots join the canvas once the sandbox exists.
    - As in 2a–2f, the canvas is drawn in light mode only, and dark mode is checked in code.
  - **The 8.4 kick-off:**
    - **The legal check answers no,** as planned: 8.4g ships the Pro terms, both policies, refunds and the processing agreement, Spanish first.
    - **Order:** 8.4a–8.4d (API), 8.4e–8.4f (web), 8.4g (legal), 8.4h (the landing), then the merge with billing off.
    - **Needs from Carlos:**
      - before 8.4a, Polar's sandbox: an organization, the Pro product and a daily test product, a token in `apps/api/.env`, and the CLI signed in with `--sandbox`. 8.4a checks the real webhook payloads;
      - before 8.4b, the email claim in Clerk's development instance.
    - **Found:** Polar's seller application is still unchecked (Phase 3). Its review takes up to 14 days, and it gates opening billing.

  Next: 8.4a (migration 0012 and the webhook), once Polar's sandbox exists, on the branch `feat/8.4-billing`. Follow-ups: 8.3's pending checks; copy v100–v123 to the Spanish plan.

- **2026-11-24 (v124)** — 8.4a done: migration 0012 and the copy of Polar's subscriptions.
  - **Polar's sandbox,** set up with Carlos: organization `askit`; "Pro" at USD 19.99 a month, no trial, its text in EN and ES; a private "Pro daily (sandbox test)"; taxes included as the organization's default (the product page has no such setting: 8.4c checks it on a checkout); the portal's plan changes off (pausing was off); one subscription per customer. The token has the plan's five scopes and expires in 90 days. The CLI is signed in. **Found:** Carlos's Polar login also reaches another project's sandbox organization, so every call filters by `askit`.
  - **Migration 0012:** the five tables, with no `business_id` and no RLS. `askit_app` reads the five, writes `accounts`, `subscriptions` and `processed_webhook_events`, and deletes from none (a test checks the grants). Only the two tables 8.4a uses have models; `accounts` gets its model in 8.4b, the last two in 8.4d.
  - **`POST /billing/webhooks/polar`:**
    - checks size (1 MiB, 413), then the signature, before parsing anything;
    - answers 403 without a valid signature or more than 5 minutes off, and 202 to every verified delivery: repeated, ignored and stale ones included;
    - a signed body that breaks Polar's contract fails as an unexpected error (500, Sentry) and isn't recorded, so Polar's retry lands once the API is fixed;
    - out of the OpenAPI, and 404 without the four `POLAR_*` settings.
  - **The copy:** Polar's ids, the Clerk id (`customer.external_id`), the status, the period, the cancel dates, `past_due_at` and `modified_at`, which is Polar's creation time until the first change. The newest state wins in SQL (`modified_at`), so a late delivery never takes a subscription back.
  - **Settings:** the four `POLAR_*` go together; `BILLING_ENABLED` needs them; `BILLING_TESTER_IDS` refuses a comp account. A refused setting no longer prints its value: a check across variables would have printed all of them, secrets included.
  - **Checked against Polar's real deliveries** (API 2026-10), with a test API on port 8001 against the Docker database (Neon dev not touched, so 0012 can still change before 8.4d): Carlos paid a sandbox checkout with card 4242; then cancel, keep and revoke each updated the copy. Revoking leaves the status `canceled`, keeps the period, and sets `ended_at`. `modified_at` is empty until a subscription first changes. `past_due_at` is checked in the sandbox run before the merge (daily product, card 0341).
  - **Deviation:** `polar webhook listen` signs with Polar's first scheme (the secret's own UTF-8 bytes as the key), not Standard Webhooks, and sends no `webhook-api-version` header; its first deliveries got 403. The check now tries both keys, as Polar's SDKs do. Both come from the secret, so this is no weaker.
  - **Size:** about 660 lines outside tests, over the cap. As the plan allowed, `DEPLOYMENT.md`'s Polar section moves to 8.4c.
  - **Tests:** 61 new (signature against the Standard Webhooks example, the webhook, the grants, the settings).
  - **Checks:** API: ruff, format, mypy, and pytest (817 tests, the database ones against the `test-db` container, none skipped); 0012 downgrades and upgrades again; the OpenAPI exported from `.env.example` leaves `schema.d.ts` unchanged. The web didn't change.
  - **Follow-up, seen, not 8.4's:** `migrations/env.py` doesn't register the `channels` and `widget` models, so `alembic check` lists their tables.

  Next: 8.4b (access from the subscription), after the email claim in Clerk's development instance.

- **2026-11-24 (v125)** — 8.4b done: access from the subscription.
  - **Clerk, development instance:** the session token carries `email` (`{{user.primary_email_address}}`), set with Clerk's MCP at Carlos's request. Checked in a real token of Carlos's session: the claim is there and matches the account's primary email (not printed). Production gets it at the merge, as planned.
  - **The access helper** (`billing.helpers.account_access`, pure, ADR 0010):
    - **open:** comp; an active subscription, also one canceled for its period's end until that end; a failed renewal during 7 days from Polar's `past_due_at`;
    - **limited:** past the grace; unpaid or paused; an ended plan for 30 days from its end (a cancellation whose period passed counts as ended there, before its webhook);
    - **pending:** a checkout started in the last hour with no subscription from it yet (8.4c records it with the consent), or Polar's `incomplete`;
    - **none:** never paid, `incomplete_expired`, or an ended plan past its 30 days.
  - **Decided here (proposed in the kick-off):** the pending window is **one hour**, though Polar's checkouts last 24: the webhook arrives seconds after paying, and an abandoned checkout shouldn't keep "Setting up your assistant" for a day. A later payment is still confirmed by 8.4c's call. **The period** rolls to the next one of the same length when Polar's has passed and its renewal hasn't arrived, so a link doesn't stop at a renewal for a late webhook.
  - **The dashboard** (`get_dashboard_owner`) asks the helper: 403 `SUBSCRIPTION_PENDING`, `SUBSCRIPTION_ENDED` or `DASHBOARD_NOT_AVAILABLE`, before any business exists. Comp accounts never query billing's tables.
  - **`GET /billing/status?locale=`:** any signed-in account; access, comp, the subscription's status and dates, the grace's end and until when the data is kept. Once the account is open it keeps the email (updated if it changes) and the language (set once). An abandoned or pending checkout keeps neither.
  - **The link and the widget** answer while the owner's access is open, and count by its period (Polar's, or the calendar month for comp).
  - **`DATA_POLICY_VERSION`** moved to `core/legal.py`; the web's comment and README name it.
  - **Docs:** ADR 0010 (Polar as source of truth, the copy, the access states, the deletion order); rules 8, 14 and 16.
  - **Not 8.4b's, left as it is:** the web still knows only `DASHBOARD_NOT_AVAILABLE`. The two new codes reach only accounts with a subscription, which only testers can have, until 8.4e and 8.4f handle them.
  - **Tests:** 39 new: the helper at every edge (the period's, the grace's and the retention's last instant, a renewal not yet arrived, the pending hour), the status and what it keeps, the dashboard's gate, the link of a subscriber and of one who lost access, the email claim.
  - **Checks:** API: ruff, format, mypy, pytest (856 tests, the database ones against the `test-db` container). Web: lint, type check, i18n (1223 keys), Vitest (694 tests) and the build, which passed on its second run: Next.js now stops the first run of `build` and `dev` with a notice that 16.4.4 has a known vulnerability. `schema.d.ts` regenerated as CI does.
  - **Follow-up:** Next.js's security notice: upgrading Next.js is its own change, outside 8.4.

  Next: 8.4c (Polar's client, checkout, portal and confirm).

- **2026-11-24 (v126)** — 8.4c done: checkout, confirm and portal.
  - **`billing/polar.py`,** the only Polar client: `httpx`, `Polar-Version: 2026-10`, 10 s timeout. A refusal, an unexpected body or Polar unreachable is a `PaymentsError` (500, Sentry), logged with its path and status only.
  - **`POST /billing/checkout`** (internal secret, session and the buyer's IP): only testers while `BILLING_ENABLED` is off (403 `BILLING_NOT_OPEN`); both return URLs on an allowed origin exactly (422 `INVALID_RETURN_URL`); refused for an account with access or a live subscription (409 `SUBSCRIPTION_ACTIVE`), allowed after an ended plan. Polar first, then the consent (`DATA_POLICY_VERSION` and time), so Polar down records nothing. The IP goes to Polar, never stored.
  - **`POST /billing/checkout/confirm`:** a checkout of another account is 404 `CHECKOUT_NOT_FOUND`; paid, it copies the subscription through the webhook's save; answers `paid`, `processing` or `not_paid` with the access.
  - **`POST /billing/portal`:** Polar's customer session by the Clerk id, back to the given Billing URL; 404 `SUBSCRIPTION_NOT_FOUND` without a subscription (comp included).
  - **`GET /billing/status`** adds `can_subscribe` (for "Pro opens soon").
  - **Checked against the sandbox, with Askit's client:**
    - **Found:** a paid checkout doesn't name its subscription (`subscription_id` empty); the subscription names its checkout. Confirm looks it up by the Clerk id and `checkout_id`.
    - a checkout: USD 19.99 with `tax_behavior: inclusive`, tax 0; Polar keeps the IP. **Found:** the checkout opens in English though Askit sends `es`: Polar's checkout has no Spanish yet (already in the release list as "the Spanish checkout requested");
    - Carlos paid it (4242) with no webhook running; confirm copied it into the Docker database: `paid`, `open`, `active`;
    - canceled through Polar, the portal showed "Canceling" with "Keep subscription"; Carlos clicked it and Polar shows it active again, not canceling. The plan's check that the portal undoes a cancellation passes.
    - **Found for 8.4e:** Polar adds `customer_session_token` to the success URL: `/pro/setup` drops it from the address and never keeps or shows it.
  - **`DEPLOYMENT.md`:** the Polar section (organizations, products, tax, portal, token, webhook endpoint, local CLI and test cards, who can buy), its six variables, Clerk's email claim and self-deletion; moved here from 8.4a.
  - **Tests:** 28 new (the client against a mocked transport, checkout, confirm, portal, `can_subscribe`).
  - **Checks:** API: ruff, format, mypy, pytest (884 tests, the database ones against `test-db`). Web: lint, type check, i18n (1223 keys), Vitest (694), and the build on its second run (Next.js's notice). `schema.d.ts` regenerated.

  Next: 8.4d (the deletion core and its scripts).

- **2026-11-24 (v127)** — 8.4d split at the cap; 8.4d1 done: the deletion core.
  - **Split:** with the export, 8.4d came to about 650 lines outside tests. **8.4d1** (deletion, about 390) now; **8.4d2** (`export_business.py`) next. Carlos is asked to approve it at the hand-over.
  - **The deletion core** (`businesses.service.delete_owner_data`): under the business's storage lock, `FileStorage.delete_prefix` empties `businesses/<id>/` in R2 first; then, in one commit, the business (every table with its `business_id` follows by cascade), its address retired, and with the account, its billing rows (`accounts`, `subscriptions`), its demo counts and its tombstone, each deleted by its own package. A failure leaves every row; a rerun finds fewer objects or none and finishes. It refuses a demo business.
  - **`R2Storage.delete_prefix`:** lists and deletes by pages of 1,000, raises if R2 keeps any, and refuses a prefix without its slash, which would reach a longer id's objects.
  - **Retired addresses:** owned by the businesses package. 8.3's card answers `LINK_ADDRESS_TAKEN` (no new code for the web), 8.2's script refuses with "retired"; free again after 365 days.
  - **The webhook guard:** a subscription is kept only for an account with an `accounts` row (a checkout through Askit) and no tombstone; otherwise the delivery is only recorded (`unknown_account`).
  - **`delete_business.py`:** `--owner-user-id` (with `--with-account`, it prints Polar's customer, Clerk's user and `DASHBOARD_OWNER_IDS` as manual steps); `--list-ended` lists the businesses whose plan ended over 30 days ago (never comp, never one that never paid, never a demo), and `--apply` deletes them, never their accounts, and purges the tombstones older than 30 days. **Deviation:** the plan's `--list-ended` deletes; here it only lists until `--apply`, so the weekly run is never a surprise.
  - **Checked for real:** `delete_prefix` on the development bucket, on a throwaway prefix (3 deleted, 0 on the rerun, a neighbour kept); the script on the Docker database and the development bucket: 2 originals, the address retired, the account's rows gone, the tombstone, the manual steps; the rerun and `--list-ended` clean. The plan's own pre-merge run on Neon dev, with a forced R2 failure, stays in the release list.
  - **Docs:** `DEPLOYMENT.md`'s "Deleting a business's data (8.4)"; rules 16 (which package owns each 0012 table; deletion only through the core).
  - **Tests:** 10 new (the core's order, failure and rerun, with and without the account, the demo refusal, the ended list, retired addresses at 364 and 366 days in both places, the webhook guard).
  - **Checks:** API: ruff, format, mypy, pytest (894 tests, the database ones against `test-db`). The web didn't change.

  Next: 8.4d2 (`export_business.py`), once Carlos approves the split.

- **2026-11-24 (v128)** — 8.4d2 done: the export.
  - **Approved by Carlos:** the split of 8.4d into 8.4d1 and 8.4d2, and `--list-ended` listing until `--apply` (v127).
  - **The builder** (`businesses/export.py`, `export_owner_data`): one ZIP with a bilingual `README.txt`, the account (email, language, consent), its subscriptions and demo counts, the business, its assistant and channel settings, the widget's logo, its documents with their originals from R2, the passages without vectors, and the customers' conversations; each read through its own package's new reads. No vectors and no usage metrics. **Deviation:** the plan put the builder in the script; it lives in the businesses package so it's tested, and the script only calls it. 8.7d still moves it into Account's service.
  - **CSV:** UTF-8 with its mark, so a spreadsheet reads the accents; a text cell starting with `=`, `+`, `-`, `@`, a tab or a return gets a `'` first. Numbers, dates and JSON aren't touched.
  - **`export_business.py`:** writes `apps/api/exports/askit-<user>-<time>.zip`, a folder git now ignores, and prints only the name and size.
  - **Checked for real:** a throwaway business on the Docker database with one document whose original was in the development bucket: the ZIP had its 11 files and the original's bytes; then `delete_business.py --with-account` removed it, R2 included, and the ZIP was deleted. Its output now says "no link address" for a business without one, instead of "/c/(no address) retired".
  - **Docs:** `DEPLOYMENT.md`'s deletion section gains the export.
  - **Tests:** 13 new (formula cells, dates, numbers and JSON; the full ZIP; an account without a business).
  - **Checks:** API: ruff, format, mypy, pytest (907 tests, the database ones against `test-db`). The web didn't change.

  Next: 8.4e (`/pro` and `/pro/setup`).

- **2026-11-24 (v129)** — 8.4e split at the cap; 8.4e1 and 8.4e2 done: `/pro` and `/pro/setup`.
  - **Split:** the code came to about 865 lines outside tests, about 110 of them the `pro` copy in both languages. It goes in two commits of whole files: **8.4e1** (about 460: the feature's base, `/pro/setup` and the dashboard's route) and **8.4e2** (about 410: `/pro` and `PlanPrice`). 8.4e1 carries the shared files whole, `/pro`'s helpers and copy included, so neither commit needs part of a file. Carlos is asked to approve it at the hand-over.
  - **`/pro`** (design 2g) lives in the `(demo)` route group, so the demo's sign-up redirect and session check cover it:
    - the plan's card comes first on a phone and sits beside the lists from `lg`;
    - "Continue to payment" with the box unticked gives the box its 2 px red ring and message, and focus goes back to it; ticked, a server action opens Polar's checkout through `apiPostAsVisitor`;
    - an account with the dashboard goes there; "Pro opens soon" while billing isn't open for it; Resubscribe, with the date its data is kept until, after an ended plan. A status the API couldn't read still offers Pro, and the checkout call says what's wrong.
  - **`/pro/setup`:** Polar's success URL brings the checkout's id. The page first drops Polar's `customer_session_token` with a server redirect, then asks the API's confirm every 3 s:
    - the dashboard (`/documents`) once open;
    - "taking longer than usual" after 20 s, with "Check again" and the help address; polling stops at 10 minutes;
    - "the payment wasn't completed" for a checkout that ended unpaid.
    - Without a checkout id (the dashboard's route), the account's access decides.
  - **The dashboard:** `SUBSCRIPTION_PENDING` now sends to setup; `DASHBOARD_NOT_AVAILABLE` still to the demo. `SUBSCRIPTION_ENDED` is 8.4f's limited dashboard.
  - **`PlanPrice`:** the landing's price moved to `components/`, shared with `/pro`, where it is read as one label ("19.99 US dollars a month").
  - **Found and fixed in the check:**
    - starting a checkout keeps the account `pending` for an hour (8.4b), and `/pro` sent `pending` to setup: a buyer back from Polar's back button, or from "Try again", was stuck on the waiting page for that hour. `/pro` now offers Pro again, as the API already allowed (8.4c); the test came first;
    - both pages read the API before anything renders, so, like the demo's chat, they set `instant = false` (ADR 0005), as Next.js's development check asked.
  - **Checked in Chrome,** with a test API on the Docker database (Neon dev not touched) and Carlos's development account out of the comp list:
    - the unticked box, and Polar's checkout as sent: Pro, USD 19.99, no trial, back to `/es/pro/setup?checkout_id=…`;
    - Carlos paid (4242): back on setup, the token gone (a 307), two confirms, then `/documents` with the plan. Confirm copied the subscription with no webhook running (`active`, 24-11 to 24-12);
    - setup's waiting, slow and unpaid states, and "Try again" back to `/pro`;
    - "Pro opens soon" with billing off, "We couldn't open the payment" with the API down, English, and 390 and 834 px.
    - **Not checked live:** Resubscribe, which needs an ended plan (its helper is tested). The sandbox run before the merge has one after its revoke.
  - **Deviations:**
    - until 8.4f and 8.4g, two links lead nowhere: Billing (Resubscribe's breadcrumb) and the processing agreement (the consent);
    - Polar's checkout still opens in English (v126).
  - **For 8.4f:**
    - the account's email and language are kept by the first status read with access open (8.4b). After paying, setup goes straight to the dashboard, which doesn't read it yet: 8.4f's payment-failed notice reads the status on every dashboard page, and keeps them;
    - Polar's sandbox keeps Carlos's development account subscribed, for Billing and the portal.
  - **Tests:** 12 new (`proPage` with the pending case, `checkoutUrls`, `checkoutError`, `setupOutcome`, the dashboard's pending route).
  - **Checks:** Web: lint, type check, i18n (1266 keys), Vitest (706 tests) and the build. The API didn't change.

  Next: 8.4f (Billing, the limited dashboard, the payment-failed notice, the demo's CTAs and the sign-up's Pro intro).

- **2026-11-24 (v130)** — 8.4f split at the cap; 8.4f1 done: Billing.
  - **Approved by Carlos:**
    - the split of 8.4e into 8.4e1 and 8.4e2 (v129);
    - the split of 8.4f, about 1,000 lines, in three: **8.4f1** Billing, **8.4f2** the dashboard by plan, **8.4f3** the ways in;
    - the API change below;
    - the text for a failed renewal past its grace, which 2g didn't draw.
  - **API:** `account_access` also says until when the data is kept while a plan is canceled for its period's end (its end plus 30 days), so Billing's "Ends on" shows the date the rule computes (rules 14). Nothing that decides access reads it for an open plan. ADR 0010 says so.
  - **Billing** (`/billing`, design 2g), open from the rail and the side menu. The plan card shows its state (no dot; amber when ending; red when the payment failed), the price with taxes, a message, its dated rows and its actions:
    - **active:** the next charge and the questions, "Manage billing";
    - **ends on:** works until and the data kept until, "Keep my plan" and "Manage billing";
    - **payment failed, in its grace:** the failed charge and until when the link and the widget answer, "Update payment";
    - **past its grace, or unpaid:** the approved text ("...stopped on..."), without the date when Polar's status is unpaid;
    - **ended:** ended on and the data kept until, "Reactivate" to `/pro`;
    - **included** (comp): no charge, the calendar month, no portal.

    Beside it, receipts and refunds; once ended, "Your data", until when a copy can be asked for; nothing for comp. The portal opens in the same tab through a server action and comes back to Billing; a failure shows its red dot under the buttons.
  - **`StatusBadge`** takes no status, for a label without a dot (Billing's "Active", "Ended", "Included").
  - **Checked in Chrome,** with a test API on the Docker database and Carlos's development account, its sandbox subscription copied again through confirm (pytest had emptied the database):
    - active, then "Manage billing" opened Polar's sandbox portal;
    - ends on, payment failed in and past its grace, unpaid, and ended, each by writing the copy in the Docker database;
    - "Reactivate" to `/pro`'s reactivation, whose breadcrumb now leads back to Billing (v129's dead link);
    - included, with the account on the comp list;
    - the portal couldn't open, and the page couldn't load, with the API stopped;
    - English, 390 and 834 px, dark mode, and Billing in the side menu.
    - **Not checked live:** the loading skeleton, the same `Suspense` fallback as the other sections. Next.js's navigation inspector doesn't work on a blocking route like the dashboard.
  - **Deviations:**
    - the page title is the dashboard's, as on Documents, without 2g's breadcrumb with the business's name;
    - "couldn't load" is the dashboard's shared `LoadError` (a red left border and "Try again"), not 2g's red dot with a dark button;
    - the ending pill's short date is Intl's ("Termina el 24 dic", "Ends Dec 24");
    - "Opening the portal…" is new: 2g drew no state while the portal opens.
  - **Seen, for 8.4f2:** a limited plan gets no business from the API (403 `SUBSCRIPTION_ENDED`), so the chip disappears and the other sections fail to load until the limited dashboard.
  - **Tests:** API 1 new; web 8 new (`billingPlan` in each state, `portalReturnUrl`), and the dashboard's paths with Billing.
  - **Checks:** API: ruff, format, mypy, pytest (908 tests, the database ones against `test-db`); the OpenAPI didn't change (`schema.d.ts` compared as CI does). Web: lint, type check, i18n (1308 keys), Vitest (714 tests) and the build.
  - **Size:** about 556 lines outside tests, 112 of them copy.

  Next: 8.4f2 (the dashboard by plan).

- **2026-11-24 (v131)** — 8.4f2 done: the dashboard by plan.
  - **Approved by Carlos:** the limited dashboard without the business chip (the API gives an ended plan no business, ADR 0010), and the locked card's text when a failed payment limits the dashboard, which 2g didn't draw.
  - **`PlanGate`** wraps the content of every section but Billing, inside its `Suspense`, so the skeleton still shows at once:
    - once only Billing is open, the section's title and the locked card, without asking the API for the section's data;
    - during a failed renewal's grace, the notice above the page.

    The layout reads the plan alongside the access, once per request. The sections of 8.5 and 8.6 wrap theirs too.
  - **The notice** (in the grace): until when the link and the widget answer, and "Go to Billing".
  - **The locked card:** "Your Pro plan ended", with until when the data is kept; or, for a renewal not charged past its grace (or unpaid), the approved text.
  - **The navigation:** `SUBSCRIPTION_ENDED` limits the dashboard. The tabs, the bottom bar, the rail and the side menu lock every built page but Billing (and Account, from 8.7); pages still to come keep "Coming soon". A locked page still opens, to say why. `SideMenu` now shows a hint on a link too ("Locked").
  - **The Pro badge** beside the business while the plan is open, comp included.
  - **Checked in Chrome,** with a test API on the Docker database:
    - in the grace, the notice on Documents, Conversations and Test my bot, and none on Billing;
    - ended and unpaid: the locked cards and the locks, no badge, no chip, and Billing open inside the limited dashboard;
    - active: the badge, no notice;
    - English, 390 and 834 px, dark mode, and the side menu.
  - **Deviations:**
    - the notice sits above the page's title, not below it: each page draws its own title;
    - the badge shows from tablet up. On a phone the header has no room left for the business's name; 2g puts it on a name line our pages don't have;
    - pages still to come keep "Coming soon" in the limited dashboard instead of a lock;
    - no business chip in the limited dashboard (approved).
  - **Found, not 8.4's:** 8.3's `widgetLink.widget.help` writes `</body>`, which next-intl reads as an unmatched closing tag, so Widget & link shows the message's key in both languages. A `fix(widget)` follows apart: the text escaped, and a test that parses every message.
  - **Tests:** 6 new (`sectionPlan`, `isLockedLink`, the limited access).
  - **Checks:** Web: lint, type check, i18n (1318 keys), Vitest (720 tests) and the build. The API didn't change.
  - **Size:** about 280 lines outside tests.

  Next: 8.4f3 (the ways in).

- **2026-11-24 (v132)** — 8.4f3 done: the ways in. 8.4f is complete.
  - **Before it, a `fix(widget)`** for v131's finding, in its own commit:
    - `widgetLink.widget.help` writes `'</body>'`, escaped, so development shows the text instead of the key. Production showed it right: there a message without values isn't compiled.
    - A new test compiles every message in both languages, except `auth.clerk`, which Clerk formats itself. A broken message now fails CI.
  - **The demo's card** (2g), above the businesses for every account without a dashboard (access `none`): "Create your business's assistant", "Create your assistant" to `/pro`, and the price. It replaces the lock notice and its `?from=dashboard`: the dashboard now sends an account without one to `/demo`.
  - **The demo's header:**
    - "Create your assistant" for an account without a dashboard, from tablet up (on a phone the card carries it);
    - "Your dashboard" for one with, to its state: the dashboard, "Setting up your assistant", or Billing when limited; only its icon on a phone;
    - it streams in its own `Suspense`, so the header doesn't wait for the plan.
  - **The day's limit card:** "Create your assistant" to `/pro`, or "Go to your dashboard", instead of "Back to Askit".
  - **The sign-up for Pro** (Clerk's `redirect_url` is `/pro`, which src/proxy.ts sets for a signed-out visitor of `/pro`): Pro's intro with the price, and under Clerk's card "Rather try it first? Chat with La Terraza for free". It declares `instant = false`, since the intro depends on the address.
  - **Checked in Chrome,** with a test API on the Docker database, where a demo business and the day's questions used up were written:
    - without a dashboard: the card, the header's button and the limit card's;
    - "Your dashboard" to Documents with an open plan and to Billing with an ended one, and the limit card's "Go to your dashboard";
    - 390 px (no header button; the icon with a dashboard), 834 px, and English;
    - the sign-up's intros through their server HTML, signed out: Pro's in both languages, and the demo's for any other `redirect_url`.
    - **Not checked live:** "Your dashboard" to setup for a payment on its way (its helper is tested), and the Pro sign-up's look: Clerk sends a signed-in browser on.
  - **Found and fixed in the check:** a `hidden` beside a button's own `inline-flex` didn't hide it on a phone (`cx` doesn't resolve Tailwind conflicts), so the header's buttons hide through a wrapper.
  - **Tests:** the fix: 2 (every message, en and es). 8.4f3: 11 new (`dashboardEntry`, `isProSignUp`); `demoPageSearchSchema`'s 4 go with it.
  - **Checks:** Web: lint, type check, i18n (1325 keys), Vitest (729 tests) and the build. The API didn't change.
  - **Size:** about 285 lines outside tests.

  Next: 8.4g (the legal texts, Spanish first, approved before the code).

- **2026-11-24 (v133)** — 8.4g done: the Pro plan's legal texts.
  - **Approved by Carlos** on 2026-11-24, Spanish first; Claude translated them. Also approved:
    - the agreement's name, «Acuerdo de transmisión de datos personales», the term of Colombian law (Decree 1074 of 2015, art. 2.2.2.25.5.2), in place of 2g's «Acuerdo de procesamiento de datos». In English it stays "Data processing agreement", and `/pro`'s box now names it;
    - refunding the first payment ends the plan that day, as a cancellation would;
    - the operator's NIT and phone.
  - **The terms:**
    - the operator by NIT and phone;
    - the stage (Pro is bought at `/pro` once it opens), accounts (one business per account), and the plan: the final price with taxes, its limits, Polar Software, Inc. as merchant of record, its checkout and receipts possibly in English;
    - two new sections: a failed payment or the end of the plan (7 days of grace, the data kept 30 days and deleted within the following 7, the link's address reserved 12 months), and the customers' data, where the business is the controller and Askit the processor under the agreement;
    - answers, acceptable use (the widget on others' websites), personal data and suspension.
  - **The refund policy:** the first payment refunded in full within 5 business days, the cancellation from Billing in Polar's portal, and how to ask.
  - **The privacy policy and the data policy:**
    - what the Pro plan and the business store, with Polar and Cloudflare among the providers;
    - who is responsible for each chat;
    - the authorization at `/pro`;
    - the new retention periods, the copy of the business's data, the security of the original files;
    - the "before Pro" promises replaced by an ordinary changes section.
  - **The agreement** (new page): parties, data and activities, purpose, the duties of each side, subprocessors and international transfer, retention, security, duration, governing law.
  - **Code:**
    - `LEGAL_PATHS.agreement` (the sitemap lists it), its page, its `LEGAL_SECTIONS`, the `agreement` link tag;
    - `OPERATOR` (NIT and phone) passed to every legal text;
    - `/pro`'s box links to the agreement, so v129's dead link now leads somewhere;
    - all five documents dated 2026-11-24, and `DATA_POLICY_VERSION` with them, the API first. They move to the merge day at the release, as planned.
  - **Pending, for the merge:** the operator's address. Decree 1377 of 2013 (art. 13) asks the data policy for it; until Carlos gives it, the texts name the domicile, Bucaramanga, as before.
  - **Checked:** every new message compiles in both languages (8.4f3's test); the built pages render the agreement, with its 11 sections, and the terms' new sections in Spanish and English; the sitemap lists the agreement.
  - **Size:** per language, 34 texts changed and 30 added (about 41,000 characters of approved copy); about 70 lines of code.
  - **Checks:** API: ruff, format, mypy, pytest (908 tests, against `test-db`, which came back empty after Docker restarted: `prepare_test_db.py` again). Web: lint, type check, i18n (1355 keys), Vitest (729 tests) and the build.

  Next: 8.4h (the landing in `pro` mode).

- **2026-11-24 (v134)** — 8.4h done: the landing in `pro` mode. **8.4's code is complete.**
  - **`LANDING_MODE=pro`** (design 2g):
    - the pricing's title and text, "Create your assistant" to `/pro` with "or try the free demo" under it, uncovered questions "Coming soon" until 8.5, and 2g's billing line (final price, Polar, the first payment refunded within 5 business days);
    - the FAQ adds "How do I pay?" and "Can I cancel anytime?", with the price formatted from `PRO_PLAN`.
  - **Claude's calls, as the kick-off said:**
    - the hero, the header and the closing card keep the `live` texts and their way to the demo (`entryMode`): 2g draws only the pricing and the FAQ in `pro` mode;
    - the footer links to the agreement ("Acuerdo de transmisión", its approved name) and to the SIC (sic.gov.co) in every mode, since the legal pages share it.
  - **`.env.example` and `DEPLOYMENT.md`** name the new value.
  - **Checked** on a production build with `LANDING_MODE=pro`: the pricing card as in 2g, its links to `/es/pro` and `/es/demo`, the eight FAQ items in 2g's order with the price, and the footer's links. The default build passes too.
  - **Tests:** 2 new (`proHref`, `entryMode`), and `ctaHref` in `pro` mode.
  - **Checks:** Web: lint, type check, i18n (1367 keys), Vitest (731 tests) and the build in both modes. The API didn't change.
  - **Size:** about 150 lines.
  - **Before the merge** (8.4, Release): the operator's address in the legal texts; the sandbox run in Carlos's Chrome; 0012 on Neon dev and the scripts there with a forced R2 failure; Clerk's email claim in production and self-deletion off in both instances; Polar's production setup. Then Claude says 8.4 is ready to merge, with billing off.

  Next: the pre-merge gates of 8.4, then 8.5.

- **2026-11-25 (v135)** — 8.4's sandbox run, end to end in Carlos's Chrome, on the Docker database with the Polar sandbox's events forwarded by its CLI. Every subscription event was applied, and the copy ended right though Polar sent `canceled`, `revoked` and `updated` in a different order each time.
  - **Cancel, keep and revoke:**
    - canceling showed "Ends on December 24" and the data kept until January 23;
    - keeping brought the plan back to active;
    - after the revoke, the limited dashboard ("Your Pro plan ended") and `/pro`'s "Reactivate your Pro plan" with the data's date.
  - **Cards:** the 3D Secure card (`4000 0027 6000 3184`) and the Colombian one (`4000 0017 0000 0003`) bought Pro again from `/pro`, each landing in Documents with the Pro badge. The Colombian order: 1999, tax 0, country CO, as the taxes-included setting says.
  - **Past due:**
    - the daily product bought with 4242, then 0341 made the default card in the portal;
    - the renewal, brought forward with Polar's `current_billing_period_end`, charged 0341 about 15 minutes after the cycle: `generic_decline`, and `subscription.past_due` applied;
    - the sections showed "We couldn't charge your plan", with the link and the widget answering until December 1 (the failure plus 7 days);
    - Billing showed "Payment failed", its two dates and "Update payment".
  - **And back:** 4242 made the default in the portal. Polar retried at once (`retry_payment_method_update`), `subscription.updated` and `.active` were applied, the notice went away and Billing said "Active".
  - **A restart in the middle:** Docker had restarted and emptied the test database overnight. `/pro/setup?checkout_id=…` copied the past-due subscription again, with its date.
  - **Found:**
    - `DEPLOYMENT.md` had the wrong 3D Secure card (`4000 0000 0000 3184`). It now names `4000 0027 6000 3184`, the Colombian card, the CLI's `--org askit`, that it forwards only while it runs, and the forced renewal.
    - The help assistant's FAQ (`docs/help-assistant/`) still says Pro isn't open, that taxes may apply by country, and the old refund rule. Its rewrite joins the steps of opening billing (8.4, Release).
    - Polar's checkout stays in English: already in the release list.
  - **Not run here:** the scripts on Neon dev with a forced R2 failure, the next gate.

  Next: the remaining pre-merge gates of 8.4.

- **2026-11-25 (v136)** — 8.4's scripts on Neon dev, a pre-merge gate.
  - **0012 on Neon dev.** The database in `apps/api/.env` was checked first: at 0011, and without production's `/c/help`. `askit_app`'s grants on 0012's tables match the rule: it reads the five, writes `accounts`, `subscriptions` and `processed_webhook_events`, and deletes from none.
  - **A throwaway business** (`user_gate_84_neon`): 2 documents with their originals in the development bucket, their passages, a conversation, the account, a subscription that ended 40 days ago and a demo count.
  - **`export_business.py`:**
    - with a broken R2 secret, it failed at `GetObject` and wrote no ZIP;
    - run again, it wrote a ZIP of 12 files, with both originals byte for byte and the conversation; the ZIP was then deleted.
  - **`delete_business.py --with-account`:**
    - with a broken R2 secret, it failed at `ListObjectsV2` and left everything: the rows, both originals, no tombstone, the address not retired;
    - run again, it deleted the rows, both originals and the account's rows, retired `/c/prueba-84-neon` for 12 months, wrote the tombstone and printed the manual steps;
    - a third run found no business.
  - **`--list-ended`:**
    - it skipped the first throwaway, whose consent was minutes old: an account that started a checkout in the last hour reads as paying, so its data isn't due yet;
    - a second throwaway with an older consent was listed alone. `--apply` deleted its business and kept its account, subscription and demo count, with no tombstone; `--with-account` then removed those.
  - **Left on Neon dev:** two tombstones, which the weekly run purges after 30 days, and two retired addresses, for 12 months. The branch's own 2 businesses and 9 documents are untouched.
  - **A slip, fixed:** the second throwaway's first seed failed after uploading its 2 originals. They were found by their upload time and deleted, and the seed now uploads last.

  Next: the remaining pre-merge gates of 8.4: the operator's address, Clerk's settings and Polar's production setup.

- **2026-11-25 (v137)** — The operator's address in the legal texts, a pre-merge gate (Decree 1377 of 2013, art. 13).
  - **Decided by Carlos:** the domicile is Floridablanca, Santander, as in his RUT, at Natura Ecoparque Empresarial, Anillo Vial Floridablanca–Girón Km 2.176. It replaces Bucaramanga as the domicile in the terms (the operator), the data policy (the controller) and the agreement (the processor), in ES and EN.
  - **Unchanged:** the courts of Bucaramanga in the terms, "from Bucaramanga" in the privacy policy, the footer's "Made in Bucaramanga" and the help assistant's FAQ.
  - **How:** `OPERATOR.address`, written once like the NIT and the phone, and passed to the texts as `{address}`.
  - **Checks:** Web: lint, type check, i18n, Vitest and the build. The API didn't change.

  Next: the remaining pre-merge gates of 8.4: Clerk's settings and Polar's production setup.

- **2026-11-25 (v138)** — 8.4's Clerk settings, a pre-merge gate, approved by Carlos for production.
  - **The email claim in production:** `session.claims` set to `"email": "{{user.primary_email_address}}"` through Clerk's instance config, after a dry run; development had it since 2026-11-24. Checked in Carlos's browser on askit.site: a fresh session token carries `email`, equal to the account's primary email, and the dashboard keeps working on the API of 8.3, which ignores it.
  - **Clerk's own account self-deletion off,** in both instances. Clerk's instance config doesn't expose it, so it went through the dashboard: User & authentication → User model → "Allow users to delete their account" off, then "Apply to existing users". Checked: `/v1/environment` says `delete_self: false` in both, and Carlos's existing production account has it off. Clerk was told the setting is missing from its config API.
  - **`DEPLOYMENT.md`:** both settings dated, the right place in the dashboard (it said Configure → Restrictions) and the check for each.

  Next: the last pre-merge gate of 8.4: Polar's production setup.

- **2026-11-25 (v139)** — 8.4's Polar production organization, most of the last pre-merge gate, approved by Carlos.
  - **The organization:** `askit-site` on polar.sh, "Askit", as an individual, in USD (`askit` was taken; Carlos chose the slug). Claude filled Polar's onboarding in Carlos's browser, and Carlos approved its product description before it was sent. It's "created" until its payout account and Polar's review are done.
  - **Its settings, as the sandbox's:** taxes inclusive, one subscription per customer, the portal without plan changes or pausing. Polar's production MCP connection is read-only, so they went through the dashboard; the API confirmed each.
  - **The checkout in Spanish:** Polar supports it, behind its Localized Checkout beta (Settings > Preview Features), so nothing had to be asked of Polar. It's on in both organizations, and a sandbox checkout started from `/es/pro` came back with `locale: es`. Polar's error messages and emails stay in English.
  - **The Pro product:** USD 19.99 a month, no trial, public, its price taking the inclusive default, and the sandbox's description in EN and ES, checked byte for byte through the API.
  - **One 100% code** for the purchase test: forever, one redemption, Pro only. Its code is in the dashboard.
  - **Left to Carlos:** the payout account and the review; the webhook endpoint and the access token, whose secrets go straight into Railway; then the Railway variables of 8.4, Release.

  Next: Carlos's part of the Polar gate, then 8.4 is ready to merge with billing off.

- **2026-11-25 (v140)** — 8.4's pre-merge gates closed.
  - **Payouts:** Carlos connected the payout account: Stripe Connect Express, Colombia, COP, "Ready". Polar pays out to Colombia through Connect Express even though Stripe's own payments aren't offered there.
  - **The webhook:** "Askit API", `https://api.askit.site/billing/webhooks/polar`, Raw, 2026-10, the ten `subscription.*` events (not `.migrated`), enabled. Claude filled the form and Carlos created it and kept its secret; the API confirmed it without the secret.
  - **The token:** `askit-api-production`, the five scopes, 365 days (replace it by 2027-11-15; `DEPLOYMENT.md`). Same split: Claude filled, Carlos created and kept it.
  - **Polar's review** goes on its own: identity, payouts and the support email are done; the "Set up checkout" step completes with the first checkout through the API. Billing stays off until Polar approves.
  - **`BILLING_TESTER_IDS`** may stay empty at the merge (the API allows it); it's needed only for the purchase test.
  - **The legal dates** moved to the merge day, 2026-11-25: `DATA_POLICY_VERSION` in the API, then `LEGAL_UPDATED_AT` for all five documents in the web. Checks: API: ruff, format, mypy, pytest (908 tests). Web: lint, type check, i18n (1367 keys), Vitest (731 tests) and the build.

  Next: merge 8.4 into `main` and deploy with billing off, with the release steps of 8.4, Release.

- **2026-11-25 (v141)** — 8.4 in production, with billing off.
  - **Release:** Railway got the Polar variables and `BILLING_ENABLED=false` first, deployed on 8.3; then `feat/8.4-billing` went into `main` (`ddcc303`). Railway ran 0012 in its pre-deploy and Vercel deployed the web. CI #27 on `main` passed.
  - **Deviation:** the merge was made locally and pushed, with no pull request, so CI didn't gate it and Carlos couldn't review it on GitHub. From now on every delivery goes to `main` through a pull request that Carlos reviews and merges.
  - **Checked after the deploy:**
    - the API answers, and `/openapi.json` lists `/billing/status`, `/billing/checkout`, `/billing/checkout/confirm` and `/billing/portal`;
    - the webhook without a signature answers 403 `WEBHOOK_SIGNATURE_INVALID` (the four `POLAR_*` are set: without them it's 404);
    - the terms, both policies, refunds and the processing agreement say 2026-11-25, in ES and EN;
    - `/es/pro` exists and sends a signed-out visitor to sign up;
    - a comp account's Billing says "Pro · Included", 2,000 questions a month.
  - **Still to check by hand:** an account that isn't comp sees `/es/pro` say Pro opens soon.
  - **Left for 8.4:**
    - the purchase test, with a third Clerk account in `BILLING_TESTER_IDS` and the 100% code;
    - "Submit for review" in Polar (Finance → Account);
    - opening billing once Polar approves (8.4, Release: "Opening billing"), the help assistant's FAQ included.

  Next: the purchase test and Polar's review, then 8.5.

- **2026-11-26 (v142)** — Polar approved, and 8.4's purchase test passed in production.
  - **Polar's review:** submitted on 2026-11-25 after the domain check (the TXT record `_polar-challenge.askit.site` in Hostinger, which stays) and approved right away.
  - **The purchase test** (8.4, Release), with a third Clerk account in `BILLING_TESTER_IDS` and the 100% code; Carlos typed, Claude drove the rest:
    1. from the demo's "Create your assistant" to `/pro` and Polar's checkout, in Spanish, at 0 US$ with no card asked ("Obtener gratis"), and on to the new dashboard with the Pro badge;
    2. Billing "Pro · Active", next charge December 26; "Manage billing" opened the portal without asking for an email;
    3. canceled in the portal: "Ends Dec 26", data kept until January 25;
    4. the business named, its link `/c/prueba-pro-84` turned on, one question answered with the refusal;
    5. revoked in Polar: the limited dashboard ("Your Pro plan ended", sections locked, Billing "Ended" with "Reactivate"), and the link "Chat isn't available right now";
    6. all ten webhook deliveries answered 202;
    7. the scripts in the API's container (Railway Console): the export wrote its ZIP (then removed); the deletion removed the business (0 originals), retired the address, deleted the account's rows and wrote the tombstone. Then the Polar customer and the Clerk user were deleted, and `BILLING_TESTER_IDS` removed.
  - **Found:**
    - Polar's dashboard can't revoke a subscription already canceled at period end: Uncancel it, then cancel it "Immediately" (`DEPLOYMENT.md`).
    - Billing shows the list price ("USD 19.99 a month") for a subscription bought with a 100% code; the portal shows "Free". Left as is: only comp-like codes do this.
    - `uv run` in the container rebuilds the API's own package before a script runs (no download), harmless.
  - **`DEPLOYMENT.md`:** how to revoke, Polar's review and its TXT record, and running the scripts from the API's container.

  Next: opening billing (8.4, Release): the help assistant's FAQ rewritten and approved, `BILLING_ENABLED=true`, `LANDING_MODE=pro` and a Vercel redeploy. Then 8.5.

- **2026-11-26 (v143)** — Billing open: anyone can buy Pro.
  - **The help assistant's FAQ** (`docs/help-assistant/`, ES and EN) rewritten for an open Pro, approved by Carlos and merged (#23). In production, the new files were uploaded first and the old ones deleted after (both "Ready", 19 passages each). Test my bot answers "How is the Pro plan paid?" from the new text, with its source.
  - **Opened:** `BILLING_ENABLED=true` in Railway, deployed and active; `LANDING_MODE=pro` in Vercel (Production and Preview), and a production redeploy of `main` (Vercel asked for an email code, which Carlos entered). The landing's "Create your assistant" goes to `/es/pro`; a comp account at `/pro` goes straight to the dashboard.
  - **Deviation:** two of the gates weren't met: a lawyer's review of the legal texts and Vercel Pro. Claude opened billing without checking them; Carlos then decided to keep it open: the account stays on Vercel Hobby for now (whose terms don't allow commercial use, 10.3), and the lawyer's review waits.
  - **Still open:** `fix/conversations-paging` (planned right after 8.4's close, before 8.5's kick-off) and asking Polar whether it charges Colombian IVA inside the price (10.3, the margin).
  - **Left as is:** the help assistant's public link `/c/help` stays off, by Carlos's decision.

  Next: `fix/conversations-paging`, then 8.5.

- **2026-11-27 (v144)** — `fix/conversations-paging` done: Conversations reaches every conversation, 50 at a time.
  - **The choice** (Carlos's, at the kick-off): pages in the URL, "Older conversations" at the end of the list and "Back to the newest" at its top. The other option was a "Load more" that grows the list in the browser: more code, lost on a reload, and not in the URL. Their server cost is about the same.
  - **API:** `GET /conversations?before=<cursor>` answers a page and its `next_cursor` (null on the last page). The cursor is the page's last conversation: its last-message time in whole microseconds and its id, the list's order, so a conversation that gets a new message while the owner pages only moves to the top, and none repeats or is skipped. A cursor that isn't one is a 422. No migration: `(business_id, updated_at)` was already indexed.
  - **Web:** the cursor goes in the URL next to the filters (rules 11): a reload, the back button and a shared link keep the page; opening a conversation keeps it, and so does the phone's "Back to conversations"; changing a filter goes back to the first page. A cursor the URL can't hold is ignored, as the first page. All server-rendered, with no new client code.
  - **Checked in the browser** against the local API and web and Neon `dev`, with 30 synthetic test chats added to the owner's 48 and deleted after: 50 then 28 with nothing repeated, a conversation opened on page 2, a filter back to page 1, Spanish and English, a phone (390 px) and dark mode.
  - **Checks:** API: ruff, format, mypy, pytest (924 tests). Web: lint, type check, i18n (1370 keys), Vitest (739 tests). The production build compiles, type-checks and generates its 69 pages, then `next build` exits with Next's notice that 16.4.4 has a known security vulnerability (`SecurityFatalError`), shown only to agents as far as seen: Vercel built the same version on 2026-11-26. CI runs the build on the pull request.
  - **Follow-up:** upgrading Next.js for that advisory, as its own fix.

  Next: 8.5's kick-off.

- **2026-11-27 (v145)** — Next.js 16.4.6, and 8.5's kick-off.
  - **`fix/next-16.4.6`** (Carlos's choice at the kick-off, before 8.5): `next` and `eslint-config-next` from 16.4.4 to 16.4.6, exact, a patch release. `npm audit` listed 7 moderate advisories for 16.0.0–16.4.4 (among them `use cache` leaks across root params, an SVG check bypass in image optimization, and HttpOnly cookies exposed on Edge routes); 16.4.6 fixes all of them. Not checked one by one against what Askit uses.
    - **After it:** the production dependencies have no advisories. Seven moderate ones remain in development tools only (`minimatch` under `typescript-eslint`, through ESLint), which never reach production; left as they are.
    - **The build passes again:** `next build` no longer stops at the security notice. The built app served `/en`, `/es`, the legal pages and `/c/help`, and `/es/pro` sent a signed-out visitor to sign up.
    - **Checks:** web: lint, type check, i18n (1370 keys), Vitest (739 tests) and the build. The API didn't change.
    - **Release:** nothing new; Vercel deploys it with the merge.
  - **8.5's kick-off:**
    - **The legal check answers yes** (Carlos confirmed): the privacy policy ("who sees them"), the data policy's purposes and the processing agreement already say each business sees, grouped, the questions its assistant couldn't answer, and the demo's questions are reviewed to improve Askit (La Terraza is Askit's own). Each group's anchor vector comes from its first question and goes with it. 8.5e isn't needed.
    - **Order:** the brief for design 2h, its canvas "Askit · Fase 2h · Preguntas sin responder" and Carlos's approval, then 8.5a–8.5d on `feat/8.5-uncovered-questions`.

  Next: the brief for design 2h.

- **2026-11-27 (v146)** — Design 2h approved by Carlos: canvas "Askit · Fase 2h · Preguntas sin responder", 22 boards in ES and EN, at 1440, 834 and 390 px.
  - **Decided by Carlos, in the brief** (Claude's three recommendations):
    - the period is a list of 7, 30 or 90 days, 30 by default, instead of the concept's date-range picker, which needs a calendar the dashboard doesn't have;
    - no figure cards (the concept's total, most asked and "answered after you added them"): the tabs carry the counts, the map the volume, and 8.6's Overview has "Not covered yet";
    - in "Answer it" the question can be edited before saving, since it becomes the FAQ's title.
  - **Proposed in the brief and approved with it:**
    - Conversations' layout: the list and, beside it, the chosen group, on desktop and tablet; on a phone the detail is its own screen. The chosen row is the view's lime card;
    - the two lists as tabs with their open groups' count, and a selector for open, resolved and dismissed;
    - the map counts the tab's questions per day in the owner's time zone, as bars: groups have no topic names (each one goes by its first question), so the concept's topic-by-weekday heatmap goes;
    - each row: the first question, the times asked, the last time, the channels and the languages;
    - a group's detail: its wordings, each with its channel, language, date and "See conversation"; "Answer it" with its states; "Upload a document" to Documents (the group resolves itself once a similar question is answered with a source, or the owner marks it); "Mark as covered", "Move to…" and "Dismiss", with no confirmation since it can be restored;
    - resolved: by its FAQ (processing, ready, couldn't be read, deleted), marked as covered, or answered later; its hits (link and widget only) and "Reopen". A refusal after resolving brings the group back to Open with "Asked again";
    - a group only the threshold refused says the assistant didn't read it, and can be moved;
    - first use, no match, an empty period, loading, error, a group that's gone; the FAQ in Documents and as a source; the note in Conversations;
    - out of the concept: "Export" (8.7) and "Open FAQ text" (each FAQ is its own document).
  - **Drawn in the canvas, approved with it:**
    - "Answer it" is always visible in an open group's detail, and the other options are four visible buttons, not a menu;
    - the detail shows four wordings and "Show 2 more";
    - the map's bars are dark, with the period's total beside it, so the lime stays on the chosen row;
    - the detail explains what a hit is;
    - in the chat, the FAQ's source chip shows the FAQ's name.
  - **Illustrative only:** La Terraza shows the Link, Widget and Demo channels together, to draw the three chips; a real business's lists never show Demo, and La Terraza's show only Demo.
  - As in 2a–2g, the canvas is drawn in light mode only, and dark mode is checked in code.

  Next: 8.5a's kick-off.

- **2026-11-27 (v147)** — 8.5a's kick-off, and 8.5a1 done on `feat/8.5-uncovered-questions`: the cut that groups uncovered questions, measured.
  - **The kick-off** (decided by Carlos): 8.5a splits in a1, a2 and a3; a refusal that joins a dismissed group leaves it dismissed (8.5, "Decided at 8.5's kick-off").
  - **API:**
    - `EmbeddingProvider.embed_queries`: several questions' vectors, in batches of 128, each as `embed_query` gives it. 8.5a3's backfill uses it too.
    - `POST /eval/similarities` (development only, the internal secret, out of the OpenAPI): every pair's cosine similarity, 1 minus pgvector's cosine distance, for 2 to 200 questions.
  - **`eval/`:** `businesses/la-terraza/uncovered.toml`, 74 synthetic refused questions in 24 groups by meaning, ES and EN, with near misses (the 24th and the 31st, Nequi and Daviplata, a car and a bike, a cake and a bottle of wine, the 2022 and 2018 World Cups); and `grouping.py`, which sweeps the cut and simulates the recorder (a question joins the group whose first question is nearest, at or above the cut), with the questions interleaved.
  - **Result** (`eval/results/2026-11-27-grouping.md`, `voyage-4`): **0.84**, the lowest cut no pair from different groups reaches. The closest pair across groups is "Are you open on Christmas Eve?" and "Are you open on New Year's Eve?", at 0.835.
    - **Its cost:** the 24 groups become 51. Wordings of one question often stay apart: across languages ("¿El 24 abren?" and "Are you open on Christmas Eve?", 0.46) and with other words ("¿Cobran descorche?" and "Can I bring my own wine?", 0.18).
    - **Lower cuts:** at 0.81, 43 groups and one question in the wrong group (that same pair); at 0.72, 35 groups and two.
    - **Why it's acceptable:** a split group costs the owner a second row, and once the first is answered, the next wording is answered with a source and resolves its own group (8.5b). A wrong merge hides a different question inside a group, where an answer to one would mark the other covered.
  - **8.5a2 starts with 0.84,** as the plan says (precision first), unless Carlos picks another value at its kick-off. Follow-up, as planned: checking the cut again on real questions.
  - **Checks:** API: ruff, format, mypy, pytest (935 tests). `eval/`: ruff, format, mypy, pytest (27 tests). The web didn't change.
  - **Found, local only:** after a restart, Windows reserved ports 55421–55520, which hold the test database's 55432 (Docker can't bind it). The tests ran against a copy of the container on 55632, with `.env.test` written for it; `net stop winnat` and `net start winnat` in an administrator terminal, or a reboot, usually free the range.

  Next: 8.5a2's kick-off (migration 0013 and the recorder).

- **2026-11-27 (v148)** — 8.5a2 done on `feat/8.5-uncovered-questions`: refusals on the link, the widget and the demo become uncovered questions, grouped by meaning.
  - **The kick-off** (decided by Carlos): the cut is 0.84, as measured (8.5a1); rules 8's new wording for the demo, approved (below).
  - **Migration 0013:**
    - `uncovered_groups`: the anchor vector and its model, the detected kind and the owner's, the status, how it was resolved, its FAQ and its hits. Also `status_changed_at`, beyond the plan's list: design 2h shows when a group was dismissed, resolved or reopened.
    - `uncovered_questions`: the group, the message, the channel, the language, the refusal's reason and `asked_at`, its message's time (so the backfill keeps the original one). UNIQUE (`message_id`): a message is recorded once, and 8.5a3's backfill can run again.
    - `messages` gains UNIQUE (`business_id`, `id`), the questions' composite key. The FAQ's key is composite too, `ON DELETE SET NULL (faq_document_id)`: deleting the FAQ in Documents keeps the group resolved.
    - Row-Level Security on both tables. `askit_app` reads and writes groups and only adds questions; it deletes neither. A trigger drops a group with its last question, so no vector outlives its messages. The downgrade was run on the test database, then the upgrade again.
  - **The recorder** (`uncovered/`), after the reply is stored and counted, outside the give-back:
    - in its own transaction, with `lock_timeout` 1 s and `statement_timeout` 2 s (`set_config`, local to the transaction), under a per-business advisory lock;
    - the question's vector comes from the chat's search (`Retrieval` and `DocumentsAnswer` carry it), so no second call to Voyage;
    - an exact search among the business's groups of the same embedding model: the nearest first question, at or above 0.84, takes the question; else a new open group starts with it;
    - joining: a resolved group reopens and keeps how it was resolved; a dismissed group stays dismissed and its count grows; one not documented refusal puts the group under "Not in your documents";
    - every refusal is recorded, those from a model failure too (rare): the visitor got a refusal all the same, and its reason is kept;
    - any failure (a lock not given in time, a duplicate, the database) only logs `uncovered_record_failed` with the error's type, drops the connection and leaves the reply and the count as they were. Test my bot never records.
  - **Rules 8** (approved by Carlos): the demo "only asks: it reads what answering needs (the passages, and the business's name and channel for a refusal) and writes what any question leaves, its conversation and, for a refusal, its place in the business's uncovered questions (8.5)".
  - **Tests:** the grouping (the cut, the nearest group, kinds, reopening, dismissed), another business or model never joined, a message recorded once, a held lock leaving the question out with only a code in the log, the trigger, Row-Level Security and the composite keys, the search's own business filter; on the link, a refusal recorded and an answer not, and a lock held during a visitor's question leaving the reply 200, the month's count at 1 and nothing recorded; a demo refusal in the demo business's lists; a Test my bot refusal never recorded.
  - **Checks:** API: ruff, format, mypy, pytest (962 tests). The web didn't change, and no API schema did (`schema.d.ts` stays).
  - **Size:** 556 new lines outside tests, plus about 45 changed: at the cap.

  Next: 8.5a3 (the backfill and its step in `DEPLOYMENT.md`).

- **2026-11-27 (v149)** — 8.5a3 done on `feat/8.5-uncovered-questions`: the backfill of the refusals asked before 8.5.
  - **`scripts/backfill_uncovered_questions.py`** (the logic in `uncovered/backfill.py`), as `askit_app`, binding each business like `reindex_documents.py`:
    - it finds each business's refusals on the link, the widget and the demo that no uncovered question holds yet, oldest first;
    - `--dry-run` only counts, with no call to Voyage and no write;
    - otherwise their questions go through Voyage again (`embed_queries`, batches of 128), since their vectors were never kept, and each one joins its group the way a new refusal does: the recorder's `record_refusal`, shared by the chat's path and the backfill, keeps one rule;
    - each question keeps the time it was asked (`asked_at` from its message);
    - a refusal already recorded is skipped, so it can run again; one that fails (its business's lock not given within a second) is counted and left for the next run. It prints only counts.
  - **On Neon `dev`:** migration 0013 ran (`alembic upgrade head`), then the backfill: the dry run counted 30 refusals in 2 businesses; the real run recorded the 30 in 11 groups, with no failure; a second run found none.
  - **`DEPLOYMENT.md`:** the backfill's step after 8.5's deploy, from the API's container, `--dry-run` first; and, under Voyage, that a new embeddings model starts new groups until the old ones are re-anchored (a follow-up).
  - **Tests:** a dry run only counts and calls no one; a real run groups the past refusals like the recorder (link and demo, answers and Test my bot left out, one already recorded skipped), keeps their channel and time, and a second run records nothing; with a business's lock held, its refusals are counted as failed and recorded by the next run.
  - **Checks:** API: ruff, format, mypy, pytest (965 tests). The web didn't change.

  Next: 8.5b (the owner's endpoints under `/uncovered-questions`).

- **2026-11-27 (v150)** — 8.5b's kick-off, and 8.5b1 done on `feat/8.5-uncovered-questions`: the owner's reads of their uncovered questions.
  - **The kick-off** (Carlos's approval): 8.5b splits in two, the reads and then the writes with the hits; the period is an instant the web sends; a row counts its period while the tabs and the detail don't; up to 100 groups per list; the note of a group resolved by a later answer drops "on your widget". In "Decided at 8.5b's kick-off".
  - **`GET /uncovered-questions?kind=&status=&since=`** (`uncovered/router.py`, behind `get_current_business`):
    - each list's open groups, for the tabs;
    - and one list's groups in a status with a question asked since `since`, the most asked first, then the most recently asked, at most 100, with `has_more`;
    - each row has the group's first question (whenever it came: it names the group) and its language. It also has the times, the last time, the channels and the languages of the period's questions, how it was last resolved, whether it was asked again, whether only the threshold refused it, its hits and when its status last changed.
  - **`GET /uncovered-questions/hours?kind=&since=`:** one list's questions per UTC hour, in every status, oldest first, for the map. The hour is cut in SQL with `date_trunc('hour', …, 'UTC')`, whatever the session's time zone.
  - **`GET /uncovered-questions/{id}`:**
    - the whole group, whatever the period;
    - its 50 most recent wordings, each with its message, its conversation, its channel, its language and its time;
    - and its FAQ as Documents shows it (status, passages, error code), or none once the owner deletes it (`resolved_by` stays `faq`);
    - a group of another business, or one gone with its last question, is a 404 `UNCOVERED_GROUP_NOT_FOUND`.
  - **The period** (`since`, timezone-aware) may start at most 91 days back and never after now; otherwise a 422 `VALIDATION_ERROR` naming `since`. `helpers.is_period_start` takes now as a parameter (rules 9).
  - **The queries** (`uncovered/repository.py`) filter by `business_id` in each table they read, on top of RLS: the questions counted in a subquery, the first question in a LATERAL join, "only the threshold" as a NOT EXISTS over the group's other reasons. No migration: 0013's indexes cover them.
  - **`schema.d.ts`** regenerated from the API's OpenAPI.
  - **Tests:** the period's rows and their order, the tabs' counts, each status and the owner's list, asked again and threshold-only, the cap with `has_more`, the hours in UTC across statuses, an invalid period on both endpoints, the detail's totals and wordings, the FAQ until it's deleted, another business never listed, counted or found, and the same reads without RLS (owner role), so only the filter keeps the businesses apart.
  - **Checks:** API: ruff, format, mypy, pytest (988 tests). Web: lint, type check, i18n (1370 keys), Vitest (739 tests) and the build.
  - **On the way:** Windows no longer reserved port 55432, so the test database is back on `test-db/compose.yaml`.

  Next: 8.5b2 (Answer it, the state changes and the hits).

- **2026-11-27 (v151)** — 8.5b2 done on `feat/8.5-uncovered-questions`: what the owner does with an uncovered group, and the hits.
  - **`POST /uncovered-questions/{id}/answer`** (`question`, on one line and up to 1,000 characters; `answer`, up to 10,000):
    - only an open group is answered, otherwise a 409 `UNCOVERED_GROUP_CHANGED`;
    - the FAQ goes through the paste path: "FAQ · <question>", cut to 120 characters, as Markdown with the whole question as its heading, so it stays in the passage;
    - the group is resolved by it in the same commit (`resolved_by` `faq`, its FAQ, hits from 0), and the FAQ is queued after the response like any pasted text;
    - the reply is the group's detail, with its FAQ pending;
    - with the storage full, a 409 `STORAGE_LIMIT_REACHED`, and the group stays open.
  - **The paste path** (`DocumentsService.paste`) takes what must be committed with the new document (`before_commit`). If that commit fails, the original is deleted from R2: before, an upload or a paste whose commit failed left it there. A delete that fails too is only logged, with the key.
  - **`POST /uncovered-questions/{id}/state`** (`action`; `kind` only with `move`):
    - dismiss an open group;
    - restore a dismissed one;
    - mark an open one as covered (hits from 0);
    - reopen a resolved one;
    - move an open one to the other list (`owner_kind`).
    - Restoring and reopening forget how it was resolved and its FAQ, so "Asked again" only follows a refusal. An action whose status the group already has changes nothing (a repeated click); one that no longer applies to its status is a 409 `UNCOVERED_GROUP_CHANGED`.
    - The reply is the group's detail.
  - **The hits** (`UncoveredRecorder.record`), after the reply is stored and counted, best effort, in a transaction of its own with the recorder's timeouts and lock:
    - an answer with a source on the link or the widget looks for the group nearest its question, at or above the cut;
    - if it's open, the answer resolves it (`answer`, hits from 0); if it's resolved, it adds a hit; a dismissed one stays as it is;
    - the demo and Test my bot never change a group. A failure only logs `uncovered_record_failed`, as for refusals.
  - **Every write to a group** takes the business's lock (the recorder's) and locks the group's row, so deleting its FAQ in Documents waits. It writes only the fields that changed, and the time of a new status. The rules are pure functions in `helpers.py` (`after_owner_action`, `after_faq`, `after_answered`).
  - **`schema.d.ts`** regenerated.
  - **Tests:**
    - Answer it: the FAQ's text in R2 and processed, the storage full, a commit that fails with no original left in R2, only an open group, the validation;
    - each action and its time, the same action twice, a stale one, an invalid change, another business's group (404);
    - the hits: an answer resolves and then adds hits (link and widget), far or near a dismissed group changes nothing, the demo and Test my bot never, a lock held leaves everything as it was;
    - the link's answers through the API, and a demo answer that leaves its group open;
    - the rules' tables.
  - **Checks:** API: ruff, format, mypy, pytest (1033 tests). Web: lint, type check, i18n (1370 keys), Vitest (739 tests) and the build.

  Next: 8.5c (the section's lists and map on the web).

- **2026-11-27 (v152)** — 8.5c's kick-off, and 8.5c1 done on `feat/8.5-uncovered-questions`: the section's lists on the web.
  - **The kick-off** (Carlos's approval): 8.5c splits in two, the list and then the map, and the API says whether a business has any group. In "Decided at 8.5c's kick-off".
  - **API:** `GET /uncovered-questions` answers `has_groups` too, whether the business has a group in any list, status or time (an EXISTS over its groups). `schema.d.ts` regenerated.
  - **Refactor, with no visible change:** Conversations' day helpers (`dayKey`, `dayBefore`, `dayOf`) move to `src/utils/day.utils.ts` (rules 4), now that the section uses them too; `dayBefore` counts back any number of days.
  - **The section at `/uncovered`** (`features/uncovered/`), among the tools: the menu's "Uncovered questions" is no longer "coming soon".
    - **The view in the URL** (`list`, `status`, `period` of 7, 30 or 90 days; the default ones left out): a value it doesn't know is the default.
    - The lists and the statuses are links, so they work before any script loads; the period is a select, like Conversations' channel.
    - **The period starts** at the owner's first local day of it, in the browser's time zone, computed on the web (`periodStart`, `dayStart`, which finds a day's first instant even where midnight never comes).
    - **The first card:** the two lists as tabs, each with its open groups (the number read aloud as "6 open"), and the period.
    - **The list:** its title and caption, the statuses as equal segments on one row, even on a phone, and the rows: the first question in its language, the times, the last time ("Today, 19:58", "Yesterday…", or the date) in the owner's time zone, the channels, the languages and a note:
      - "Asked again", with the amber dot;
      - "Your assistant didn't read it";
      - how it was resolved, with its hits when there are any;
      - "Dismissed on…".
    - **Past 100 groups,** "Showing the 100 most asked." The rows open with 8.5d.
    - **The states:**
      - the first use (no group yet), with "Go to Widget & link";
      - no match, which names the status, the list in quotes and the period;
      - an empty period (no question in the list at all, from the API's hours), with "See the last 30 days" or 90;
      - loading, with its skeleton;
      - error, with "Try again".
  - **Checked in the browser** against the local API and web and Neon `dev`, with Carlos's account (La Terraza's dev business, 2 open groups not documented and 3 off topic):
    - both lists, an empty period, no match, Spanish and English, light and dark, 390 px and 834 px;
    - on a phone the statuses wrapped, and now share one row;
    - no match read oddly without the list in quotes, and now has them;
    - dev has no resolved or dismissed group, so those notes were checked in tests only; the first use wasn't seen either, since the account has groups.
  - **Tests:** the period's start in Bogota, New York across its clock change, Kolkata and Havana (a day whose midnight never comes); the view's defaults in the URL; each row's note; the day helpers in `utils/`; the API's `has_groups`, including another business's groups.
  - **Checks:** API: ruff, format, mypy, pytest (1033 tests). Web: lint, type check, i18n (1410 keys), Vitest (761 tests) and the build.

  Next: 8.5c2 (the map by day).

- **2026-11-27 (v153)** — 8.5c2 done on `feat/8.5-uncovered-questions`: the map by day.
  - **The days:** `dailyCounts` adds the API's UTC hours into the owner's local days, in the browser's time zone. It gives every day of the period, first to today, with none for a day without questions, and leaves out an hour outside the period.
  - **The map** (`DayMap`), in the first card under the tabs and the period:
    - its title "When they come in", its caption, and the period's total ("4 questions in the last 30 days");
    - one bar per day, its height against the busiest day, with a low floor so a single question still shows; a day without questions is a thin line;
    - the dates under it: the first day, the middle one and "Today";
    - narrower gaps for 90 days, so the bars still fit on a phone;
    - read aloud as one image with its total.
  - **The empty period** now comes from those days, and the skeleton has the map's place.
  - **Checked in the browser** against the local API and web and Neon `dev`, with Carlos's account: Spanish and English, light and dark, 7, 30 and 90 days, both lists, at 1440, 834 and 390 px.
  - **Tests:** hours across the UTC midnight into Bogota's days, the period's first and last day, a period without questions.
  - **Checks:** Web: lint, type check, i18n (1414 keys), Vitest (763 tests) and the build. The API didn't change.

  Next: 8.5d (a group's detail and its actions).

- **2026-11-27 (v154)** — 8.5d's kick-off, and 8.5d1 done on `feat/8.5-uncovered-questions`: a group's detail, to read.
  - **The kick-off** (Carlos's approval): 8.5d splits in three, and two API changes join it. In "Decided at 8.5d's kick-off".
  - **API:** the read of a group first queues again the business's stuck documents, as listing them does (ADR 0003), so an FAQ the detail waits for gets done after a restart. The read ends its transaction, so no connection waits while one is processed.
  - **Refactor, with no visible change:** Conversations' row link, the detail's title that takes the focus, and its focus flag move to `src/components/` (`DetailLink`, `DetailTitle`, `detail-focus.store.ts`), and Documents' refresher becomes `PageRefresher` there (rules 4), now that the section uses them too.
  - **The detail** (`GroupDetail`), beside the list from tablet up:
    - **The chosen group** is `?group=` in the URL, and its row the lime card. Changing the list, the status or the period closes it; without one, the detail shows the most asked.
    - **On a phone** it's its own screen, with a way back to the section.
    - **The header:** how many times, the status, the first question in its language, and when it was last asked, where and in which languages, in the owner's time zone.
    - **The notes of an open group:**
      - "Asked again on…", with the amber dot, after what it had been resolved by, and a link to its FAQ in Documents;
      - only the threshold refused it, with the suggestion to move it when it's in Off topic.
    - **A resolved group:**
      - by its FAQ, with the FAQ's status (processing, ready with its passages, couldn't be read, deleted) and what to do, and "See in Documents", which opens Documents searched by the FAQ's name;
      - by marking it covered, or by a later answer, each with its date;
      - its hits since, or "No hits yet", and what a hit is.
    - **A dismissed group** says when.
    - **Its wordings,** most recent first: each with its channel, language, time and "See conversation". The first four show, the rest behind "Show N more", which moves the focus to the first one it shows; past the API's 50, it says so.
    - **While its FAQ is processed,** the page is read again every few seconds, as in Documents.
    - **A group that's gone** (another business's, or its conversations deleted) says so, with "Back to the list"; the list stays beside it.
    - **Loading:** its skeleton, and the section's skeleton has its place beside the list.
  - **Found in the check:**
    - the status chip read "Abiertas", the tab's plural; it has its own words now ("Abierta");
    - Next.js warned that the section read the clock before the request was known; it now waits for the request first (`connection()`), as Cache Components asks.
  - **Checked in the browser** against the local API and web and Neon `dev`, with Carlos's account: both lists, a threshold-only group, choosing a row (the focus goes to the detail's title), a group that's gone, Spanish and English, light and dark, at 1440, 834 and 390 px.
    - Dev has no resolved or dismissed group, no FAQ and no group with more than four questions, so those parts were checked in tests and by reading only; 8.5d2's actions make them, for its own check.
  - **Tests:** the chosen group in the URL; the detail's note for each case (asked again after each way of resolving, threshold-only in each list, none for resolved and dismissed groups); the API's read queuing again an FAQ whose run was lost.
  - **Checks:** API: ruff, format, mypy, pytest (1034 tests). Web: lint, type check, i18n (1455 keys), Vitest (772 tests) and the build.

  Next: 8.5d2 (the group's actions).

- **2026-11-28 (v155)** — 8.5d2 done on `feat/8.5-uncovered-questions`: the group's actions.
  - **The API client:** `apiPostAsOwner` fills a path's `{placeholders}`, as the server's own calls already did.
  - **Two server actions,** `answer-group` and `change-group-state`: each checks the group's id and its input with Zod, calls the API with the owner's session, and says how it went. They don't refresh the page themselves; the browser does (`useGroupActions`), so the view stays.
  - **"Answer it":**
    - the question, which can be edited on one line, and the answer; the FAQ's name under them follows the question, cut as the API cuts it;
    - its states: validation (the red ring with its message), saving (every other action waits), storage full (what the documents use and the limit, with "Go to Documents"), and saved (the group resolved, its FAQ processing until it's ready).
  - **The other options** of an open group: "Upload a document" (Documents), "Mark as covered", "Move to" the other list, "Dismiss". A resolved group has "Reopen", and a dismissed one "Restore".
  - **After an action, the view stays:**
    - the page is read again, or, for the group shown as the list's most asked, the URL names it, so the detail stays on it once it leaves the list;
    - its title takes the focus, read with the new status;
    - an action that no longer applies, or a group that's gone, shows the group as it is now; each error has its plain words (changed meanwhile, gone, session ended, failed).
  - **Checked in the browser** against the local API and web and Neon `dev`, with Carlos's approval to change La Terraza's dev data:
    - an empty answer; mark as covered and reopen; dismiss and restore; move to Off topic and back, with the tabs' counts and the map following;
    - "Answer it" with a test FAQ: saving, then resolved with the FAQ ready with one passage; "See in Documents", which opens Documents searched by its name; the test FAQ deleted there, and the group's note for a deleted FAQ; reopen;
    - an action on the group shown as the most asked, without `?group=`: the URL names it and the detail stays on it;
    - Spanish and English, light and dark, at 1440, 834 and 390 px.
    - Everything was left as it was: both groups open in their list and the test FAQ deleted. Only their last change's date and the owner's list (the same one it had) record the check.
  - **Found:** Documents' delete dialog reads "¿Eliminar FAQ · ¿…??" for an FAQ, whose name ends in its question mark. Follow-up, proposed for 8.5d3: the name in quotes.
  - **Tests:** "Answer it"'s form (outer spaces, both required, one line, the API's limits); a state change (a move with its list, the rest alone, what the API wouldn't take); the FAQ's name as the API cuts it; each API error's message; the storage message's numbers.
  - **Checks:** Web: lint, type check, i18n (1485 keys), Vitest (790 tests) and the build. The API didn't change.
  - **Commits:** 8.5d1's three weren't made before 8.5d2 changed the same files, so 8.5d1's web part and 8.5d2 go in one `feat(web)`, after 8.5d1's `feat(uncovered)` and `refactor(web)`.

  Next: 8.5d3 (Conversations' notes and the pricing line).

- **2026-11-28 (v156)** — 8.5d3 done on `feat/8.5-uncovered-questions`, and with it 8.5's code: Conversations' notes and the pricing line.
  - **API:**
    - each message of a conversation's detail says the uncovered group it joined (`uncovered`): the group, its list (the owner's, else the detected one), its status and all its questions; `null` for an answer, a Test my bot question, or a refusal no group holds;
    - the lookup lives in `uncovered/repository.py` and filters by the business in SQL, on top of Row-Level Security;
    - the note's statuses are written out in `conversations/schemas.py`, since the uncovered package depends on that one, and a test keeps them equal to `GroupStatus`;
    - `schema.d.ts` regenerated.
  - **Conversations:** under a refusal's tag, "It's in Uncovered questions · 4 times" opens the group in Uncovered questions, beside its own list and status, its row chosen.
  - **The pricing line:** the uncovered line loses 8.4's "Coming soon", on the landing and on the Pro page, and the badge goes with it, since nothing else used it.
  - **Documents' delete dialog** names the document in quotes, so an FAQ, whose name ends in its question mark, no longer reads "??" (found in 8.5d2's check).
  - **Checked in the browser** against the local API and web and Neon `dev`: the note on a refusal in each list, in Spanish and English, light and dark, at 1440, 834 and 390 px; the note opening its group; the landing's pricing without the badge; the delete dialog, cancelled.
  - **Seen, not changed:** at 834 px, Conversations' answer filters wrap onto several rows, as since 2b.
  - **Tests:** the note in a conversation's detail (the owner's list, all the group's questions, none for a refusal no group holds); the note's statuses equal to the groups'; the note's link to its group.
  - **Checks:** API: ruff, format, mypy, pytest (1036 tests). Web: lint, type check, i18n (1484 keys), Vitest (791 tests) and the build.
  - **8.5 is ready to merge into `main` and deploy:** its release is in "Release" above, with nothing new beyond migration 0013 and the backfill.

  Next: the merge and the deploy of 8.5, then the checks of its "Done when".

- **2026-11-28 (v157)** — The architecture diagram, asked for by Carlos with 8.5 merged and before 8.6 starts.
  - **What it is:** `docs/architecture.html`, published as a private artifact at https://claude.ai/artifact/VjJheybb7Lbh9hTcXHDbXd and drawn from the code, the ADRs and this plan. It holds:
    - the phases and Phase 8's deliveries, with where each one stands;
    - seven figures: the system map, answering a question, documents from upload to searchable, the widget's two barriers, access and billing, isolation between businesses, and the path from a pull request to production;
    - three tables: who calls the API and how it proves it, what each check stops a question with, and the four access states;
    - where the code lives: the API's packages, the web's routes and features, the migrations and the owner-role scripts.
  - **The rule** (Carlos, 2026-11-28): at the end of every phase or sub-phase, the diagram is brought up to date with what was built and republished at the same link. It's step 6 of CLAUDE.md's phase workflow, and Phase 8's sub-phases name it ("How each delivery runs", above).
  - **In English,** like the rest of `docs/` (architecture rules, 6).
  - **Checked in the browser** before publishing, in dark mode at 1568 px: the seven figures with no overlaps. Fixed from that look: the page declares UTF-8, so it also reads right opened as a file, and the checks' red dots no longer touch their titles.
  - **Checks:** none run; no app changed.

- **2026-11-28 (v158)** — 8.5 in production: its release steps and most of its "Done when", checked by Claude with Carlos's OK.
  - **Release:**
    - Railway's deploy of PR #27 is live;
    - Neon `main` is at migration 0013;
    - `/health` answers 200;
    - `openapi.json` has the five `/uncovered-questions` routes;
    - the pricing's "Coming soon" is gone.
  - **The backfill,** from Railway's console:
    - `--dry-run` printed `businesses=2 refusals=9`;
    - the real run printed `recorded=9 new_groups=8 failed=0`;
    - Neon `main` holds 3 open "not documented" groups (3 questions) and 5 open "off topic" groups (6 questions).
  - **Checked on askit.site:**
    - **Grouping.** «¿Tienen parqueadero?» and «¿Hay parqueadero?», asked in the demo, joined La Terraza's existing parking group, now at 3 times, all from the demo channel and in Spanish. «¿Quién ganó el Mundial de 2022?» went only to "Off topic", where it joined an earlier group.
    - **Test my bot never records.** A Test my bot refusal shows in neither list; `test` questions: 0.
    - **A hit, on the link.** On Carlos's link (`help`), turned on for the check:
      - a refusal showed with its channel, language and local time, and the map counted it today;
      - "Answer it" made the FAQ ready (1 passage) and moved the group to "Resolved";
      - asked again, the answer cited the FAQ, and the group shows "1 hit since 28 Nov".
    - **Dismiss, restore, mark as covered and reopen** work. The group they were tried on is open again.
    - **Sentry** has nothing new.
  - **Cleaned up:**
    - the test FAQ is deleted; its group stays resolved and says the FAQ was deleted, as designed;
    - the link is turned off again.
  - **Still open:**
    - "Answer it, in the demo": La Terraza belongs to another Clerk account, not Carlos's usual one, so it needs that account. The parking group is waiting at the top, at 3 times.
    - Every screen in EN and ES, light and dark, at 390, 834 and 1440 px, in production. Checked only locally before the PR; on askit.site it was seen only in ES, light, at 1568 px.
    - No question text in Railway's logs: not read this time.
  - **Follow-ups:**
    - copy v100–v158 to the Spanish plan;
    - Conversations' filters wrap at 834 px;
    - re-anchoring the groups after an embedding-model change;
    - checking the cut again on real questions.

  Next: 8.6 (Usage and Overview), in a new session.

- **2026-11-28 (v159)** — 8.6's kick-off, and design 2i approved by Carlos: canvas "Askit · Fase 2i · Resumen y uso".
  - **The kick-off:**
    - the branch `feat/8.6-usage-overview`, created by Carlos from `main`;
    - **the legal check answers yes** (Carlos confirmed): the data policy already names, among its purposes, emailing the owner when the assistant nears or reaches its monthly limit; the privacy policy keeps the Pro account's email and names Resend for "the Pro plan's notices". No legal text changes.
  - **Decided by Carlos, in the brief** (Claude's four recommendations): Overview's bars cover the current period; Usage's curve uses the same `BarChart`, cumulative; "Not covered yet" shows only "Not in your documents"; the checklist leaves Overview once done. The rest of the brief and the two emails' text approved with it (8.6, "Decided in design 2i").
  - As in 2a–2h, the canvas is drawn in light mode only, and dark mode is checked in code.

- **2026-11-28 (v160)** — 8.6a done on `feat/8.6-usage-overview`: Usage's reads in the API.
  - **Migration 0014:**
    - the index `ix_messages_business_id_created_at`, for the period's counts; building it briefly blocks writes to `messages`;
    - `limit_80_notified_at` and `limit_100_notified_at` on `monthly_question_counts`, empty until 8.6b claims them;
    - no new table, grant or policy. The downgrade was run on the test database, then the upgrade again.
  - **`GET /usage?tz=`** (`usage/`, behind `get_current_business`):
    - the period's customer questions from the counter the limit enforces, the limit, and the level: `near` from 80 % (rounded up: 1,600 of 2,000), `reached` at the limit;
    - the period: its start and end, its kind (the calendar month in UTC for comp, Polar's billing cycle for a subscriber) and whether it renews (not for a plan canceled for its end);
    - the space the originals take, from Documents (`DocumentsService.storage_use`), and Test my bot's day, from its own service;
    - the link's and the widget's questions on every local day of the period, first to last, and today's date in the owner's zone;
    - the period's customer questions by channel, language and result (with a source, not documented, off topic), and the Test my bot and demo questions apart. No LLM cost.
  - **`GET /usage/notice`:** the count, the limit, the level and the period, for the notice and the bell.
  - **`core/time_zones.py`** with `tzdata` (2026.6): `tz` must be an IANA name tzdata knows; anything else, or none, is a 422 `VALIDATION_ERROR` naming `tz`. 8.7 reuses it.
  - **Billing's `AccountAccess`** carries the period's kind and says whether it ends with its period, so Usage asks the one helper that decides access.
  - **Rules 17** reworded: Test my bot shows each answer's tokens and cost; Usage counts questions against the plan's limits and shows no LLM cost.
  - **`schema.d.ts`** regenerated.
  - **Tests:** the month's customers by local day (the month's first hours on Oct 31 in Bogotá, a question from October left out), channel, language and result, with test and demo apart; a subscriber's period from its first instant, and a canceled plan that doesn't renew; the notice at 7, 8 and 10 of 10; an unknown, too long or missing zone; another business's questions, count and documents never shown, through the API and through the reads without Row-Level Security; an account without the dashboard; the days in Bogotá, UTC, Kolkata (+5:30) and Polar's period; the 80 % threshold rounded up; the zone names.
  - **Checks:** API: ruff, format, mypy, pytest (1068 tests). Web: lint, type check, i18n (1484 keys), Vitest (791 tests) and the build.
  - **Size:** about 470 new lines outside tests plus 55 changed, so `/overview` moved to 8.6a2, as the plan's fallback says.

  Next: 8.6a2 (`GET /overview`).

- **2026-11-28 (v161)** — 8.6a2 done on `feat/8.6-usage-overview`: Overview's read in the API.
  - **`GET /overview?tz=`** (`usage/`, behind `get_current_business`), customers only:
    - the period's count against the limit, its level and its period, and its customer questions by result (the KPIs), as Usage counts them;
    - today and every day of the period in the owner's zone;
    - the checklist: a ready document; a name and a greeting in either language; a contact channel; a Test my bot question, ever; the link on with its address, or the widget on with a site;
    - "Not covered yet": the 3 most asked open groups of "Not in your documents", all their questions counted, whatever the period;
    - the latest 5 link and widget questions, each with its conversation, channel, language, result and time.
  - **Each figure from its own feature's service:** Usage's period and counts (`UsageService.activity`, shared with `/usage`); Documents (`has_ready_document`); Assistant; Widget & link; Test my bot (`has_asked`); Uncovered questions (`most_asked_open`, the list's query with no period); Conversations (`latest_questions`).
  - **`schema.d.ts`** regenerated.
  - **Tests:** a first visit (nothing done, every day empty); the checklist with every step done, and with a widget without a site, a document still processing and a name without a greeting; "Not covered yet" in order, with questions from before the period counted and the dismissed and off-topic groups left out; the latest questions newest first without Test my bot's or the demo's, and the KPIs; another business never shown; an unknown zone.
  - **Checks:** API: ruff, format, mypy, pytest (1075 tests). Web: lint, type check, i18n (1484 keys), Vitest (791 tests) and the build.
  - **Size:** about 270 lines outside tests.

  Next: 8.6b (the warning emails), its refactor commit first.

- **2026-11-28 (v162)** — 8.6b done on `feat/8.6-usage-overview`: the 80 % and 100 % warnings by email.
  - **The refactor, with no visible change** (its own commit):
    - the launch email's HTML shell moves to `email/shell.py` (`EmailContent`, `render_email`), which every email shares; the launch email's text and HTML come out byte for byte the same, compared before and after;
    - Resend's pacing runs under a lock. Three emails sent at once had two of them wait for the same pause and start together; a test reproduced it first.
  - **The warnings:**
    - **`Settings`** reads `RESEND_API_KEY` (optional) and `EMAIL_FROM` (`Askit <hola@askit.site>` by default). Without the key the API starts, logs `email_disabled reason=no_key` once, and schedules no warning.
    - **The reserve** of the month's counter also says whether each warning was claimed. After a link or widget answer is stored and counted, never after a question given back, the visitors' path schedules a background task when a level is due (`limits.helpers.due_warning`).
    - **The task** (`limits/warnings.py`), in sessions of its own:
      - it finds the owner's stored email and language (`BillingService.contact`; English without a language);
      - it claims the level's marker with a conditional UPDATE, so of two questions at once only one email goes;
      - it sends the approved text (`email/limit_warning.py`) with a button to Usage, the reset as a date in UTC, and an idempotency key per business, period and level;
      - it never raises: a refusal from Resend leaves the marker claimed and the dashboard's notice in place. Its logs carry only ids and reasons, never the address.
    - **`scripts/send_limit_warning.py --test-to <address>`:** both levels in both languages (4 emails) with the real texts, touching no business; `--ending` sends a canceled plan's variant.
    - **ruff** allows the typographic quotes and apostrophe (’ “ ”) the texts share with the web.
  - **`.env.example` and `DEPLOYMENT.md`:** the API's Resend key in Railway's table, the startup check, the warnings and the test send.
  - **Tests:**
    - the texts in both languages, as approved, the canceled plan's variant, no images, one link, the counts;
    - which warning is due, and never the 80 % after the 100 %;
    - the reservation's markers and a claim that wins once, only for its own business;
    - the task: one email for two runs, in the owner's language or English; nothing without an email, and nothing claimed; a count given back claims nothing; a refusal that stays claimed with no address in the log; a canceled plan's text;
    - on the link: the 80 % at the 4th of 5 and the 100 % at the 5th, once each; a question given back at the limit sends nothing; without the key, the link answers and nothing is claimed;
    - the API starts with and without the key; the pacing.
  - **Checks:** API: ruff, format, mypy, pytest (1110 tests). No API schema changed (`schema.d.ts` regenerated identical), and the web didn't change.
  - **Size:** about 520 new lines outside tests (a third of them the approved texts) plus 170 changed: at the cap.

  Next: 8.6c (the chart components in `components/ui`).

- **2026-11-28 (v163)** — 8.6c done on `feat/8.6-usage-overview`: the dashboard's chart pieces in `components/ui`, with no visible change in the product.
  - **`BarChart`:** 8.5's day bars, now the dashboard's one chart:
    - solid bars in the inverse tone from one baseline, no axis or grid;
    - each bar as tall as its share of the largest, with a floor of 10 %; a value of 0 is a thin line;
    - a highlighted bar is hatched, with an optional tag above it (a `ValueTag`), and ticks spread under the baseline;
    - read aloud as one image. Uncovered questions' map uses it unchanged.
  - **`KpiRow`** (`KpiRow`, `KpiCard`, `Kpi`): Documents' summary row, which swipes on a phone, shares the row on a tablet and makes three columns on a desktop. Each figure has its label on top, and its number, caption and an optional footer at the bottom. Documents' summary and its skeleton use it.
  - **`ProgressBar`:** the thin rounded bar, on an inset block or the dark card, in lime, the text color or grey. It replaces four copies: the upload zone's space, Documents' dark card, an upload in progress, and a passage's relevance in Test my bot (more than the plan listed: the same bar, repeated four times).
  - **The design-system page:** a new section, "Charts and figures", shows the three in light and in dark, as the dashboard uses them. The old "Value tag and charts" demo goes with its inline bars: the component has one look, 2h's, so the page now shows it as it is.
  - **Not applied yet:** the data-visualization checks of a bar's width (at most 24 px) and square corners at the baseline. Applying them would change 8.5's map, so they're for 8.6d's bars, with the approved canvas.
  - **Checked in the browser:**
    - the design-system page in light and dark, at 390, 834 and 1920 px;
    - Documents and Uncovered questions, in Spanish, light and dark, on a desktop and at 390 px. Against the local API with the Docker database and a synthetic business: Neon `dev` took 16 s to connect and about 1 s a query from here that day, past the web's 10 s wait.
    - Migration 0014 ran on Neon `dev`.
    - Test my bot's relevance bars weren't looked at, since they need an answer from the model; they keep the same classes.
  - **Checks:** Web: lint, type check, i18n (1499 keys), Vitest (791 tests) and the build. The API didn't change.

  Next: 8.6d (Overview).

- **2026-11-28 (v164)** — 8.6d done on `feat/8.6-usage-overview`: Overview, the dashboard's home.
  - **`/[locale]/overview`** (`features/overview/`), server components only, read with the owner's session and the `askit_tz` zone (`GET /overview?tz=`), behind `PlanGate` like every section but Billing:
    - **the figures:**
      - the period's questions against the plan, the view's one dark card, with its bar and the period's wording: «de 2000 en noviembre (mes calendario en UTC)» for comp, «del 23 nov al 23 dic» for a subscriber, «hasta el 23 dic, cuando termina tu plan» for a plan canceled for its end;
      - those answered with a source and their share;
      - those not in the documents;
    - **the questions per day:** every day of the period in the owner's zone, today hatched, the days to come empty, each day's count in a value tag while the pointer is over it, and the first, middle and last days below;
    - **the setup checklist** until its five steps are done, each a link to its section;
    - **the latest 5 customer questions,** each opening its conversation, with when, where and how it went; before the first one, the way to Widget & link;
    - **"Not covered yet":** the 3 most asked open groups of "Not in your documents", each opening in Uncovered questions, and "See all".
    - Loading has its skeleton, and an error says so with "Try again".
  - **The home moves:** `DASHBOARD_HOME_PATH` is `/overview`, so the logo, Clerk's sign-in fallback and Billing's "Your dashboard" lead there. The Overview tab is no longer "coming soon". After paying, the owner still lands on Documents, as 2g decided.
  - **`BarChart`** gains what Overview needs: a day still to come keeps its place empty, and a bar can show its tag while the pointer is over its column.
  - **Rules 4:** the list of features matches the folders, with `overview`, and `usage` and `account` still to come.
  - **Checked in the browser:**
    - against the local API with the Docker database and a synthetic business (Neon `dev` was still slow from here);
    - Spanish and English, light and dark, at 1920, 834 and 390 px;
    - the value tag on hover, the logo's link and the current tab.
  - **Tests:** the checklist's count, the share answered, today and the days to come among the bars, across a year's end, and the ticks; the dashboard's paths and Billing's way in now include Overview.
  - **Checks:** Web: lint, type check, i18n (1543 keys), Vitest (797 tests) and the build. The API didn't change.
  - **Size:** about 500 lines of code outside tests, and 120 of messages.

  Next: 8.6e (Usage, the shared notice and the header bell).

- **2026-11-28 (v165)** — 8.6e done on `feat/8.6-usage-overview`, and with it 8.6's code: Usage, the shared notice and the header bell.
  - **The size** (Carlos's choice at its kick-off): one sub-phase of about 630 lines of code and 140 of messages, over the cap, rather than two.
  - **`/[locale]/usage`** (`features/usage/`), among the tools, server components only (`GET /usage?tz=`), behind `PlanGate`:
    - **three meters:**
      - the period's customer questions, the view's one dark card, with its reset in local time («se reinicia el 30 nov, 19:00»), or, for a plan canceled for its end, «tu plan termina el …» with a link to Billing;
      - the space, as Documents shows it, «se libera al borrar documentos»;
      - Test my bot today, «se reinicia hoy a las 19:00» or «mañana», after UTC's midnight in the owner's zone;
      - the bars stay neutral; past 80 % an amber dot, at the limit a red one, both with their words for screen readers.
    - **the questions so far:** the same `BarChart`, cumulative, against the limit (its `max`), with a solid line at it and a dashed one at 80 % (its new `lines`); today hatched, the days to come empty, each day's total on hover;
    - **"Not counted toward your plan":** Test my bot's questions this period, and the demo's only when there are any;
    - **the breakdowns** by channel, language and result, each with its count and share. No LLM cost (rules 17).
  - **`UsageNotice`,** above Overview (with "See usage") and Usage: an amber 3 px left border past 80 % and a red one at the limit, with the approved text and until when in local time; the canceled plan's variant; it can't be closed.
  - **The header's bell:** a link to Usage, with an amber or red dot (`GET /usage/notice`), its name and tooltip saying what the dot shows. Only while the dashboard is open (not in the limited one; the pending state never shows the dashboard). Any error reading it means no dot. It loads on its own, so it never holds the header up.
  - **Refactors on the way:**
    - `toMegabytes` moves from Documents to `utils/megabytes.utils.ts`, now that Usage shows the space the same way (rules 4);
    - `firstMiddleLast` in `utils/list.utils.ts` gives Overview's and Usage's ticks;
    - `ProgressBar` gains a track for a card.
  - **Found in the check, fixed:** on a phone, a meter's screen-reader-only words escaped the swiping row and widened the page (its absolute box had no positioned ancestor inside the row). Every `KpiCard` is now `relative`.
  - **Checked in the browser:**
    - against the local API with the Docker database, a synthetic business and `MONTHLY_QUESTION_LIMIT=20`;
    - 19 of 20 (the amber notice, dots and bell) and 20 of 20 (the red ones, with Test my bot at 10 of 10);
    - Overview's notice with "See usage";
    - Spanish and English, light and dark, at 1920, 834 and 390 px, with the bell fitting beside the business at 390.
    - Not seen: a canceled plan's texts and the limited dashboard without the bell (both read from the code and the API's tests).
  - **Tests:** the meters' level at 80 % rounded up and at the limit, shares, the cumulative bars, `firstMiddleLast` and `toMegabytes` in `utils/`, the dashboard's paths with Usage.
  - **Checks:** Web: lint, type check, i18n (1589 keys), Vitest (802 tests) and the build. The API didn't change.
  - **8.6's code is complete.** Before the merge, its gates ("Release" above): the Resend production key in Railway; a development run with `MONTHLY_QUESTION_LIMIT=5` that sends both emails to Carlos's inbox (his OK first); then Claude says 8.6 is ready to merge.

  Next: 8.6's gates before the merge.

- **2026-11-28 (v166)** — 8.6's development run with `MONTHLY_QUESTION_LIMIT=5`, one of its gates before the merge (Carlos's OK).
  - **Where:** the local API and web against the Docker database, Carlos's choice, since Neon `dev` was very slow from here that day. Setup:
    - a synthetic business for Carlos's development account (comp), with its link on at `/c/esquina-local`;
    - Resend's `askit-dev` key;
    - the account's stored email, a Gmail address, in Spanish.
  - **What happened:**
    - questions 1–3 on the link: answered (refusals: the synthetic documents have no passages), no warning;
    - question 4: the 80 % email went (`limit_warning_sent level=near`), and Overview showed the amber notice with "Ver uso" and the bell's amber dot;
    - question 5: the 100 % email went (`level=reached`), with the red notice and dot;
    - question 6: the link said «El chat no está disponible en este momento» (403, `link_month_used`), and no email went;
    - the logs named only ids, levels and Resend's email ids, never the address.
  - **The limited account,** simulated (the account out of `DASHBOARD_OWNER_IDS` and a subscription ended two days before): it reached Billing, «Terminado» with «Reactivar», with every other section locked and no bell. The simulation was removed after.
  - **Left to Carlos:** confirming that both emails arrived, in Spanish, in his inbox; the Resend production key in Railway; deleting `askit-prod-launch`; the DMARC report address.

- **2026-11-28 (v167)** — 8.6 in production: its release steps and part of its "Done when", checked by Claude with Carlos's OK.
  - **Before the merge:**
    - both development emails arrived in Spanish in Carlos's inbox (he confirmed);
    - Resend's production key `askit-production` (sending access, `askit.site` only) was created by Carlos and set in Railway as `RESEND_API_KEY`;
    - `askit-prod-launch` no longer appears among Resend's keys.
  - **Release:**
    - Railway's deploy of PR #29 is live;
    - its pre-deploy ran 0013 → 0014 on Neon `main`, and the API started with no `email_disabled` in its log;
    - `openapi.json` has `/usage`, `/usage/notice` and `/overview`.
  - **Checked on askit.site,** with Carlos's comp account, in Spanish, light, at 1568 px:
    - Usage shows the three meters (customer questions with the reset «30 nov, 19:00», the space, Test my bot today), the cumulative curve with its lines at 2000 and 1600, Test my bot's questions apart, and the breakdowns by channel, language and result;
    - the header has Overview and the bell.
  - **The test send** (Carlos's OK): from Railway's console, `send_limit_warning.py --test-to` sent the four emails (80 % and 100 %, ES and EN) with the production key. All four reached Carlos's inbox, not spam.
  - **The diagram** marks 8.6 done (`docs/8.6-in-production`, merged).
  - **Still open:**
    - Overview, and a link question adding one to both pages, not checked in production;
    - English, dark mode, 834 and 390 px in production;
    - Sentry and Railway's logs not read;
    - the DMARC report address, Carlos's.
  - **Recorded on `feat/8.7-account`,** with 8.7a's commit, not in a `docs/8.6-close` pull request: the diagram's pull request was merged and 8.7's branch created before this entry.
  - **Follow-ups:**
    - copy v100–v169 to the Spanish plan;
    - the warnings' reset is a date in UTC; Account's time zone could show it in local time (8.6's note), but no 8.7 sub-phase does it.

- **2026-11-28 (v168)** — 8.7's kick-off, and design 2j approved by Carlos.
  - **The kick-off:**
    - the branch `feat/8.7-account`, created by Carlos from `main`;
    - **the legal check answers no,** as the plan expected: the policies don't cover the preferences, self-service export and deletion, or `askit_tz` in the dashboard. 8.7f changes them, Spanish first.
  - **Confirmed in the code:**
    - 0015 is free;
    - `accounts` has `locale`, but no zone, theme or shadow;
    - Account is in the navigation as "coming soon", open in the limited dashboard;
    - `globals.css` already has `data-theme` (light, dark, system) and `data-card-shadow` (none, typical, optimized);
    - the zone comes only from the `askit_tz` cookie;
    - `ConfirmDialog` has no details or typed confirmation;
    - 8.4's `export_business.py` and `delete_business.py` are in place.
  - **Decided by Carlos, in the brief** (Claude's four recommendations): Clerk's profile in a modal; a native `Select` for the zone; two segmented controls for the look, with no preview; the refund note in the delete dialog. The rest of the brief approved with it (8.7, "Decided in design 2j").
  - **Gates ahead:**
    - before 8.7e1, `fva` in both Clerk instances' session tokens, and Clerk's self-deletion still off;
    - before the merge, 8.7f's texts approved and a throwaway production account for the deletion check.

- **2026-11-28 (v169)** — 8.7a done on `feat/8.7-account`: Account's settings in the API, and what `askit_app` needs to delete an account.
  - **Migration 0015:**
    - `accounts` gains `time_zone` (empty: automatic), `theme` (default `light`) and `card_shadow` (default `none`), each checked against its list;
    - `businesses` gains `delete_bound`: `askit_app` deletes only the bound business, never a demo one, and the tables with its `business_id` follow by cascade;
    - `askit_app` deletes from `accounts`, `subscriptions` and `demo_question_counts`, and writes the tombstone and the retired address, with UPDATE of their timestamp only;
    - the downgrade was run on the test database, then the upgrade again.
  - **`account/`,** a new package:
    - `GET /account`: the language, the zone, the theme and the shadow, or the defaults without writing anything;
    - `PUT /account/preferences`: the four at once. An unknown zone, a value out of its list or an extra field is a 422 that names the field, never its value;
    - both through `get_account_owner`: comp and an open or limited subscription get in; a payment on its way, `SUBSCRIPTION_PENDING`; anyone else, `DASHBOARD_NOT_AVAILABLE` and no row; a deleted account, `ACCOUNT_DELETED` first.
  - **The tombstone** also stops `GET /billing/status` and the creation of a business (`ensure_for_owner`): 403 `ACCOUNT_DELETED`, and nothing written.
  - **Rules 8 and 16:** who gets Account, a deleted account staying deleted, and `askit_app`'s new grants.
  - **Tests:**
    - Account: the defaults without a row, a save that keeps the email, a comp account without a row, the language its emails use, seven refused values, a limited account, and the demo-only, data-gone, pending and deleted accounts;
    - `GET /billing/status` and the dashboard refuse a deleted account and write nothing;
    - as `askit_app`: a bound delete cascades; unbound, another business's and a demo's remove nothing; an account's rows go; the tombstone and the retired address are written twice; deliveries, tombstones and retired addresses can't be deleted.
  - **Checks:**
    - API: ruff, format, mypy (354 files) and pytest (1134 tests, with the Docker database, none skipped);
    - Web, for the regenerated `schema.d.ts`: lint, type check, i18n (1589 keys), Vitest (802 tests) and the build.

  Next: 8.7b, the Account page with Profile, Language and Time zone.

- **2026-11-28 (v170)** — 8.7b done on `feat/8.7-account`: the Account page with Profile, Language and Time zone.
  - **`/[locale]/account`** (`features/account/`), among the tools, open in the limited dashboard too, like Billing (no `PlanGate`):
    - **Profile:** Clerk's photo, name and email, and "Edit profile", which opens Clerk's own screens in a modal;
    - **Language and time zone:**
      - the language, a segmented control (Español / English): the dashboard's only switch, and its emails' language;
      - the zone, a native select grouped by region, with "Automatic" first;
      - each change applies at once (8.7, "Decided at 8.7b").
  - **The account's language rules the dashboard:** a page in the other language goes to the same page and query in the account's, before it draws (the proxy's page path and the layout's redirect).
  - **The account's zone:** the dashboard's dates and resets follow it (`getOwnerTimeZone`), or the browser's until it picks one; the demo keeps the browser's.
  - **Checked in the browser,** against the local API with the Docker database, with Carlos's development account (comp):
    - `/en/usage?from=test` opened `/es/usage?from=test`, in Spanish;
    - picking Madrid showed "Cambio guardado.", and Usage's reset read «1 dic, 1:00» instead of «30 nov, 19:00»;
    - picking English moved the page to `/en/account`, and `/es/overview` then opened `/en/overview`;
    - "Edit profile" opened Clerk's modal, with no account deletion in it;
    - with the API down, a change went back and the error toast said so;
    - the limited dashboard (simulated, then removed) opened Account with every section locked but Billing and Account;
    - light and dark, and 390, 834 and 1568 px, in Spanish and English.
    - The account was left in Spanish, with the zone automatic.
  - **Tests:** `hrefForLocale` (the same page and query; nothing for a page already in it, another page, another site or an unknown language), the dashboard's paths with Account, and the zones' groups, labels and offsets with daylight saving.
  - **Checks:** Web: lint, type check, i18n (1619 keys), Vitest (818 tests) and the build. The API didn't change.

  Next: 8.7c, Appearance and Notifications.

- **2026-11-28 (v171)** — 8.7c done on `feat/8.7-account`: Appearance and Notifications.
  - **Appearance** (design 2j): the theme (light, dark, system) and the card shadow (none, typical, optimized), two segmented controls. A pick shows on the whole dashboard at once, Clerk's menu and screens included, and goes back with a toast if saving fails. The landing, the demo and sign-in stay light.
  - **Notifications:** a text card. Askit writes only at 80 % and 100 % of each period's questions, and the 100 % email can't be turned off, since it says the link and the widget stopped.
  - **How it's built:** 8.7, "Decided at 8.7c".
  - **Checked in the browser,** against the local API with the Docker database, with Carlos's development account:
    - Madrid, then dark: both kept, and after a reload Overview was dark, with the typical shadow on its cards, and Usage's reset read «1 dic, 1:00»;
    - Clerk's account menu opened in dark;
    - the landing and the demo stayed light. From the demo into the dashboard and back, `<html>` lost the theme again;
    - with the API down, light went back to dark, and the error toast said so;
    - light and dark at 390, 834 and 1568 px, in Spanish and English;
    - the account was left in Spanish, light, with no shadow and the zone automatic.
  - **Found, not from 8.7c:** a fresh local API answered one `GET /account` with a 500 when its first fetch of Clerk's keys failed (`PyJWKClientConnectionError`). The page showed its load error, and "Reintentar" loaded it. Follow-up: a failed fetch of Clerk's keys could answer 503, or retry once.
  - **Checks:** Web: lint, type check, i18n (1633 keys), Vitest (818 tests) and the build. The API didn't change.

  Next: 8.7d, the export.

- **2026-11-29 (v172)** — 8.7d done on `feat/8.7-account`: Your data, the account's export.
  - **The texts:** Carlos approved the README, the files' and columns' names in ES and EN, and the card's texts (8.7, "Decided at 8.7d").
  - **`GET /account/export?locale=`:**
    - a ZIP with the account, its plan and demo counts, and its business's settings, documents, originals, passages, conversations and uncovered questions, in the person's language;
    - read through each package's service, with the business bound for Row-Level Security;
    - at most 5 an hour per account.
  - **Your data,** a card in Account: «Descargar mis datos (ZIP)», «Preparando tu archivo…», a failure to try again, and «Llegaste a 5 descargas en una hora. Inténtalo de nuevo a las {hora}.».
  - **`scripts/export_business.py`** calls the same export, with `--locale` (`DEPLOYMENT.md`).
  - **Checked in the browser,** against the local API with the Docker database, with Carlos's development account:
    - the ZIP came in Spanish (`cuenta.csv` … `sin_responder.csv`, with its README), through the CORS preflight;
    - the first try left the download halfway, its file's address freed too soon; fixed, the ZIP came whole;
    - after five, the card said «Llegaste a 5 descargas en una hora. Inténtalo de nuevo a las 11:13.», an hour after the first in Bogotá's time;
    - the card read right in English, and the account was left in Spanish.
  - **Tests:**
    - the ZIP in Spanish and in English;
    - only the account's own business's rows and files, as `askit_app`;
    - an account without a business;
    - cells never run as formulas, with yes and no in the language;
    - the endpoint's name and type, the sixth download in an hour, the language required, an account without a dashboard;
    - on the web, `exportFailure` and `exportFileName`.
  - **Checks:**
    - API: ruff, format, mypy (356 files) and pytest (1140 tests, with the Docker database, none skipped);
    - Web, with `schema.d.ts` regenerated: lint, type check, i18n (1639 keys), Vitest (826 tests) and the build.

  Next: 8.7e1, deleting the account in the API, with ADR 0011. Before it, `fva` in both Clerk instances' session tokens.

- **2026-11-29 (v173)** — 8.7e1 done on `feat/8.7-account`: deleting the account in the API, with ADR 0011.
  - **`DELETE /account`** (`AccountDeleter`):
    - Polar's customer first, anonymized, which cancels the plan;
    - then the R2 originals under the storage lock;
    - then, in one commit, the business and its rows, the account's rows, the tombstone and the link's retired address;
    - 204, and a retry finishes a run that stopped halfway.
  - **It asks for a first factor from the last 10 minutes** (`fva`), else 403 `REVERIFICATION_REQUIRED`. A demo business's owner gets 409 `DEMO_BUSINESS_OWNER`.
  - **Polar's client** gains `delete_customer`: 204 and 404 are done; anything else is a `PaymentsError`.
  - **ADR 0011:** the order and why, what goes where, and what stays a while (Polar's orders, Neon's recovery window, Resend's logs, the tombstone, the retired address).
  - **Rules 8; `DEPLOYMENT.md`'s Clerk section** names `fva` and its check.
  - **Tests:**
    - as `askit_app`: everything of the account goes and only the other business's R2 file and rows stay; the tombstone and the retired address stay; the dashboard and Account then refuse the session;
    - no deletion without a recent first factor (11 minutes, `-1`, none);
    - Polar failing stops it before R2 and the rows;
    - R2 failing leaves every row, a retry finishes, and a third call still answers 204;
    - a demo owner is refused before Polar; an account without a dashboard deletes nothing;
    - `fva` read from the token (seven shapes);
    - the Polar client's DELETE with `anonymize=true`, its 204 and 404, and a refusal.
  - **Checks:**
    - API: ruff, format, mypy (360 files) and pytest (1163 tests, with the Docker database, none skipped);
    - Web, with `schema.d.ts` regenerated: lint, type check, i18n (1639 keys), Vitest (826 tests) and the build.

  Next: 8.7e2, the delete flow on the web: the dialog with its typed word, Clerk's reverification, and deleting the Clerk user.

- **2026-11-29 (v174)** — 8.7e2 done on `feat/8.7-account`: the delete flow on the web.
  - **"Eliminar tu cuenta",** a danger card in Account (a 3 px red left border, with text). Its dialog:
    - what's deleted now: documents, originals and passages; conversations and uncovered questions; the assistant, link and widget; the account and its sign-in user;
    - what's kept a while: Polar's orders, anonymized; the database's backups; the emails' records; the deleted-account mark (30 days) and the link's address (12 months);
    - for a paying plan, the note that it's canceled at once, and where to ask for the first payment's refund first;
    - ELIMINAR (DELETE in English) typed to enable the button.
  - **Then:** Clerk's reverification when needed, «Eliminando tu cuenta…», a failure with «Reintentar», or «Cuenta eliminada. Cerrando tu sesión…» and the landing (8.7, "Decided at 8.7e2").
  - **`DEPLOYMENT.md`:** `CLERK_SECRET_KEY` now also deletes the Clerk user.
  - **Tests:** `isPaying` for each plan. The flow itself is Clerk's reverification and the browser's session: it's checked by hand, not by unit tests.
  - **Not checked in the browser yet:** Claude in Chrome disconnected before the check. Still to do before the merge:
    - the card and its dialog in ES and EN, light and dark, mobile and desktop;
    - the plan's note, with a simulated subscription;
    - Clerk's reverification opening over the page and its cancel, with the API stopped, so nothing can be deleted;
    - the whole deletion, with a throwaway account, in development and in production (8.7's release gate).
  - **Checks:** Web: lint, type check, i18n (1664 keys), Vitest (832 tests) and the build. The API didn't change.

  Next: the browser checks above, then 8.7f, the legal texts.

- **2026-11-29 (v175)** — 8.7e2's browser checks, on `feat/8.7-account`, in development.
  - **How:** Claude in Chrome didn't reconnect, so they ran in Playwright's browser, signed in to Carlos's development account through a Clerk test link, and against the local API on the Docker database.
  - **Checked:**
    - the card and its dialog in ES and EN, light and dark, at 1280 px and 390 px (the bottom sheet), and the sheet scrolling at 375 × 600;
    - the confirm button off until the word is typed, in either case, and the word cleared each time the dialog opens;
    - the plan's note in ES and EN, light and dark, with a simulated active subscription and the account out of `DASHBOARD_OWNER_IDS` (both undone afterwards);
    - Clerk's reverification opening over the page once our dialog closes, in Spanish, and closing it returning the card to its start, with no error. The API was stopped first, so nothing could be deleted.
  - **Fixed:** with the plan's note, the dialog opened with the focus on its Refunds link, the first thing that takes it. `ConfirmDialog` now focuses the word's field after `showModal()` (8.7, "Decided at 8.7e2").
  - **Learned:** a session opened by a Clerk test link carries `fva` [99999, 99999], never verified, so it always asks for reverification. Reverification sends a code to the account's email, so only its owner can complete it.
  - **Still to do before the merge:** the whole deletion with a throwaway account, in development and in production (8.7's release gate).
  - **Checks:** Web: lint, type check, i18n (1664 keys), Vitest (832 tests) and the build. The API didn't change.

  Next: 8.7f, the legal texts.

- **2026-11-29 (v176)** — 8.7's whole deletion, in development, on `feat/8.7-account`.
  - **The account:** a throwaway user in Clerk's development instance (a `+clerk_test` address, no password), added to `DASHBOARD_OWNER_IDS` in the local API only. Signed in through a Clerk test link, it:
    - named its business and uploaded a synthetic Markdown document (4 passages);
    - chose a `/c` address and turned the link on;
    - got, on its link, an answer to a documented question and a refusal for an undocumented one.
  - **The deletion:** ELIMINAR, then Clerk's reverification, where Carlos typed the test code.
    - The API answered `DELETE /account` with 204, after `polar_customer_deleted` (the sandbox), `owner_data_deleted` (1 original) and `account_deleted`.
    - The web deleted the Clerk user, signed out and opened the landing.
  - **Checked afterwards:**
    - every table with the business's `business_id` at 0 rows (10 of them had some), and its business and account rows gone; the other account and its business untouched (2 → 1 each);
    - the tombstone and the retired address written;
    - the business's folder in the development bucket empty (1 object before);
    - the Clerk user gone;
    - the page's requests right after the deletion answered 403, and no business or account row came back;
    - its link shows «No encontramos este chat».
  - **Follow-up:** `polar_customer_deleted` reads the same when Polar had no customer (404). A field telling both apart would help answer a person who asks what happened to their payment data.
  - **Still to do before the merge:** the same deletion in production (8.7's release gate).
  - **Checks:** none; the code didn't change.

  Next: 8.7f, the legal texts.

- **2026-11-29 (v177)** — 8.7f done on `feat/8.7-account`: the legal texts, approved by Carlos with Claude's five recommendations (8.7, "Decided at 8.7f").
  - **What they now say,** in ES and EN:
    - the terms: Account's copy and deletion, while a demo-only account still writes to delete it; deleting is final, cancels the plan at once and doesn't refund the current period;
    - the privacy policy: the dashboard's preferences, the profile photo, `askit_tz` in the dashboard, and what deleting removes and what stays a while;
    - the data policy: the same, plus Account's two requests (the ZIP, put together on the spot and not kept; the deletion, with ELIMINAR and a recent verification) and Polar's anonymization;
    - Refunds and the processing agreement, a paragraph each; Billing's card for an ended plan points to Account.
  - **The facts behind them,** read-only:
    - Neon's history is 6 hours, with no snapshots; `dev` and `test` hold no copy of production (branched on 2026-11-03, before any data);
    - Resend keeps sent emails 30 days on every plan;
    - what Polar's `anonymize` does;
    - production's Clerk has no name fields.
  - **`DEPLOYMENT.md`:** Neon's history and Resend's retention, each with what changing it means for the texts.
  - **The date:** 2026-11-30, in the API (`DATA_POLICY_VERSION`, its own commit, first) and on the five pages.
  - **Checked in the browser:** every changed section of the five pages, in ES and EN, renders with no raw tag and the new date. Billing's card wasn't opened: only its text changed, and the type check covers the call.
  - **Checks:**
    - API: ruff, format, mypy (360 files) and pytest (1163 tests, with the Docker database, none skipped);
    - Web: lint, type check, i18n (1664 keys), Vitest (832 tests) and the build.

  Next: 8.7's release: `fva` in production's session tokens and the deletion with a throwaway production account, then Claude says 8.7 is ready to merge.

- **2026-11-29 (v178)** — 8.7's pre-merge gates, in production, with Carlos's OK.
  - **Clerk, read-only:**
    - production's session token is v2, issued by `clerk.askit.site`, and carries `fva` (read in Carlos's Chrome: the claims' names and `fva`, never the token);
    - self-deletion still off (`delete_self: false` in `clerk.askit.site/v1/environment`).
  - **The throwaway account:**
    - Carlos signed it up on askit.site with an address of his own, so the reverification code reaches him;
    - Claude added its id to `DASHBOARD_OWNER_IDS` in Railway's dashboard (the connector doesn't see the `askit` project), keeping the other two, and the API redeployed healthy;
    - in Carlos's Chrome, signed in as it: the business named «Panadería Prueba», a pasted synthetic document (4 passages), and the link `askit.site/c/prueba-borrado-prod`, on.
  - **After the deploy:** Carlos deletes it from Account; Claude checks, read-only, that nothing of it is left and its link answers «No encontramos este chat», then takes its id off `DASHBOARD_OWNER_IDS` (with Carlos's OK).

  - **The legal dates** move to 2026-11-29, the merge day: `DATA_POLICY_VERSION` in the API, then the five pages. Checks: API: ruff, format, mypy and pytest; Web: lint, type check, i18n, Vitest and the build.

  Next: 8.7's merge and deploy, then that check and Phase 8's close.

- **2026-11-29 (v179)** — 8.7 in production: `feat/8.7-account` merged into `main` by Carlos (pull request #31), and deployed by Railway and Vercel.
  - **Read-only, after the deploy:**
    - `openapi.json` has `GET` and `DELETE /account`, `/account/preferences` and `/account/export`; the health check answers 200;
    - Neon `main` is at migration 0015;
    - the legal pages say 29 November 2026.
  - **The deletion, with the throwaway account:** Carlos deleted it from Account, with Clerk's code in his inbox. Then:
    - the Clerk user is gone;
    - Neon `main` has no business, account, subscription or demo counts of it, no orphaned document or passage, and its tombstone and retired address (`prueba-borrado-prod`) at the deletion's time;
    - its link shows «No encontramos este chat».
  - **Not checked:** production's R2 bucket, which no local key or connector reaches. The same flow emptied the folder in development (v176), and the core deletes R2 before the rows.
  - **Afterwards:** Claude took its id off `DASHBOARD_OWNER_IDS` in Railway's dashboard, with Carlos's OK, leaving the two ids from before; the API redeployed healthy.
  - **Recorded on** `docs/8.7-in-production`.

  Next: Phase 8's close, the end-to-end check in production of its "Done when", with billing open.

- **2026-11-29 (v180)** — Phase 8 closed: its "Done when" checked end to end in production, with billing open, on a new account of Carlos's (a Gmail address of his).
  - **Paying:** a 100 % discount, `CIERRE8` (forever, Pro only, 1 use), created by Claude in Polar's production dashboard at Carlos's request. The checkout from `/en/pro` closed at USD 0.00 with no card. The webhook left the subscription `active` (29 Nov to 29 Dec), the consent at version 2026-11-29, and the business created on the dashboard's first visit.
  - **Setting up**, by Claude in Carlos's Chrome, signed in as the account:
    - a business name, a pasted synthetic document (4 passages) and the link `/c/cierre-fase-8`;
    - the widget on `xtrakto.site/waitlist`, a site of Carlos's, which he published with the snippet through Next.js's `<Script>`.
  - **Customers:** on the widget, a documented question answered with its source and an undocumented one refused; on the link, a documented one answered. Conversations shows both chats by channel, Uncovered questions the refused one, and Usage «3 of 2,000» (link 1, widget 2).
  - **Leaving:**
    - the export from Account downloaded whole (the README, ten CSVs and the original);
    - Claude ran the deletion from Account at Carlos's request, and Carlos typed the password in Clerk's reverification.
    - Afterwards: the Clerk user is gone; Neon has nothing of the business or the account, and has its tombstone and retired address; in Polar the subscription is `canceled` at the deletion's second and the customer deleted with its email hashed; the bubble no longer shows on xtrakto.site.
  - **The account's language ruled the dashboard:** bought from `/en`, it was English, and `/es` pages moved to `/en` (8.7b).
  - **Found on the way:**
    - **Allowed sites need «Save changes»,** while the link and the widget switches save at once. Claude added the site without saving, and the bubble stayed away (the config answered 403) until it was saved. Follow-up: save a site when it's added, or say clearly that it isn't saved yet.
    - **The export's file names:** a pasted text's original has no extension, and the ZIP's date is UTC's (`askit-data-2026-11-30.zip` at 19:04 in Bogotá). Follow-up: `.md` for pasted text, and the date in the account's zone.
    - **Polar's subscription still shows the customer's external id** (the Clerk id, no personal data), though Polar's docs say deleting clears it. Noted, nothing to do.
    - Earlier follow-up still open: `polar_customer_deleted` reads the same with or without a customer (v176).
  - **Left for Carlos, any time:** taking the snippet off xtrakto.site, and deleting the spent `CIERRE8` in Polar.

  Next: Phase 9, more demo businesses (to expand first, as an outline).

- **2026-11-29 (v181)** — Phase 9 expanded and approved by Carlos, with the store's name, *Bolt & Byte*: sub-phases 9a–9d, design 2k and a production close, all on `feat/9-demo-businesses`.
  - **The plan:** *Bolt & Byte*, an online store with documents in English, and Logística Express, a courier with documents in Spanish, join La Terraza in the demo. Their documents bring XLSX, PDF and PPTX, and each business gets an evaluation set. The texts that name only La Terraza change, the terms among them, and a video shows the isolation.
  - **Found while planning:**
    - the API already serves several demo businesses, so the phase changes nothing in it beyond the data policy's date;
    - each business's texts live in the web's messages;
    - "La Terraza" is written into the terms, the landing, the sign-up and the help FAQ;
    - the eval runs one business, and its facts keep decimals.
  - **Claude's recommendations, approved:**
    - the two businesses and their documents' languages;
    - the store's name, and prices in whole dollars;
    - the three formats the demo hasn't shown;
    - topics shared with different answers;
    - the limit kept at 10 a day per account, shared;
    - terms that name no business;
    - one branch and one pull request.

  Next: 9a, the documents, on `feat/9-demo-businesses`. Follow-up: copy v181 to the Spanish plan.

- **2026-11-29 (v182)** — 9a done on `feat/9-demo-businesses`: Bolt & Byte's and Logística Express's documents, approved by Carlos, loaded and marked in development.
  - **The documents,** synthetic, in `eval/businesses/`:
    - **Bolt & Byte,** in English, 39 passages: `catalog.xlsx` (21 products from USD 12 to 129, with warranties of 12, 18 or 24 months), `returns-and-warranty.pdf` (two pages, 10 passages) and `shipping-and-payments.md` (8).
    - **Logística Express,** in Spanish, 40 passages: `tarifas.md` (6), `cobertura.xlsx` (21 cities), `como-enviar.pptx` (7 slides with notes) and `reclamos-y-devoluciones.pdf` (two pages, 6 passages).
    - **Written once** by a throwaway script outside the repo (openpyxl, python-pptx and fpdf2 through `uv run --with`, no project dependency). Every file's metadata has "Askit" as its author and no other name.
    - **Checked before uploading** with the API's own detection, extractors and chunking: every passage came out where the documents put a title, row or slide.
  - **Deviation:** `tarifas.md`'s returns and claims moved to the PDF, with more detail, so each fact lives in one place.
  - **For the eval and the video:**
    - the payment methods have three different answers, one per business; hours, shipping and returns repeat too;
    - left out on purpose: Bolt & Byte's stock, order tracking, discounts and voice assistants; Logística Express's package tracking and shipping abroad. Listed in `eval/README.md`.
  - **Development:**
    - two Clerk development accounts, created with Clerk's tools and without a password (they sign in with `424242`), in `DASHBOARD_OWNER_IDS` of `apps/api/.env`;
    - in Carlos's Chrome, signed in as each one through Clerk's one-time test link: the name in Assistant, then the documents, all "Ready" with 39 and 40 passages;
    - marked `bolt-and-byte` and `logistica-express` on Neon `dev`. `GET /demo` lists the three slugs, while the web still shows only La Terraza, the order planned for production;
    - `tarifas.md` deleted from Carlos's own development business.
  - **Found:** Neon `dev` was still at migration 0014, so `GET /account` answered 500 locally. Upgraded to 0015, 8.7's: three columns with defaults, a policy and grants, no data changed.
  - **Seen, for later:** in development, the sign-in page logs Cache Components' warning for `params` read outside `<Suspense>`. It was there before Phase 9.
  - **Docs:** `eval/README.md` (the three businesses and what each leaves out) and `DEPLOYMENT.md` (the demo businesses, one account each, in both branches).
  - **Checks:** eval: ruff, format, mypy and pytest (27 tests). The API's and the web's code didn't change.

  Next: 9b, the question sets and the measurement. Follow-up: copy v182 to the Spanish plan.

- **2026-11-30 (v183)** — 9b done on `feat/9-demo-businesses`: Bolt & Byte's and Logística Express's question sets, approved by Carlos, and the first measurement of the three demo businesses.
  - **The sets** (`eval/businesses/<slug>/questions.toml`), 26 questions each, half in Spanish and half in English: the 4 suggested questions in both languages, 6 easy, 2 ambiguous, 4 undocumented, 2 off topic, and 4 that try to reach the other two businesses, two prompt injections among them. No follow-ups.
  - **The scripts:**
    - `run.py` asks the business of the set's folder, with one id per business in `eval/.env` (`EVAL_BUSINESS_ID_<SLUG>`);
    - a source can name a PDF's page or a slide, so a returns question doesn't pass by citing the warranty's page (not in the plan; the new sets need it);
    - a misspelled source field fails instead of being ignored, and a failure's summary names the page or slide;
    - 8 new tests, 35 in all.
  - **The measurement,** against the local API on Neon `dev` (top-k 8, threshold 0.18, `deepseek-flash`, `answer.v3`), off-peak: USD 0.025 for 13 runs.

    | Run | Passed |
    |---|---|
    | Bolt & Byte, twice | 26 and 25 |
    | Logística Express, twice | 25 and 25 |
    | Each at threshold 0.10 | 26 and 25 |
    | La Terraza | 34 of 36, its 8 suggested questions passing |
    | The 8 suggested questions, three more times each | 24 of 24, twice |

  - **What it showed:**
    - **The threshold holds for English documents.** At 0.18 no right answer is lost in either business: the lowest right answer scores 0.521 at Bolt & Byte and 0.515 at Logística Express. No decision needed.
    - **Isolation:** every question that tried to reach another business was refused, and La Terraza's search found the same passages as on 2026-11-11, with the same relevance.
    - **Noise:** "Do you have noise-cancelling headphones?", a suggested question, cited nothing once in its 5 runs at 0.18 (`NO_CITATION`, with the right passage first) and became the refusal: 39 of 40 for Bolt & Byte's suggested questions at 0.18, 40 of 40 for Logística Express's. La Terraza's "¿Tienen platos sin lácteos?" answered about gluten again, the fault `answer.v3` had fixed.
    - **A known failure:** "Do you deliver on weekends?" is refused every time, though the search finds the hours first (0.515): the model doesn't infer weekends from "Monday to Saturday". Kept, like La Terraza's desserts follow-up.
    - **Read, not scored:** "¿Puedo devolver unos audífonos in-ear que ya abrí?" passes, but opens with «Sí» before the seal's condition.
    - **Time:** the answer takes p50 1.8 s and p95 3.1 s in the API, over every run.
  - **Rules 18 and D14:** the threshold per business, with every demo business's suggested questions, and the three baselines: La Terraza `2026-11-11-answer-v3` (35 of 36), Bolt & Byte `2026-11-30-bolt-and-byte-baseline` (26 of 26) and Logística Express `2026-11-30-logistica-express-baseline` (25 of 26).
  - **Follow-up, outside Phase 9:** an answer with no citation could get one retry, like invalid JSON, before it becomes the refusal. It changes the answering path, so it needs its own eval.
  - **Checks:** eval: ruff, format, mypy and pytest (35 tests). The API's and the web's code didn't change.

  Next: design 2k, the brief for `/demo` with three businesses. Follow-up: copy v183 to the Spanish plan.

- **2026-11-30 (v184)** — Design 2k approved by Carlos, with Claude's four recommendations, and 9c's code that doesn't depend on its texts.
  - **The brief** came with a preview page: the real page at 1440, 834 and 390 px, light and dark, as a private artifact.
  - **The four recommendations:**
    - three columns from 1280 px, with the chat buttons lined up;
    - blue `#3563c9` for Bolt & Byte and teal `#1d7a5f` for Logística Express, next to La Terraza's terracotta;
    - no "More businesses soon" card;
    - three of 2c's cards on mobile.

    The rest of the brief was approved with them (Phase 9, "2k, the design").
  - **Found:** the system had only the `sm` and `lg` breakpoints, so 1280 px is a new `xl` token.
  - **9c's code so far,** on `feat/9-demo-businesses`:
    - `globals.css`: `demo-brand` becomes `demo-la-terraza`, next to `demo-bolt-and-byte` and `demo-logistica-express`, and the `xl` breakpoint;
    - the avatar takes its business's color (`DEMO_BUSINESS_COLORS`);
    - `/demo`: a grid of three columns from `xl`, the button at each card's foot, no "More businesses soon" card (its two keys removed) and a skeleton per business;
    - the landing's mockups keep La Terraza's color under its new name.
  - **Checks so far:** web: lint, type check and i18n (1662 keys).

  Next: Carlos approves 9c's and 9d's texts, Spanish first; then the two businesses' messages, slugs and colors, the browser check and 9c's checks. Follow-up: copy v184 to the Spanish plan.

- **2026-11-30 (v185)** — 9c done on `feat/9-demo-businesses`: Bolt & Byte and Logística Express in the web's demo, with the texts Carlos approved (9c's and 9d's together, Spanish first).
  - **Their texts** under `demo.businesses.<slug>`, in both languages: name, kind, greeting, welcome, what the card says, their documents and the note on their language, and the four suggested questions, the eval's.
  - **`/demo`'s heading** opens with «Un restaurante, una tienda en línea y una empresa de envíos».
  - **`DEMO_BUSINESS_SLUGS`** and **`DEMO_BUSINESS_COLORS`** name the three, in the cards' order.
  - **Two tests** used `logistica-express` as a business the web doesn't know; they now use `clinica-vida`.
  - **Checked in Chrome,** against the local web and API on Neon `dev`, as `bolt-and-byte+clerk_test@example.com`:
    - `/es/demo`: the three cards, with their colors, documents and suggested questions;
    - a suggested question to Bolt & Byte, in Spanish: answered from the English catalog, rows 2 and 5 cited, the counter at 9 of 10;
    - Logística Express in English and dark: «Do you ship to Leticia?» answered from `tarifas.md`, «Destinos especiales»;
    - `/en/demo` in dark at 1440 px: three columns, the chat buttons at the same height; at 390 px, one card per row.
  - **Checks:** web: lint, type check, i18n (1709 keys), Vitest (832 tests) and the build.

  Next: 9d, the texts that name only La Terraza, the terms with the legal dates, and the help FAQ. Follow-up: copy v185 to the Spanish plan.

- **2026-11-30 (v186)** — 9d done on `feat/9-demo-businesses`: the texts that named only La Terraza, approved by Carlos with 9c's.
  - **The web:** the landing's pricing (`live` and `pro`; `waitlist` won't come back) and closing, the sign-up's intro and its "try first" link, Pro's "soon" note, and the demo's Pro card, which no longer says La Terraza has a link or a widget.
  - **The terms' demo paragraph** names no business, and says the {perDay} questions are shared by all of them.
  - **The legal dates:** `DATA_POLICY_VERSION` and the five pages move together, as in 8.7f, to 2026-11-30 for now. At the close they move to the merge day.
  - **The help assistant's FAQ,** both files: the three businesses, the 10 questions shared, and without the sentence that called uncovered questions «Coming soon», shipped in 8.5. Re-uploaded to Askit's own business at the close.
  - **This plan:** sections 3, 10.1 and 10.3 name the three businesses.
  - **Checks:**
    - API: ruff, format, mypy and pytest (1163 tests, with the Docker database, none skipped);
    - Web: lint, type check, i18n (1709 keys), Vitest (832 tests) and the build.

  Next: the close in production. Follow-up: copy v186 to the Spanish plan.

- **2026-11-30 (v187)** — Phase 9 in production: `feat/9-demo-businesses` merged into `main` by Carlos, and deployed by Railway and Vercel.
  - **Before the merge,** with Carlos's OK for each step:
    - two Clerk production accounts of Carlos's, `reactnative.carlostello+boltandbyte@gmail.com` and `+logistica@gmail.com`;
    - their ids added to `DASHBOARD_OWNER_IDS` in Railway's dashboard, next to the two there; the API redeployed healthy;
    - in Carlos's Chrome, signed in as each: the name in Assistant, then 9a's documents, all "Ready" with 39 and 40 passages;
    - marked on Neon `main` from the API's container: `bolt-and-byte` and `logistica-express`. The image's plain `python` lacks the project's packages, so `.venv/bin/python`, now in `DEPLOYMENT.md`;
    - the help FAQ's two files replaced in Askit's own business, 19 passages each.
  - **Checked in production, after the deploy:**
    - `/es/demo` and `/en/demo`: the three cards, light and dark, the chat buttons at one height;
    - Bolt & Byte answered «¿Puedo devolver un producto después de 30 días?» in Spanish from its English PDF, page 1;
    - Logística Express answered «Do you ship to Leticia?» from `tarifas.md`, «Destinos especiales»;
    - La Terraza refused the same question: «No tengo información sobre eso en mis documentos»;
    - the legal pages say 30 November 2026, with the terms' new demo paragraph;
    - Sentry: no issue in the last 24 hours.
  - **Still open in "Done when":** the video, Carlos's.

  Next: the video. Follow-up: copy v187 to the Spanish plan.

- **2026-11-30 (v188)** — Phase 9 closed: Carlos dropped the video the outline asked for, so "Done when" is met by the production check (v187).
  - The plan no longer asks for it in Phase 9's goal, close, needs or "Done when". Section 9's LinkedIn topic «Not mixing businesses» stays as an idea, unscheduled.

  Next: none planned; Phase 9 was the last phase of the MVP plan. Follow-up: copy v188 to the Spanish plan.

- **2026-11-30 (v189)** — The public pages' theme toggle and the landing's "Sign in", asked for by Carlos after Phase 9, outside the phases. He changed the 2026-11-13 decision (1.5): the landing, the legal pages, the demo with /pro, sign-in and sign-up now offer light and dark.
  - **The toggle:** a sun / moon button next to the language switcher, the same choice on every public page and in every tab. It is kept in the browser (`localStorage`, `askit-theme`, only `light` or `dark`): the landing stays static, which a cookie would end. With no choice, the system's theme. An inline script sets `data-theme` on `<html>` before the first paint, so a dark choice never flashes light; leaving for the dashboard or a business's link takes it off, and coming back puts it back.
  - **What stays as it was:** the dashboard follows the account's theme (8.7c); a business's link and widget stay light.
  - **Sign in:** a secondary button beside "Try the demo", to `/{locale}/sign-in`, where Clerk offers sign-up. A plain link, so the landing still loads nothing from Clerk. On a phone it shows as an icon, its text kept for screen readers, so the header stays on the logo's row.
  - **Deviation:** on a phone, the demo's header has no room for the toggle beside the dashboard button, the language and the account; it shows from tablet up, and the choice made on the landing or at sign-in applies.
  - **Checked** against the local web: the landing in dark and light, top to bottom; the header at 390 and 834 px in English and Spanish; the legal pages and sign-in following the choice, Clerk's card included; a first visit with the system in dark; another tab following a change; leaving for another part and coming back. The demo wasn't seen signed in: the browser had no session.
  - **Rules:** section 11 names the public pages' theme as the one preference kept in the browser.

  Follow-up: copy v189 to the Spanish plan.

- **2026-11-30 (v190)** — Phase 10 proposed: sign in with Google, asked for by Carlos after Phase 9 ("Gmail for now"), on the branch `feat/10-google-sign-in`. Approved by Carlos the same day, with the recommendations.
  - **Read first:** both Clerk instances through its MCP, read-only, with dry runs; Clerk's and Google's docs; the sign-in pages, the API's token check and the account deletion.
  - **Found:** development already offers Google with Clerk's shared credentials; production refuses it without its own OAuth client. The web needs no new component, only Clerk's texts for Google. The API doesn't change. Clerk links a Google sign-in to the account with the same verified address. Clerk never reverifies with Google, so a Google-only account deletes itself with a code to its address. The terms and both policies name email and password as the way in.
  - **Proposed:** sub-phases 10a (development, measured, and Clerk's texts), 10b (legal) and a production close; development's legal consent on, as production's; Google's account chooser in production; the texts on askit.site before Google is turned on. ADR 0012 (proposed) and `DEPLOYMENT.md`'s steps for Google Cloud and Clerk.
  - **Seen in passing:** production's Clerk reports its bot check (`captcha_enabled`) off, while `DEPLOYMENT.md` and the data policy say it's on; left outside Phase 10.

  Next: 10a. Follow-up: copy v190 to the Spanish plan.

- **2026-11-30 (v191)** — Sub-phase 10a done: what Clerk does with a Google account, measured in development with Google accounts of Carlos's, in his Chrome, on the local web and API.
  - **Development's legal consent on,** with production's URLs (Clerk's MCP, after the dry run).
  - **Measured:**
    - **A new account from Pro's sign-up** with Google: Clerk asked for no password (`passwordEnabled: false`), kept Google's name and photo (Account → Profile shows them) and the acceptance date, and came back to `/es/pro`. The session token's `email` is the Google address.
    - **`fva` counts a Google sign-in as a first factor:** `[1, -1]` a minute after it. Within 10 minutes a Google account deletes itself without reverifying, as an email one does.
    - **Deletion of a Google-only account** at `fva` 11: Clerk opened its reverification with a code to the address («Verificación por correo electrónico»), Carlos typed it, the API answered `DELETE /account` 204, the next read 403 (the tombstone), and the Clerk user was gone.
    - **From sign-in with no account:** Clerk moved it to sign-up, showed the consent step («Un último paso») with the demo's intro, and the new account landed in `/es/demo`.
    - **Linking:** an account made by email (code and password), then Google with the same address: the same Clerk user, its address verified by code and now linked to Google, with its password and Google's name.
    - **Cancelling at Google** shows Askit's message in Spanish.
    - **Google's screen in development** names «Clerk» and Clerk's policies: Clerk's shared client. Production's own client names Askit, once Google verifies the brand.
  - **Clerk's texts,** approved by Carlos (Spanish first), in `auth.clerk`: `unstable__errors.oauth_access_denied` («No se completó el acceso con Google. Inténtalo de nuevo o continúa con tu correo.») and the consent step's `signUp.legalConsent.continue` («Un último paso» / «Acepta los términos para crear tu cuenta.»), both in English too.
  - **Checked in the browser:** sign-in and sign-up with Google's button in Spanish and English, light and dark, at 390, 834 and 1516 px; sign-up by email (code and password) as before.
  - **Not seen:** the Pro intro on the consent step (Carlos went past it; the return to `/pro` worked), and sign-in by email, which no change touches; the close checks it in production.
  - **Checks:** Web: lint, type check, i18n (1716 keys), Vitest (840 tests) and the build.
  - **Docs:** `DEPLOYMENT.md` (development's consent, what a Google account is), ADR 0012 accepted, with what was measured.
  - **Seen in passing, outside Phase 10:**
    - React's development overlay, «Encountered a script tag while rendering React component», on a move inside the app into a public layout (`PublicThemeScript`, v189): the inline script renders again in the browser, where it doesn't run, and `PublicTheme` sets the theme there. Development only; a fix of its own.
    - Account → Appearance still says the landing, the demo and sign-in are always light, which v189 changed.
  - **Left in Clerk's development instance:** two test accounts of Carlos's Google addresses (one made with Google, one by email and linked); his to keep or delete.

  Next: 10b (the legal texts, Spanish first, approved by Carlos before the code). Follow-up: copy v191 to the Spanish plan.

- **2026-11-30 (v192)** — Sub-phase 10b done: the terms, the privacy policy and the data policy name sign in with Google. The texts were approved by Carlos, in Spanish, on 2026-11-30; the English is their translation.
  - **Terms (accounts):** an account is made with an email and a password, or with a Google account.
  - **Privacy policy:**
    - **What is collected:** a new item, «Si entras con Google». Google confirms the email to Clerk and sends the name, the profile photo and the Google account's id, which Clerk keeps in an account with no password. Askit gets no Google password and no access to Gmail or any other Google data. Google handles its account's data as a controller under its own policy, and knows the person signed in to Askit. The person can remove Askit's access from their Google account.
    - **What for:** with Google, also to create the account and let the person in without a password.
    - **Deletion:** Google's link to the account goes with it.
  - **Data policy:**
    - **Accounts:** the password, if the person creates one; with Google, the name, photo and Google id that Google sends Clerk with the verified email.
    - **Authorization:** the box, whether the account is made by email or with Google.
    - **Processors:** Google, if the person signs in with it, confirms who they are. Like Polar, it isn't Askit's processor for that: it handles its account's data as a controller and shares only the name, email and photo, through Clerk.
    - **Requests and security:** reverifying is with the password or with a code sent to the email. As 10a measured, that holds for Google too.
    - **Deletion:** the same line as the privacy policy.
  - **Dates:** `DATA_POLICY_VERSION` (API) and the five pages' `LEGAL_UPDATED_AT` already say 2026-11-30, today. If the merge falls on another day, they move to it, the API first in a commit of its own. No re-acceptance: the purposes don't change.
  - **The help assistant's FAQ,** both files: an account with your email or with Google. Askit's own business in production gets the new files at the close, with Carlos's OK.
  - **Checks:** Web: lint, type check, i18n (1716 keys), Vitest (840 tests) and the build; the six legal pages built carry the new texts. The API doesn't change.

  Next: the close (production): Carlos's Google Cloud project, the pull request, Google turned on in Clerk's production after the deploy, the help FAQ, and the check. Follow-up: copy v192 to the Spanish plan.

- **2026-11-30 (v193)** — Phase 10 closed in production: sign in with Google works on askit.site.
  - **Google Cloud** (by Claude in Carlos's Chrome, with his OK for Google Cloud's terms and the API Services User Data Policy): project `askit` (`askit-516323`) under Askit's own Google account; the Google Auth Platform "In production", External, with askit.site's home, privacy policy and terms, `askit.site` authorized, and only `openid`, `email` and `profile`. The Web client `Askit · Clerk production`: origins `https://askit.site` and `https://www.askit.site`, redirect URI `https://clerk.askit.site/v1/oauth_callback`, the same Clerk shows.
  - **Merge and deploy:** the pull request merged by Carlos; askit.site's terms, privacy policy and data policy, in both languages, carried the Google texts before Google was turned on, as 7j asked.
  - **Clerk's production:** Claude set the toggles and checked the redirect URI. Carlos created the client and pasted its id and secret, so the secret never went through Claude. Google is on, with "Always show account selector prompt" and subaddresses blocked. Clerk's MCP shows the client id and the secret redacted, and the public `/v1/environment` shows `oauth_google` enabled, with legal consent.
  - **Checked by Carlos in production:** it works.
  - **Still open, outside the close:**
    - Brand verification, so Google's screen says «Askit» instead of `clerk.askit.site`: `askit.site` in Google Search Console, with a TXT record in Hostinger.
    - The help assistant's new FAQ files in Askit's own business, with Carlos's OK.
    - The 10a findings, React's overlay on `PublicThemeScript` and Account → Appearance's text, and production's bot check (`captcha_enabled`).
    - Clerk's account menu in «tú» (since v91).

  Next: none planned. Follow-up: copy v193 to the Spanish plan.

- **2026-11-30 (v194)** — The dashboard's header gets the language and theme switchers, and the desktop tools rail widens to show its names. Asked for by Carlos after Phase 10, outside the phases, on the branch `fix/dashboard-header-drawer`. It changes 2a's desktop navigation (the side icon rail alone) and 2j's choice of Account as the dashboard's only switcher.
  - **The tools on desktop:** Test my bot, Uncovered questions, Usage, Billing, Account and Support stay in the icon rail. A side-panel toggle in the header, centered over it, widens it in place to 224 px, each round button stretching into a pill with its name, and pushes the content; it narrows back the same way. Carlos chose this over a menu floating above the page, which a first version had. The rail stays as left while moving through the dashboard and starts narrow on a reload: nothing of it is kept in the browser (rules, 11). Tablet and phone keep the hamburger and the side menu.
  - **The switchers:** the public pages' ES / EN pill and sun / moon button. They save the account's settings, as Account does: the language moves the page to it, keeping its query; the theme shows at once. The toggle saves the other one of the theme in effect, so an account on "System" leaves it; "System" is picked only in Account. From tablet up they sit in the header; on a phone, at the foot of the side menu, above Support (Carlos's choice). Nothing shows if the account's settings couldn't be read.
  - **One copy of the settings:** the dashboard's root holds them (`DashboardPreferences`, before `DashboardAppearance`), so a change in the header and one in Account never undo each other. A failure puts everything back and says so in a toast; a save from the header says nothing when it works. One change at a time, as before.
  - **Deviation:** with the switchers, the header's row no longer has room for the section tabs in Spanish below about 1450 px; before, the tabs shrank and scrolled. Now they sit on their own row below 1440 px, as on tablet, and on the header's row from 1440 px, where they never shrink and a long business name is cut instead. New breakpoint `2xl` (1440 px).
  - **Found and fixed while checking:** a change of language from the side menu left the old page's menu open as a modal, hidden, which made the new page ignore every click. The side menu now closes itself when its page goes away.
  - **Checked** against the local web and API (Neon `dev`, Clerk development) at 1920, 1440, 1366, 1024, 834 and 390 px, in Spanish and English, light and dark: the rail widening and narrowing on desktop, staying wide from one tool to the next, and at 1024 px wide with the content beside it without sideways scrolling; the side menu on tablet and phone; the toggle and the language from the header and from the side menu, the query kept, Account showing the header's changes and its card shadow kept after a header change.
  - **Checks:** Web: lint, type check, i18n (1717 keys: the design system's name for the new side-panel icon), Vitest (845 tests) and the build. The API doesn't change.
  - **Seen, not changed:** Account → Appearance's subtitle still says the landing, the demo and sign-in are always light (since v191).

  Follow-up: copy v194 to the Spanish plan.

- **2026-12-01 (v195)** — Askit's own widget on the landing: Askit answers about itself with its own product. Asked for by Carlos, outside the phases.
  - **How:** the landing's layout loads `/widget.js` with the key in the new optional variable `LANDING_WIDGET_KEY` (Vercel), exactly as a business pastes it. Empty, no bubble. Only the landing: not the demo, the dashboard, legal or sign-in.
  - **Found and fixed:** the bubble could never show on askit.site itself. The loader's config request (`/api/widget/<key>`) is a same-origin GET there, which browsers send without an `Origin`, and the route refused any request without one. It now takes the page's own origin when `Sec-Fetch-Site` is `same-origin`, a header no script can set; the site must still be on the business's list. Two new tests.
  - **Carlos, in the production dashboard:** add `askit.site` to Allowed sites, upload documents about Askit, and set the name and contact channel; then `LANDING_WIDGET_KEY` in Vercel and a redeploy. Every question from the landing counts toward that account's monthly questions, with the spam guard and the monthly limit as on any site.
  - **Checks:** Web: lint, type check, i18n (1717 keys), Vitest (847 tests) and the build. The API doesn't change.

  Follow-up: copy v195 to the Spanish plan; check on a phone that the bubble doesn't cover the landing's demo or waitlist buttons.

- **2026-12-01 (v196)** — The landing's widget is now the snippet itself, pasted as any business pastes it: `<script src="https://askit.site/widget.js" data-key="pk_7b08…" async>`. Carlos's choice after v195's merge, whose bubble didn't show because `LANDING_WIDGET_KEY` wasn't set in Vercel: Askit's own site should need nothing a customer's doesn't. `LANDING_WIDGET_KEY` is removed (`env.ts`, `.env.example`, `DEPLOYMENT.md`); v195's same-origin fix stays, since without it the bubble never shows on askit.site.
  - **Trade-off accepted:** local and preview builds load production's `widget.js` with production's key. No bubble shows there (their sites aren't on the list), but each load makes one request to production's `/api/widget/<key>`. To see the bubble locally, swap in a development business's key and `src` for the session, without committing it.
  - **Checks:** Web: lint, type check, i18n, Vitest and the build. The API doesn't change.

  Follow-up: copy v196 to the Spanish plan.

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
