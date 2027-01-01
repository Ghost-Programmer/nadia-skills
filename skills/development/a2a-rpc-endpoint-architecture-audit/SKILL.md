---
name: a2a-rpc-endpoint-architecture-audit
description: Conducts a reproducible architectural, protocol-compliance, zero-trust security, and concurrency audit of a Java/Spring Boot Agent-to-Agent (A2A) JSON-RPC 2.0 endpoint and produces a prioritized KISS remediation plan. Trigger when reviewing an A2A RPC service, auditing JSON-RPC 2.0 / Google A2A wire compliance, or hardening embedded loopback A2A HTTP transports and DAG multi-agent orchestration.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: A2aRpcEndpointArchitectureAuditSkill
  self-generated: true
  generated-by: Software Architect
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# A2A RPC Endpoint Architecture & Security Audit

Provides a structured, repeatable architectural review workflow for Agent-to-Agent (A2A) JSON-RPC 2.0 endpoints in Java/Spring Boot applications (including desktop/non-servlet runtimes). This workflow systematically uncovers dead HTTP bindings, Spring Actuator exposure traps, JSON-RPC 2.0 / Google A2A wire contract drift, SSRF and privilege-escalation flaws, secret leakage, and non-atomic task lifecycle or DAG concurrency defects, yielding a prioritized P0/P1/P2 KISS remediation plan.

---

## 1. Trigger Conditions & Problem Signatures

Activate this skill when any of the following conditions apply:

- A user or orchestrator requests an architectural, protocol-design, security, or concurrency review of an A2A RPC endpoint (`/.well-known/agent.json`, `/api/a2a/agents`, `/api/a2a/rpc`).
- Spring MVC `@RestController` A2A endpoints are unreachable at runtime (e.g., desktop/JavaFX or CLI apps configured with `spring.main.web-application-type=none`).
- Suspected JSON-RPC 2.0 / Google A2A wire incompatibilities (both `result` and `error` serialized, numeric request `id` coerced to `String`, `UPPER_SNAKE_CASE` `TaskState`, missing `-32700`/`-32600`/`-32602`/`-32002` mappings, or unconfigured standalone `ObjectMapper` instances).
- Outbound remote A2A delegation or DAG fan-out raises SSRF, credential exposure, `ToolRiskLevel` policy-bypass, or concurrency/cancellation race concerns.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by A2A transport hardening or remote agent integration MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.a2a.bearer-token`, `nadia.prop.a2a.base-url`, `nadia.prop.a2a.max-concurrent-tasks`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Runtime Transport Binding & Actuator Exposure Audit (P0)**
   - Inspect `application.properties` / `application.yml`, application bootstrap code, and `build.gradle` / `pom.xml` to verify whether `spring.main.web-application-type=none` disables Spring MVC controllers (`@RestController`), leaving A2A routes dead in runtime while an embedded JDK loopback `HttpServer` handles local IPC.
   - Check whether `spring-boot-starter-actuator` is present without `spring-boot-starter-security` alongside `management.endpoints.web.exposure.include=*`. Flag this as a critical trap: flipping to `servlet` mode would expose `/actuator/env`, `/actuator/beans`, and `/actuator/heapdump` unauthenticated.
   - Recommend the KISS transport architecture: keep `web-application-type=none` for desktop/local runtimes, mount `/.well-known/agent.json`, `/api/a2a/agents`, and `/api/a2a/rpc` on the existing loopback `127.0.0.1` listener, align `base-url` to the active loopback port, restrict Actuator exposure to `health`, and remove dead MVC controllers.

2. **Step 2 - JSON-RPC 2.0 & Google A2A Wire Contract Compliance Audit (P1)**
   - **Envelope & IDs**: Verify `@JsonInclude(JsonInclude.Include.NON_NULL)` on `JsonRpcResponse` (ensuring `result` and `error` are mutually exclusive per JSON-RPC 2.0 §5), use `JsonNode` (not `String`) for request/response `id` so numeric IDs are preserved, and validate `jsonrpc.equals("2.0")`.
   - **A2A Schema Fidelity**: Verify `TaskState` serializes in kebab-case (`submitted`, `working`, `input-required`, `completed`, `failed`, `canceled`) via `@JsonValue`/`@JsonCreator`, `TaskStatus.message` is a structured `A2aMessage` (`role` + `parts`), `MessagePart` omits null fields and handles `text`/`data`/`file` parts, and `JsonRpcError` includes the optional `data` field.
   - **Discovery, Routing & Capabilities**: Confirm staff `AgentCard`s route cleanly (per-staff URL `/api/a2a/rpc/{staffSlug}` or validated `metadata.targetAgent`), outbound callers dispatch to discovered `AgentCard.url` (rather than hardcoded paths) with card caching and auth headers, and `AgentCapabilities` only advertises implemented features (e.g., `stateTransitionHistory=false` unless history is persisted; `streaming=false` unless SSE `tasks/sendSubscribe` is implemented).
   - **Shared `ObjectMapper` & Error Codes**: Audit for standalone `new ObjectMapper()` instantiations lacking `WRITE_DATES_AS_TIMESTAMPS=false` and `FAIL_ON_UNKNOWN_PROPERTIES=false`; enforce one injected `ObjectMapper` bean and eliminate raw string-concatenated JSON errors. Verify complete JSON-RPC/A2A error mapping:
     - `-32700` Parse error (malformed JSON)
     - `-32600` Invalid Request (missing/wrong `jsonrpc`, non-object/batch body, missing `method`)
     - `-32601` Method not found
     - `-32602` Invalid params (missing/blank `params.id` or wrong param types)
     - `-32001` Task not found
     - `-32002` Task not cancelable (already `completed`, `failed`, or `canceled`)
     - `-32603` Internal error (redacted summary)

3. **Step 3 - Zero-Trust Security, SSRF & Privilege Boundary Audit (P0)**
   - **Inbound Hardening**: Verify loopback-only socket binding (`127.0.0.1`), strict `Host` header allowlist (`localhost` / `127.0.0.1`) to block DNS rebinding, constant-time `MessageDigest.isEqual` Bearer token authentication, `Content-Type: application/json` enforcement on RPC routes, and bounded request body reads (e.g., 1 MB cap; flag unbounded `InputStream.readAllBytes()`).
   - **Outbound SSRF Defense**: Inspect URL validators (`validateHttpUrl` or equivalent). Confirm they reject blank hosts, embedded userinfo credentials, and non-`http`/`https` schemes, resolve DNS via `InetAddress.getAllByName(host)` to block loopback, link-local (`169.254.0.0/16`), RFC1918/site-local, unspecified (`0.0.0.0`/`::`), multicast, and IPv4-mapped IPv6 targets, enforce `HttpClient.Redirect.NEVER`, require `https://` whenever a Bearer token is attached, and cap outbound response bodies (e.g., 5 MB).
   - **Policy & Risk-Level Integrity**: Verify orchestration/DAG tools annotated with lower risk levels (e.g., `LOCAL_MUTATION`) cannot invoke `remoteA2a=true` nodes to bypass `EXTERNAL_SIDE_EFFECT` approval gates.
   - **Secret Hygiene & Least Information**: Confirm exception messages and remote task payloads pass through secret redaction wired with the properties service (not `null`), credential-bearing Java `record` types override `toString()` to mask tokens, and `AgentCard` `AgentSkill.tags` expose high-level domain tags rather than internal tool allowlist names.

4. **Step 4 - Concurrency, Atomic Task Lifecycle & DAG Orchestration Audit (P1)**
   - **Atomic State Machine & Cancellation**: Verify all task state transitions occur inside `tasks.compute(taskId, ...)`, terminal states (`completed`/`failed`/`canceled`) are immutable, and `tasks/cancel` cancels an active `Future<?>` / `AtomicBoolean` handle cooperatively rather than suffering lost-update races.
   - **Idempotency & Task IDs**: Verify `tasks/send` honors validated caller-supplied `params.id` (deduplicating retries by payload hash and rejecting conflicting payloads with `-32602`) and generates full UUIDv4 IDs (flag truncated 8-char hex IDs).
   - **Bounded Eviction & Backpressure**: Flag arbitrary hash-bucket eviction (`keys().nextElement()`) that can evict active `WORKING` tasks. Require insertion/access-ordered LRU eviction restricted to terminal tasks, bounded active execution via a `Semaphore` (e.g., `max-concurrent-tasks=8`), bounded synchronous waits or async submission for `tasks/get` polling, and max DAG node/wave-width limits.
   - **Remote Registry Isolation & DAG Correctness**: Confirm remote `sendRemoteTask` responses validate non-null `result`/fields and key storage by locally generated `taskId` (preventing remote peers from overwriting local tasks). Confirm `InterruptedException` restores `Thread.currentThread().interrupt()`, DAG waves pair each `Future` with its `DagNode` under a single shared `System.nanoTime()` deadline (preventing $N \times T$ timeout multiplication and `"unknown"` node attribution), placeholder substitution uses single-pass regex scoped strictly to `node.dependsOn()`, and orchestration tools generate unique per-invocation session/correlation IDs.

5. **Step 5 - Prioritized Remediation Synthesis & Validation**
   - Consolidate findings into a clear verdict (`APPROVE`, `CONDITIONAL`, or `HOLD / DO NOT SHIP AS-IS`) with exact file/line citations and a phased KISS remediation plan:
     - **P0**: Transport binding, Actuator lockdown, inbound auth/Host/body-cap, DNS/IP SSRF guard, `ToolRiskLevel` enforcement, secret redaction.
     - **P1**: Shared `ObjectMapper`, JSON-RPC 2.0 / A2A wire schema & error-code compliance, atomic `tasks.compute` lifecycle, cooperative cancel, idempotency, bounded eviction, `Semaphore`, DAG deadline/placeholder fixes.
     - **P2**: Per-staff RPC routing hygiene, domain capability tags, deduplicated `dependsOn`, structured JSON error serialization.
   - After fixes are applied, run targeted live verification probes against the active loopback port to confirm HTTP binding, Bearer/Host enforcement, JSON-RPC error codes, and cancellation/idempotency behavior.

---

## 3. Tool & Command Reference

Use `executeSessionCommand` to inspect the codebase and validate live endpoint behavior.

### Static Architecture & Security Scan Patterns

```bash
# 1. Check web runtime mode, Actuator exposure, and HTTP listener bindings
grep -rnE "web-application-type|management\.endpoints|HttpServer\.create|@RestController|a2a\.base-url" src/main/

# 2. Check Jackson ObjectMapper drift and hand-concatenated JSON responses
grep -rnE "new ObjectMapper\(|JsonInclude|TaskState|JsonRpcResponse|JsonRpcRequest" src/main/

# 3. Check inbound body reads, Host/Auth checks, SSRF validators, and ToolRiskLevel gates
grep -rnE "readAllBytes\(|validateHttpUrl|HttpClient\.Redirect|MessageDigest\.isEqual|ToolRiskLevel|remoteA2a" src/main/

# 4. Check concurrency, weak IDs, eviction, InterruptedException, and DAG placeholder logic
grep -rnE "substring\(0,\s*8\)|keys\(\)\.nextElement|InterruptedException|substitutePlaceholders|future\.get\(" src/main/
```

### Post-Fix Live Endpoint Verification Patterns

```bash
# Confirm AgentCard discovery on active loopback port
curl -sS -i http://127.0.0.1:8085/.well-known/agent.json

# Confirm unauthenticated RPC call is rejected (401)
curl -sS -o /dev/null -w "%{http_code}\n" -X POST http://127.0.0.1:8085/api/a2a/rpc \
  -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","id":1,"method":"tasks/get","params":{"id":"missing"}}'

# Confirm malformed JSON returns JSON-RPC -32700 with mutually exclusive error object
curl -sS -X POST http://127.0.0.1:8085/api/a2a/rpc \
  -H "Authorization: Bearer $A2A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{invalid-json'

# Confirm invalid jsonrpc version returns -32600 and missing params.id returns -32602
curl -sS -X POST http://127.0.0.1:8085/api/a2a/rpc \
  -H "Authorization: Bearer $A2A_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"1.0","id":42,"method":"tasks/get","params":{}}'
```

---

## 4. Edge Cases & Guardrails

- **Never flip `spring.main.web-application-type=servlet` casually**: Adding Tomcat without first locking down `management.endpoints.web.exposure.include`, binding strictly to `127.0.0.1`, and enforcing authentication immediately opens unauthenticated Actuator endpoints.
- **Guard against DNS rebinding and IPv4-mapped IPv6 SSRF**: String prefix checks on hostnames or IPs are insufficient. Always validate `Host` on inbound loopback requests and resolve all A/AAAA records via `InetAddress.getAllByName` on outbound requests while disabling automatic redirects (`Redirect.NEVER`).
- **Never trust remote `task.id` as a local registry key**: Key outbound remote task records by locally generated UUIDv4 IDs (storing the remote peer's task ID as a separate field) so a malicious remote agent cannot overwrite local task entries.
- **Prevent cascading placeholder injection in DAG workflows**: Never run sequential `String.replace` over all workflow outputs. Use a single-pass `Pattern.compile("\\{\\{([^}]+)}}")` `Matcher` restricted exclusively to `node.dependsOn()` so upstream text containing `{{otherNode}}` cannot trigger unintended expansion.
- **Eliminate hand-built JSON strings**: Always serialize error envelopes via the shared `ObjectMapper` to prevent malformed JSON or injection when exception messages contain quotes, backslashes, or control characters.
- **Coordinate with QA verification**: Pair this architectural audit with `a2a-rpc-endpoint-qa-verification` so every P0/P1 architectural remediation is locked down by automated unit, contract, SSRF, and concurrency regression tests.
