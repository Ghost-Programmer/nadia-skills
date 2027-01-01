---
name: mcp-spec-article-live-verification
description: Primary-source fact-checking and JSON Schema validation workflow for Model Context Protocol (MCP) technical articles and live WordPress drafts against official versioned MCP specifications (2025-06-18, 2025-11-25, 2026-07-28) and JSON Schemas. Trigger when verifying MCP wire-level JSON-RPC payloads, Streamable HTTP headers, lifecycle methods, error taxonomies, or cross-version SEP changes in technical drafts and Kanban fact-check tasks.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: research
  display-name: McpSpecArticleLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# MCP Protocol Specification Article Live Verification

Provides a reproducible, primary-source verification workflow for auditing wire-level Model Context Protocol (MCP) technical articles and their paired live WordPress drafts. It combines automated JSON-RPC payload validation against official versioned MCP JSON Schemas, cross-version specification and SEP compliance checks (`2025-06-18`, `2025-11-25`, `2026-07-28`), local-vs-WordPress normalized content parity verification, and structured Kanban/brief reporting.

---

## 1. Trigger Conditions & Problem Signatures

- Kanban fact-checking directives or editorial review requests for articles covering the Model Context Protocol (JSON-RPC 2.0 envelopes, `stdio` / Streamable HTTP / SSE transports, lifecycle negotiation, primitives, error codes, or OAuth 2.1 authorization).
- Drafts comparing or bridging multiple MCP specification revisions (`2025-06-18`, `2025-11-25`, `2026-07-28`) where deprecated/removed methods, header requirements, or error-handling rules frequently drift from primary sources.
- Requirements to verify that a local Markdown draft matches a live WordPress draft in content, taxonomy, slug, cross-links, and prose word count before advancing a Kanban card.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools (such as WordPress REST credentials or GitHub tokens if rate-limited) MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.wordpress.url`, `nadia.prop.github.token`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Draft Discovery & Live WordPress Parity Verification**:
   - Locate the local Markdown draft (typically `~/.nadia/session/brain/<slug>.md`) and fetch the corresponding live WordPress draft via `wp_get_post_full` (if published as a draft).
   - Verify WordPress metadata: `status` (`draft`), `slug`, category IDs/names, and tag IDs/names match the task brief.
   - Normalize both the local Markdown and WordPress HTML (stripping markup/formatting tags and collapsing whitespace) and compute normalized token parity (`matched_tokens / total_tokens`, target `100%`).
   - Measure pure prose word count (excluding fenced code blocks and reference tables) against the editorial brief target (e.g., `1,400–1,800` words).
   - Probe all internal series cross-links and external primary-source links with HTTP `HEAD`/`GET` checks to confirm `HTTP 200` status.

2. **Step 2 - Primary-Source Schema Retrieval & Wire Payload Validation**:
   - Retrieve the official MCP JSON Schemas (`schema/<version>/schema.json`) and specification markdown/docs for every revision cited in the article (`2025-06-18`, `2025-11-25`, `2026-07-28`).
   - Extract all fenced JSON wire examples (requests, results, errors, notifications) from the draft using a parser script via `executeSessionCommand`.
   - Validate every extracted JSON payload structurally against the matching `schema/<version>/schema.json` definitions (`JSONRPCRequest`, `JSONRPCResponse`, `JSONRPCErrorResponse`, `JSONRPCNotification`, `RequestId`, and method-specific parameter/result schemas).
   - Flag any schema violations, especially subtle divergences between vanilla JSON-RPC 2.0 and MCP's schema (e.g., `RequestId` disallowing `null` in `JSONRPCErrorResponse`).

3. **Step 3 - Cross-Version Specification, SEP & Normative Audit**:
   - Systematically verify every protocol claim, header table row, method matrix row, and error code entry against the primary specification text for each cited revision:
     - **Streamable HTTP Headers (`2025-11-25` vs `2026-07-28`)**: Confirm `MCP-Protocol-Version` remains mandatory on every `POST` in `2026-07-28` and must match `params._meta["io.modelcontextprotocol/protocolVersion"]` (omission or mismatch yields `400 Bad Request` + `-32020 HeaderMismatch`). Confirm `Mcp-Method` and `Mcp-Name` are required in `2026-07-28` (`SEP-2243`, not optional hints) and that `Mcp-Name` covers `tools/call`, `prompts/get`, and `resources/read` (`params.uri`).
     - **Method & Feature Lifecycle (`2026-07-28` SEPs)**: Confirm `ping` (`PingRequest`), `logging/setLevel` (replaced by per-request `_meta["io.modelcontextprotocol/logLevel"]`), and `resources/subscribe` / `resources/unsubscribe` (replaced by `subscriptions/listen`) were removed under `SEP-2575`, while the overall logging notification feature (`notifications/message`) was deprecated under `SEP-2577`. Verify directionality/transport constraints: in `2026-07-28`, `notifications/cancelled` applies to stdio-client / server-subscription-teardown only (HTTP closes the SSE stream) and `notifications/progress` is Server → Client only.
     - **Error Taxonomy & Tool Validation**: Confirm tool input validation failures (e.g., regex/argument validation in `tools/call`) return Tool Execution Errors (`result.isError: true`) under `2025-11-25` (`SEP-1303`) and `2026-07-28`, rather than protocol-level JSON-RPC `-32602`. Confirm `JSONRPCErrorResponse` omits `id` (`id?: string | number`) when a request is unparseable instead of setting `"id": null`. Verify version scoping of MCP error codes (`-32042` `URLElicitationRequiredError` is `2025-11-25` only, superseded by MRTR `input_required`; `2026-07-28` adds `-32020`, `-32021`, `-32022`).
     - **RFC 2119 Requirement Levels**: Cross-check `MUST` vs `SHOULD` wording directly against the spec (e.g., `Origin` header validation is `MUST`, whereas localhost `127.0.0.1` binding is `SHOULD`).

4. **Step 4 - Severity Classification, Report Generation & Kanban Transition**:
   - Group every verified discrepancy by severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) with exact file line ranges (`L<start>–L<end>`), quoted claims, and exact primary-source schema/SEP citations.
   - Write the complete audit report to `~/.nadia/session/brain/fact-check-<slug>.md`.
   - Execute Kanban Column Stage Directives:
     - If zero issues are found, move the card to the **Draft** column.
     - If one or more issues are found, move the card to the **Issues** column **first**, then mark the card `approved = true` (`execution_status = 'IDLE'`).
   - Record a verdict summary in `brief_entry` using code `factcheck_<slug>`.

5. **Step 5 - Validation**:
   - Confirm the saved audit report exists and includes exact line numbers and severity totals matching the summary verdict.
   - Confirm the Kanban card reflects the target column and approval state required by the stage directive.
   - Confirm the brief entry ID was persisted and all referenced local files and WordPress post IDs match.

---

## 3. Tool & Command Reference

- **WordPress Live Draft Retrieval**:
  - `wp_get_post_full` — Fetch full HTML content, `status`, `slug`, category IDs, and tag IDs for the live WordPress draft ID to run parity checks against the local Markdown file.
- **Schema Fetching & Automated Wire-Payload Verification (`executeSessionCommand`)**:
  - Fetch official schemas for target spec revisions from the official MCP specification repository (`schema/2025-06-18/schema.json`, `schema/2025-11-25/schema.json`, `schema/2026-07-28/schema.json`).
  - Run a Python verification script via `executeSessionCommand` to:
    1. Parse all fenced ````json` blocks from `~/.nadia/session/brain/<slug>.md` and validate each envelope and method payload against `schema/<version>/schema.json` using `jsonschema` (or programmatic schema checks).
    2. Normalize tokens between the local Markdown and live WordPress HTML to verify `100%` token parity and compute pure prose word count (stripping code blocks and tables).
    3. Issue HTTP status checks against cross-linked WordPress posts/URLs to confirm `HTTP 200`.
    4. Query `schema/2026-07-28/schema.json` `$defs` / `definitions` programmatically to confirm presence or absence of methods (e.g., `PingRequest`, `SetLevelRequest`, `SubscribeRequest`) and error codes rather than relying on memory.
- **Kanban & Brief State Updates**:
  - Move the card to **Draft** (pass) or **Issues** (fail), and set `approved = true` only **after** the card has been moved when issues are found.
  - Insert/log the audit verdict into `brief_entry` with code `factcheck_<slug>`.

---

## 4. Edge Cases & Guardrails

- **Never rely on memory for MCP revision differences**: The `2025-06-18`, `2025-11-25`, and `2026-07-28` specifications contain breaking removals (`SEP-2575`), deprecations (`SEP-2577`), header mandates (`SEP-2243`), and error-handling shifts (`SEP-1303`). Always inspect the exact versioned `schema.json` and spec text before clearing a claim.
- **Do not conflate vanilla JSON-RPC 2.0 with MCP JSON-RPC schemas**: Even when a payload is valid vanilla JSON-RPC 2.0 (such as `"id": null` on parse error or returning `-32602` for tool argument regex errors), verify MCP-specific schema constraints and SEP error-handling rules.
- **Distinguish `MUST` vs `SHOULD` accurately**: Overstating a `SHOULD` recommendation (like binding local servers to `127.0.0.1`) as a `MUST` requirement is a real RFC-style spec accuracy issue; always verify exact normative keywords.
- **Check both local and live WordPress drafts**: Any issue found in the local Markdown draft applies equally to the live WordPress draft when normalized parity is 100%; explicitly note both artifacts in the audit verdict so downstream fixes update both.
- **Strict Kanban ordering guardrail**: When issues are flagged, always move the card to the **Issues** column *before* marking it approved; marking approved prior to moving can violate stage transition directives or trigger premature re-execution.
- **Separate prose word count from wire transcripts**: Technical protocol references contain large raw JSON blocks and header/method tables; strip code fences and tables before evaluating prose word-count targets.
