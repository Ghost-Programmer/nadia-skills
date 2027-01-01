---
name: acp-harness-sandbox-live-verification
description: Fact-check technical articles and specifications covering Agent Harness internals, Agent Client Protocol (ACP) JSON-RPC 2.0 wire schemas, Linux/Firecracker sandbox isolation, Spring AI 2.1 session compaction, and KV-cache prefix-caching math against live upstream specs, Maven BOMs, and compiled JAR bytecode. Trigger when auditing coding-agent harness, ACP protocol, container/microVM sandboxing, or Spring Boot 4.2 / Spring AI 2.1 internals drafts.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: research
  display-name: AcpHarnessSandboxLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# ACP, Agent Harness, and Sandbox Isolation Live Verification

A reproducible multi-step fact-checking workflow for auditing deep systems and protocol articles covering coding-agent harnesses, Agent Client Protocol (ACP) JSON-RPC 2.0 framing, OS/microVM containment (Linux namespaces, seccomp-bpf, Firecracker), KV-cache context-window engineering, and Spring AI 2.1 / Spring Boot 4.2 session compaction. Instead of relying on memory or prose summaries, every wire schema, syscall count, VMM overhead figure, Java SDK type, BOM version, and cost/capacity formula is verified directly against upstream source files, JAR bytecode (`javap`), and executable Python calculations.

---

## 1. Trigger Conditions & Problem Signatures

- Fact-checking technical drafts or specifications that combine **Agent Client Protocol (ACP)** JSON-RPC 2.0 wire schemas, **container/microVM sandboxing** (`runc`, seccomp-bpf, gVisor, Firecracker), **context-window / KV-cache compaction math**, and **Spring AI 2.1 / Spring Boot 4.2 / Java 25** harness implementations.
- Common high-signal defect patterns caught by this workflow:
  - Canonical ACP JSON Schemas falsely rejecting valid frames (`content` typed strictly as `object` instead of allowing `ToolCallContent[]`, strict `additionalProperties: false` blocking ACP's standard `_meta` extension field, or missing `availableCommands` on `available_commands_update`).
  - Flattened vs. wrapped `session/request_permission` cancellation payloads (`{"outcome":"cancelled"}` vs. spec-compliant `{"outcome":{"outcome":"cancelled"}}`) or conflating `optionId` with `PermissionOptionKind` (`kind`).
  - Misattributed LLM KV-cache algorithms (e.g., attributing **RadixAttention** to vLLM instead of **SGLang**, whereas vLLM implements **Automatic Prefix Caching (APC)** over PagedAttention block hashing).
  - Inflated `runc` host-kernel syscall counts (e.g., claiming `~500` syscalls when Linux `x86_64` defines fewer than `400` total `common`/`64` syscalls).
  - Conflating Firecracker's VMM memory overhead (`<= 5 MiB`) with full guest RAM (`128 MiB`) or host runtime/page-cache margin.
  - Stale BOM dependency versions under Spring Boot 4.2 (e.g., citing `JUnit 5` when `spring-boot-dependencies-4.2.0.pom` manages `junit-jupiter:6.1.3` / JUnit 6).
  - Cross-part series contradictions with companion drafts (e.g., SQLite `PRAGMA synchronous=FULL` vs. `PRAGMA synchronous=NORMAL` established in an earlier series part).
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.wordpress.baseUrl` or `nadia.prop.maven.repoDir`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Inventory Claims, Editorial Constraints & Companion Series Drafts**:
   - Read the target draft and extract every verifiable claim into discrete buckets: (a) ACP wire schemas and JSON-RPC examples, (b) Linux/Firecracker containment numbers, (c) KV-cache/inference engine attributions, (d) Spring AI 2.1 / Spring Boot 4.2 / Java 25 APIs and BOM versions, (e) mathematical formulas/tables, and (f) references to earlier series articles.
   - Check prose word count, absence of leading emojis/chat sign-offs, and cross-reference any claimed settings from earlier parts (such as SQLite `PRAGMA` statements, schema names, or config keys) directly against the sibling Markdown drafts in `session/brain/`.

2. **Step 2 - Verify ACP Wire Schemas Against Compiled ACP Java SDK Bytecode**:
   - Locate or fetch the target ACP Java SDK JAR (e.g., `acp-core-0.83.0.jar`) in the local Maven/Gradle cache or Maven Central, then inspect schema classes with `javap -p -v` or `javap -p`.
   - Validate every field type and JSON annotation (`@JsonProperty`) in the article's JSON Schemas and wire examples against `AcpSchema` inner classes:
     - Confirm whether `SessionUpdate` variants use `ContentBlock` (object, e.g., `*_chunk`) vs. `List<ToolCallContent>` (JSON array, e.g., `tool_call`, `tool_call_update`) and include `availableCommands` for `available_commands_update`.
     - Check whether strict objects (`"additionalProperties": false`) omit ACP's optional `"_meta"` (`@JsonProperty("_meta")`) extension property.
     - Verify `AcpSchema$RequestPermissionResponse` nesting: cancelled outcomes wrap inside `result.outcome` as `{"outcome":{"outcome":"cancelled"}}`, and `PermissionOption` separates arbitrary `optionId` strings from `PermissionOptionKind` (`kind`) enum/open-value records.
     - Verify all ACP open value records (e.g., `StopReason`, `ToolCallStatus`, `PermissionOptionKind`, `PlanEntryStatus`, `PlanEntryPriority`, `Role`).

3. **Step 3 - Verify OS/Container Syscall & MicroVM Overhead Claims Against Upstream Sources**:
   - **Linux / `runc` seccomp-bpf syscall count**: Download upstream `arch/x86/entry/syscalls/syscall_64.tbl` from `torvalds/linux` and `seccomp/default.json` from `moby/profiles`, then run a Python intersection script to compute:
     - Total `common`/`64` `x86_64` syscalls defined in `syscall_64.tbl` (and highest syscall number).
     - Exact count of unconditionally allowed `x86_64` syscalls vs. total allowed including conditional rules in Docker/Moby's default seccomp profile.
   - **Firecracker VMM overhead**: Fetch `firecracker-microvm/firecracker/main/SPECIFICATION.md` and verify the documented VMM memory overhead (`<= 5 MiB` per microVM on a `1 vCPU, 128 MiB RAM` reference guest). Flag any prose that conflates VMM/jailer overhead with guest kernel/RAM or host page-cache margin.

4. **Step 4 - Verify Spring Boot 4.2 BOM, Spring AI 2.1 Compaction Bytecode & LLM Engine Attributions**:
   - Fetch or read `spring-boot-dependencies-<version>.pom` (e.g., `4.2.0`) and confirm managed versions for Spring Framework (`7.1.x`), Jackson (`3.1.x`), and JUnit (`junit-jupiter:6.1.x` = JUnit 6, flagging any stale `JUnit 5` mentions).
   - Run `javap -p` against Spring AI `2.1.x` session/compaction JARs to confirm exact class names, method signatures, and string constants (`WindowCompactionStrategy.snapToTurnStart`, `CompactionWindow`, `ChatModelSummarizer`, `CompactionBoundary`, `SessionRecallTools`, `JdbcSessionRepository`, `PostgresJdbcSessionRepositoryDialect`, `SessionTurnAdvisor.UNANSWERED_TOOL_RESULT`, `ReasoningPart`, `OpaquePayload`, `ToolCallPart`, `ToolResultPart`).
   - Verify inference-engine KV-cache mechanism attributions against official project documentation: **vLLM** -> **Automatic Prefix Caching (APC)** over PagedAttention; **SGLang** -> **RadixAttention**.

5. **Step 5 - Recompute Quantitative Models & Verify Publication Metadata**:
   - Execute a Python verification script for every mathematical formula, capacity calculation (e.g., `U_max`, `1 GiB = 1073741824` bytes, `N_sandboxes = floor(...)`), UTF-8 boundary math (continuation bytes `0x80..0xBF`, byte budgets), and turn-by-turn KV-cache hysteresis compaction cost model (billed tokens, percentage reduction, speedup/cost multiplier, break-even turn `k`).
   - Verify published companion URLs (`HTTP 200`), WordPress category IDs, and tag slugs via the public WordPress REST API (`/wp-json/wp/v2/categories`, `/wp-json/wp/v2/tags`) even when an authenticated WordPress MCP server is not mounted (explicitly noting that private draft HTML parity could not be fetched without the authenticated MCP).

6. **Step 6 - Classify Findings, Write Audit Report & Route Workflow State**:
   - Assign severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) to every failed claim with exact file line numbers, upstream evidence, and concrete drop-in fixes.
   - Save a structured Markdown audit report, then advance or route the tracking task according to verdict (move to Draft if zero issues; move to Issues and mark approved for revision if any discrepancies remain).

---

## 3. Tool & Command Reference

All commands run via `executeSessionCommand` (adjust shell quoting for PowerShell vs. POSIX as needed).

- **Inspect ACP & Spring AI JAR Bytecode**:
  ```bash
  javap -cp /path/to/acp-core-0.83.0.jar -p \
    com.agentclientprotocol.sdk.spec.AcpSchema\$RequestPermissionResponse \
    com.agentclientprotocol.sdk.spec.AcpSchema\$SessionNotification \
    com.agentclientprotocol.sdk.spec.AcpSchema\$ToolCall
  ```
  ```bash
  javap -cp /path/to/spring-ai-client-chat-2.1.0.jar -p -constants \
    org.springframework.ai.chat.client.advisor.SessionTurnAdvisor \
    org.springframework.ai.chat.session.WindowCompactionStrategy
  ```

- **Compute Exact `runc` / Moby Seccomp Allowed `x86_64` Syscall Counts**:
  ```bash
  python3 -c "
  import json, urllib.request
  tbl = urllib.request.urlopen('https://raw.githubusercontent.com/torvalds/linux/master/arch/x86/entry/syscalls/syscall_64.tbl').read().decode()
  x64 = {}
  for line in tbl.splitlines():
      if not line or line.startswith('#'): continue
      parts = line.split()
      if len(parts) >= 3 and parts[1] in ('common', '64'):
          x64[parts[2]] = int(parts[0])
  prof = json.loads(urllib.request.urlopen('https://raw.githubusercontent.com/moby/profiles/main/seccomp/default.json').read().decode())
  uncond, all_allow = set(), set()
  for rule in prof['syscalls']:
      if rule.get('action') == 'SCMP_ACT_ALLOW':
          names = set(rule.get('names', [])) & set(x64)
          all_allow |= names
          if not rule.get('includes') and not rule.get('args'):
              uncond |= names
  print(f'total_x64={len(x64)} max_nr={max(x64.values())} uncond_allow={len(uncond)} total_allow={len(all_allow)}')
  "
  ```

- **Check Firecracker Official VMM Memory Overhead Specification**:
  ```bash
  curl -fsSL https://raw.githubusercontent.com/firecracker-microvm/firecracker/main/SPECIFICATION.md | grep -niE "memory|MiB|overhead|128"
  ```

- **Check Spring Boot 4.2 Managed BOM Versions (JUnit, Jackson, Spring Framework)**:
  ```bash
  curl -fsSL https://repo1.maven.org/maven2/org/springframework/boot/spring-boot-dependencies/4.2.0/spring-boot-dependencies-4.2.0.pom \
    | grep -E "<(junit-jupiter|jackson-bom|spring-framework)\.version>"
  ```

- **Verify Public WordPress Taxonomies & Companion Links (Fallback When WP MCP Is Unmounted)**:
  ```bash
  curl -fsSL "https://<blog-host>/wordpress/wp-json/wp/v2/categories?include=495,363,443,441&_fields=id,name,slug"
  curl -fsSL -o /dev/null -w "%{http_code}\n" "https://<blog-host>/wordpress/<companion-slug>/"
  ```

---

## 4. Edge Cases & Guardrails

- **Polymorphic Wire Fields vs. Strict JSON Schema**: Never approve `"additionalProperties": false` on ACP JSON Schemas unless optional `"_meta": { "type": ["object", "null"] }` is explicitly declared; ACP permits `_meta` extensibility across params, results, and nested option objects.
- **Internal Consistency Is Not Enough**: Always verify wire examples against *both* the article's own canonical JSON Schema *and* compiled SDK bytecode—articles frequently contradict their own schema in prose summaries or edge-case matrices (e.g., forgetting the outer `outcome` wrapper on cancelled permission responses).
- **Separate VMM Overhead from Total Sandbox Budget**: When an article uses a conservative capacity-planning margin like `128 MiB` (`0.125 GiB`) per microVM, verify the arithmetic separately from the prose label—the capacity formula (`N_sandboxes = floor(...)`) may remain valid once the term is accurately labeled as combined VMM + guest kernel + host runtime/page-cache margin rather than pure Firecracker VMM overhead (`<= 5 MiB`).
- **BOM Inheritance Over Assumption**: Major framework upgrades (such as Spring Boot 4.x) bump foundational test and serialization dependencies (e.g., JUnit 6, Jackson 3). Always inspect the exact published `-dependencies` POM rather than assuming prior major-version defaults.
- **Unmounted Authenticated CMS MCP**: If the WordPress/CMS MCP server is unavailable in the current session, verify all public endpoints (categories, tags, live companion links) via the public REST API and explicitly record in the audit summary that private draft HTML parity could not be inspected—never falsely mark live draft parity as verified.
