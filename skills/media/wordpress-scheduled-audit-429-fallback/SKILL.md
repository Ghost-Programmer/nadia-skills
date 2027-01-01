---
name: wordpress-scheduled-audit-429-fallback
description: Audits scheduled WordPress Kanban cards and verifies multi-part series publish ordering when the WordPress MCP server returns an HTTP 429 authentication lockout, falling back to RAG memory, Brief logs, local session artifacts, and sibling Kanban cards without hammering retries.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: media
  display-name: WordpressScheduledAudit429FallbackSkill
  self-generated: true
  generated-by: Nadia
allowed-tools: getCard listKanbanBoard listMcpServers callMcpServerTool listColumnCards getBriefEntries getMemoryById getCurrentDateTime searchMemory executeSessionCommand
tools: [getCard, listKanbanBoard, listMcpServers, callMcpServerTool, listColumnCards, getBriefEntries, getMemoryById, getCurrentDateTime, searchMemory, executeSessionCommand]
---

# WordPress Scheduled Post Audit & Series Order Verification (HTTP 429 Fallback)

When auditing a scheduled WordPress publication card on a Kanban board, the WordPress MCP endpoint (such as `easy-mcp-ai/v1/mcp`) can block live verification with an `HTTP 429` authentication rate-limit error. This skill provides a reproducible degraded-mode audit workflow that halts retries immediately to avoid extending the lockout, reconstructs and cross-verifies archived post and media state from RAG memory, Brief entries, and local session files, and audits all sibling cards in the `Scheduled` column to detect and resolve multi-part editorial series publish-order inversions.

---

## 1. Trigger Conditions & Problem Signatures

- A Kanban task directive asks to audit, verify, or advance a card already parked in a blog `Scheduled` column (e.g., GhostProgrammer `Scheduled` column).
- Calling `callMcpServerTool` against a WordPress MCP server (e.g., `wp_get_post`) fails with an authentication lockout error:
  - `HTTP 429 from MCP server '<server>': {"error":"Too many failed authentication attempts. Try again later."}`
- Multi-part article series (e.g., `Part 1 of 4` through `Part 4 of 4`) are scheduled across future calendar slots and must be audited for chronological sequence consistency before go-live.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools (such as WordPress MCP authentication tokens or application passwords) MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.wordpress.authToken`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Card, Board & Clock Verification**:
   - Call `getCard` with the target card ID to extract the proposed slug, editorial series name, part number (e.g., `Part 4 of 4`), and target blog metadata.
   - Call `listKanbanBoard` to confirm the card's current row ID, column ID (`Scheduled`), `sortOrder`, and `approved` state.
   - Call `getCurrentDateTime` to capture the authoritative system clock for comparing against the scheduled publish timestamp.

2. **Step 2 - Single Live MCP Probe & Immediate 429 Circuit-Break**:
   - Call `listMcpServers` to confirm the target WordPress MCP server (e.g., `ghostprogrammer`) is `enabled: true` and inspect its endpoint URL.
   - Attempt a single read-only probe via `callMcpServerTool` (e.g., `wp_get_post` with the known post ID).
   - If the response returns `HTTP 429` (`Too many failed authentication attempts`), **stop all further live calls to that MCP server immediately**. Do not loop or retry, as additional requests can extend the lockout window.

3. **Step 3 - Archived Post & Media Reconciliation (Memory + Brief)**:
   - Call `searchMemory` (querying by slug, card ID, or post title, checking `userId: "default"` when prior runs stored records there) and inspect full entries with `getMemoryById` to recover the last verified WordPress state: post ID, permalink, slug, `status: future`, scheduled ISO-8601 timestamp and timezone, paired daily slot, and `featured_media` ID.
   - Call `getBriefEntries` (filtering for `wordpress_updates` or the post/series keywords) to corroborate the recorded post ID, media upload ID, and scheduling timestamp from the prior publishing run.

4. **Step 4 - Local Session Artifact Verification**:
   - Call `executeSessionCommand` to verify that all required local artifacts exist on disk with non-zero file sizes under the session workspace (e.g., `brain/<slug>.md`, `brain/fact-check-<slug>.md`, and `brain/images/<slug>-featured.jpg`).
   - Confirm the local media file matches the archived upload record (e.g., byte size and filename slug).

5. **Step 5 - Multi-Part Series Sequence Audit**:
   - Call `listColumnCards` on the `Scheduled` column (`rowId` and `columnId`) to enumerate all scheduled cards.
   - Filter for every sibling card belonging to the same editorial series (`Part 1` through `Part N`).
   - Cross-reference each sibling card's scheduled timestamp via `searchMemory` / `getMemoryById` and `getBriefEntries` to construct a chronological table of `(Series Part, Card ID, Post ID, Scheduled Timestamp, Board State)`.
   - Verify strict monotonic ordering (`Part 1 < Part 2 < ... < Part N`). If an inversion is detected (e.g., Part 4 scheduled before Part 1), compute the minimal timestamp swap (e.g., a 1-swap between Part 1 and Part 4) that restores strict order without displacing unrelated articles.

6. **Step 6 - Validation & Go-Live Gating Report**:
   - Confirm whether the scheduled publish timestamp is still in the future relative to `getCurrentDateTime`. If so, keep the card parked in `Scheduled` (do not prematurely advance to Published/Completed).
   - Produce a structured verification table separating **Verified (Live/Local/Memory)** items from **Blocked (`HTTP 429`)** live checks, document any detected series publish-order inversion with exact post IDs and target timestamps, and list concrete follow-up actions once the MCP auth lockout is cleared.

---

## 3. Tool & Command Reference

- `getCard`: Retrieve target card metadata, `promptMarkdown`, slug, and series/part position.
- `listKanbanBoard`: Identify row/column IDs and confirm the card's current column (`Scheduled`) and approval status.
- `getCurrentDateTime`: Obtain current local timestamp to calculate time remaining until scheduled publication.
- `listMcpServers`: Verify MCP server registration, enabled state, and endpoint (`.../wp-json/easy-mcp-ai/v1/mcp`).
- `callMcpServerTool`: Perform a single read-only probe (`wp_get_post`) to test live WordPress accessibility; abort further MCP calls on `HTTP 429`.
- `searchMemory` / `getMemoryById`: Recover archived post ID, `status: future`, scheduled timestamp, timezone, and `featured_media` ID (note: check `userId: "default"` if scoped searches return empty).
- `getBriefEntries`: Corroborate prior scheduling events recorded under `wordpress_updates`.
- `executeSessionCommand`: Verify local markdown drafts, fact-check reports, and featured image files exist on disk with valid sizes.
- `listColumnCards`: Retrieve all cards in the `Scheduled` column to detect sibling series parts and audit publish-order alignment.

---

## 4. Edge Cases & Guardrails

- **Never retry-loop on `HTTP 429` auth lockouts**: Repeated failed calls to WordPress `easy-mcp-ai` endpoints can reset or prolong the IP/account rate-limit ban. Fail fast on the first `HTTP 429` and switch to archived verification.
- **Distinguish archived state from live state**: Always label WordPress metadata recovered from RAG memory or Brief entries as *Archived / Recorded* rather than *Live Verified* so downstream operators know live confirmation is still pending.
- **Do not mutate Kanban status while live verification is blocked**: Keep future-dated cards parked in `Scheduled` until the publish date passes and live `status: publish` confirmation succeeds.
- **Minimize calendar disruption when fixing series inversions**: Prefer swapping timestamps strictly among the out-of-order sibling posts of the same series rather than cascading shifts across unrelated scheduled posts.
- **Check default memory scope**: Prior automated runs may store RAG records under `userId: "default"`; verify that scope before concluding an archived scheduling record is missing.
