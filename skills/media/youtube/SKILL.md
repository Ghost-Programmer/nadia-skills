---
name: youtube
description: Searches YouTube videos and channels, retrieves video metadata, comments, playlists, and channel analytics, and manages playlists or uploads through Nadia's connected Composio MCP server (`Composio`).
---

# YouTube via Composio MCP Skill (`YouTubeSkill`)

## 1. Purpose

Use this skill to search YouTube videos and channels, inspect video statistics, descriptions, comments, and playlists, monitor subscribed channels, and manage channel content via **Composio** (`https://connect.composio.dev/mcp`).

## 2. Standard Composio MCP Workflow

1. **Discover YouTube Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "youtube search videos channel stats comments playlists upload"}]})`.
2. **Verify Connection**:
   - If the `youtube` toolkit is not connected, call `COMPOSIO_MANAGE_CONNECTIONS` for toolkit `youtube` and present the OAuth sign-in link to the user.
3. **Execute Action**:
   - Invoke the discovered `YOUTUBE_*` tool slug via `COMPOSIO_MULTI_EXECUTE_TOOL`.
   - **Publishing Guardrail**: Confirm before uploading videos, posting public comments, or modifying public playlists unless explicitly instructed.

## 3. Role-Specific Guidance

- **Personal Assistant**: Summarize new videos from key channels, manage watchlists/playlists, and track channel notifications or analytics.
- **Researcher**: Find authoritative conference talks, demos, interviews, and primary-source video evidence with timestamps and citations.
- **Journalist**: Research breaking video reports, inspect public commentary, and draft companion YouTube titles, descriptions, and chapter markers for coverage.
