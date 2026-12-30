---
name: instagram
description: Publishes Instagram posts/reels/carousels, retrieves media insights and comments, and monitors brand/creator accounts through Nadia's connected Composio MCP server (`Composio`).
---

# Instagram via Composio MCP Skill (`InstagramSkill`)

## 1. Purpose

Use this skill to inspect Instagram Business/Creator accounts, retrieve media posts, comments, and engagement analytics, and publish visual content via **Composio** (`https://connect.composio.dev/mcp`).

## 2. Standard Composio MCP Workflow

1. **Discover Instagram Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "instagram get media insights comments create post publish"}]})`.
2. **Verify Connection**:
   - If the `instagram` toolkit is not connected, call `COMPOSIO_MANAGE_CONNECTIONS` for toolkit `instagram` and share the OAuth link with the user.
3. **Execute Action**:
   - Invoke the discovered `INSTAGRAM_*` tool slug via `COMPOSIO_MULTI_EXECUTE_TOOL`.
   - **Publishing Guardrail**: Present the caption, hashtag set, and image/media URL for approval before publishing publicly unless explicitly instructed to publish immediately.

## 3. Role-Specific Guidance

- **Personal Assistant**: Track Instagram engagement highlights, comment summaries, and coordinate scheduled posts.
- **Researcher**: Analyze public brand/creator campaigns, visual trends, and audience sentiment.
- **Journalist**: Pair `@Graphic Artist` feature visuals with punchy Instagram captions to promote published stories.
