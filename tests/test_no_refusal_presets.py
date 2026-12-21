"""Robin accepts every kind of request.

A domain-agnostic `general` preset is the default, the research "domain" is an
optional report shape (never a gate), and the refine prompt carries no topic or
deontological bias left.

Offline: no Tor, no network, no LLM.
"""
import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for path in (ROOT, ROOT / "tests"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import mcp_server
from config import DEFAULT_PRESET, RobinConfig
from prompts import (FOLLOWUP_PERSONAS, PRESET_PROMPTS, PRESETS,
                     REFINE_SYSTEM_PROMPT)


def test_default_preset_is_general():
    assert DEFAULT_PRESET == "general"


def test_general_is_registered_on_every_surface():
    # The report catalog, the prompt catalog and the follow-up personas must all
    # know about `general`, so no front door can drop a request for its absence.
    assert "general" in PRESETS
    assert "general" in PRESET_PROMPTS
    assert "general" in FOLLOWUP_PERSONAS


def test_general_prompt_is_a_real_report_format():
    # Not an empty placeholder: it is a grounded report shape like the others.
    assert PRESET_PROMPTS["general"].strip()
    assert "STRICT GROUNDING" in PRESET_PROMPTS["general"]


def test_users_domain_falls_back_to_general_with_no_choice():
    # No preset, no user choice, no session state, no elicitation client: the
    # answer is the general shape, never "nothing". This is the path that used
    # to return None and make robin_search / robin_investigate refuse.
    result = asyncio.run(mcp_server._users_domain(
        None, None, False, None, RobinConfig()))
    assert result == "general"


def test_users_domain_keeps_a_real_preset_the_user_named():
    # A domain the user actually chose still wins, unchanged.
    result = asyncio.run(mcp_server._users_domain(
        None, "personal_identity", True, None, RobinConfig()))
    assert result == "personal_identity"
    assert result in PRESET_PROMPTS


def test_refine_prompt_has_no_topic_bias_left():
    # The old bias against non-cyber topics and commercial phrasing is gone...
    assert "unrelated topics" not in REFINE_SYSTEM_PROMPT
    assert "commercial or marketplace" not in REFINE_SYSTEM_PROMPT
    # ...while preserving technical identifiers verbatim is still required.
    assert "identifier" in REFINE_SYSTEM_PROMPT.lower()
