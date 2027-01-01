---
name: spring-ai-tool-calling-live-verification
description: Live Gradle, JUnit 5, Micrometer ObservationHandler, configuration-metadata, and javap bytecode verification workflow for Spring AI 2.1+ tool-calling and MCP client articles or codebases. Trigger when auditing @Tool, FunctionToolCallback, ToolContext, returnDirect, ToolExecutionExceptionProcessor, ToolCallingManager confirmation/resume loops, or modern MCP tool filters to catch startup crashes, broken MCP self-healing, and stale observation span claims that pass compilation.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: SpringAiToolCallingLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# Spring AI Tool Calling & Modern MCP Live Verification

Static review and `-Xlint:deprecation` compilation routinely miss fatal runtime defects in Spring AI 2.1+ tool-calling and MCP client implementations—including Spring Boot startup crashes when combining `protocol: modern` MCP connections with legacy `McpToolFilter` beans, blanket `IllegalStateException.class` rethrow policies breaking remote MCP `isError: true` self-healing, outdated Spring AI 1.0 Micrometer span-nesting claims, and `IllegalArgumentException` crashes when resuming paused parallel tool-confirmation batches. This skill codifies an offline-capable, execution-backed Gradle, JUnit 5, `javap`, and `spring-configuration-metadata.json` verification workflow to expose these issues and validate remediations before advancing editorial or engineering sign-off.

---

## 1. Trigger Conditions & Problem Signatures

Activate this skill when auditing, fact-checking, or troubleshooting Spring AI 2.1+ (on Spring Boot 4.x / Java 25) tool-calling articles, reference architectures, or codebases exhibiting any of the following signatures:

- **MCP `protocol: modern` + `McpToolFilter` Startup Crash**: `application.yml` configures an MCP connection with `protocol: modern` alongside an `org.springframework.ai.mcp.McpToolFilter` bean, crashing on boot in `McpToolCallbackAutoConfiguration.checkLegacyFilterAndNameGenerator(...)` with `IllegalStateException: A McpToolFilter bean is defined, but it does not filter the tools of the MCP connections that use the MODERN protocol [...]`.
- **MCP `isError: true` Self-Healing Sabotage**: Custom `DefaultToolExecutionExceptionProcessor` registers blanket `IllegalStateException.class` in `rethrowExceptions(...)` while remote MCP tools are enabled (`SyncMcpToolCallback` and `SyncModernMcpToolCallback` wrap recoverable remote MCP `CallToolResult(isError = true)` responses in `IllegalStateException`).
- **Stale Spring AI 1.0 Observability Span Hierarchy**: Documentation claims `spring.ai.tool` (`execute_tool <toolName>`) spans are nested directly beneath `gen_ai.client.operation` model spans (in Spring AI 2.1+, `ChatModel.call(Prompt)` executes a single turn and closes `gen_ai.client.operation` before tool execution, making `spring.ai.tool` a sibling span under `spring.ai.advisor` / `spring.ai.chat.client` or the caller's outer span).
- **Parallel Multi-Tool Confirmation Resume Failure**: Code catches `ToolCallConfirmationRequiredException` and resumes `DefaultToolCallingManager.executeToolCalls(prompt, response, decisions)` using only `pause.getToolCallIds()`, throwing `IllegalArgumentException: Every tool call of the reply needs a decision; missing: [...]` when a turn mixes confirmation-gated and non-confirmation sibling calls.
- **Schema, `ToolContext`, `returnDirect`, or YAML Drift**: Claims regarding `JsonSchemaGenerator` Draft 2020-12 / JSpecify / Bean Validation output, `ToolContext` omission and mandatory non-empty enforcement, `ToolContextToMcpMetaConverter` key forwarding, `returnDirect` mixed-batch short-circuiting, deprecated `defaultToolCallbacks` / `toolCallbacks` APIs, or `spring.ai.*` YAML keys and defaults.
- **Configuration Properties (`nadia.prop.*`)**: This verification workflow runs offline using stubbed `ChatModel` implementations and in-memory Spring Boot contexts. If optional authenticated CMS/WordPress draft parity checks or remote API checks are performed, any credentials or base URLs MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.wordpress.baseUrl`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Diagnosis & Context Verification**
   - Extract all Gradle/Maven build coordinates, `application.yml` configuration properties, Java `@Tool` / `FunctionToolCallback` / `@Configuration` / manual `ToolCallingManager` listings, and prose claims (schema output, span hierarchy, deprecation notes, word-count/taxonomy targets).
   - Verify the local JDK and Gradle versions match the target stack (e.g., JDK 25 LTS and Gradle 9.x) via `executeSessionCommand`.
   - If auditing a blog article, verify target CMS taxonomy endpoints (categories, tags, companion slugs) and prose structural metrics before or alongside runtime testing.

2. **Step 2 - Scaffold & Compile an Isolated Gradle Harness**
   - Create a temporary scratch Gradle project outside the workspace/article directory using the exact Spring Boot, dependency-management plugin, and Spring AI BOM versions claimed.
   - Copy the article's Java listings and `application.yml` verbatim into `src/main/java` and `src/main/resources`.
   - Compile with `-parameters -Xlint:deprecation` (`gradle compileJava`) to verify parameter-name retention, clean resolution from Maven Central, and zero deprecation warnings.

3. **Step 3 - Verify YAML Properties Against JAR Configuration Metadata**
   - Locate resolved `spring-ai-*` and `spring-boot-*` JARs in the local Gradle cache and inspect `META-INF/spring-configuration-metadata.json` (and `@ConfigurationProperties` classes via `javap`) to confirm every YAML key, default value, and enum constant verbatim (e.g., `spring.ai.tools.limits.*`, `on-limit-exceeded`, `confirmation.enabled`, `observations.include-content`, `mcp.client.streamable-http.connections.*`).

4. **Step 4 - Execute Targeted JUnit 5 Live Runtime Probes**
   - **Probe 1 (Full Spring Boot Context Boot + MCP Filter Check)**: Boot the actual `ApplicationContext` with the verbatim `application.yml` and `@Configuration` classes (supplying a dummy API key and disabling live network calls where needed). Confirm whether `McpToolCallbackAutoConfiguration` throws `IllegalStateException` on `protocol: modern` + `McpToolFilter`; then verify booting cleanly with `org.springframework.ai.mcp.modern.client.McpModernToolFilter`.
   - **Probe 2 (`JsonSchemaGenerator` Exact Output)**: Invoke `JsonSchemaGenerator.generateForType(...)` and `generateForMethodInput(...)` against the article's record/method types; assert Draft 2020-12 output, `"additionalProperties": false`, JSpecify `@NullMarked`/`@Nullable` handling, `ToolContext` exclusion, and absence of Jakarta Bean Validation keywords by default.
   - **Probe 3 (`ToolContext` Guard & `ToolContextToMcpMetaConverter`)**: Invoke `MethodToolCallback` with `null` and empty `ToolContext` (`Map.of()`) to verify `IllegalArgumentException`; exercise `ToolContextToMcpMetaConverter.defaultConverter()` vs. custom allowlisting converters to confirm `"exchange"` exclusion and secret-leak prevention.
   - **Probe 4 (`returnDirect` Single & Mixed Parallel Batches)**: Execute `DefaultToolCallingManager.executeToolCalls(...)` with (a) a single `returnDirect = true` tool call (assert `ToolExecutionResult.FINISH_REASON.equals("returnDirect")` and `returnDirect() == true`) and (b) a mixed parallel batch (`returnDirect = true` + `returnDirect = false`, asserting `returnDirect() == false`).
   - **Probe 5 (`ToolExecutionExceptionProcessor` + MCP `isError: true` Check)**: Exercise recoverable validation errors (`ConstraintViolationException`) vs. fatal errors (`SecurityException`), AND inspect `SyncMcpToolCallback.call(...)` and `SyncModernMcpToolCallback.call(...)` bytecode to verify that `CallToolResult(isError = true)` is wrapped in `IllegalStateException`—flagging blanket `IllegalStateException.class` in `rethrowExceptions(...)`.
   - **Probe 6 (Parallel Multi-Tool Confirmation & Resume)**: Register one `@Tool(requiresConfirmation = true)` and one standard `@Tool`, feed a parallel assistant response requesting both, and assert:
     - Neither tool executes prior to `ToolCallConfirmationRequiredException`.
     - Resuming with only `ToolCallDecisions.of(ToolCallDecision.allow(gatedId))` reproduces `IllegalArgumentException: Every tool call of the reply needs a decision; missing: [...]`.
     - Resuming with decisions covering all keys in `ToolCallDecisions.toolCallKeys(assistantMessage)` succeeds.
   - **Probe 7 (Live Micrometer `ObservationHandler` Span Tree Capture)**: Register a custom `ObservationHandler<Observation.Context>` on an `ObservationRegistry` wired into `ChatClient` + `ToolCallingAdvisor` (with a stubbed `ChatModel` returning a tool call then a final text answer). Record each observation's `name`, `contextualName`, and `parentObservation` to verify the exact live span tree (`spring.ai.tool` as a sibling of `gen_ai.client.operation` under `spring.ai.advisor`).
   - **Probe 8 (Deprecation & Dynamic MCP Provider Reflection/Bytecode Checks)**: Use reflection and `javap` to verify `@Deprecated(forRemoval = true, since = "2.0.0")` on `ChatClient.Builder.defaultToolCallbacks(...)` / `ChatClientRequestSpec.toolCallbacks(...)`, confirm `DefaultChatClientRequestSpec.tools(...)` retains `ToolCallbackProvider` in `toolCallbackProviders`, and confirm `OpenAiChatModel` / `OpenAiResponsesChatModel` do not run internal tool loops.

5. **Step 5 - Validation, Remediation Verification & Cleanup**
   - Re-run the JUnit probes with every recommended fix applied (e.g., `McpModernToolFilter`, narrowed `rethrowExceptions` without blanket `IllegalStateException.class`, full `ToolCallDecisions` coverage on parallel resume) to prove 100% pass rate.
   - Classify each discrepancy by severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) with exact file line citations, observed exception messages / bytecode offsets / span trees, and concrete code diffs.
   - Update workflow/Kanban state per stage directives (noting synchronization requirements for any paired CMS/WordPress draft) and delete the temporary scratch Gradle directory.

---

## 3. Tool & Command Reference

Use `executeSessionCommand` with the following reproducible command patterns:

- **Compile with Parameter Names & Deprecation Checks and Run Live Probes**:
  ```bash
  gradle --project-dir /tmp/spring-ai-tool-verify clean compileJava test --info --stacktrace
  ```
- **Inspect Resolved Spring AI 2.1 JAR Bytecode (`javap`)**:
  ```bash
  # Check modern vs. legacy MCP filter startup guard
  javap -cp /path/to/spring-ai-autoconfigure-mcp-client-common-2.1.0.jar -p -c \
    org.springframework.ai.mcp.client.common.autoconfigure.McpToolCallbackAutoConfiguration

  # Check MCP isError=true IllegalStateException wrapping & modern filter signature
  javap -cp /path/to/spring-ai-mcp-2.1.0.jar -p -c \
    org.springframework.ai.mcp.SyncMcpToolCallback \
    org.springframework.ai.mcp.modern.client.SyncModernMcpToolCallback \
    org.springframework.ai.mcp.modern.client.McpModernToolFilter \
    org.springframework.ai.mcp.modern.client.McpModernConnectionInfo \
    org.springframework.ai.mcp.ToolContextToMcpMetaConverter

  # Check DefaultToolCallingManager decision validation and ToolCallingAdvisor span structure
  javap -cp /path/to/spring-ai-model-2.1.0.jar -p -c \
    org.springframework.ai.model.tool.DefaultToolCallingManager
  javap -cp /path/to/spring-ai-client-chat-2.1.0.jar -p -c \
    org.springframework.ai.chat.client.advisor.ToolCallingAdvisor
  ```
- **Verify `META-INF/spring-configuration-metadata.json` Inside Resolved JARs**:
  ```bash
  jar xf /path/to/spring-ai-autoconfigure-model-tool-2.1.0.jar META-INF/spring-configuration-metadata.json
  ```
- **Verified `McpModernToolFilter` Bean Pattern (Spring AI 2.1 `protocol: modern`)**:
  ```java
  @Bean
  McpModernToolFilter warehouseReadOnlyMcpFilter() {
      return (connectionInfo, tool) -> {
          if ("warehouse".equalsIgnoreCase(connectionInfo.name())) {
              return tool.name().startsWith("inventory_") || tool.name().startsWith("shipment_");
          }
          return true;
      };
  }
  ```
- **Verified `ToolExecutionExceptionProcessor` Pattern (Preserving MCP Self-Healing)**:
  ```java
  DefaultToolExecutionExceptionProcessor delegate = DefaultToolExecutionExceptionProcessor.builder()
      .alwaysThrow(false)
      .rethrowExceptions(List.of(SecurityException.class)) // Do NOT add blanket IllegalStateException.class
      .build();
  ```

---

## 4. Edge Cases & Guardrails

- **Never Trust Compilation Alone for MCP & Tool Calling**: Legacy `McpToolFilter` with `protocol: modern`, blanket `IllegalStateException.class` in `rethrowExceptions`, and partial `ToolCallDecisions` on parallel resume all compile with `0` errors and `0` warnings under `-Xlint:deprecation`. Always boot the real Spring Boot context and run live JUnit probes.
- **Avoid Blanket `IllegalStateException.class` in `rethrowExceptions`**: Whenever local and MCP tools share a `ToolExecutionExceptionProcessor`, blanket `IllegalStateException.class` converts every recoverable remote MCP `CallToolResult(isError = true)` into a fatal crash. Rethrow only specific fatal exception subclasses (e.g., `SecurityException`, `ClientAuthorizationException`, or a dedicated fatal domain/infrastructure exception).
- **Check Both `McpToolFilter` and `McpModernToolFilter` When Mixing Protocols**: Legacy MCP connections use `McpToolFilter` (`connectionInfo.initializeResult().serverInfo().name()`), whereas `protocol: modern` connections require `McpModernToolFilter` (`connectionInfo.name()`). Defining only the legacy filter when any modern connection exists triggers a fail-fast startup crash.
- **Parallel Confirmation Resume Must Cover All Tool Calls**: `ToolCallConfirmationRequiredException.getToolCallIds()` lists only the confirmation-gated tool calls, but `DefaultToolCallingManager` requires a decision entry for every key in `ToolCallDecisions.toolCallKeys(assistantReply)`. Auto-allow non-gated sibling calls alongside operator allow/deny decisions when resuming.
- **Coordinate With Adjacent Verification Skills**: Use `spring-ai-multi-agent-live-verification` for multi-agent Kafka/A2A/`@Async` delegation flows, `mcp-spec-article-live-verification` for raw MCP JSON-RPC wire specification audits, and `spring-article-live-verification` for general Spring Boot/gRPC/Integration builds.
- **Keep Scratch Workspaces Isolated & Synced**: Always execute Gradle builds in a temporary directory and remove it after capturing audit evidence. When flagging issues on a draft mirrored to a CMS (such as WordPress), explicitly require fixes to be synchronized across both the local Markdown file and the CMS draft before re-verification.
