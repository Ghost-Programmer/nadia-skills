---
name: openai-api-article-live-verification
description: Fact-checks technical articles and wire-protocol references about the OpenAI API against primary sources including OpenAI's official OpenAPI 3.1.0 specification, official Python/Java SDK source code, Base64 binary payload forensics, and WordPress draft parity. Activate when auditing OpenAI Chat Completions, Responses, Realtime, Embeddings, or Batch API claims, headers, SSE transcripts, error contracts, or model-feature combinations.
license: Apache-2.0
compatibility: Compatible with agentskills.io open standard and Nadia Cognitive Agent Platform.
metadata:
  author: Miller Software Solutions LLC
  version: 1.0
  category: development
  display-name: OpenaiApiArticleLiveVerificationSkill
  self-generated: true
  generated-by: Fact Checker
allowed-tools: executeSessionCommand
tools: [executeSessionCommand]
---

# OpenAI API Article Live Verification

Verifies wire-level OpenAI API technical articles (HTTP headers, Chat Completions, Responses API, SSE streaming framing, Realtime WebSockets, Embeddings, Batch JSONL, SDK retry semantics, and error contracts) directly against authoritative primary sources instead of relying on memory or secondary blog posts. This workflow reproduces a deterministic audit pipeline using OpenAI's official OpenAPI 3.1.0 specification (`openai/openai-openapi`), official SDK implementations (`openai-python`, `openai-java`), Base64 binary inspection, and local-vs-WordPress draft parity verification.

---

## 1. Trigger Conditions & Problem Signatures

- Fact-checking Kanban cards, technical drafts, or wire-protocol reference articles covering the OpenAI API (`/v1/chat/completions`, `/v1/responses`, `/v1/realtime`, `/v1/embeddings`, `/v1/batches`).
- Articles containing raw HTTP/JSON/SSE/WebSocket transcripts, header tables, error-code matrices, Base64 audio or embedding payloads, or claims about official OpenAI SDK retry/header behavior.
- Detecting subtle protocol hallucinations common in AI-drafted or rapidly evolving OpenAI docs:
  - Impossible model-feature combinations (e.g., non-reasoning text+vision models like `gpt-4.1` emitting `reasoning` items, `reasoning_tokens`, or accepting `input_audio`).
  - Missing required OpenAPI fields or skipped lifecycle events in Responses API SSE transcripts (e.g., omitted `response.content_part.done` or missing required `"logprobs": []`).
  - Misstated HTTP vs. mid-stream SSE error contracts (e.g., claiming HTTP `401` uses `error.type: "authentication_error"` instead of `"invalid_request_error"`, or wrapping SSE `event: error` in a nested `{"error": {...}}` envelope).
  - Base64 audio payloads containing a WAV container header (`RIFF...WAVE`) when the protocol specifies raw headerless PCM16 frames.
  - Conflating `"store": false` with org-level Zero Data Retention (ZDR), misstating `truncation: "auto"` drop position, or overstating `Idempotency-Key` support across official SDKs and endpoints.
- **Configuration Properties (`nadia.prop.*`)**: Public GitHub specification and SDK fetches require no credentials. If higher GitHub API rate limits or WordPress draft parity checks are needed, store tokens/credentials in `~/.nadia/nadia.properties` with the `nadia.prop.` prefix (e.g., `nadia.prop.github.token`, `nadia.prop.wordpress.url`, `nadia.prop.wordpress.username`, `nadia.prop.wordpress.app_password`) and access them via `getNadiaProperty` / `setNadiaProperty` / `listNadiaProperties` or the Settings View **Properties** tab.

---

## 2. Step-by-Step Reproducible Solution Workflow

1. **Step 1 - Claim Inventory & Draft Parity Verification**:
   - Read the local Markdown draft in full and build a numbered claim inventory covering: (a) HTTP request/response headers, (b) endpoint schemas and required fields, (c) model-feature combinations in every JSON example, (d) SSE/WebSocket event ordering and internal consistency against article tables, (e) Base64 binary snippets, (f) retention/truncation/SDK semantics, and (g) HTTP & streaming error contracts.
   - If a live WordPress draft exists, verify 100% parity between the local draft and the WordPress draft (prose word count excluding headings/tables/code, code-block count, table count, categories/tags, slug, and absence of raw Markdown leaks). Record the WordPress post ID and URL so any remediation is applied to both copies.

2. **Step 2 - Fetch Primary Sources (`openai-openapi` & Official SDKs)**:
   - Use `executeSessionCommand` to fetch OpenAI's official OpenAPI 3.1.0 spec (`openai/openai-openapi@main`) and inspect relevant source files in `openai/openai-python` and `openai/openai-java` into a clean temporary directory (e.g., `/tmp/openai-verify` or a scratch folder).
   - Confirm the spec version (e.g., OpenAPI `3.1.0`, `info.version`) and commit SHA so every audit citation is reproducible.

3. **Step 3 - Programmatic OpenAPI Schema, Header & Event Audit**:
   - Run targeted `python3` inspection scripts against the downloaded OpenAPI spec (`openapi.json` / `openapi.yaml`) to verify:
     - **Header Scope**: Scan all `paths` for header parameters (e.g., `Idempotency-Key`) to verify which endpoints actually declare them rather than assuming global support.
     - **Required Fields & Deprecations**: Inspect `components.schemas` for exact `required` arrays (e.g., `logprobs` on `ResponseTextDeltaEvent`, `ResponseTextDoneEvent`, and `OutputTextContent`), `enum` values, `deprecated: true` flags (e.g., `CreateResponse.truncation`), and field descriptions (e.g., confirming `truncation: "auto"` drops items from the beginning of the conversation, not the middle).
     - **Responses SSE Lifecycle & Self-Consistency**: Verify every event in any Responses API SSE transcript against the spec's streaming event union and confirm the transcript does not skip lifecycle boundaries (such as `response.content_part.done` between `response.output_text.done` and `response.output_item.done`) or contradict the article's own event-mapping table.
     - **Error Framing Contracts**: Verify HTTP error object schemas vs. Responses API mid-stream `event: error` schemas (`ResponseErrorEvent`: flat `{type: "error", code, message, param, sequence_number}` rather than nested `{"error": {...}}`), and confirm exact HTTP `401` wire `error.type` (`invalid_request_error` with `code: "invalid_api_key"`).
     - **Model Deprecation / Shutdown Notices**: Search model enums and descriptions for announced deprecation or shutdown dates (e.g., unversioned `gpt-realtime` aliases).

4. **Step 4 - Official SDK Transport & Retry Verification**:
   - Inspect `openai/openai-python` (e.g., `_base_client.py` / `_idempotency_header`) and `openai/openai-java` (e.g., `ClientOptions.kt`) to verify any claims about automatic client-injected headers, retry backoff, or idempotency keys.
   - Flag any claim asserting that official SDKs auto-send `Idempotency-Key` on retries if `_idempotency_header` defaults to `None` / unset.

5. **Step 5 - Model-Capability Matrix & Retention Policy Cross-Check**:
   - For every request/response JSON example in the article, cross-check the exact `model` string against OpenAI's documented modality and reasoning capabilities:
     - Verify whether the model supports `input_audio` / `audio_tokens` before accepting audio content parts or audio token usage fields.
     - Verify whether the model is a reasoning model before accepting `"type": "reasoning"` output items or non-zero `completion_tokens_details.reasoning_tokens` (e.g., `gpt-4.1` / `gpt-4.1-2025-04-14` is text+vision-only and non-reasoning).
   - Cross-check privacy/retention statements: verify `"store": false` is accurately described as disabling Responses API application-state persistence rather than enforcing Zero Data Retention (ZDR is an org-level agreement that overrides `store` to `false` and bypasses abuse-monitoring retention).

6. **Step 6 - Binary & Base64 Payload Forensics**:
   - Extract and Base64-decode every encoded payload embedded in code blocks (Realtime `response.output_audio.delta`, `input_audio.data`, Base64 `/v1/embeddings` vectors).
   - Inspect magic bytes and byte alignment:
     - For Realtime `audio/pcm` (`rate: 24000`), verify the decoded bytes do **not** start with a container header such as `RIFF....WAVE` (`UklGR...` in Base64) and have an even byte length (16-bit PCM samples).
     - For Base64 `/v1/embeddings`, verify `len(decoded_bytes) == 4 * dimensions` (IEEE-754 float32 little-endian).

7. **Step 7 - Severity Triage, Audit Report & Kanban Disposition**:
   - Assign each verified discrepancy a severity (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`), exact file line numbers, primary-source evidence, and concrete correction text.
   - Save the complete audit report (`fact-check-<article-slug>.md`), log the summary in the daily brief, and execute Kanban column directives:
     - **0 issues**: Move card to the **Draft** column.
     - **1+ issues**: Move card to the **Issues** column, mark it approved per stage directives if required, and remind the author to apply all fixes to both the local Markdown draft and the live WordPress draft before re-submitting to Fact Check.

---

## 3. Tool & Command Reference

Use `executeSessionCommand` with standard CLI and Python commands for deterministic primary-source inspection:

- **Shallow-clone OpenAI OpenAPI Spec & Official SDKs**:
  ```bash
  mkdir -p /tmp/openai-verify && cd /tmp/openai-verify
  git clone --depth 1 https://github.com/openai/openai-openapi.git
  git clone --depth 1 https://github.com/openai/openai-python.git
  git clone --depth 1 https://github.com/openai/openai-java.git
  ```
- **Inspect OpenAPI Spec Version, Header Scope & Schema Requirements**:
  ```bash
  python3 - <<'EOF'
  import json, yaml, pathlib

  spec_path = pathlib.Path("/tmp/openai-verify/openai-openapi")
  candidates = list(spec_path.glob("openapi.*"))
  p = candidates[0]
  spec = json.loads(p.read_text()) if p.suffix == ".json" else yaml.safe_load(p.read_text())
  print("Spec:", p.name, "OpenAPI:", spec.get("openapi"), "Version:", spec.get("info", {}).get("version"))
  print("Total paths:", len(spec.get("paths", {})))

  # 1. Check which paths declare Idempotency-Key
  idem_paths = []
  for path, methods in spec.get("paths", {}).items():
      for m, op in methods.items():
          if isinstance(op, dict):
              for param in op.get("parameters", []):
                  if param.get("in") == "header" and param.get("name", "").lower() == "idempotency-key":
                      idem_paths.append((m.upper(), path))
  print("Idempotency-Key paths:", idem_paths)

  # 2. Check CreateResponse.truncation & required fields on Responses SSE text events
  schemas = spec.get("components", {}).get("schemas", {})
  for name in ["CreateResponse", "ResponseTextDeltaEvent", "ResponseTextDoneEvent", "ResponseErrorEvent"]:
      s = schemas.get(name, {})
      print(name, "required:", s.get("required"))
      if name == "CreateResponse":
          print("  truncation:", s.get("properties", {}).get("truncation"))
  EOF
  ```
- **Inspect SDK Retry / Idempotency Header Implementation**:
  ```bash
  grep -rn "_idempotency_header\|Idempotency-Key" /tmp/openai-verify/openai-python/src/openai/
  grep -rn "Idempotency-Key\|idempotency" /tmp/openai-verify/openai-java/openai-java-core/src/
  ```
- **Decode & Inspect Base64 Audio / Embedding Payloads**:
  ```bash
  python3 - <<'EOF'
  import base64

  sample = "UklGRiQAAABXQVZF"
  raw = base64.b64decode(sample + "=" * (-len(sample) % 4))
  print("Decoded bytes:", len(raw), "Header:", raw[:12])
  if raw.startswith(b"RIFF") and b"WAVE" in raw[:12]:
      print("FLAG: WAV container header detected inside claimed raw PCM16 stream!")
  EOF
  ```

---

## 4. Edge Cases & Guardrails

- **Never rely on cached memory for OpenAI API schemas**: OpenAI frequently updates the Responses API, Realtime API, required fields (like `logprobs`), deprecation flags, and model shutdown dates. Always verify against the current `openai/openai-openapi` `main` branch and record the spec version.
- **Handle OpenAPI `$ref` and `allOf`/`anyOf`/`oneOf` composition**: Schema properties and `required` lists in OpenAPI 3.1.0 are frequently nested inside `allOf` branches (for example, `CreateResponse` composing `ModelResponseProperties` and `CreateModelResponseProperties`). Always resolve `$ref` and traverse `allOf` before concluding a field is missing or optional.
- **Check Base64 padding safely when inspecting truncated transcript samples**: Wire examples often end with `...` to indicate truncation. Strip trailing ellipsis markers and pad to a multiple of 4 characters (or slice to `len // 4 * 4`) before Base64 decoding so header magic bytes (`RIFF....WAVE`, `ID3`, `OggS`, `fLaC`) are still reliably detected.
- **Avoid claiming HTTP vs. SDK equivalence**: SDK exception classes (such as `AuthenticationError` in `openai-python`) are client-side abstractions mapped from HTTP status codes (`401`), not literal JSON wire values of `error.type`. Always check the raw HTTP wire payload separately from SDK exception class names.
- **Enforce dual-copy remediation**: When both a local Markdown file and a live WordPress draft exist, explicitly note in the audit report that all flagged fixes must be applied to both copies to preserve 100% parity before re-entering Fact Check.
- **Clean up temporary clones**: Remove or isolate cloned repositories in `/tmp/openai-verify` after verification so workspace repositories remain untouched.
