# ADR 0006: Exact vector search per business, with no vector index

- **Status:** accepted
- **Date:** 2026-11-05
- **Phase:** 5a

## Context

Each question is compared with the passages (chunks) of one business. The search must never cross businesses: it filters by `business_id` inside the query, with Row-Level Security as a second barrier (rules, 16).

pgvector offers two ways to find the closest vectors:

- **Exact search:** no vector index. Postgres computes the distance to every candidate row and keeps the closest ones.
- **Approximate indexes** (HNSW, IVFFlat): they find the closest vectors of the whole table first and apply the `WHERE` afterwards. All businesses share the `chunks` table, so the closest vectors usually belong to other businesses: the search can return fewer passages than asked for, or none. pgvector 0.8 (Neon runs 0.8.6) can keep scanning the index until enough rows pass the filter ("iterative index scans"), but the result stays approximate, and the work grows with the other businesses' data.

A business is small. Each account has 10 MB for its originals (plan, 10.3), and a chunk holds at most 1,500 characters (`CHUNK_MAX_CHARS`, sub-phase 4b). An account of 10 MB of plain text, the worst case, makes about 7,000–8,000 chunks; a menu, an FAQ and a few PDFs make a few hundred.

## Decision

- **Exact search per business.** The query, written by hand with SQLAlchemy Core (`retrieval/repository.py`):

  ```sql
  SELECT id, document_id, source_name, location, content,
         embedding <=> :question AS distance
  FROM chunks
  WHERE business_id = :business_id AND embedding_model = :model
  ORDER BY distance, id
  LIMIT :top_k
  ```

  - **Cosine distance** (`<=>`). The relevance shown to the owner is `1 − distance`, the cosine similarity.
  - **The id breaks ties**, so the same question always gets the same passages.
  - **Only chunks of the question's model** are compared (rules, 17): vectors of two models can't be compared.
  - **top-k = 5** for now; the evaluation (Phase 7) tunes it.
- **No vector index.** The business's rows are found through the unique index that already exists on `(business_id, document_id, position)`; Postgres computes the distance for each of them and keeps the closest `top_k`.
- **The question is embedded with Voyage in `query` mode**, the same model as the documents, which use `document` mode.

## Measurement

On 2026-11-05, on the Neon `test` branch: Postgres 18, pgvector 0.8.6, a 0.25 CU compute (the project's size, production included). Three synthetic businesses held 13,000 chunks in all, each with a random 1,024-dimension vector and about 1,200 characters of text. The query above ran with `EXPLAIN ANALYZE` for a random question, 7 times per business. The data was deleted afterwards.

| Chunks of the business | Time in the database (median of 7) | Plan |
|---|---|---|
| 1,000 | 3.5 ms | Index Scan on `uq_chunks_business_id_document_id_position`, then Sort |
| 4,000 | 14.4 ms | Seq Scan, then Sort |
| 8,000 (a 10 MB plain-text account) | 26.8 ms | Seq Scan, then Sort |

- **Time grows linearly:** about 3.3 ms per 1,000 chunks. That is small next to embedding the question with Voyage and writing the answer with DeepSeek, each a network call of hundreds of milliseconds or more.
- **Index or full scan:** Postgres scanned the whole table for the two big businesses because each held a large share of these 13,000 rows. With many businesses, each one is a small share, and the unique index finds its rows.
- **Warm cache:** every page was in memory, since the data had just been written. After Neon suspends the compute (scale to zero), the first question reads from storage and takes longer.

## Alternatives considered

- **HNSW with iterative scans:** fast on large tables, but approximate. It would need tuning (`hnsw.ef_search`, `hnsw.max_scan_tuples`) and checking its recall against exact search, and building it costs memory the 0.25 CU compute doesn't have to spare. It's the path if a business grows to tens of thousands of chunks.
- **IVFFlat:** needs training on existing data, and its lists mix every business. A poor fit for many small businesses in one table.
- **One partition or partial index per business:** a schema change at every sign-up.
- **A separate vector database:** a second store to keep isolated, back up and delete from (Law 1581), for a size Postgres handles.

## Consequences

- The search time grows with the business's number of chunks, not with the rest of the table.
- The search is exact: the evaluation (Phase 7) measures the model, the prompt and top-k, not an index's recall.
- If the storage limit grows well beyond 10 MB, or the measured time stops fitting the answer's budget, this decision is revisited with HNSW and iterative scans, measuring recall against exact search.
- After a change of embedding model, the chunks of the old model stop being found until they're embedded again: re-indexing must re-embed every chunk (rules, 17).
