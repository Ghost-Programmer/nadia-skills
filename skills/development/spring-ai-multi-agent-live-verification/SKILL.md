---
name: spring-ai-multi-agent-live-verification
description: Live Gradle/JUnit 5 runtime and bytecode verification workflow for Spring AI multi-agent communication tutorials and codebases covering @Tool-wrapped ChatClient specialists, Advisor cycle guards, ToolExecutionExceptionProcessor rethrow behavior, ReplyingKafkaTemplate correlation ID wire headers, and @Async virtual-thread fan-out. Trigger when fact-checking or auditing Spring AI agent-to-agent code samples to catch silent runtime failures that pass compilation and static review.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: SpringAiMultiAgentLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# Spring AI Multi-Agent Live Verification

Static review and compilation alone miss critical runtime defects in Spring AI multi-agent architectures—including static `ChatClient.builder(chatModel)` bypassing Spring Boot auto-configuration, `DefaultToolExecutionExceptionProcessor` silently swallowing cycle-guard exceptions into retry loops, `ReplyingKafkaTemplate` corrupting UTF-8 correlation ID headers with appended binary UUIDs, and `@Async` listeners executing synchronously without `@EnableAsync`. This skill codifies a deterministic, offline-capable Gradle and JUnit 5 live verification workflow to expose these defects and validate proposed fixes before publishing or approving technical articles.

---

## 1. Trigger Conditions & Problem Signatures

Activate this skill when auditing or fact-checking technical articles, blueprints, or repositories that combine Spring AI with multi-agent delegation, Spring Messaging, or cross-service agent handoffs, especially when any of the following signatures appear:

- **Static `ChatClient.builder(chatModel)` factory usage** inside `@Bean` definitions instead of injecting Spring Boot's prototype-scoped `ChatClient.Builder` (risks silently passing `ObservationRegistry.NOOP`, `toolCallingAdvisorBuilder = null`, and bypassing `spring.ai.tools.limits.*` and `ToolExecutionExceptionProcessor`).
- **Custom cycle-guard or budget-guard exceptions** thrown from an `Advisor` or `@Tool`-wrapped specialist agent without configuring `DefaultToolExecutionExceptionProcessor` `rethrowExceptions` (risks infinite/budget-exhausting LLM tool-error retry loops under default `alwaysThrow = false`).
- **Manual `KafkaHeaders.CORRELATION_ID` UTF-8 headers with `ReplyingKafkaTemplate`** and `@KafkaListener` workers decoding `lastHeader` as UTF-8 (risks header corruption because `ReplyingKafkaTemplate` defaults to `binaryCorrelation = true` and appends a 16-byte binary UUID header).
- **`@Async` agent event listeners or virtual-thread fan-out executors** declared without verifying `@EnableAsync` on the `@Configuration` class.
- **Spring AI + OpenAI reasoning models (`gpt-5`, `gpt-5-mini`)** passing custom `.temperature(...)` options, **A2A `AgentCard`** DTOs using legacy v0.3 `url` instead of v1.0 `supportedInterfaces`, or **Gradle 9+ Kotlin DSL** snippets omitting `repositories { mavenCentral() }` or `tasks.withType<Test> { useJUnitPlatform() }`.
- **Configuration Properties (`nadia.prop.*`)**: This live verification workflow runs offline using stubbed `ChatModel` implementations, in-memory Spring contexts, and loopback HTTP servers, so no external API keys are required. If optional live-endpoint or CMS sync checks are added, any credentials MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.<service>.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Diagnosis & Context Verification**
   - Extract all code blocks, `build.gradle.kts` / `pom.xml` dependency declarations, and `application.yml` configuration snippets from the target article or repository.
   - Verify build-file completeness before running tests: confirm `repositories { mavenCentral() }` is declared and, for Gradle 8/9+ Kotlin DSL with JUnit 5, confirm `tasks.withType<Test> { useJUnitPlatform() }` is present (declaring `junit-platform-launcher` alone fails test discovery).
   - Check version alignment across Spring Boot, Spring AI, Spring Kafka, and any external protocol specs (e.g., A2A v1.0) claimed in the prose.

2. **Step 2 - Build an Isolated Gradle Verification Harness**
   - Create a temporary scratch Gradle project matching the exact Spring Boot, Spring AI, and Spring Kafka versions cited in the article.
   - Copy the article's classes (`@Configuration`, `@Tool` specialist beans, `Advisor` cycle/budget guards, Kafka request/reply producer and worker, A2A bridge DTOs, and `application.yml`) verbatim into the harness.
   - Inspect compiled Spring AI / Spring Kafka dependency bytecode with `javap` where behavior depends on framework defaults (`ChatClient.builder(ChatModel)`, `DefaultToolExecutionExceptionProcessor`, `OpenAiChatModel.createRequest`, `ReplyingKafkaTemplate`).

3. **Step 3 - Execute Targeted JUnit 5 Live Runtime Probes**
   - **Auto-Configuration & Cycle-Guard Probe**: Wire a deterministic mock/stub `ChatModel` that triggers an indirect delegation cycle (`Coordinator -> Specialist -> Coordinator`). Count total `ChatModel.call(...)` invocations and verify whether `ChatClient.builder(chatModel)` drops `ObservationRegistry` / `ToolExecutionExceptionProcessor` and whether `DefaultToolExecutionExceptionProcessor` (`alwaysThrow = false`) swallows the cycle-guard exception into a tool-error string, causing extra LLM turns until budget exhaustion.
   - **OpenAI Request Serialization Probe**: Construct `OpenAiChatModel` with the article's `OpenAiChatOptions` (e.g., `gpt-5` / `gpt-5-mini` with custom `temperature`) and invoke `createRequest(...)` (or capture outbound request JSON) to verify whether non-default `temperature` is forwarded verbatim without stripping.
   - **`ReplyingKafkaTemplate` Wire Header Probe**: Instantiate `ReplyingKafkaTemplate` with default settings (`binaryCorrelation = true`), intercept the produced `ProducerRecord` headers when the article manually attaches a UTF-8 `KafkaHeaders.CORRELATION_ID`, and assert what `record.headers().lastHeader(KafkaHeaders.CORRELATION_ID).value()` produces when decoded as UTF-8 in the worker.
   - **`@Async` & Virtual-Thread Execution Probe**: Boot an `AnnotationConfigApplicationContext` with the article's `@Configuration` class(es) and invoke the `@Async`-annotated listener/method; assert whether `Thread.currentThread().getName()` matches the caller thread (proving `@EnableAsync` is missing) or runs on the configured executor/virtual thread.
   - **A2A v1.0 Loopback & `@ConfigurationProperties` Binding Probe**: Serve a conformant A2A v1.0 `AgentCard` payload (`supportedInterfaces` instead of legacy v0.3 `url`) over a local loopback HTTP server, deserialize it through the article's client/bridge DTO, and assert non-null endpoint resolution. Bind `application.yml` via `Binder` / `@ConfigurationProperties` to verify all keys map cleanly.

4. **Step 4 - Live-Verify Proposed Fixes Before Reporting**
   - Write a dedicated fix-verification test class (`VerifyProposedFixesTest`) applying each recommended remediation:
     - Inject Spring Boot's `@Scope("prototype")` `ChatClient.Builder` bean into each specialist `@Bean` method rather than calling static `ChatClient.builder(chatModel)`.
     - Register `DefaultToolExecutionExceptionProcessor.builder().rethrowExceptions(List.of(DelegationGuardException.class)).build()` and assert immediate cycle-guard abort with **zero** extra LLM retry calls.
     - Remove manual `KafkaHeaders.CORRELATION_ID` header attachment on `ReplyingKafkaTemplate` requests and read the domain `correlationId` from the typed request payload in the `@KafkaListener` worker.
     - Add `@EnableAsync` to the configuration class and verify off-caller-thread execution.
     - Remove custom `.temperature(...)` on OpenAI GPT-5 reasoning models (use `.reasoningEffort(...)` or switch to non-reasoning models such as `gpt-4.1-mini` / `gpt-4.1`), and migrate `AgentCard` to `List<AgentInterface> supportedInterfaces`.
   - Re-run Gradle `:test` to confirm 100% pass rate on the remediated code.

5. **Step 5 - Validation & Audit Reporting**
   - Classify each finding by severity (`HIGH` for broken runtime execution, swallowed cycle guards, API HTTP 400s, or wire corruption; `MEDIUM` for silent synchronous `@Async` fallback or schema mismatch; `LOW` for build-script omissions) with exact line references and observed JUnit output.
   - Verify parity between local Markdown drafts and published/CMS drafts (e.g., code-block counts, formatting, metadata) before updating workflow state or flagging issues for revision.

---

## 3. Tool & Command Reference

Use `executeSessionCommand` to compile, inspect framework bytecode, and run JUnit 5 verification suites in an isolated scratch workspace:

- **Run full live audit JUnit suite with stack traces and test output:**
  ```bash
  ./gradlew test --tests "*ArticleLiveAuditTest" --info --stacktrace
  ```
- **Run deep-dive runtime capture and proposed-fix verification suites:**
  ```bash
  ./gradlew test --tests "*DeepDiveLiveVerificationTest" --tests "*VerifyProposedFixesTest" --info
  ```
- **Inspect Spring AI / Spring Kafka default behavior directly in resolved JAR bytecode:**
  ```bash
  javap -c -p -cp "$(./gradlew -q printRuntimeClasspath)" \
    org.springframework.ai.chat.client.ChatClient \
    org.springframework.ai.tool.execution.DefaultToolExecutionExceptionProcessor \
    org.springframework.kafka.requestreply.ReplyingKafkaTemplate
  ```
- **Minimal Gradle 9+ Kotlin DSL test configuration check:**
  ```kotlin
  repositories {
      mavenCentral()
  }

  tasks.withType<Test> {
      useJUnitPlatform()
  }
  ```
- **Verified `ToolExecutionExceptionProcessor` cycle-guard abort bean pattern:**
  ```java
  @Bean
  ToolExecutionExceptionProcessor toolExecutionExceptionProcessor() {
      return DefaultToolExecutionExceptionProcessor.builder()
          .rethrowExceptions(List.of(DelegationContext.DelegationGuardException.class))
          .build();
  }
  ```

---

## 4. Edge Cases & Guardrails

- **Do not rely on compilation alone**: All five high/medium runtime bugs in this pattern (`ChatClient.builder(chatModel)`, swallowed `DelegationGuardException`, `ReplyingKafkaTemplate` binary correlation header collision, missing `@EnableAsync`, and A2A v0.3 `url` deserializing as `null`) compile cleanly without warnings. Always execute runtime JUnit probes.
- **Avoid double-testing non-Spring concerns from scratch**: Coordinate with dedicated skills when applicable—use `openai-api-article-live-verification` for exhaustive OpenAI parameter rules, `a2a-protocol-article-live-verification` for full A2A schema validation, and `spring-article-live-verification` for baseline Spring Boot audits.
- **Keep verification deterministic and offline**: Stub `ChatModel` responses and Kafka `ProducerFactory` / loopback HTTP endpoints in JUnit tests so cycle counts, header bytes, and thread transitions are 100% reproducible without external network flakiness or paid LLM API calls.
- **Check `ChatClient.Builder` prototype scope**: Injecting a single shared `ChatClient.Builder` instance across multiple `@Bean` methods without prototype scoping (or cloning via `.mutate()`) can leak system prompts, default advisors, or tools between specialist agents; verify each specialist receives an isolated builder instance.
- **Verify both source-of-truth copies**: When auditing blog or documentation drafts that mirror a CMS (such as WordPress), confirm fixes or issue reports reference exact line numbers in the local Markdown and note required synchronization with the CMS draft.
