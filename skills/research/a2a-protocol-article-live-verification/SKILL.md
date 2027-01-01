---
name: a2a-protocol-article-live-verification
description: Live technical fact-checking workflow for Agent2Agent (A2A) protocol articles that validates embedded JSON/SSE payloads against upstream A2A JSON Schema, checks JWS ES256 signatures, reconciles v0.3 vs. v1.0 transport/error/streaming deltas, and verifies local-to-WordPress draft parity before moving Kanban cards.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: research
  display-name: A2aProtocolArticleLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# A2A Protocol Article Live Verification

End-to-end verification workflow for fact-checking technical articles and wire-level references covering the Agent2Agent (A2A) protocol. It pairs automated Draft-7 JSON Schema and JWS payload validation against upstream `a2aproject/A2A` specification artifacts with v0.3-vs-v1.0 transport, streaming, OAuth, and error-code audits, followed by local Markdown-to-WordPress draft parity checks and Kanban stage routing.

---

## 1. Trigger Conditions & Problem Signatures

- A Kanban Fact Check task or editorial review requests verification of an article covering the Agent2Agent (A2A) protocol (`AgentCard`, `/.well-known/agent-card.json`, Task lifecycle state machine, JSON-RPC 2.0 / HTTP+JSON / gRPC bindings, SSE framing, push notifications, or A2A error codes).
- Embedded JSON examples (`AgentCard`, polymorphic `Part`, `SendMessageRequest`, SSE `SendStreamingMessageSuccessResponse` frames, `TaskPushNotificationConfig`) or JWS signatures need programmatic validation rather than manual visual inspection.
- Claims mix A2A `v0.3.0` and `v1.0` conventions (for example, legacy `/v1/` REST paths vs. unprefixed v1.0 paths, `a2a.v1.A2AService` vs. `lf.a2a.v1.A2AService`, removed `TaskStatusUpdateEvent.final`, or `-32007` error naming).
- A local Markdown draft must be verified for byte-for-byte code/diagram block parity, zero Markdown leakage, and metadata accuracy against a live WordPress draft before advancing the Kanban card.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools (such as WordPress MCP credentials or GitHub tokens if rate-limited) MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.<service>.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Draft Discovery, Style Compliance & WordPress Parity Check**:
   - Locate the local Markdown draft (e.g., under the session brain directory) and retrieve the corresponding live WordPress draft using the WordPress MCP tool (`wp_get_post_full`).
   - Run a local script via `executeSessionCommand` to compute:
     - Prose word count (excluding headings, Markdown tables, and fenced code blocks) vs. the brief's target range, plus total body word count.
     - Style hygiene checks: zero leading emojis in title/slug and zero chat-assistant sign-offs.
     - WordPress metadata verification: `status: draft`, exact `slug`, category IDs/names, tag set, `modified` timestamp, and `content_sha256`.
     - Content parity: extract all fenced code/diagram blocks from Markdown and HTML `<pre>/<code>` blocks from WordPress to verify byte-for-byte identity, zero raw Markdown leaks in rendered HTML, and 100% prose/table token parity.

2. **Step 2 - Primary-Source JSON Schema Validation (`a2aproject/A2A`)**:
   - Fetch the authoritative upstream A2A specification artifacts (`a2aproject/A2A@v0.3.0` `specification/json/a2a.json`, plus v1.0 `specification.md` and `a2a.proto`) into a temporary working directory via `executeSessionCommand`.
   - Extract each JSON and SSE payload block from the draft and validate them with a Draft-7 JSON Schema validator against the corresponding definitions in `a2a.json`:
     - `AgentCard` (required fields, `protocolVersion`, `preferredTransport`, `additionalInterfaces`, `capabilities`, `securitySchemes`, `security`, `defaultInputModes`, `defaultOutputModes`, `skills`, `supportsAuthenticatedExtendedCard`, `signatures`).
     - Polymorphic `Part` objects (`text`, `file` with `bytes`/`uri`, `data`).
     - `SendMessageRequest` (confirming required discriminators such as `"kind": "message"`, `role: user|agent`, `messageId`, `taskId`, `contextId`).
     - Every SSE `data:` frame against `SendStreamingMessageSuccessResponse` (`Task`, `Message`, `TaskStatusUpdateEvent`, `TaskArtifactUpdateEvent` with `append`/`lastChunk`).
     - `TaskPushNotificationConfig` and `SetTaskPushNotificationConfigRequest`.
   - Require `0` schema validation errors across all extracted blocks.

3. **Step 3 - JWS / JCS Cryptographic & Interface Normative Checks**:
   - For any `AgentCard.signatures` entry, base64url-decode `protected` and verify valid JSON header fields (`alg`, `kid`, `typ`).
   - Base64url-decode `signature` and verify raw byte length matches the declared JWA algorithm (for `ES256`, verify an 86-character base64url string decoding to exactly 64 raw non-DER bytes `R || S` per RFC 7518 Section 3.4).
   - Verify `additionalInterfaces` normative wording matches RFC 2119 (`SHOULD`) and that gRPC interface endpoints use an `https://` URL.

4. **Step 4 - Cross-Transport Bindings & v0.3/v1.0 Spec Delta Audit**:
   - Audit every method row across JSON-RPC 2.0, HTTP+JSON/REST, and gRPC (`message/send`, `message/stream`, `tasks/get`, `tasks/cancel`, `tasks/resubscribe`, `tasks/pushNotificationConfig/set|get|list|delete`, `agent/getAuthenticatedExtendedCard`, and `ListTasks` / `GET /tasks`).
   - Confirm canonical A2A v1.0 conventions are not silently conflated with v0.3 legacy forms:
     - REST paths: unprefixed v1.0 canonical routes vs. v0.3 legacy `/v1/...` prefix.
     - gRPC service package: `lf.a2a.v1.A2AService` (v1.0) vs. `a2a.v1.A2AService` (v0.3).
     - v1.0 fields such as `returnImmediately` and `taskPushNotificationConfig`.
     - Explicit note on the upstream v1.0 `specification.md` (`POST`) vs. `a2a.proto` (`GET`) HTTP method discrepancy for `/tasks/{id}:subscribe`.

5. **Step 5 - Error Code Matrix, Streaming & Security Verification**:
   - Check the HTTP+JSON error envelope against A2A v1.0 Sections 5.4 and 11.6: `google.rpc.Status` over `Content-Type: application/a2a+json` with `google.rpc.ErrorInfo` (`domain: "a2a-protocol.org"`).
   - Verify cell-for-cell mappings for JSON-RPC error codes `-32001` through `-32009` (HTTP `400`/`404`/`500` and gRPC `FAILED_PRECONDITION`/`NOT_FOUND`/`INVALID_ARGUMENT`/`INTERNAL`, plus the `-32007` naming change between v0.3 and v1.0).
   - Verify all 8 canonical Task lifecycle states (`submitted`, `working`, `input-required`, `auth-required`, `completed`, `failed`, `canceled`, `rejected`) and transition rules.
   - Verify streaming semantics: v1.0 removal of `TaskStatusUpdateEvent.final` and v1.0 Section 3.1.6 mandatory initial `Task` snapshot on `SubscribeToTask`.
   - Verify OpenAPI-aligned `securitySchemes` (`oauth2`, `openIdConnect`, `http`, `apiKey`, `mutualTLS`), `OAuthFlows` (`authorizationCode`, `clientCredentials`, `deviceCode`, deprecated `implicit`/`password`, per-flow `refreshUrl`), and extension header negotiation (`X-A2A-Extensions`).

6. **Step 6 - Audit Report, Kanban Routing & Brief Logging**:
   - Write or update the structured fact-check audit report in the session brain directory (`fact-check-<slug>.md`) listing every verified claim, schema validation result, and any open issues.
   - Follow Kanban Column Stage Directives:
     - If all claims verify (`0` issues), move the Kanban card from Fact Check to the **Draft** column (leaving `approved = false`, `execution_status = 'IDLE'`).
     - If any claims fail verification, move the Kanban card to the **Issues** column and mark the card **approved** after moving.
   - Log a concise verification summary entry (`brief_entry` with `code = 'factcheck_<slug>'`).

---

## 3. Tool & Command Reference

- **`executeSessionCommand`**:
  - Fetch upstream A2A spec files (`a2aproject/A2A@v0.3.0` `specification/json/a2a.json`, v1.0 `specification.md`, `a2a.proto`) via `curl` or `git` for offline deterministic validation.
  - Run a Python script using `jsonschema` (`Draft7Validator`) to validate extracted JSON and SSE `data:` payloads against `a2a.json` definitions (`AgentCard`, `Part`, `SendMessageRequest`, `SendStreamingMessageSuccessResponse`, `TaskPushNotificationConfig`, `SetTaskPushNotificationConfigRequest`).
  - Run Python `base64.urlsafe_b64decode` checks on JWS `protected` headers and `signature` payloads (confirming `len(sig_bytes) == 64` for ES256 `R || S`).
  - Run Python text/HTML normalization and `hashlib.sha256` comparison scripts to audit prose word count, code-block byte-for-byte parity, Markdown leakage, and prose/table token parity.
- **WordPress MCP (`wp_get_post_full`)**:
  - Retrieve live draft status, slug, modified timestamp, categories, tags, and full rendered HTML content for parity verification.
- **Kanban & Brief Tools**:
  - Move the card to Draft or Issues per stage directives, set approval state accordingly, and record the `brief_entry` audit log.

---

## 4. Edge Cases & Guardrails

- **Draft-7 Schema Sub-Definition Resolution**: When validating individual objects (`Part`, `SendMessageRequest`, `SendStreamingMessageSuccessResponse`, `TaskPushNotificationConfig`) against `specification/json/a2a.json`, resolve local `$ref` definitions via a schema resolver referencing the root `a2a.json` document rather than validating sub-schemas in isolation.
- **ES256 JWS Encoding Pitfall**: Standard cryptographic libraries often emit ASN.1 DER-encoded ECDSA signatures (~70–72 bytes). JWS ES256 (RFC 7518 Section 3.4) strictly requires raw 64-byte concatenated `R || S` (86 base64url characters without padding). Always decode and check exact byte length.
- **v0.3 vs. v1.0 Spec Drift**: A2A evolved significantly between `v0.3.0` and `v1.0` (REST `/v1/` prefix removal, `a2a.v1.A2AService` to `lf.a2a.v1.A2AService`, removal of `TaskStatusUpdateEvent.final`, `-32007` naming, and the upstream `specification.md` `POST` vs. `a2a.proto` `GET` mismatch on `/tasks/{id}:subscribe`). Flag any article that mixes versions without explicit version callouts.
- **HTML Entity & Code Block Parity**: WordPress Gutenberg/block editors can escape quotes, angle brackets, or ampersands inside `<pre><code>` blocks. Unescape HTML entities when comparing code blocks, while still checking that no raw Markdown syntax (`**`, ```` ``` ````, unrendered tables) leaked into rendered HTML paragraphs.
- **Kanban Approval Rule**: Never mark a card approved when moving it to **Draft**; only mark it approved *after* moving it to the **Issues** column when verification fails, per Column Stage Directives.
