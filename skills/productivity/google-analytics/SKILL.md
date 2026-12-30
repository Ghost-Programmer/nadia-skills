---
name: google-analytics
description: Queries Google Analytics (GA4) properties, traffic reports, active users, acquisition channels, top pages, and conversion metrics through Nadia's connected Composio MCP server (`Composio`).
---

# Google Analytics via Composio MCP Skill (`GoogleAnalyticsSkill`)

## 1. Purpose

Use this skill to inspect Google Analytics (GA4) account/property performance, run custom date-range reports, check real-time active users, and analyze traffic sources, top landing pages, and conversions via **Composio** (`https://connect.composio.dev/mcp`).

## 2. Standard Composio MCP Workflow

1. **Discover Google Analytics Tools**:
   - Call `callMcpServerTool(serverName: "Composio", toolName: "COMPOSIO_SEARCH_TOOLS", arguments: {"queries": [{"use_case": "google analytics list properties run report realtime traffic metrics"}]})`.
2. **Verify Connection**:
   - If the `google_analytics` / `googleanalytics` toolkit is not yet connected, call `COMPOSIO_MANAGE_CONNECTIONS` and share the OAuth sign-in link with the user.
3. **Run Reports**:
   - Invoke the discovered `GOOGLE_ANALYTICS_*` / `GOOGLEANALYTICS_*` tool slug via `COMPOSIO_MULTI_EXECUTE_TOOL` with property ID, date range (e.g., `7daysAgo` to `today`), dimensions (`pagePath`, `sessionSourceMedium`, `country`), and metrics (`sessions`, `activeUsers`, `screenPageViews`, `conversions`).
4. **Present Insights**:
   - Summarize findings in clean Markdown tables with period-over-period trends, top pages, acquisition breakdown, and actionable recommendations.
