---
name: spring-article-live-verification
description: Empirically fact-checks Java, Spring Boot, Gradle, gRPC, and Spring Integration technical articles by compiling code listings in an isolated Gradle sandbox, running live JUnit integration tests, inspecting resolved dependency bytecode with javap, and validating Maven Central and WordPress blog metadata before advancing Kanban editorial cards.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: SpringArticleLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# Spring & Java Technical Article Live Verification

Static review of technical Java and Spring articles routinely misses Gradle plugin collisions, silent runtime hangs, resource leaks, and subtle API changes in bleeding-edge releases (such as Spring Boot 4.x, Spring Integration 7.x, Spring gRPC 1.x, and JDK 24/25). This skill codifies an execution-backed fact-checking workflow that extracts article code listings into a temporary Gradle harness, runs live Protobuf/Java builds and JUnit integration tests, inspects dependency JARs via `javap`, and verifies blog publishing metadata before moving a Kanban card to Draft or Issues.

---

## 1. Trigger Conditions & Problem Signatures

- A Kanban task or user request asks to fact-check, audit, or verify a technical Java/Spring article before publishing or moving it between editorial columns (e.g., `Fact Check` -> `Draft` or `Issues`).
- An article contains `build.gradle.kts` / `pom.xml` snippets, `.proto` contracts, `application.yml` configuration properties, Spring Boot auto-configuration claims, `IntegrationFlow` / gRPC gateways, virtual-thread claims, or JEP release attributions.
- Symptoms caught specifically by this workflow rather than text-only review:
  - Gradle plugin failures such as `InvalidUserDataException: Cannot add a PluginOptions with name 'grpc' as a PluginOptions with that name already exists` or `Could not find com.google.protobuf:protoc:`.
  - Reactive/EIP gateway calls silently hanging until `DEADLINE_EXCEEDED` when a `.filter(...)` drops messages without completing the reply channel.
  - Silent configuration overrides (e.g., `.methodName(...)` overwriting a header enricher, or `.requestTimeout(...)` used where `.replyTimeout(...)` is required).
  - Unclosed iterators or missing cancellation guards in streaming callbacks (e.g., `ServerCallStreamObserver`).
- **Configuration Properties (`nadia.prop.*`)**: Any settings, API keys, or credentials required by this skill or its tools (for example, WordPress REST API base URL or credentials if authenticated draft checks are needed) MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.wordpress.baseUrl`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Diagnosis & Context Verification**:
   - Locate the target article markdown file and identify all verifiable claims: Maven/Gradle coordinates, plugin versions, `.proto` definitions, Java listings, YAML properties, architectural/internal mechanics claims, JEP/JDK release attributions, prose word-count targets, categories, tags, slug, and internal blog links.
   - Verify local toolchain versions (JDK, Gradle) via `executeSessionCommand` so the sandbox matches the article's target runtime (e.g., JDK 25, Gradle 9.x).
   - Check live external metadata: query Maven Central for exact artifact/plugin availability and verify target WordPress categories, tags, and referenced internal post URLs return `HTTP 200`.

2. **Step 2 - Tool & Command Execution**:
   - **Scaffold an Isolated Verification Harness**: Create a temporary directory (outside the article directory) containing the article's exact `build.gradle.kts`, `settings.gradle.kts`, `src/main/proto/*.proto`, `src/main/java/...` listings, and `src/main/resources/application.yml`.
   - **Run Codegen & Compilation**: Execute `./gradlew :generateProto :compileJava` (or `gradle :generateProto :compileJava`) to catch plugin incompatibilities, missing artifact alignment, or broken imports/signatures.
   - **Run Live JUnit Integration Tests**: Write targeted JUnit tests (`src/test/java/...`) exercising:
     - YAML property binding against the real Spring Boot `@ConfigurationProperties` classes.
     - Live server/client execution (e.g., Netty gRPC server + Spring Integration `IntegrationFlow`).
     - Stubbed external brokers where needed (for example, stubbing `KafkaTemplate.getProducerFactory()` so wire-tap/outbound flows run cleanly without an external broker).
     - Negative and edge-case paths (e.g., sending filtered-out payloads such as `amountCents <= 0` with a short deadline to detect `DEADLINE_EXCEEDED` hangs, testing stream cancellation and normal completion for iterator leaks).
   - **Inspect Resolved Dependency Bytecode (`javap`)**: For any claim about framework internals (auto-configuration conditions, interceptor `@Order` precedence, plugin actions, streaming `Sinks.many()` vs. `Mono` dispatch, timeout semantics, or virtual-thread executors), locate the resolved JAR in the Gradle cache and inspect the class signatures and bytecode directly with `javap -p` / `javap -c`.
   - **Verify Prose & Publishing Metadata**: Count prose words (both including and excluding markdown headings, excluding code fences) against the brief's target range, and verify WordPress frontmatter categories, tags, slug, and internal links.

3. **Step 3 - Validation**:
   - Re-run `./gradlew test` after diagnosing any failure to confirm both the failure reproduction and the proposed fix work end-to-end.
   - Produce a structured fact-check audit report saved alongside the article, categorizing findings by severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) with exact line-number citations, root causes observed from build/runtime/bytecode evidence, and concrete fixes, alongside a verified-clean summary (`verified / total` claims).
   - Apply the Kanban stage directive:
     - If all claims verify cleanly, move the card to the **Draft** column.
     - If any issues are flagged, move the card to the **Issues** column, mark it approved as directed, and note that fixes must be synced to both the local markdown file and any paired WordPress draft.
   - Clean up temporary verification directories after capturing all evidence.

---

## 3. Tool & Command Reference

Use `executeSessionCommand` with the following reproducible command patterns:

- **Toolchain & Build Verification**:
  ```bash
  java -version
  gradle --version
  gradle --project-dir /tmp/article-verify clean generateProto compileJava test --info
  ```
- **Bytecode Inspection of Resolved Gradle JARs**:
  ```bash
  # Find a resolved framework JAR in the local Gradle cache
  find ~/.gradle/caches/modules-2/files-2.1 -name "spring-grpc-core-*.jar" -o -name "spring-integration-grpc-*.jar" -o -name "spring-boot-gradle-plugin-*.jar"

  # Inspect class signatures, annotations, and method bytecode
  javap -cp /path/to/dependency.jar -p -c fully.qualified.ClassName
  ```
- **External Link & Maven Central Verification**:
  ```bash
  # Verify internal blog post URL resolves cleanly
  curl -s -o /dev/null -w "%{http_code}\n" "https://example.com/?p=3961"

  # Verify Maven Central artifact metadata
  curl -s "https://repo1.maven.org/maven2/org/springframework/grpc/spring-grpc-core/maven-metadata.xml"
  ```
- **Prose Word Count (Excluding Fenced Code Blocks)**:
  - Strip YAML frontmatter and triple-backtick code fences before counting words, reporting both heading-inclusive and heading-exclusive totals to compare against editorial word-count ranges.

---

## 4. Edge Cases & Guardrails

- **Spring Boot 4.2.0+ Protobuf Plugin Alignment**: Spring Boot `4.2.0`'s `ProtobufPluginAction` automatically attaches the `grpc` plugin option (`@generated=omit`) to all `generateProtoTasks` and requires `com.google.protobuf` `0.9.6`+ for versionless `protoc` alignment. Manually calling `task.plugins { create("grpc") }` inside `generateProtoTasks` throws `InvalidUserDataException`. Only declare `protobuf { plugins { create("grpc") } }`.
- **Silent Hangs in Request-Reply Integration Flows**: Always test rejected/filtered inputs against `GrpcInboundGateway` (and similar request-reply gateways) with an explicit short deadline. A `.filter(...)` without `.discardFlow(...)` or `throwExceptionOnRejection(true)` silently drops the message and leaves `MonoReplyChannel` waiting until `DEADLINE_EXCEEDED`.
- **Timeout & Header Override Traps**: Verify via `javap` or tests whether a builder method sets send-timeout (`.requestTimeout(...)`) vs. reply-timeout (`.replyTimeout(...)`), and whether a static `.methodName(...)` overrides dynamic `GrpcHeaders.SERVICE_METHOD` header enrichers via `LiteralExpression`.
- **Streaming Lifecycle Leaks**: When auditing `ServerCallStreamObserver` or reactive stream handlers, verify that resources (iterators, cursors) are closed on *both* cancellation (`setOnCancelHandler`) and normal completion (`setOnCloseHandler` or before `onCompleted()`), and that `setOnReadyHandler` checks `!observer.isCancelled()` and guards terminal signals with an `AtomicBoolean`.
- **JEP & Version Attribution Accuracy**: Never trust prose statements attributing a JEP to an LTS release without verifying the official OpenJDK JEP page (for example, JEP 491 was delivered in JDK 24 and included in Java 25 LTS, not introduced in Java 25).
- **Isolation & Synchronization**: Run all Gradle builds in a scratch directory so temporary files never pollute the article workspace. When issues are flagged on an article with an existing WordPress draft, explicitly note in the audit report that revisions must be applied to both the local markdown source and the WordPress draft.
