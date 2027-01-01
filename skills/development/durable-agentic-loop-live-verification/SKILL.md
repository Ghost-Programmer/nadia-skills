---
name: durable-agentic-loop-live-verification
description: Live execution-backed verification workflow for auditing custom durable agentic loop engines (Java/Spring Boot, raw HTTP LLM clients, JSON-Schema tool dispatchers, PostgreSQL checkpointing/idempotency stores, and SSE telemetry brokers) using an isolated Gradle sandbox, local PostgreSQL schema, and loopback HTTP server. Trigger when fact-checking or auditing articles, blueprints, or implementations of from-scratch agentic loop runtimes for distributed-systems, concurrency, SQL fencing, timeout, and wire-protocol defects.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: DurableAgenticLoopLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# Durable Agentic Loop Live Verification

Static code review routinely misses subtle protocol violations, SQL retry deadlocks, split-brain checkpoint overwrites, parallel timeout stacking, and SSE replay-vs-live race conditions in custom agentic loop runtimes. This skill codifies an isolated, execution-backed verification harness using a disposable Gradle sandbox, a temporary local PostgreSQL schema loaded with verbatim DDL, an in-process loopback HTTP server, and targeted JUnit 5 adversarial probes to prove or falsify every runtime claim with measured evidence.

---

## 1. Trigger Conditions & Problem Signatures

Activate this skill when:
- Fact-checking or reviewing an article, reference architecture, or codebase implementing a custom agentic loop engine (raw HTTP `/v1/chat/completions` loop driver, reflection-free JSON-Schema tool registry, deterministic stopping controller, idempotent mutating tools, PostgreSQL durable checkpoints, and SSE step streaming).
- Auditing high-risk distributed-systems and runtime claims such as:
  - "Zero-magic" raw HTTP LLM clients with stop-synthesis finalization (`allowTools = false`).
  - Hand-rolled JSON Schema validators (`Draft 2020-12`) and OpenAI `strict: true` function definitions.
  - Virtual-thread or parallel tool-batch dispatchers claiming strict per-tool wall-clock timeouts.
  - PostgreSQL idempotency tables (`IN_PROGRESS` / `FAILED` / `COMPLETED`) and lease-based crash resume.
  - SSE telemetry brokers combining database historical replay (`Last-Event-ID`) with live in-memory fan-out.
- Re-verifying a draft (Pass 2) after defects were flagged across both local markdown sources and CMS drafts (e.g., WordPress).
- **Configuration Properties (`nadia.prop.*`)**: Any local PostgreSQL connection overrides, CMS credentials, or API keys required during verification MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.<service>.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Structural Audit & Isolated Sandbox Provisioning**:
   - Inventory all prose claims against extracted code blocks: verify package counts, listed directories, Spring `@ConfigurationProperties` / bean wiring classes required to boot controllers, and exact dependency coordinates (JDK, Gradle, Spring Boot, Jackson, Micrometer, Spring AI) against Maven Central / Gradle Plugin Portal POMs and OpenJDK JEP pages.
   - Extract the verbatim Java source files, `schema.sql`, and build script into a disposable temporary Gradle project directory matching the target stack (e.g., Java 25, Gradle 9.x, Spring Boot 4.2.x).
   - Create an isolated temporary schema in local PostgreSQL (e.g., `audit_loop_<id>`) and execute the verbatim `schema.sql` against it (and test H2 `MODE=PostgreSQL` if claimed). Confirm clean compilation (`./gradlew testClasses`) before running behavioral probes.

2. **Step 2 - Execute Adversarial JUnit 5 Live Verification Probes**:
   Author and run a dedicated JUnit 5 audit suite (e.g., `LiveAuditTest`) exercising all six high-failure subsystems:
   - **Probe A — Raw HTTP LLM Wire Contract (In-Process Loopback HTTP Server)**:
     - Stand up an in-process HTTP server capturing raw JSON request bodies sent to `/v1/chat/completions`.
     - Trigger both normal tool-enabled turns and stop-synthesis turns (`allowTools = false`).
     - Assert `"tool_choice": "none"` is NOT sent when `"tools"` is omitted or empty (which violates OpenAI's contract: `HTTP 400: 'tool_choice' is only allowed when 'tools' are specified`).
     - Return `HTTP 400` / `HTTP 500` during stop-synthesis and verify errors are surfaced/logged rather than silently swallowed in an empty `catch (Exception ignored)` block.
   - **Probe B — JSON Schema DSL & OpenAI `strict: true` Compliance**:
     - Test `pattern` validation against unanchored substrings (e.g., pattern `"abc"` against `"zzabczz"`). Draft 2020-12 requires unanchored regex matching (`Pattern.compile(p).matcher(s).find()`), not anchored `Pattern.matches(p, s)`.
     - Build a tool definition containing an optional property (`isRequired = false`) and inspect the serialized wire schema: verify `strict: true` is not emitted when properties are omitted from `required` (OpenAI strict mode rejects schemas where `required` does not list every property).
   - **Probe C — Parallel Tool Dispatcher Timeout & Cancellation Bounds**:
     - Measure wall-clock duration for a parallel batch of `N` slow read-only calls (e.g., `3` tools sleeping `100ms` with `toolTimeout = 100ms`). Flag if total elapsed time scales sequentially (`~N × toolTimeout`) instead of sharing one bounded deadline.
     - Run a non-interruptible slow handler (e.g., busy-wait or uninterruptible sleep exceeding `toolTimeout`) and assert the dispatcher returns near `toolTimeout` without blocking inside `ExecutorService.close()`.
     - Run single-call batches and mutating tool calls that exceed `toolTimeout` to verify timeouts are not bypassed on non-parallel code paths.
   - **Probe D — PostgreSQL Idempotency Store Failure & Retry Liveness**:
     - Execute `tryClaim()` -> `markFailed()` -> `tryClaim()` against live PostgreSQL for both `downstreamSupportsIdempotencyKey = true` and `false`.
     - Verify whether `tryClaim()`'s `UPDATE ... WHERE` clause only targets `status = 'IN_PROGRESS' AND leased_until <= :now` (which matches `0` rows after `status = 'FAILED'`, permanently deadlocking retries into `IN_FLIGHT_CONFLICT` or incorrect `RECONCILIATION_REQUIRED`).
   - **Probe E — PostgreSQL Split-Brain Lease-Ownership Fencing**:
     - Claim a run with Worker A, advance/expire its lease, and claim the same run with Worker B.
     - Have stale Worker A call `saveCheckpoint()` and `finishRun()`.
     - Assert PostgreSQL rejects stale Worker A's writes via fenced predicates (`WHERE run_id = :id AND lease_owner = :owner` / lease token check) and that Worker B's checkpoints, `status`, and `final_output` remain intact.
   - **Probe F — SSE Replay-vs-Live Concurrency & Terminal TOCTOU**:
     - Seed historical events (e.g., IDs `1..17`), start `subscribe(runId, lastEventId)` with a controlled latch/delay during DB replay, and concurrently invoke `publish(event 18)` before replay emits `15, 16, 17`. Assert historical rows are NOT silently dropped by a live event prematurely advancing `lastSentEventId`.
     - Complete a run in the window between a controller's terminal-status pre-check and `broker.subscribe()`, asserting the subscriber completes cleanly instead of leaking an open emitter.

3. **Step 3 - Validation, Audit Reporting & Cleanup**:
   - Execute the full JUnit 5 probe suite (`./gradlew test --info`) and record concrete measurements (exact elapsed milliseconds, SQL row counts, captured HTTP request JSON, missing SSE event IDs, and line-numbered source references).
   - Classify each finding by severity (`CRITICAL`, `HIGH`, `MEDIUM`) with exact file/line citations and write the structured audit report.
   - Update tracking artifacts (e.g., move the Kanban card to `Issues` and mark approved if required by column stage directives, or move to `Draft` if all probes pass; log the verification summary).
   - Remove all temporary test resources: delete the scratch Gradle sandbox directory and execute `DROP SCHEMA IF EXISTS <temp_schema> CASCADE;` against local PostgreSQL. Confirm the workspace and database are clean.

---

## 3. Tool & Command Reference

Use `executeSessionCommand` to run the isolated Gradle build, PostgreSQL DDL/cleanup, and JUnit 5 verification probes:

- **Create & verify isolated PostgreSQL schema (verbatim DDL)**:
  ```powershell
  psql -U postgres -d postgres -c "DROP SCHEMA IF EXISTS audit_loop_tmp CASCADE; CREATE SCHEMA audit_loop_tmp;"
  psql -U postgres -d postgres -v ON_ERROR_STOP=1 -c "SET search_path TO audit_loop_tmp;" -f "<sandbox>/src/main/resources/schema.sql"
  ```
- **Compile & execute JUnit 5 live verification probes**:
  ```powershell
  Push-Location "<sandbox>"
  gradle test --tests "*LiveAuditTest" --info
  Pop-Location
  ```
- **Mandatory cleanup of temporary PostgreSQL schema and scratch directory**:
  ```powershell
  psql -U postgres -d postgres -c "DROP SCHEMA IF EXISTS audit_loop_tmp CASCADE;"
  Remove-Item -LiteralPath "<sandbox>" -Recurse -Force
  ```

---

## 4. Edge Cases & Guardrails

- **Never rely solely on H2 `MODE=PostgreSQL` for SQL concurrency or DDL verification**: H2 diverges from real PostgreSQL on partial unique indexes, `ON CONFLICT` locking semantics, `FOR UPDATE SKIP LOCKED`, and `jsonb` operators. Always run `schema.sql` and state-transition/fencing probes against real local PostgreSQL in a dedicated disposable schema.
- **Avoid mutating shared databases or production tables**: Always scope verification DDL and queries to a freshly created temporary schema (`search_path = audit_loop_<id>`) and unconditionally drop it in a final cleanup step, even if probes fail.
- **Guard against `try-with-resources` on `Executors.newVirtualThreadPerTaskExecutor()`**: Remember `ExecutorService.close()` blocks until all submitted tasks terminate; always include a non-interruptible handler probe when auditing virtual-thread timeouts.
- **Verify external dependency & taxonomy claims independently**: Confirm BOM/artifact versions directly from Maven Central/Gradle Plugin Portal POMs and JEP statuses from `openjdk.org/jeps/<num>` rather than trusting prose summaries.
- **Synchronize dual-destination fixes before Pass 2**: When auditing blog articles backed by both a local markdown file and a CMS draft (e.g., WordPress), explicitly require that all flagged code/prose fixes be applied to both copies before re-running verification.
