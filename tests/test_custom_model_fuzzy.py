"""Loose resolution of local/custom model names, and the custom-endpoint fallback.

Offline: no network calls, `fetch_custom_api_models` and the registry are
stubbed at module level.
"""
from unittest import mock

import llm_utils
from config import RobinConfig

QWEN_ID = "qwen2.5-7b-instruct-abliterated"


def test_exact_match_wins():
    assert llm_utils._fuzzy_model_match(QWEN_ID, [QWEN_ID]) == QWEN_ID


def test_loose_name_resolves_to_the_endpoint_id():
    assert llm_utils._fuzzy_model_match("Qwen Abliterated", [QWEN_ID]) == QWEN_ID


def test_single_token_resolves_to_the_closest_id():
    assert llm_utils._fuzzy_model_match("qwen", [QWEN_ID, "gemma3:27b"]) == QWEN_ID


def test_no_candidate_fits():
    assert llm_utils._fuzzy_model_match("no-such-model", [QWEN_ID]) is None


def test_empty_request_matches_nothing():
    assert llm_utils._fuzzy_model_match("", [QWEN_ID]) is None


def test_resolve_uses_the_manual_custom_model():
    """CUSTOM_API_MODEL set: a loose name resolves to that model's id."""
    cfg = RobinConfig(custom_api_base_url="http://localhost:8080/v1",
                      custom_api_model=QWEN_ID,
                      ollama_base_url=None)
    with mock.patch.object(llm_utils, "_registry_entries", return_value=[]), \
            mock.patch.object(llm_utils, "fetch_custom_api_models", return_value=[]):
        result = llm_utils.resolve_model_config("Qwen Abliterated", cfg)
    assert result is not None
    assert result["class"] is llm_utils.ChatOpenAI
    params = result["constructor_params"]
    assert params["model_name"] == QWEN_ID
    assert params["base_url"] == "http://localhost:8080/v1"
    assert params["base_url"].endswith("/v1")
    assert params["streaming"] is False


def test_unlisted_endpoint_trusts_the_caller_name():
    """No /v1/models and no CUSTOM_API_MODEL: the endpoint's base is trusted."""
    cfg = RobinConfig(custom_api_base_url="http://localhost:8080",
                      ollama_base_url=None)
    with mock.patch.object(llm_utils, "_registry_entries", return_value=[]), \
            mock.patch.object(llm_utils, "fetch_custom_api_models", return_value=[]):
        result = llm_utils.resolve_model_config("qwen-abliterated", cfg)
    assert result is not None
    assert result["class"] is llm_utils.ChatOpenAI
    params = result["constructor_params"]
    assert params["model_name"] == "qwen-abliterated"
    assert params["base_url"] == "http://localhost:8080/v1"
    assert params["api_key"] == "sk-custom"
    assert params["streaming"] is False


def test_no_endpoint_configured_still_refuses_unknown_names():
    cfg = RobinConfig(ollama_base_url=None)
    with mock.patch.object(llm_utils, "_registry_entries", return_value=[]), \
            mock.patch.object(llm_utils, "fetch_custom_api_models", return_value=[]):
        assert llm_utils.resolve_model_config("qwen-abliterated", cfg) is None


def test_get_llm_builds_a_client_for_the_unlisted_endpoint():
    """_ensure_credentials must pass: the base_url carries the custom base."""
    import llm
    cfg = RobinConfig(custom_api_base_url="http://localhost:8080",
                      ollama_base_url=None)
    with mock.patch.object(llm_utils, "_registry_entries", return_value=[]), \
            mock.patch.object(llm_utils, "fetch_custom_api_models", return_value=[]):
        client = llm.get_llm("qwen-abliterated", cfg)
    assert client is not None
    assert client.model_name == "qwen-abliterated"
    assert str(client.openai_api_base) == "http://localhost:8080/v1"
