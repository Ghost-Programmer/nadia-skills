---
name: a2a-rpc-endpoint-qa-verification
description: Systematically audits and verifies Google A2A JSON-RPC 2.0 HTTP endpoints in Spring Boot / Java applications for transport reachability, wire-contract compliance, task state-machine concurrency, idempotency, timeout/SSRF safety, and automated MockMvc/HttpServer/concurrency test coverage. Trigger when reviewing, hardening, or regression-testing an A2A RPC endpoint (`POST /api/a2a/rpc`, `/.well-known/agent.json`, `/api/a2a/agents`) or diagnosing A2A task lifecycle, serialization, and cancellation defects.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: A2aRpcEndpointQaVerificationSkill
  self-generated: true
  generated-by: Quality Engineer
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# A2A RPC Endpoint QA Verification

A reproducible Quality Engineering audit and automated verification workflow for Google Agent-to-Agent (A2A) JSON-RPC 2.0 endpoints (`POST /api/a2a/rpc`, `GET /.well-known/agent.json`, `GET /api/a2a/agents`) in Spring Boot / Java services. It prevents false confidence from POJO-only unit tests by systematically validating runtime HTTP reachability, JSON-RPC 2.0 / A2A wire schemas, atomic task state transitions, idempotency, timeout/interrupt propagation, SSRF/redaction boundaries, and concrete three-tier automated tests.

---

## 1. Trigger Conditions & Problem Signatures

- User or orchestrator requests a QA review, security/reliability audit, or automated verification suite for an A2A JSON-RPC 2.0 endpoint or A2A task coordinator.
- Existing A2A tests pass (`BUILD SUCCESSFUL`) but only instantiate `@RestController` directly as a POJO without exercising Spring MVC routing, Jackson serialization, or a live HTTP container.
- Suspected wire-contract or runtime defects such as:
  - `@RestController` A2A endpoints unreachable at runtime because `spring.main.web-application-type=none` is configured.
  - JSON-RPC responses emitting both `result` and `error` (e.g., `"error": null` or `"result": null`), coercing numeric `id` values to strings, or returning Spring HTTP 400/415 bodies instead of JSON-RPC `-32700` / `-32600`.
  - `tasks/cancel` mutating already `COMPLETED` / `FAILED` tasks to `CANCELED` or being clobbered back to `COMPLETED` by in-flight execution.
  - Duplicate `tasks/send` requests executing side effects multiple times because caller-supplied `params.id` is ignored.
  - Unbounded synchronous RPC execution, swallowed `InterruptedException`, incomplete SSRF host checks, unredacted exception messages, or non-FIFO task registry eviction.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.<service>.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Empirical Test Baseline & Runtime Reachability Audit**:
   - Run the existing A2A test suite cleanly with `--rerun-tasks` to establish a verified baseline.
   - Inspect existing tests to determine whether the HTTP/Spring MVC layer is actually exercised (`MockMvc` / live HTTP server) or bypassed via direct POJO calls (`new A2aHttpController(...).handleRpc(...)`).
   - Verify runtime HTTP transport wiring in `application.properties` and the main application bootstrap class: confirm whether `spring.main.web-application-type=none` disables `@RestController` endpoints or whether an embedded HTTP server (e.g., `com.sun.net.httpserver.HttpServer`) exposes the A2A routes on loopback.
   - Audit existing assertions for defective test oracles (such as asserting that canceling an already `COMPLETED` task transitions it to `CANCELED`).

2. **Step 2 - JSON-RPC 2.0 & Google A2A Wire-Contract Audit**:
   - Check `JsonRpcResponse` and `MessagePart` for `@JsonInclude(JsonInclude.Include.NON_NULL)` so `result` and `error` are mutually exclusive per JSON-RPC 2.0 §5.
   - Verify `request.jsonrpc()` is strictly validated as `"2.0"` and `JsonRpcRequest.id` preserves `String | Number | Null` (`Object`/`JsonNode`) rather than coercing numeric IDs to `String`.
   - Confirm a `@RestControllerAdvice` (or equivalent HTTP handler) maps malformed JSON (`HttpMessageNotReadableException`), invalid bodies, and unsupported media types to JSON-RPC `-32700` (Parse error) / `-32600` (Invalid Request).
   - Verify A2A schema compliance: kebab-case `TaskState` values (`completed`, `input-required`), `TaskStatus.message` structured as an A2A `Message` (`role` + `parts`), `Instant` timestamps serialized as ISO-8601 (`SerializationFeature.WRITE_DATES_AS_TIMESTAMPS` disabled), and `params.message.parts` handling by explicit `part.type` (`text`, `data`, `file`).
   - Verify parameter validation error codes: missing/blank `params.id` on `tasks/get` and `tasks/cancel` returns `-32602` (Invalid params) rather than `-32001` (Task not found), and unknown `targetAgent` / non-string parameter types are explicitly rejected.

3. **Step 3 - State-Machine, Concurrency, Idempotency & Timeout Audit**:
   - Inspect `cancelTask` and task update paths to confirm state transitions are atomic (`tasks.compute(...)`), reject transitions out of terminal states (`COMPLETED`, `FAILED`, `CANCELED`) with A2A `-32002` (`TaskNotCancelableError`), and interrupt/cancel in-flight workers so late completions cannot overwrite `CANCELED`.
   - Verify `tasks/send` honors caller-supplied `params.id` (or `Idempotency-Key`) with atomic deduplication (`computeIfAbsent` / shared in-flight `CompletableFuture`) and rejects conflicting payload hashes for the same `taskId` with `-32602`.
   - Audit bounded task retention: verify eviction never drops active `WORKING` tasks, does not rely on arbitrary `ConcurrentHashMap.keys().nextElement()` order, and does not evict an unrelated task when updating an existing `taskId`.
   - Audit failure and timeout handling: verify inbound `tasks/send` enforces an execution timeout (rather than pinning HTTP threads indefinitely), `InterruptedException` restores `Thread.currentThread().interrupt()`, fatal errors do not leave tasks stuck in `WORKING`, infrastructure errors map to `-32603`, and parallel DAG callers enforce a shared wave deadline with accurate timed-out `nodeId` attribution.

4. **Step 4 - Security, Redaction & Remote Client Resilience Audit**:
   - Confirm secret redaction (`SecretRedactionGuardrail.redact(...)` with configured properties service) covers inbound prompts, outbound outputs, AND exception messages stored in `FAILED` `TaskStatus.message` / `metadata.error`.
   - Audit remote URL validation (`validateHttpUrl`) for SSRF gaps beyond scheme checks: block cloud metadata (`169.254.169.254`), private RFC1918/loopback ranges (unless explicitly allowed for local testing), `file://`, and hostless URIs (`http://`).
   - Verify remote JSON-RPC client paths handle HTTP 4xx/5xx, timeouts, malformed JSON, missing/null `result`, and null `A2aTask.id` without throwing `NullPointerException`, and attach configured auth headers during discovery and invocation.
   - Check task ID entropy (prefer full UUIDs over truncated 32-bit substrings) and payload/prompt size limits.

5. **Step 5 - Build & Execute the 3-Tier Automated Verification Suite**:
   - Implement or update targeted JUnit 5 tests covering three isolated layers:
     1. **Spring MVC Wire-Contract Tests (`MockMvcBuilders.standaloneSetup` + `@RestControllerAdvice`)**: validate JSON-RPC envelopes, mutual exclusivity of `result`/`error`, numeric/string IDs, `-32700`/`-32600`/`-32601`/`-32602`/`-32001`/`-32002`, ISO-8601 timestamps, `params.message.parts`, `GET /.well-known/agent.json`, and `GET /api/a2a/agents`.
     2. **Service Edge, Redaction, SSRF & Remote Fault-Injection Tests (embedded JDK `HttpServer`)**: verify terminal-state cancel rejection, FIFO eviction protecting `WORKING` tasks, secret redaction in thrown exceptions, SSRF URL rejection (`@ParameterizedTest`), remote HTTP 200 missing-`result` / 4xx / 5xx / timeout handling, and interrupt-flag preservation.
     3. **Concurrency & Idempotency Tests (`CountDownLatch` + `Executors.newVirtualThreadPerTaskExecutor()`)**: verify cancel-during-`WORKING` race never clobbers `CANCELED` to `COMPLETED`, concurrent duplicate `tasks/send` with identical `params.id` executes the backing agent exactly once, and burst writes respect the bounded task limit without NPEs.
   - Re-run Gradle tests after remediation and confirm every new verification test passes alongside a live HTTP reachability check.

---

## 3. Tool & Command Reference

- **Run baseline or targeted A2A JUnit 5 tests (Windows PowerShell via `executeSessionCommand`)**:
  ```powershell
  .\gradlew.bat test --tests "com.nadia.app.a2a.A2aAndDagCoordinatorTest" --rerun-tasks
  ```
- **Run full A2A package verification suite**:
  ```powershell
  .\gradlew.bat test --tests "com.nadia.app.a2a.*" --rerun-tasks
  ```
- **Core Verification Test Patterns**:
  - **MockMvc setup**: `MockMvcBuilders.standaloneSetup(new A2aHttpController(service)).setControllerAdvice(new A2aExceptionHandler()).setMessageConverters(new MappingJackson2HttpMessageConverter(mapper)).build()` with `JavaTimeModule` and `SerializationFeature.WRITE_DATES_AS_TIMESTAMPS` disabled.
  - **Remote fault injection**: Bind `com.sun.net.httpserver.HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0)` on an ephemeral port to return malformed JSON, missing `result`, HTTP 500, or delayed responses, always stopping the server in a `finally` block.
  - **Concurrency race harness**: Use two `CountDownLatch` barriers (`entered` and `release`) inside an executor override (`setLocalTaskExecutorOverride`) to deterministically trigger `tasks/cancel` while a task is in `WORKING` state and verify final state remains `CANCELED`.
  - **JSON-RPC / A2A Expected Error Codes**:
    - `-32700`: Parse error (malformed JSON)
    - `-32600`: Invalid Request (wrong `jsonrpc` version, missing method, bad envelope)
    - `-32601`: Method not found
    - `-32602`: Invalid params (missing/blank `params.id`, conflicting idempotent payload, invalid types)
    - `-32603`: Internal error (missing orchestrator / infrastructure failure)
    - `-32001`: Task not found
    - `-32002`: Task not cancelable (already in terminal state)

---

## 4. Edge Cases & Guardrails

- **Never trust POJO controller tests as proof of HTTP reachability**: Always check `spring.main.web-application-type` and confirm an active servlet container or embedded `HttpServer` binds the routes in default runtime configuration.
- **Avoid locking in bugs via existing test assertions**: Inspect existing passing tests for invalid oracles (e.g., asserting `COMPLETED -> CANCELED`) before treating them as regressions to preserve.
- **Separate SSRF production guards from loopback test stubs**: When testing remote A2A client fault handling against `127.0.0.1` via JDK `HttpServer`, inject or enable an explicit test-only allowlist rather than weakening production SSRF blocking of loopback, RFC1918, and `169.254.169.254` metadata addresses.
- **Never leak real secrets in tests or failure logs**: Use synthetic dummy token formats in redaction unit tests and verify both `TaskStatus.message` and `metadata.error` strip matched patterns and configured secrets.
- **Always restore thread interruption**: Whenever catching `InterruptedException` in remote HTTP calls or concurrency helpers, immediately call `Thread.currentThread().interrupt()` so upstream virtual-thread or DAG timeouts propagate cleanly.
- **Prioritize findings by severity**: Triage into P0 (transport reachability blocker, atomic state/cancel/idempotency/timeout correctness) and P1 (JSON-RPC/A2A wire compliance, SSRF, secret redaction, bounded FIFO eviction, DAG wave timeout attribution) so remediation proceeds in dependency order.
