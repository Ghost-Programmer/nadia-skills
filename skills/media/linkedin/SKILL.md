---
name: linkedin
description: Publishes posts and articles, retrieves profile/company updates, monitors professional feeds, and manages LinkedIn engagement through Nadia's connected Composio MCP server (`Composio`).
---

# LinkedIn via Composio MCP Skill (`LinkedInSkill`)

## 1. Purpose

Use this skill to research LinkedIn profiles/organizations, draft and publish professional posts or article shares, and check engagement metrics using **Composio** (`https://connect.composio.dev/mcp`).

## 2. Standard Composio MCP Workflow

1. **Discover LinkedIn Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "linkedin create post get profile company posts comments"}]})`.
2. **Verify Connection**:
   - If the `linkedin` toolkit is not connected, call `COMPOSIO_MANAGE_CONNECTIONS` for toolkit `linkedin` and present the OAuth sign-in URL to the user.
3. **Execute Action**:
   - Invoke the discovered `LINKEDIN_*` tool slug via `COMPOSIO_MULTI_EXECUTE_TOOL`.
   - **Editorial Safety**: Always show the drafted LinkedIn post copy (and any hashtags/links) to the user for approval before publishing publicly unless the user explicitly instructed immediate posting.

## 3. Role-Specific Guidance

- **Personal Assistant**: Draft executive thought-leadership updates, summarize key professional notifications, and schedule or post approved updates.
- **Researcher**: Gather public company updates, executive announcements, and industry commentary for dossiers and reports.
- **Journalist**: Repurpose published WordPress articles into crisp LinkedIn distribution posts with compelling hooks, key takeaways, and article links.
