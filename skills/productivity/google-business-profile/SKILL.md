---
name: google-business-profile
description: Manages Google Business Profile locations, business hours, customer reviews and replies, local posts, and search/maps performance insights through Nadia's connected Composio MCP server (`Composio`).
---

# Google Business Profile via Composio MCP Skill (`GoogleBusinessProfileSkill`)

## 1. Purpose

Use this skill to view and manage **Google Business Profile** (formerly Google My Business) listings—checking customer reviews, drafting/posting review replies, updating business hours or info, publishing local updates, and tracking Maps/Search insights via **Composio** (`https://connect.composio.dev/mcp`).

## 2. Standard Composio MCP Workflow

1. **Discover Google Business Profile Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "google business profile list locations get reviews reply post update hours"}]})`.
2. **Verify Connection**:
   - If the Google Business Profile toolkit is not connected, invoke `COMPOSIO_MANAGE_CONNECTIONS` and share the OAuth sign-in URL with the user.
3. **Execute Action**:
   - Invoke the discovered tool slug via `COMPOSIO_MULTI_EXECUTE_TOOL`.
   - **Publishing Guardrail**: Always show drafted customer review replies, local post copy, or business-hour edits to the user for approval before publishing publicly unless explicitly instructed to publish immediately.
4. **Summarize Cleanly**:
   - Highlight new/unanswered reviews (rating, reviewer, sentiment), listing status, and key local search performance metrics.
