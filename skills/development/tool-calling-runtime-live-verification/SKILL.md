---
name: tool-calling-runtime-live-verification
description: Live-verifies custom Java/Spring Boot multi-provider LLM tool-calling runtimes and technical articles against live JDK/Spring Boot builds, JSON Schema Draft 2020-12 rules, OpenAI/Anthropic/Gemini strict-schema and SSE wire specs, and Virtual Thread concurrency probes. Trigger when fact-checking or auditing from-scratch tool-calling implementations, schema dispatchers, SSE argument accumulators, or parallel Virtual Thread executors.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: ToolCallingRuntimeLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# Tool-Calling Runtime Live Verification

This skill codifies a reproducible, probe-driven live verification workflow for auditing custom, provider-agnostic LLM tool-calling runtimes implemented from scratch in Java (e.g., Java 25 LTS) and Spring Boot (e.g., Spring Boot 4.2). Unlike high-level framework audits, it compiles extracted runtime listings in an isolated build harness and executes targeted JUnit 5 wire-protocol, schema-normalization, SSE-streaming, and Virtual Thread concurrency probes to surface subtle runtime defects that static reading misses.

---

## 1. Trigger Conditions & Problem Signatures

- Fact-checking or auditing technical articles, blueprints, or reference implementations that build a raw-HTTP tool-calling runtime, JSON Schema reflection generator, SSE delta accumulator, or Virtual Thread parallel tool dispatcher in Java and Spring Boot.
- Verifying multi-provider wire-protocol compatibility across **OpenAI Responses API (`/v1/responses`)**, **Anthropic Messages API**, and **Google Gemini `generateContent`**.
- Investigating or preventing known failure classes in custom tool runtimes:
  - HTTP `400` rejections caused by leaking unsupported JSON Schema keywords under Anthropic `strict: true` or non-`false` `additionalProperties` for `Map<String, V>` types under OpenAI/Anthropic strict modes.
  - Outdated provider claims regarding OpenAI `strict: true` supported keywords (standard vs. fine-tuned models).
  - Truncated JSON arguments bypassing `MAX_TOKENS` fail-fast guards when Anthropic `content_block_stop` arrives before `message_delta(stop_reason: "max_tokens")`.
  - Gemini `thought: true` summary parts leaking into assistant response text.
  - Draft 2020-12 `pattern` validators erroneously using anchored `.matches()` instead of unanchored `.find()`.
  - Parallel Virtual Thread dispatchers stacking timeouts sequentially (`N × timeout`), blocking inside `try (ExecutorService ...)` `close()` on non-interruptible handlers, or permitting late audit writes after returning `TOOL_TIMEOUT`.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.wordpress.url`, `nadia.prop.wordpress.token`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Stack Baseline, Compilation & Bytecode Verification**:
   - Inventory every claim in the article or codebase: JDK version, JEP numbers, Spring Boot / transitive dependency coordinates, YAML properties, starter packaging (`spring-boot-starter-webmvc` vs. `spring-boot-starter-restclient` for `RestClient.Builder`), and prose/editorial constraints.
   - Create an isolated scratch Gradle or Maven verification harness pinned to the exact target JDK and Spring Boot BOM.
   - Extract all Java listings and compile with `-parameters -Xlint:deprecation` to enforce zero compiler errors and zero deprecation warnings.
   - Inspect resolved dependency trees and `META-INF/spring-configuration-metadata.json` to verify claimed framework versions and YAML keys, and execute a `@SpringBootTest` context-boot test.
   - Run `javap -v` on compiled Java `record` classes to verify JLS §8.10.1 annotation propagation (e.g., Jakarta Validation `@Target` placement across record components, canonical constructor parameters, and fields).

2. **Step 2 - Multi-Provider Strict JSON Schema Normalization Probes (Probe 2)**:
   - Fetch and cross-check primary provider documentation before asserting schema rules:
     - **Anthropic**: `https://platform.claude.com/docs/en/build-with-claude/structured-outputs#json-schema-limitations` and `strict-tool-use`.
     - **OpenAI**: `https://developers.openai.com/api/docs/guides/structured-outputs`.
   - Write JUnit 5 probes executing the runtime's schema generator and provider normalizers against representative Java `record` payloads (including constrained numeric/string fields, optional/nullable fields, and `Map<String, V>` fields):
     - **Anthropic `strict: true` check**: Verify that `minimum`, `maximum`, `multipleOf`, `minLength`, `maxLength`, `maxItems`, `minItems > 1`, and non-`false` `additionalProperties` are stripped or normalized whenever `"strict": true` is sent. Flag any leaked keyword as a critical HTTP `400` defect.
     - **OpenAI `strict: true` check**: Verify the article does not falsely claim standard (non-fine-tuned) OpenAI models reject `pattern`, `format`, `minLength`, `maxLength`, `minimum`, `maximum`, `minItems`, or `maxItems` (restrictions apply to fine-tuned models and composition keywords such as `allOf`/`not`). Confirm `Map<String, V>` schemas do not leak non-`false` `additionalProperties`, and verify prose accurately attributes nullable union emission (`["string", "null"]`) to the canonical builder vs. normalizer.

3. **Step 3 - Draft 2020-12 Schema Validator Semantics Probe (Probe 3)**:
   - Execute unit tests against the custom JSON Schema validator using unanchored regex patterns (e.g., `pattern: "SKU"` against `"PREFIX-SKU-123"`).
   - Confirm regex evaluation uses unanchored substring search (`Matcher.find()`), not full-string matching (`Matcher.matches()`), as mandated by JSON Schema Draft 2020-12.

4. **Step 4 - Multi-Provider SSE Streaming & Truncation State-Machine Probes (Probe 4)**:
   - **OpenAI `/v1/responses`**: Cross-check request/response wire fields and SSE event names against `openai/openai-openapi`.
   - **Anthropic `MAX_TOKENS` Event Ordering (Probe 4B)**: Per `https://platform.claude.com/docs/en/build-with-claude/streaming`, feed a synthetic truncated tool-call SSE sequence where `content_block_stop` arrives **before** `message_delta` carrying `stop_reason: "max_tokens"`. Assert that the accumulator fails fast on truncated JSON rather than letting a `finalized = true` flag bypass the `MAX_TOKENS` guard and crash Turn *N + 1* request serialization (e.g., `mapper.readTree(...)`).
   - **Gemini `generateContent` Thought Filtering (Probe 4C)**: Feed SSE chunks containing parts with `"thought": true` alongside regular text and `functionCall` parts. Assert that thought summary parts are filtered out and never appended to `AssistantTurn.text()`.

5. **Step 5 - Virtual Thread Parallel Dispatcher, Timeout & Audit Isolation Probes (Probe 5)**:
   - **Wall-Clock Deadline Probe (Probe 5B)**: Dispatch *N* parallel slow tool calls (e.g., 3 tools each sleeping longer than a `120ms` timeout). Measure total wall-clock elapsed time and fail if elapsed time scales as `~N × timeout` (indicating sequential per-future `future.get(timeout)` loops instead of a shared submission-time deadline).
   - **Non-Interruptible Handler Close & Late Audit Probe (Probe 5C)**: Dispatch a non-interruptible handler that outlives a short timeout (e.g., `100ms`) inside a try-with-resources Virtual Thread `ExecutorService`. Verify:
     1. Whether `ExecutorService.close()` blocks until the hung task finishes instead of returning near the tool timeout budget.
     2. Whether the timed-out background thread can still commit a success row into the `tool_call_audit` / idempotency store after `TOOL_TIMEOUT` has already been returned.
   - **Context & Correlation Check**: Verify `ScopedValue` propagation across Virtual Threads and exact 1:1 `tool_call_id` correlation between model requests and tool result envelopes.

6. **Step 6 - End-to-End Local HTTP SSE, Persistence & Observability Probe (Probe 6)**:
   - Start an in-process HTTP server emitting real SSE frames for tool calls and final responses.
   - Exercise the full agent turn loop to verify JDBC audit idempotency, structured error envelopes, and live Micrometer `Observation` span recording.

7. **Step 7 - Editorial Sync, Audit Report & Kanban Disposition**:
   - Check local Markdown prose word count against target bounds and verify any paired CMS/WordPress draft metadata (categories, tags, preview availability) returns `HTTP 200`.
   - Record all verified and flagged claims in a structured audit report citing exact file line numbers, primary spec URLs, and live probe measurements, and log a brief entry if required by the workflow.
   - Apply the column disposition directive:
     - **0 issues**: Move the Kanban card to **Draft**.
     - **1+ issues**: Move the Kanban card to **Issues**, and mark the card **approved** only *after* the move completes.

---

## 3. Tool & Command Reference

- **Isolated Build & Strict Compilation (Gradle + JDK 25)**:
  ```powershell
  ./gradlew test --rerun-tasks --console=plain
  ```
  Configure `JavaCompile` in the scratch harness with:
  ```groovy
  tasks.withType(JavaCompile).configureEach {
      options.compilerArgs.addAll(['-parameters', '-Xlint:deprecation'])
  }
  ```
- **Resolved Dependency & Metadata Inspection**:
  ```powershell
  ./gradlew dependencies --configuration runtimeClasspath
  ```
  Inspect `META-INF/spring-configuration-metadata.json` inside resolved Spring Boot jars to verify configuration property names and defaults.
- **Record Bytecode & Annotation Target Inspection**:
  ```powershell
  javap -v build/classes/java/main/com/example/InventoryQuery.class
  ```
- **Primary Wire-Spec & Protocol Verification Targets**:
  - Anthropic Structured Outputs & Strict Tool Use: `https://platform.claude.com/docs/en/build-with-claude/structured-outputs#json-schema-limitations`
  - Anthropic Streaming Messages: `https://platform.claude.com/docs/en/build-with-claude/streaming`
  - OpenAI Structured Outputs: `https://developers.openai.com/api/docs/guides/structured-outputs`
  - OpenAI OpenAPI Spec: `openai/openai-openapi`

---

## 4. Edge Cases & Guardrails

- **Never rely on compilation alone**: All 11 listings in a custom tool-calling runtime can compile with zero errors/warnings and pass `@SpringBootTest` while still harboring critical wire-protocol HTTP `400` bugs, SSE truncation crashes, and sequential timeout stacking. Behavioral JUnit 5 probes are mandatory.
- **Check provider docs live before flagging or approving**: Provider strict-schema support evolves rapidly (for example, OpenAI expanding `strict: true` support on standard models while Anthropic maintains specific numeric/length/array keyword rejections). Always verify against current official documentation rather than memory.
- **Test realistic failure timing in concurrency probes**: Use deterministic non-interruptible delays (e.g., `LockSupport.parkNanos` in a loop ignoring interrupts or uninterruptible I/O simulation) alongside interruptible sleeps to expose `ExecutorService.close()` blocking and late audit-write race conditions.
- **Preserve dual-surface consistency**: When an article has both a local Markdown source and a CMS/WordPress draft, explicitly note in the audit report that every flagged fix must be synced to both targets before re-verification.
- **Follow Kanban state ordering strictly**: When flagging issues under a Kanban directive that requires approval after moving, always move the card to the `Issues` column *first* and set `approved = TRUE` *after* the column move succeeds.
