---
name: watchblog-unregistered-rss-atom-fallback
description: Recovers from `watchBlog` failing with `Tool not registered in ToolRegistry` during scheduled or ad-hoc blog monitoring by querying target RSS/Atom feeds via `executeSessionCommand`, deduplicating against `blog_watcher_state` memory and existing brief entries, and persisting new articles and updated cursors.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: research
  display-name: WatchBlogUnregisteredRssAtomFallbackSkill
  self-generated: true
  generated-by: Personal Assistant
allowed-tools: watchBlog getCurrentDateTime listMemories searchMemory getBriefEntries executeSessionCommand getSkillInstructions storeBriefEntry saveMemory
tools: [watchBlog, getCurrentDateTime, listMemories, searchMemory, getBriefEntries, executeSessionCommand, getSkillInstructions, storeBriefEntry, saveMemory]
---

# WatchBlog Unregistered RSS/Atom Fallback

When automated or user-requested blog monitoring attempts to invoke `watchBlog` and receives `{"error": "Tool not registered in ToolRegistry"}`, this workflow provides a stateful, deterministic fallback. It resolves target blog URLs to their underlying RSS/Atom endpoints, fetches and parses recent posts via `executeSessionCommand`, deduplicates against RAG memory (`blog_watcher_state`) and Executive Briefing Storage (`getBriefEntries`), saves new articles via `storeBriefEntry`, and checkpoints updated feed cursors via `saveMemory`.

---

## 1. Trigger Conditions & Problem Signatures

- `watchBlog` returns `{"error": "Tool not registered in ToolRegistry"}` when checking one or more blog URLs (for example during an Immediate Execution Plan or recurring digest run).
- A blog monitoring duty must still deliver verified new posts to Executive Briefing Storage (`category: "news"`) and preserve per-feed cursor state without failing the run.
- **Configuration Properties (`nadia.prop.*`)**: Public RSS/Atom feeds require no properties or credentials. If a private or authenticated feed requires API keys, tokens, or custom endpoint overrides, they MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.blogwatcher.auth_token`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Diagnosis & Context Verification**:
   - On the first `{"error": "Tool not registered in ToolRegistry"}` response from `watchBlog`, stop calling `watchBlog` for the remaining target URLs and immediately switch to this fallback workflow.
   - Call `getCurrentDateTime` to anchor the current run timestamp and freshness window.
   - Optionally call `getSkillInstructions` (for `blogwatcher` or `brief`) if needed to confirm target briefing or state-naming conventions.
   - Retrieve prior feed cursors by calling `listMemories` and `searchMemory` for `blog_watcher_state`.
   - Call `getBriefEntries` (filtering for recent `news` entries) as a secondary deduplication source—especially critical when `listMemories` returns `count: 0` (cold start or uninitialized cursor state).

2. **Step 2 - RSS/Atom Endpoint Resolution & Feed Fetching**:
   - Map known blog homepages to their canonical RSS/Atom endpoints:
     - `https://www.baeldung.com/` → `https://www.baeldung.com/feed`
     - `https://spring.io/blog` → `https://spring.io/blog.atom`
     - `https://www.infoq.com/news/` → `https://feed.infoq.com/news`
   - For any unmapped blog URL, use `executeSessionCommand` to inspect `<link rel="alternate" type="application/rss+xml">` or `<link rel="alternate" type="application/atom+xml">` in the page HTML, or probe common feed paths (`/feed`, `/rss`, `/rss.xml`, `/atom.xml`, `/blog.atom`).
   - Use `executeSessionCommand` to fetch and parse all target feeds in a single script (handling both RSS 2.0 `<item>` and Atom 1.0 `<entry>` XML structures), extracting `title`, `link`, `guid`/`id`, `pubDate`/`updated`, and summary text.
   - Compare extracted items against each feed's prior cursor from `blog_watcher_state` and existing entries from `getBriefEntries` to isolate strictly unseen posts.
   - For each newly discovered article whose feed snippet lacks technical depth, fetch the article page via `executeSessionCommand` to extract accurate key takeaways.

3. **Step 3 - Brief Persistence & Cursor Checkpointing**:
   - For every genuinely new post, call `storeBriefEntry` with `category: "news"`, the active staff persona (e.g., `Personal Assistant`), a deterministic unique key (`blog_<source>_<id_or_slug>`, such as `blog_baeldung_205752` or `blog_infoq_kiro_crew_software_factory`), source URL, publication timestamp, and concise executive highlights.
   - After all new brief entries are stored, call `saveMemory` under category `blog_watcher_state` recording the latest cursor (`guid`/ID/slug, link, and publication date) for **every** monitored feed—including feeds with `0` new posts—plus the check timestamp.

4. **Step 4 - Validation & Reporting**:
   - Verify each `storeBriefEntry` call returned a valid Brief Entry ID (e.g. `#344`, `#345`, `#346`) and `saveMemory` returned a persisted Memory ID.
   - Report results with a summary table (Target Blog, Feed Endpoint, New Posts count, Latest Cursor, Brief Entry IDs), concise summaries of new articles, and a brief note explaining that direct RSS/Atom polling was used because `watchBlog` was unregistered.

---

## 3. Tool & Command Reference

- **`watchBlog`**: Attempted primary tool; if it returns `Tool not registered in ToolRegistry`, abort further calls in the current run and trigger this fallback.
- **`getCurrentDateTime`**: Establishes the current local/UTC timestamp for recency filtering and report headers.
- **`listMemories` / `searchMemory`**: Queries `blog_watcher_state` to recover last-seen post IDs/GUIDs/slugs per blog.
- **`getBriefEntries`**: Retrieves previously saved briefing entries (`category: "news"`) to prevent duplicate ingestion when memory state is absent or stale.
- **`getSkillInstructions`**: Loads reference conventions from `blogwatcher` or `brief` when verifying key formats or briefing schemas.
- **`executeSessionCommand`**: Performs direct HTTP retrieval and XML parsing of RSS/Atom feeds and article pages. Example cross-format Python pattern:
  ```python
  python -c "
  import urllib.request, xml.etree.ElementTree as ET
  feeds = {
      'baeldung': 'https://www.baeldung.com/feed',
      'spring': 'https://spring.io/blog.atom',
      'infoq': 'https://feed.infoq.com/news',
  }
  for name, url in feeds.items():
      req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
      data = urllib.request.urlopen(req, timeout=20).read()
      root = ET.fromstring(data)
      print('=== ' + name + ' ===')
      items = root.findall('.//item')[:5]
      if items:
          for it in items:
              print(it.findtext('pubDate'), '|', it.findtext('guid'), '|', it.findtext('title'), '|', it.findtext('link'))
      else:
          ns = {'a': 'http://www.w3.org/2005/Atom'}
          for en in root.findall('.//a:entry', ns)[:5]:
              link_el = en.find('a:link', ns)
              href = link_el.attrib.get('href', '') if link_el is not None else ''
              print(en.findtext('a:updated', '', ns), '|', en.findtext('a:id', '', ns), '|', en.findtext('a:title', '', ns), '|', href)
  "
  ```
- **`storeBriefEntry`**: Persists each newly discovered post to Executive Briefing Storage (`category: "news"`, deterministic `blog_<source>_<slug_or_id>` key).
- **`saveMemory`**: Writes the updated consolidated `blog_watcher_state` JSON/summary cursor record for all checked feeds.

---

## 4. Edge Cases & Guardrails

- **Do not retry unregistered tools blindly**: Once `watchBlog` fails with `Tool not registered in ToolRegistry`, immediately switch to RSS/Atom fallback instead of repeating identical failing calls for every URL.
- **Cold-start flood prevention**: When `listMemories` returns `count: 0` for `blog_watcher_state`, cross-check `getBriefEntries` and constrain initial ingestion to genuinely recent items (e.g., within the last 24–72 hours relative to `getCurrentDateTime`) rather than storing the entire RSS archive.
- **RSS vs. Atom & XML quirks**: Handle both RSS 2.0 (`<item>`, `<guid>`, `<pubDate>`) and Atom 1.0 (`<entry>`, `<id>`, `<updated>`, `<link href="..."/>`), XML namespaces, and occasional malformed characters by catching parse errors per feed.
- **Per-feed fault isolation**: Set explicit HTTP timeouts (e.g., 15–20s), send a standard `User-Agent` header, and isolate exceptions per feed so a temporary outage or HTTP 403 on one blog never prevents processing the remaining targets.
- **Cursor update ordering**: Always store new articles with `storeBriefEntry` **before** calling `saveMemory` to advance `blog_watcher_state`; if saving an article fails, do not advance that feed's cursor past the failed item.
