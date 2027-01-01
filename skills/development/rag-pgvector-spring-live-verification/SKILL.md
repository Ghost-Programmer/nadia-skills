---
name: rag-pgvector-spring-live-verification
description: Empirically verifies production RAG APIs and technical articles built on PostgreSQL pgvector hybrid search (HNSW + GIN tsvector RRF), Spring Boot/Spring AI SSE token streaming, Micrometer/Prometheus observability, and concurrent Idempotency-Key ingestion pipelines. Trigger when fact-checking or troubleshooting RAG/AI microservice architectures, pgvector query plans, LLM SSE streaming whitespace corruption, missing reactive Micrometer metrics, or duplicate async job dispatch.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: RagPgvectorSpringLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# Production RAG API (pgvector, Spring Boot SSE & Micrometer) Live Verification

Static review of RAG microservice implementations and technical tutorials routinely misses four high-impact production defects: PostgreSQL 12+ silently materializing multi-referenced CTEs and disabling both `pgvector` HNSW and `tsvector` GIN indexes; raw `String` Server-Sent Events (`ServerSentEvent`) stripping leading whitespace from LLM BPE tokens per WHATWG HTML § 9.2.6; Micrometer `Observation` scopes omitting reactive SSE streams or emitting Prometheus timer summaries instead of histogram buckets; and check-then-insert `Idempotency-Key` flows failing or double-dispatching under concurrent retries. This skill codifies an execution-backed verification workflow using live PostgreSQL + `pgvector`, Spring Boot / Tomcat HTTP & SSE probes, `javap` bytecode checks, and multi-threaded concurrency tests.

---

## 1. Trigger Conditions & Problem Signatures

- Auditing, fact-checking, or debugging a Spring Boot / Spring AI RAG service or technical article that combines:
  - PostgreSQL + `pgvector` hybrid dense (`HNSW` / `vector_cosine_ops`) + lexical (`GIN` / `tsvector`) Reciprocal Rank Fusion (RRF) SQL queries with tenant/ACL filters.
  - LLM token streaming over Spring MVC or WebFlux `Flux<ServerSentEvent<...>>` endpoints.
  - Micrometer `Observation` instrumentation paired with `PrometheusMeterRegistry` histograms and OpenTelemetry tracing.
  - Asynchronous document ingestion using `Idempotency-Key` deduplication and virtual threads or background executors.
- Specific runtime symptoms and failure signatures caught by this workflow:
  - `EXPLAIN (ANALYZE)` shows `CTE Scan on query_input` and `Seq Scan` instead of `Index Scan using <hnsw_idx>` and `Bitmap Index Scan on <gin_idx>`, even when `enable_seqscan = off` and `SET LOCAL hnsw.iterative_scan = 'relaxed_order'` are set.
  - Spec-compliant SSE clients reconstruct streamed BPE tokens without spaces (e.g., `"The window is 48 hours [1]."` becomes `"Thewindowis48hours[1]."`).
  - `PrometheusMeterRegistry.scrape()` emits `# TYPE ... summary` (`_count`/`_sum`/`_max`) without `_bucket` series, or `rag_generate_seconds_count` does not increment on SSE streaming requests.
  - Concurrent duplicate `POST` requests with the same `Idempotency-Key` throw unhandled `DataIntegrityViolationException` against `UNIQUE (tenant_id, idempotency_key)` or invoke the async worker multiple times.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools (such as WordPress draft API credentials or private container registry settings if needed) MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.wordpress.baseUrl`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Diagnosis & Context Verification**:
   - Inventory all executable artifacts and claims: PostgreSQL DDL and hybrid RRF SQL queries, `pgvector` GUC settings (`hnsw.iterative_scan`, `hnsw.ef_search`, `hnsw.max_scan_tuples`), Spring Boot / Spring AI versions and configuration properties (`spring.mvc.problemdetails.enabled`, `spring.threads.virtual.enabled`, `management.metrics.distribution.percentiles-histogram.*`), REST/SSE controller signatures, Micrometer `Observation` spans/tags, and editorial/CMS metadata (word counts, internal links, paired WordPress draft parity).
   - Verify local toolchain availability (`docker`, `java`, `gradle`, `javap`) via `executeSessionCommand`.

2. **Step 2 - Live PostgreSQL + `pgvector` Hybrid RRF & Concurrency Verification**:
   - Start an ephemeral PostgreSQL + `pgvector` container (e.g., `pgvector/pgvector:pg16` with `pgvector 0.8.x`) and execute the exact DDL (`VECTOR(...)`, stored generated `TSVECTOR`, HNSW `vector_cosine_ops`, GIN `tsvector` and ACL array indexes) and seed representative multi-tenant, multi-ACL rows.
   - Run `EXPLAIN (ANALYZE)` on the hybrid RRF query under **both** ad-hoc execution and `PREPARE` / `EXECUTE` plans:
     - Check whether a multi-referenced input CTE (e.g., `WITH query_input AS (...)` referenced by both `dense_raw` and `lexical_raw`) is materialized (`CTE Scan on query_input`), which prevents PostgreSQL from pushing the query vector and `tsquery` into the HNSW and GIN index scans.
     - Verify with `SET LOCAL enable_seqscan = off; SET LOCAL enable_bitmapscan = off;` whether the planner can use the HNSW index at all; if not, test replacing `WITH query_input AS (` with `WITH query_input AS NOT MATERIALIZED (` (or binding parameters directly) and confirm `Index Scan using <hnsw_idx>` and `Bitmap Index Scan on <gin_idx>`.
   - Verify query safety and security predicates live:
     - Run `SET LOCAL hnsw.iterative_scan = 'relaxed_order'`, `hnsw.ef_search`, and `hnsw.max_scan_tuples` inside `BEGIN TRANSACTION READ ONLY`.
     - Pass unescaped punctuation, colons, and unmatched quotes into `websearch_to_tsquery('english', ...)` to confirm zero syntax errors.
     - Test ACL array overlap (`acl_groups && CAST(:callerGroups AS text[])`) with restricted groups and empty `ARRAY[]::text[]` to confirm fail-closed (`0` rows) behavior.
     - Test `INSERT ... ON CONFLICT (tenant_id, idempotency_key) DO NOTHING RETURNING *` to confirm returning `1` row on winner and `0` rows on conflict.

3. **Step 3 - Live Spring Boot Compilation, SSE Wire Framing, Micrometer & Concurrency Harness**:
   - Scaffold an isolated temporary Gradle project matching the target Java release, Spring Boot, and Spring AI versions; compile all Java listings verbatim (`--release 21 -Xlint:deprecation -Xlint:removal`).
   - Verify Spring Boot property claims directly against `META-INF/spring-configuration-metadata.json` inside the resolved `spring-boot-autoconfigure-*.jar` and `spring-boot-actuator-autoconfigure-*.jar`, and verify Spring AI types (e.g., `FactCheckingEvaluator`) via `Class.forName(...)` or `javap`.
   - **SSE Framing & Content Negotiation Probe**:
     - Inspect `org.springframework.web.servlet.mvc.method.annotation.SseEmitter$SseEventBuilderImpl` and `ReactiveTypeHandler$AbstractEmitterSubscriber` with `javap -c` to confirm how `data(...)` serializes raw `String` vs. JSON objects and how client disconnect propagates cancellation.
     - Hit a live embedded Tomcat instance with `Accept: application/json`, `Accept: */*`, and `Accept: text/event-stream`. Parse raw SSE wire lines strictly per WHATWG HTML Living Standard § 9.2.6 (strip a single leading `U+0020` space after `data:`). Confirm that BPE token deltas with leading spaces (e.g., `" window"`, `" is"`) are JSON-wrapped (e.g., `Map.of("text", delta)`) and reconstruct the exact sentence losslessly.
   - **Micrometer & Prometheus Scrape Probe**:
     - Run both synchronous JSON and streaming SSE queries against a live `PrometheusMeterRegistry` and inspect `.scrape()`:
       - Confirm whether every pipeline stage (`embed`, `hybrid_search`, `rerank`, `pack`, `generate`) increments on **both** sync and SSE paths (SSE generation requires `Flux.defer(...)` with `doOnError(obs::error)` and `doFinally(s -> obs.stop())`).
       - Confirm whether Prometheus emits `summary` (`_count`/`_sum`/`_max`) by default and emits `# TYPE ... histogram` (`_bucket`) only when `management.metrics.distribution.percentiles-histogram.<prefix>=true` is configured.
       - Attach an `ObservationHandler` to confirm high-cardinality keys (`tenant.id`, `corpus.id`) appear on `Observation.Context.getHighCardinalityKeyValues()` while producing zero high-cardinality Prometheus metric labels.
   - **Concurrent Idempotency-Key Stress Test**:
     - Execute a 16-thread `CountDownLatch`-synchronized test against the ingestion service with identical `(tenantId, idempotencyKey)` and assert `0` unhandled exceptions, `1` unique job ID returned across all threads, and `processCount == 1`.

4. **Step 4 - Validation, Audit Reporting & Kanban Routing**:
   - Re-run all failing probes against the proposed fixes to verify empirical resolution (e.g., HNSW + GIN index scans restored, lossless SSE token reconstruction, complete Prometheus histogram counts, single worker dispatch under concurrency).
   - Write a structured audit report categorizing every claim (`verified / total`) and each finding by severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) with exact line citations, observed outputs, and concrete fixes.
   - Apply editorial workflow rules: if any issue is found, move the Kanban card to **Issues** first and mark `approved = true` afterward, noting that fixes must be synced to both local Markdown and any paired WordPress draft; if all claims verify cleanly (including full Markdown-to-WordPress parity), move the card to **Draft**. Clean up temporary containers and scratch directories.

---

## 3. Tool & Command Reference

Use `executeSessionCommand` with the following reproducible command patterns:

- **Ephemeral PostgreSQL + `pgvector` Container & `EXPLAIN (ANALYZE)` Check**:
  ```bash
  docker run -d --rm --name pgvec-verify -e POSTGRES_PASSWORD=postgres pgvector/pgvector:pg16
  # Verify CTE materialization vs. AS NOT MATERIALIZED under ad-hoc and PREPARE/EXECUTE plans
  docker exec -i pgvec-verify psql -U postgres <<'SQL'
  BEGIN TRANSACTION READ ONLY;
  SET LOCAL hnsw.iterative_scan = 'relaxed_order';
  SET LOCAL hnsw.ef_search = 100;
  SET LOCAL hnsw.max_scan_tuples = 20000;
  EXPLAIN (ANALYZE, BUFFERS)
  WITH query_input AS NOT MATERIALIZED (
    SELECT CAST('[0.1, ...]' AS vector(1536)) AS qvec,
           websearch_to_tsquery('english', 'ERR_TLS_HANDSHAKE "unmatched: foo') AS tsq
  ), ...
  COMMIT;
  SQL
  docker stop pgvec-verify
  ```
- **Spring Boot Bytecode & Configuration Metadata Inspection**:
  ```bash
  # Inspect SseEmitter raw String serialization and reactive disconnect cancellation
  javap -cp /path/to/spring-webmvc-6.2.15.jar -p -c \
    'org.springframework.web.servlet.mvc.method.annotation.SseEmitter$SseEventBuilderImpl' \
    'org.springframework.web.servlet.mvc.method.annotation.ReactiveTypeHandler$AbstractEmitterSubscriber'

  # Verify Spring Boot property names and defaults directly from jar metadata
  unzip -p /path/to/spring-boot-autoconfigure-3.4.13.jar META-INF/spring-configuration-metadata.json \
    | grep -E "problemdetails\.enabled|threads\.virtual\.enabled"
  ```
- **Isolated Gradle Compilation & Live Integration Tests**:
  ```bash
  gradle --project-dir /tmp/rag-verify clean compileJava test --info
  ```
- **Live SSE Wire Framing & Content Negotiation Verification**:
  ```bash
  # Confirm raw SSE wire output preserves leading token spaces inside JSON payloads
  curl -sS -N -H "Accept: text/event-stream" -H "Content-Type: application/json" \
    -d '{"corpusId":"...","query":"What is the window?"}' http://localhost:8080/v1/query

  # Confirm single-URI fallback when Accept: */* is sent
  curl -sS -i -H "Accept: */*" -H "Content-Type: application/json" \
    -d '{"corpusId":"...","query":"What is the window?"}' http://localhost:8080/v1/query
  ```

---

## 4. Edge Cases & Guardrails

- **PostgreSQL 12+ Multi-Referenced CTE Materialization Trap**: PostgreSQL inlines a CTE by default *only* if it is referenced once and has no side effects. Any helper CTE (`query_input`) referenced by both a dense vector branch and a lexical `tsvector` branch is automatically materialized (`CTE Scan`), silently disabling HNSW and GIN index scans and rendering `hnsw.iterative_scan` inert. Always enforce `AS NOT MATERIALIZED` (or inline parameter bindings) and verify with `EXPLAIN (ANALYZE)` under both ad-hoc and prepared (`PREPARE`/`EXECUTE`) plans.
- **WHATWG SSE § 9.2.6 Leading-Space Stripping**: Per the HTML Living Standard, if a `data:` field value starts with `U+0020` (SPACE), SSE clients MUST strip that single leading space. Passing raw LLM BPE token deltas (`" window"`) to `ServerSentEvent.builder().data(delta)` corrupts spacing on the client. Always serialize token deltas as JSON objects (`{"text":" window"}`).
- **Reactive SSE Observation Leaks & Prometheus Metric Types**: Starting a Micrometer `Observation` outside a `Flux` without `Flux.defer` + `doOnError` + `doFinally(obs::stop)` misses streaming execution time or omits the metric entirely. Also never assume Prometheus emits histogram buckets by default—verify `management.metrics.distribution.percentiles-histogram.<prefix>=true` and ensure high-cardinality IDs (`tenant.id`, `corpus.id`) are attached via `highCardinalityKeyValue(...)` so they stay on trace spans and never explode Prometheus series cardinality.
- **Check-Then-Insert `Idempotency-Key` Races**: Never rely on `findBy...` followed by `insert` + `executor.execute(...)` under concurrent retries. Always verify atomic `INSERT ... ON CONFLICT (tenant_id, idempotency_key) DO NOTHING RETURNING *` and confirm that background work is dispatched *only* when the insert returns the newly created row.
- **Fail-Closed ACL Predicates**: Always test hybrid retrieval with both unauthorized ACL groups and an empty caller-group array (`ARRAY[]::text[]`) to ensure `acl_groups && :callerGroups` returns `0` rows rather than bypassing filtering.
- **Cleanup & Dual-Target Editorial Sync**: Always stop ephemeral Docker containers and remove temporary Gradle scratch directories after capturing evidence. When flagging issues on an article mirrored to a CMS (e.g., WordPress), record that all fixes must be synchronized to both the local Markdown file and the remote draft before Pass #2 re-verification.
