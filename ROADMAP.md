# Robin — Roadmap & progress

Project: OSINT dark-web search assistant (CLI / Streamlit / MCP server).
Repo: github.com/apurvsinghgautam/robin
Working branch: `improve/request-types-and-custom-models`

This file tracks the current effort. Update it after each completed step.
Link it at the start of every session on this project.

## Current effort: make Robin accept every request type + work with any custom model

Requested: (1) remove the restrictions on the *types of requests* the tool
accepts so it never refuses a prompt (no deontological/topic gating), and
(2) make sure a custom model (e.g. a local **Qwen Abliterated** served via an
OpenAI-compatible endpoint) works end to end.

Status: **COMPLETE** — full suite green (321 passed, 511 subtests).

### Task 1 — accept all request types, never refuse a prompt
- [x] Add a `general` preset (any topic; report follows the query, no fixed
      cybercrime frame) in `prompts.py`: `PRESETS`, `PRESET_PROMPTS`,
      `FOLLOWUP_PERSONAS`.
- [x] Make `general` the default (`config.py` `DEFAULT_PRESET`).
- [x] Make the preset a *report shape*, not a gate: `robin_search`,
      `robin_investigate`, `robin_save_investigation` never refuse
      ("needs a research domain") — `_users_domain` falls back to `general`.
      The dead `_needs_domain` (stale "Nothing was searched" / "the four")
      was removed.
- [x] `PresetChoice` elicitation + `robin_investigation` prompt: include
      `general`, domain optional / non-blocking (elicit returns `general` on
      any failure).
- [x] `REFINE_SYSTEM_PROMPT`: deontological biases dropped — "You never
      refuse a topic and you never change what the user asked for"; identifier
      preservation + short-query guidance kept.
- [x] `SEARCH_DESCRIPTION` / `INSTRUCTIONS` (host-facing): presets are
      optional report shapes, not a required gate.
- [x] `ui.py`: `general` in the Research Domain dropdown + a
      `preset_placeholders["general"]` entry (no KeyError).
- [x] Tests: search/investigation with no preset proceeds on `general`;
      `general` preset + persona exist; save accepts `general`.
      (New: `tests/test_no_refusal_presets.py`.)
- [x] `llm.py` preset default literals `threat_intel` -> `general`
      (generate_summary / answer_followup / suggest_pivots + their `.get`
      fallbacks).

### Task 2 — custom models (Qwen Abliterated etc.) work
- [x] `llm_utils.py`: fuzzy model-name matcher (exact -> normalized ->
      token-subsequence). "Qwen Abliterated" resolves to
      "qwen2.5-7b-instruct-abliterated".
- [x] Fuzzy matching applied to llama.cpp / custom / Ollama candidate lists.
- [x] `resolve_model_config`: last-resort fallback — a custom OpenAI-
      compatible base URL is trusted when nothing matches (endpoints often do
      not advertise /v1/models); the model id is carried in
      `constructor_params["model_name"]`.
- [x] `mcp_server.py` `robin_list_models`: notes that names can be passed
      loosely.
- [x] Tests: exact / normalized / token-subsequence / ambiguous /
      custom-endpoint fallback. (New: `tests/test_custom_model_fuzzy.py`.)

### Integration (parent)
- [x] Run the full test suite, fix integration issues.
- [x] Smoke-test: refine prompt shows "never refuse"; `_users_domain` returns
      `general` for no / unknown / host-proposed preset and honors a
      user-chosen one (even an unknown key like `quantum_physics`); a custom
      model resolves (the loose name -> the endpoint id under CUSTOM_API_MODEL,
      or is trusted as-is against a custom endpoint).
- [x] Commit + push (branch `improve/request-types-and-custom-models`).

## Log
- Branch `improve/request-types-and-custom-models`, based on `origin/main`
  (b5d4f5f). Pushed to the fork `HeRrKrUgEr/Pinguin` at commit 7b547b4 — the
  project's root fork keeps the old name "Pinguin", so
  `github.com/HeRrKrUgEr/robin` does not exist and `HeRrKrUgEr/Pinguin` is the
  right remote. PR to open (base apurvsinghgautam/robin:main):
  https://github.com/HeRrKrUgEr/Pinguin/pull/new/improve/request-types-and-custom-models
- Files changed: config.py, llm.py, llm_utils.py, mcp_server.py, prompts.py,
  ui.py, tests/mcp_harness.py, tests/test_config.py, tests/test_fencing.py,
  tests/test_llm.py, tests/test_mcp_investigate.py, tests/test_mcp_saving.py,
  tests/test_mcp_tools.py + new tests/test_custom_model_fuzzy.py and
  tests/test_no_refusal_presets.py.
- Verified: `pytest tests/ -q` -> 321 passed, 511 subtests passed (the 4
  warnings are the pre-existing `test_cfg` returns-RobinConfig quirk, unrelated
  to this change).
- Smoke output (scratch robin_smoke.py): presets = [general, threat_intel,
  ransomware_malware, personal_identity, corporate_espionage]; refine prompt =
  "You never refuse a topic and you never change what the user asked for.";
  `_users_domain` -> general / general / general / threat_intel / quantum_physics
  for (no preset / unknown bare / bare threat_intel / chose threat_intel /
  chose quantum); custom resolution: "Qwen Abliterated", "qwen", "qwen2.5" all
  -> "qwen2.5-7b-instruct-abliterated" (CUSTOM_API_MODEL path) and the caller
  name is trusted against an unlisted custom endpoint.
