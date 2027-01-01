---
name: java-jep-article-live-verification
description: Live-verifies technical Java and JDK preview-feature (JEP) articles by diffing OpenJDK source/Javadocs across consecutive JDK versions and executing verbatim compilation, behavioral, concurrency, and AOT cache probes inside official multi-version Eclipse Temurin Docker containers. Trigger when fact-checking Java/JVM articles covering new or preview JEPs, multi-JDK API evolution, JIT/AOT claims, or concurrency idioms.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: JavaJepArticleLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# Java & JDK Preview-Feature (JEP) Article Live Verification

Technical articles covering recent or preview Java JEPs frequently introduce subtle inaccuracies: conflating behavior across consecutive preview iterations (e.g., First Preview vs. Second Preview), caching non-thread-safe JDK classes in shared examples, overstating HotSpot JIT constant-folding or Project Leyden AOT caching guarantees, or misstating lazy-view evaluation semantics. This skill codifies a repeatable, evidence-backed verification workflow combining primary OpenJDK source inspection with live execution across side-by-side JDK Docker containers.

---

## 1. Trigger Conditions & Problem Signatures

- Fact-checking a draft Java/JVM blog post, tutorial, or Kanban card in the **Fact Check** column that references specific JDK versions, preview flags (`--enable-preview`), JEP numbers, or runtime/JIT/AOT optimizations.
- Articles tracing an API's evolution across multiple JDK releases (e.g., Incubator/Preview in JDK *N* → revised Preview or Final in JDK *N+1*), where exception types, retry semantics, or method signatures may have changed silently between releases.
- Code listings demonstrating concurrency primitives, lazy initialization, JMH microbenchmarks, or Project Leyden AOT caching (`-XX:AOTCacheOutput`, `-XX:AOTMode=on`) whose runtime safety or behavior cannot be confirmed by static reading alone.
- **Configuration Properties (`nadia.prop.*`)**: No custom credentials are required for public OpenJDK, Oracle Javadoc, or Docker Hub (`eclipse-temurin`) access. If WordPress draft checks or private registries require authentication, store settings in `~/.nadia/nadia.properties` using the `nadia.prop.` prefix (e.g., `nadia.prop.wordpress.baseUrl`, `nadia.prop.wordpress.token`) and access them via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Editorial, Metadata & Link Audit**
   - Extract the draft's claim inventory (JEP numbers, JDK versions, API signatures, behavioral guarantees, runtime/JIT/AOT claims, code listings, and internal/external links).
   - Verify prose word count (both including and excluding headings) against the editorial brief target, confirm categories/tags/slug formatting, and validate all internal blog references return `HTTP 200` with exact title and permalink matches.
   - Note any paired CMS draft ID (e.g., WordPress draft post ID) so downstream revision reminders keep local Markdown and remote drafts synchronized.

2. **Step 2 - Primary Source & Preview-Delta Verification**
   - For every referenced JEP, inspect the authoritative JEP specification (`https://openjdk.org/jeps/<JEP>`)—specifically checking the *Description*, *Risks and assumptions*, and *Changes since previous preview* sections.
   - Cross-check exact method signatures, exception/error-state contracts, and thread-safety notes against the official version-pinned Javadoc (`https://docs.oracle.com/en/java/javase/<VER>/docs/api/...`) and OpenJDK GitHub source (`https://github.com/openjdk/jdk/blob/jdk<VER>/src/java.base/share/classes/...`).
   - Explicitly diff behavior between consecutive JDK versions mentioned in the article (e.g., JDK 26 vs. JDK 27) to catch breaking changes such as error-state caching vs. retry semantics or changed exception wrappers.

3. **Step 3 - Live Multi-JDK Compilation & Behavioral Probing in Docker**
   - Extract every Java code listing from the article into a temporary scratch workspace and compile each verbatim inside the target JDK Docker image(s) (`eclipse-temurin:<VER>-jdk`) using `--enable-preview --release <VER>` when preview APIs are used.
   - Write compact, self-contained behavioral probes and execute them side by side across each referenced JDK version (e.g., `eclipse-temurin:26-jdk` vs. `eclipse-temurin:27-jdk`) to empirically verify:
     - **Failure, `null`, and re-entry semantics:** Confirm exact exception types and whether subsequent calls retry or remain permanently faulted.
     - **Lazy collection / view materialization:** Instrument supplier counters and test `values()`, `size()`, `keySet()`, iteration, `toArray()`, and `toString()` to distinguish truly lazy views from eager operations.
     - **Concurrency safety of cached examples:** Stress-test any shared `static final` or lazy-cached JDK object (especially legacy `java.text.*` formatters like `NumberFormat` / `SimpleDateFormat` or `Locale.of(...)` edge cases) across 4+ threads for thousands of iterations to detect silent data corruption or exceptions.
     - **Synchronization correctness in benchmarks/idioms:** Verify lock scope matches field scope (e.g., `static` fields must not be guarded by instance `synchronized` methods).

4. **Step 4 - Empirical Verification of JVM, JIT & Project Leyden AOT Claims**
   - For JIT constant-folding claims (e.g., `@Stable`, JEP 500 `final` field mutation warnings vs. enforcement), verify against the JEP's *Risks and assumptions* which field kinds (`static final`, `record`, hidden-class fields vs. ordinary instance `final` fields) are actually trusted by C2 in the target JDK.
   - For Project Leyden AOT caching claims, run a live two-phase AOT cache test inside `eclipse-temurin:<VER>-jdk` (`-XX:AOTCacheOutput=app.aot` training run followed by `-XX:AOTMode=on -XX:AOTCache=app.aot` production run) with an instrumented initializer to prove whether user-application values persist across startup or re-execute on boot.

5. **Step 5 - Severity Triage, Audit Artifact & Kanban Routing**
   - Score every discrete claim (`verified / total`) and classify each defect by severity (`CRITICAL`: factually false API/runtime contract across target JDKs; `HIGH`: thread-safety bug or overstated JVM/AOT behavior; `MEDIUM`: inaccurate scope or lazy-view claim; `LOW`: minor lock-scope or code-style defect), recording exact file line ranges, authoritative URLs, and observed command outputs.
   - Save a structured audit report (`fact-check-<slug>.md`), log a `brief_entry` under `category = "fact-check"`, and apply Kanban stage directives:
     - If **0 issues** are found, move the card to the **Draft** column.
     - If **1 or more issues** are found, move the card to the **Issues** column, mark `approved = true` *after* the move, and record a sync reminder to apply fixes to both the local Markdown file and any paired WordPress draft.

---

## 3. Tool & Command Reference

Use `executeSessionCommand` to run deterministic Docker, compilation, link-check, and AOT verification commands:

- **Verbatim preview compilation across JDK versions:**
  ```bash
  docker run --rm -v "$PWD/probe:/work" -w /work eclipse-temurin:27-jdk \
    javac --enable-preview --release 27 Example.java
  ```
- **Side-by-side behavioral / concurrency probe execution (JDK *N* vs. JDK *N+1*):**
  ```bash
  for VER in 26 27; do
    echo "=== JDK $VER ==="
    docker run --rm -v "$PWD/probe:/work" -w /work eclipse-temurin:${VER}-jdk \
      sh -c "javac --enable-preview --release ${VER} Probe.java && java --enable-preview Probe"
  done
  ```
- **Project Leyden AOT two-step training & replay probe:**
  ```bash
  docker run --rm -v "$PWD/probe:/work" -w /work eclipse-temurin:27-jdk sh -c '
    javac --enable-preview --release 27 AotProbe.java
    java --enable-preview -XX:AOTCacheOutput=app.aot AotProbe
    java --enable-preview -XX:AOTMode=on -XX:AOTCache=app.aot AotProbe
  '
  ```
- **Internal blog link & HTTP status check:**
  ```bash
  curl -sS -o /dev/null -w "%{http_code} %{url_effective}\n" -L "https://example.com/?p=4035"
  ```
- **Primary source endpoints for JEP/JDK verification:**
  - JEP specs: `https://openjdk.org/jeps/<JEP_NUMBER>`
  - JDK Javadocs: `https://docs.oracle.com/en/java/javase/<VER>/docs/api/java.base/...`
  - OpenJDK source: `https://github.com/openjdk/jdk/blob/jdk<VER>/src/java.base/share/classes/...`

---

## 4. Edge Cases & Guardrails

- **Never assume preview stability across consecutive JDKs:** Preview JEPs frequently alter exception wrapping, retry vs. permanent-error transitions, or method names between preview rounds. Always test on *every* JDK version named in the article.
- **Avoid false positives on Docker host/path mounts:** On Windows hosts, convert scratch paths cleanly for Docker volume mounts and clean up temporary probe directories after recording reproducible outputs.
- **Distinguish container-cached classes from user state in AOT tests:** Confirm via explicit side-effect logging (e.g., printing supplier invocation counts on training vs. production runs) rather than relying solely on `-Xlog:aot` class-loading messages.
- **Keep Kanban state transitions strictly ordered:** When issues are flagged, always move the card to the **Issues** column *first* and only set `approved = true` *after* the move completes.
- **Never edit the source article directly during Fact Check:** Report exact line numbers, verified evidence, and concrete replacement recommendations in the audit report so the author/journalist applies synchronized fixes to both the local Markdown artifact and the paired CMS draft.
