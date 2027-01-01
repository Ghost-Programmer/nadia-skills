---
name: spring-ai-guardrails-live-verification
description: Live-verifies Spring AI 2.1 and Spring Boot 4.2 guardrail, ordered advisor-chain, DecisionModel, streaming PII redaction, and tool-approval articles using isolated Java 25 Gradle builds, JUnit 5 probes, javap bytecode inspection, and spring-configuration-metadata.json scans. Trigger when fact-checking Spring AI guardrail blueprints, SafeGuardAdvisor or DecisionGuardrailAdvisor pipelines, Flux streaming redaction, or dual-starter OpenAI+Ollama configurations.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: SpringAiGuardrailsLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# Spring AI Guardrails Live Verification

This skill codifies a reproducible, evidence-first verification workflow for auditing technical articles and code blueprints targeting **Java 25**, **Spring Boot 4.2**, and **Spring AI 2.1** guardrail architectures. It systematically catches subtle production defects that static reading misses: multi-starter auto-configuration boot crashes, streaming lookahead secret leakage and metadata loss, mixed-batch tool-confirmation crashes, misstated `DecisionDocumentFilter` thresholds, deprecated `ChatModel` option overrides that drop tool callbacks, fail-open refusal branches, and advisor `Ordered` precedence collisions.

---

## 1. Trigger Conditions & Problem Signatures

Activate this skill when auditing or troubleshooting articles, drafts, or architectures featuring any of the following:

- **Spring AI 2.1 Guardrail Pipelines**: Articles combining `SafeGuardAdvisor`, ordered `CallAdvisor`/`StreamAdvisor` chains, `DecisionModel` (`YesNoQuestion`) classifiers, `DecisionDocumentFilter`, `@PreAuthorize`/Bean Validation tool security, or human-in-the-loop tool confirmation (`ToolCallDecisions`).
- **Dual-Model Starter Stacks**: Projects declaring both `spring-ai-starter-model-openai` and `spring-ai-starter-model-ollama` (for primary inference + local guardrail classification) that risk `NoUniqueBeanDefinitionException` in `ChatClientAutoConfiguration.chatClientBuilder`.
- **Streaming Redaction in `Flux<ChatClientResponse>`**: Lookahead-buffer redaction advisors scrubbing secrets (GitHub PATs, OpenAI `sk-proj-...` keys, Luhn PANs) across chunk boundaries while preserving final `finishReason` / usage metadata.
- **Advisor Ordering & Precedence Claims**: Claims about `Ordered` integer precedence or explicit `order` constants near `+200` (where `SessionTurnAdvisor` and `MessageChatMemoryAdvisor` reside).
- **Custom `ChatModel` Wrappers**: Code overriding `getDefaultOptions()` instead of `getOptions()` in Spring AI 2.1.
- **Configuration Properties (`nadia.prop.*`)**: No external API keys are required for local Gradle, JUnit 5, `javap`, and JAR metadata verification. Any optional credentials or blog REST tokens needed for external publication checks MUST be stored in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g. `nadia.prop.<service>.<setting>`) and accessed via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Claim Inventory & Context Verification**
   - Enumerate every verifiable claim in the target manuscript with exact line numbers: Gradle/Maven coordinates, Spring Boot / Spring AI / JDK versions, `application.yml` keys, advisor `order` constants, `DecisionDocumentFilter` thresholds, regex/key-length assumptions, `ToolCallDecisions` resumption flows, `ChatModel` wrapper overrides, JEP numbers (e.g., JEP `506`), and companion/taxonomy URLs.
   - Do not edit the source manuscript during verification.

2. **Step 2 - Isolated Java 25 / Gradle Compilation & Static Metadata Audit**
   - Create an isolated temporary Gradle sandbox targeting **JDK 25**, **Spring Boot 4.2.0**, and **Spring AI 2.1.0**, extracting the article's classes and configuration into compilable sources.
   - Compile with `-parameters -Xlint:deprecation` and require `0` errors and `0` deprecation/removal warnings. Flag any usage of `@Deprecated(forRemoval = true)` APIs (such as `ChatModel.getDefaultOptions()`).
   - Scan `META-INF/spring-configuration-metadata.json` across all resolved Gradle cache JARs to verify every `application.yml` property key, default value, and deprecation status.
   - Run `javap -p -c -v` against resolved Spring AI / Spring Boot framework classes to verify exact bytecode semantics:
     - `DecisionDocumentFilter$Policy` (threshold operators and retention vs. exclusion behavior)
     - `DefaultChatClientUtils` and `ChatModel` (`getOptions()` vs. `getDefaultOptions()` dispatch)
     - `ChatClientAutoConfiguration` (multi-`ChatModel` bean resolution conditions)
     - `SessionTurnAdvisor` and `MessageChatMemoryAdvisor` (built-in `Ordered` integer values)

3. **Step 3 - Live JUnit 5 Behavioral Probe Execution**
   Run targeted JUnit 5 probes against the real Spring Boot 4.2.0 and Spring AI 2.1.0 dependencies to verify runtime behavior across six guardrail failure domains:
   - **Probe A — Dual-Starter Context Boot (`NoUniqueBeanDefinitionException`)**:
     - Boot a Spring context with both `spring-ai-starter-model-openai` and `spring-ai-starter-model-ollama` on the classpath and the article's `application.yml`.
     - Verify whether omitting `spring.ai.model.chat: openai` crashes `ChatClientAutoConfiguration.chatClientBuilder` (`ollamaChatModel` vs. `openAiResponsesChatModel`), and confirm that adding `spring.ai.model.chat: openai` resolves startup cleanly.
   - **Probe B — `StreamingRedactionAdvisor` Chunk-Split Leakage & `finishReason` Retention**:
     - Stream multi-chunk `Flux<ChatClientResponse>` payloads where secrets split across chunk boundaries: GitHub PATs, modern OpenAI `sk-proj-...` keys (`~164` chars, not `~56`), and Luhn PANs.
     - Assert that eager full-window scrubbing does not redact only a prefix and leak trailing halves in plaintext.
     - Append a final usage-only chunk with empty `generations` and assert `finishReason: "STOP"` is not discarded by unconditional `lastEnvelope` overwrites.
   - **Probe C — Mixed-Batch Tool Confirmation Resumption (`ToolCallDecisions`)**:
     - Simulate a model reply containing both a non-gated tool call and a confirmation-gated tool call.
     - Verify whether resuming with `ToolCallDecisions.of(singleDecision)` throws `IllegalArgumentException: Every tool call of the reply needs a decision; missing: [...]`, and confirm that populating every key from `ToolCallDecisions.toolCallKeys(...)` succeeds.
   - **Probe D — `DecisionDocumentFilter.Policy.defaults()` & Fail-Closed Refusals**:
     - Probe boundary values on `DecisionDocumentFilter.Policy.defaults()` to confirm:
       - `contradiction > 0.7` is **retained** with metadata `decision.classification = CONFLICTING` (not dropped)
       - `injection` excludes at strict `> 0.7` (not `>= 0.7`)
       - `evidence` excludes at `<= 0.55` (not `< 0.55`)
     - Probe custom `DecisionGuardrailAdvisor` refusal handling across every policy dimension (`prompt_injection`, `policy_violation`, `off_topic`) to verify `decision.isRefused(...)` fails closed rather than letting refused requests through to the LLM.
   - **Probe E — `ChatModel.getOptions()` Tool-Callback Retention**:
     - Wrap a `ChatModel` overriding only `getDefaultOptions()` vs. overriding `getOptions()` and run through `DefaultChatClientUtils`.
     - Confirm `DefaultChatClientUtils` invokes `getOptions()` (never `getDefaultOptions()`), and flag any recommendation to override `getDefaultOptions()` as dropping tool callbacks.
   - **Probe F — `Ordered` Precedence & `+200` Collision Check**:
     - Assert advisor chains execute in ascending integer `order` value (descending precedence: lowest integer runs first on ingress, last on egress).
     - Verify ingress guardrails are pinned `< +200` and streaming egress redaction sits clear of `+200` (e.g., `+250`) to avoid tying `SessionTurnAdvisor` / `MessageChatMemoryAdvisor`.

4. **Step 4 - External Coordinate & Reference Checks**
   - Verify Maven Central POMs for declared artifact coordinates, OpenJDK JEP pages (e.g., JEP `506`), and public companion blog/WordPress REST taxonomy endpoints return `HTTP 200`.

5. **Step 5 - Validation, Audit Output & Cleanup**
   - Compile a structured audit report classifying each defect by severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`) with line references, reproduction evidence, and concrete remediations.
   - Route the review workflow strictly per verdict (e.g., move to `Issues` and approve for revision if defects exist; move to `Draft` only if all claims verify cleanly).
   - Remove the temporary Gradle verification sandbox once all evidence is captured.

---

## 3. Tool & Command Reference

All build, bytecode, metadata, and HTTP verification steps execute via `executeSessionCommand`:

- **Isolated Gradle Compilation & JUnit 5 Probes** (configure `JavaCompile` with `-parameters` and `-Xlint:deprecation`):
  ```powershell
  .\gradlew.bat test --rerun-tasks --info
  ```
- **Bytecode Inspection (`javap`) on Resolved Spring AI JARs**:
  ```powershell
  javap -cp "<path-to-spring-ai-jar>" -p -c -v org.springframework.ai.chat.client.DefaultChatClientUtils
  javap -cp "<path-to-spring-ai-jar>" -p -c -v org.springframework.ai.chat.model.ChatModel
  javap -cp "<path-to-spring-ai-jar>" -p -c -v "<fqcn-of-DecisionDocumentFilter$Policy>"
  ```
- **Spring Configuration Metadata Scan**:
  Extract and parse `META-INF/spring-configuration-metadata.json` across resolved JARs in the Gradle cache to confirm exact property names (e.g., `spring.ai.model.chat`) and types.
- **External Reference HTTP Verification**:
  Verify `HTTP 200` status for Maven Central POM URLs, OpenJDK JEP URLs, and companion blog/REST taxonomy endpoints via PowerShell `Invoke-WebRequest -Method Head` (falling back to `GET` if `HEAD` is disallowed).

### Guardrail Verification Matrix

| Target Component | Defect Signature to Probe | Expected Verified Behavior |
|---|---|---|
| OpenAI + Ollama starters | `NoUniqueBeanDefinitionException` in `ChatClientAutoConfiguration.chatClientBuilder` | Set `spring.ai.model.chat: openai` explicitly |
| `StreamingRedactionAdvisor` | Split PAT / `~164`-char `sk-proj-...` / Luhn PAN leaks trailing half; empty final usage chunk drops `finishReason: "STOP"` | Hold sufficient unredacted lookahead margin before flushing; preserve prior `finishReason` when trailing chunk has empty `generations` |
| `ToolCallDecisions` resumption | `IllegalArgumentException: Every tool call of the reply needs a decision; missing: [...]` on mixed batch | Populate decisions for all keys returned by `ToolCallDecisions.toolCallKeys(...)` |
| `DecisionDocumentFilter.Policy.defaults()` | Misstated drop vs. retain or strict vs. inclusive inequality | `contradiction > 0.7` retains with `decision.classification = CONFLICTING`; `injection > 0.7`; `evidence <= 0.55` |
| `DecisionGuardrailAdvisor` | `!decision.isRefused("off_topic") && ...` allows refused requests through | Fail closed whenever `decision.isRefused(...)` is true for any guarded category |
| `ChatModel` wrapper | Overriding `@Deprecated(forRemoval = true) getDefaultOptions()` drops tool callbacks | Override `getOptions()` (invoked by `DefaultChatClientUtils`) |
| Advisor `Ordered` constants | Inverted precedence terminology or `STREAMING_REDACTION = +200` tying memory/session advisors | Ascending integer `order` = descending precedence; ingress `< +200`, streaming egress at `+250` |

---

## 4. Edge Cases & Guardrails

- **Never Trust Prose Over Bytecode or Live Probes**: Subtle boundary inequalities (`>` vs. `>=`, `<` vs. `<=`) and metadata tagging (`CONFLICTING` retention vs. exclusion) frequently drift between drafts and Spring AI releases; always verify with `javap -p -c -v` and live JUnit 5 assertions.
- **Always Compile with `-parameters -Xlint:deprecation`**: Without `-Xlint:deprecation`, `@Deprecated(forRemoval = true)` overrides like `ChatModel.getDefaultOptions()` silently compile while breaking runtime tool-callback propagation.
- **Test Realistic Secret Lengths & Multi-Chunk Splits**: Single-chunk unit tests miss streaming lookahead leakage. Always split secrets at multiple offsets—including modern `~164`-character OpenAI `sk-proj-...` keys—and append a trailing usage-only `ChatClientResponse` with empty `generations`.
- **Preserve Source Integrity & Clean Up Scratch Artifacts**: Never mutate the article under audit directly; record all findings in a separate audit report and delete the temporary Gradle sandbox after verification completes.
- **Respect Strict Workflow Transition Order**: When defects are found, move the task/card to the target `Issues` column *before* marking it approved for revision, ensuring downstream writers receive an accurate, actionable defect list.
