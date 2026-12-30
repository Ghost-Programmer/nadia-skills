---
name: tiktok
description: Publishes TikTok videos/drafts, retrieves creator profile analytics and video metrics, and researches trending TikTok topics through Nadia's connected Composio MCP server (`Composio`).
---

# TikTok via Composio MCP Skill (`TikTokSkill`)

## 1. Purpose

Use this skill to inspect TikTok creator accounts, track video performance metrics, research trending short-form content, and upload/publish videos or drafts via **Composio** (`https://connect.composio.dev/mcp`).

## 2. Standard Composio MCP Workflow

1. **Discover TikTok Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "tiktok get user info list videos upload publish analytics"}]})`.
2. **Verify Connection**:
   - If the `tiktok` toolkit is not connected, call `COMPOSIO_MANAGE_CONNECTIONS` for toolkit `tiktok` and present the OAuth sign-in link to the user.
3. **Execute Action**:
   - Invoke the discovered `TIKTOK_*` tool slug via `COMPOSIO_MULTI_EXECUTE_TOOL`.
   - **Publishing Guardrail**: Confirm video title, caption, privacy level, and media source before uploading or publishing publicly.

## 3. Role-Specific Guidance

- **Personal Assistant**: Summarize creator analytics, recent video performance, and manage content calendars.
- **Researcher**: Track emerging trends, public creator signals, and viral topic momentum.
- **Journalist**: Draft short-form breaking news scripts, hooks, and captions to accompany published reporting.
