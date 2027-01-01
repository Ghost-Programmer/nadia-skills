---
name: wordpress-featured-image-slot-scheduling
description: "Automates WordPress post finalization via MCP by generating and attaching a featured image, auditing scheduled future posts in the site timezone to find the next available Monday-Friday 10:00 AM or 3:00 PM slot with fewer than two posts, scheduling the post, and logging editorial brief and memory records. Trigger when executing Kanban scheduling directives for WordPress drafts or scheduling articles under daily slot-capacity limits."
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: media
  display-name: WordpressFeaturedImageSlotSchedulingSkill
  self-generated: true
  generated-by: Journalist
allowed-tools: listMcpServers getCurrentDateTime callMcpServerTool listMcpServerTools storeBriefEntry saveMemory
tools: [listMcpServers, getCurrentDateTime, callMcpServerTool, listMcpServerTools, storeBriefEntry, saveMemory]
---

# WordPress Featured Image & Slot-Aware Editorial Scheduling

Codifies the end-to-end editorial publishing workflow for taking a ready WordPress draft from a Kanban stage directive to a fully scheduled `future` post with a generated featured image, collision-free weekday slot selection, and persistent editorial audit logging via a WordPress MCP endpoint (such as `easy-mcp-ai/v1/mcp`).

---

## 1. Trigger Conditions & Problem Signatures

- A Kanban stage directive or user request instructs the agent to:
  1. Generate and upload a featured image for an existing WordPress post and assign it as `featured_media`.
  2. Schedule the post for the next open **Monday–Friday** slot at **10:00 AM** or **3:00 PM** where fewer than two posts are already scheduled on that day.
  3. Mark the post as scheduled (`status: future`), log the update, and report Kanban column/approval status.
- A WordPress site has a deep backlog of `future` posts spanning weeks or months, making ad-hoc date selection error-prone without scanning the full scheduled queue in the site's configured timezone.
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.wordpress.mcp_server` or `nadia.prop.wordpress.default_slots`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab. The WordPress MCP server endpoint itself is configured in Nadia's MCP server registry and discovered dynamically via `listMcpServers`.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Discover WordPress MCP Server & Tool Schemas**
   - Call `listMcpServers` and locate the enabled HTTP WordPress MCP server matching the target blog (e.g., an endpoint ending in `/wp-json/easy-mcp-ai/v1/mcp`).
   - Call `listMcpServerTools` for that server to inspect the exact available tool names and parameter schemas for:
     - Reading site settings (specifically `timezone`).
     - Reading/searching a single post by ID, slug, or title.
     - Listing posts filtered by `status: future` (with pagination parameters if supported).
     - Generating and/or uploading media to the WordPress Media Library.
     - Updating a post's `featured_media`, `status`, and `date`.

2. **Step 2 - Establish Site Timezone & Target Draft Context**
   - Call `getCurrentDateTime` to obtain the current timestamp.
   - Call `callMcpServerTool` against the WordPress site-settings tool to confirm the blog's configured `timezone` (e.g., `America/Kentucky/Louisville`) so all scheduled timestamps match the site's local wall-clock time.
   - Call `callMcpServerTool` to retrieve the target draft post and verify its `id`, `title`, `slug`, current `status`, and topic summary (used to craft a relevant featured image prompt).

3. **Step 3 - Audit the Scheduled Queue & Compute the Next Open Slot**
   - Call `callMcpServerTool` to fetch **all** posts with `status: future` (paginating until every scheduled post is retrieved so deep backlogs spanning multiple months are not truncated).
   - Group existing scheduled posts by calendar date (`YYYY-MM-DD`) and exact local timestamp (`YYYY-MM-DDTHH:MM:SS`).
   - Starting from the current site-local date and time, iterate forward day by day:
     - Skip weekends (Saturday and Sunday).
     - Skip any weekday that already has **2 or more** scheduled posts.
     - On a weekday with fewer than 2 scheduled posts, evaluate the candidate slots in order: `10:00:00` (`10:00 AM`), then `15:00:00` (`3:00 PM`).
     - Select the first slot strictly in the future that is not already occupied on that date.

4. **Step 4 - Generate, Upload, and Attach the Featured Image**
   - Call `callMcpServerTool` using the WordPress MCP media/image-generation tool with a concise, topic-aligned prompt, descriptive title, and slug-based filename (e.g., `<slug>-featured`).
   - Capture the returned WordPress Media Library `id` and uploaded media URL.
   - Call `callMcpServerTool` on the post-update tool for the target `post_id`, setting:
     - `featured_media`: the uploaded Media ID
     - `status`: `future`
     - `date`: the selected site-local ISO-8601 timestamp (e.g., `YYYY-MM-DDT10:00:00` or `YYYY-MM-DDT15:00:00`)

5. **Step 5 - Validate Post State, Log Editorial Records, and Handle Kanban Handoff**
   - Re-read or inspect the update response from `callMcpServerTool` to verify:
     - `featured_media` matches the uploaded Media ID.
     - `status` is `future`.
     - `date` matches the exact computed weekday slot.
   - Call `storeBriefEntry` under category `wordpress_updates` using a deterministic code (`wp_update_<slug>`) recording the Post ID, Media ID, image URL, and scheduled publication timestamp.
   - Call `saveMemory` under category `editorial` summarizing the post ID, slug, featured image ID, and scheduled date for future editorial wave coordination.
   - If Kanban board tools (e.g., `moveKanbanCard` / `updateKanbanCard`) are available in the active session, move the card to `Scheduled` and mark it `Approved`; if they are absent from the session toolset, explicitly report the completed WordPress actions and instruct the user to perform the manual board transition.

---

## 3. Tool & Command Reference

- `listMcpServers`: Enumerates configured MCP servers to identify the enabled WordPress MCP server name and endpoint.
- `listMcpServerTools`: Lists the exact tool identifiers and JSON input schemas exposed by the discovered WordPress MCP server (always inspect before invoking to avoid mismatched parameter names).
- `getCurrentDateTime`: Returns the current local date and time used as the lower bound when searching for the next available publishing slot.
- `callMcpServerTool`: Invokes discovered WordPress MCP tools for:
  - **Site settings lookup**: Confirms `timezone` (e.g., `America/Kentucky/Louisville`).
  - **Target post retrieval**: Confirms `id`, `slug`, and `title`.
  - **Future posts listing**: Queries `status: "future"` across all pages to build the per-day occupancy map.
  - **Featured image creation/upload**: Generates or uploads the image to the WordPress Media Library and returns `media_id` and source URL.
  - **Post update**: Sets `featured_media`, `status: "future"`, and `date: "YYYY-MM-DDTHH:MM:SS"`.
- `storeBriefEntry`: Persists a structured update in the brief log (category: `wordpress_updates`, code: `wp_update_<slug>`).
- `saveMemory`: Persists an editorial record (category: `editorial`) linking the post ID, slug, featured media ID, and scheduled date.

---

## 4. Edge Cases & Guardrails

- **Paginated `future` Post Backlogs**: WordPress list endpoints default to small page sizes (often 10–20 posts). Never pick a slot from page 1 alone; paginate or set an explicit high `per_page` limit and verify total counts so you do not double-book a date months ahead in the queue.
- **Timezone Consistency**: Always align the scheduled `date` value with the WordPress site's configured `timezone` rather than assuming UTC, and verify that a same-day `10:00 AM` or `3:00 PM` slot has not already passed relative to `getCurrentDateTime`.
- **Daily Cap vs. Slot Occupancy**: Enforce both rules simultaneously: (1) total scheduled posts on that calendar day must be `< 2`, and (2) the specific time slot (`10:00:00` or `15:00:00`) must not already be occupied by an existing post.
- **Featured Image Assignment Verification**: Do not assume uploading an image to the Media Library attaches it to the post; always pass `featured_media: <media_id>` in the post update call and confirm the returned post payload reflects it.
- **Missing Kanban Tool Guardrail**: Never fabricate or silently skip Kanban state changes. If Kanban card mutation tools are not present in the session's toolset, explicitly state which board actions remain manual (`Move to Scheduled`, `Set to Approved`).
- **Draft Content Preservation**: When updating `featured_media`, `status`, and `date`, avoid overwriting the post's `content`, `categories`, or `tags` unless explicitly requested.
