# ADR 0002: pypdf to read PDFs

- **Status:** accepted
- **Date:** 2026-11-04
- **Phase:** 4b
- **Changes:** decision D17 of the architecture rules (which named `pymupdf`)

## Context

Askit extracts the text of each uploaded PDF, page by page, so a citation can name the page (plan, 5.4). D17 had picked `pymupdf`. Its license is AGPL-3.0 (or a paid commercial license from Artifex). Askit is a closed-source service used over the network, and AGPL would oblige it to offer its full source code to every user, or to pay for the license.

## Decision

Use **`pypdf`** (BSD-3-Clause) in `ingestion/extractors/pdf.py`.

- It is pure Python, with no native dependencies, and reads the text layer of digital PDFs well enough for the MVP.
- It detects encrypted PDFs. Those that open with an empty password are read; the rest fail with `FILE_UNREADABLE`.
- A PDF whose pages have no text (a scan) fails with `NO_EXTRACTABLE_TEXT`; there is no OCR in the MVP.

## Alternatives considered

- **`pymupdf`:** the best quality and speed, but AGPL-3.0 or a paid license.
- **`pdfplumber`** (MIT, on `pdfminer.six`): better with columns and tables, but slower and heavier (it brings `pypdfium2` and Pillow).

## Consequences

- Multi-column layouts, headers and footers can come out mixed. The "How to prepare your documents" guide already warns about this (plan, 5.4).
- The extractor sits behind the `DocumentExtractor` interface. If Phase 7 measures poor answers on PDFs, `pdfplumber` can replace it without touching chunking or the query.
- Test PDFs are built in memory by the tests themselves (`tests/ingestion/builders.py`), since `pypdf` doesn't write text.
