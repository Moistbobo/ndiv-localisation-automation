from __future__ import annotations

import base64
import json

import httpx
import pytest

from runner.providers import (
    FakeProvider,
    OpenAICompatProvider,
    OpenCodeV2Provider,
    ProviderError,
    TranslationRequest,
    parse_translation_json,
)
from runner.providers.fake import fake_translate


# -- parse_translation_json -------------------------------------------------

def test_parse_plain():
    assert parse_translation_json('{"translations": {"1": "甲", "2": "乙"}}', [1, 2]) == {1: "甲", 2: "乙"}


def test_parse_fenced_and_extra_keys_ignored():
    text = '```json\n{"translations": {"1": "甲", "99": "多余", "x": "y"}}\n```'
    assert parse_translation_json(text, [1, 2]) == {1: "甲"}


@pytest.mark.parametrize("text", ["", "not json", "[]", '{"foo": 1}', '{"translations": []}'])
def test_parse_rejects_bad_shapes(text):
    with pytest.raises(ProviderError):
        parse_translation_json(text, [1])


def test_parse_json_wrapped_in_prose():
    text = 'Here you go:\n```json\n{"translations": {"1": "甲"}}\n```\nHope that helps!'
    assert parse_translation_json(text, [1]) == {1: "甲"}


def test_parse_rejects_non_string_value():
    with pytest.raises(ProviderError):
        parse_translation_json('{"translations": {"1": 5}}', [1])


# -- FakeProvider -----------------------------------------------------------

def test_fake_translate_preserves_structure():
    src = "  [sad] Are you %s sure?\nNext {name}  "
    out = fake_translate(src, "？")
    assert out.startswith("  [sad] ")
    assert out.endswith("  ")
    assert out.count("\n") == 1
    assert "%s" in out and "{name}" in out
    assert "？" in out and "?" not in out


def test_fake_provider_faults_once_then_recovers():
    req = TranslationRequest(system="s", user="u", entries=[{"i": 1, "msgid": "Ready %s?"}, {"i": 2, "msgid": "Hi"}])
    provider = FakeProvider(faults={1: "drop_placeholder"})
    first = provider.translate(req)
    assert "%s" not in first.translations[1]
    second = provider.translate(req)
    assert "%s" in second.translations[1] and "？" in second.translations[1]
    assert first.input_tokens == 100 and first.output_tokens == 50


def test_fake_provider_always_fault():
    req = TranslationRequest(system="s", user="u", entries=[{"i": 1, "msgid": "Ready %s?"}])
    provider = FakeProvider(always_faults={1: "drop_placeholder"})
    for _ in range(3):
        assert "%s" not in provider.translate(req).translations[1]


# -- OpenAICompatProvider ---------------------------------------------------

def _request(entries=None):
    entries = entries or [{"i": 1, "msgid": "Hello"}, {"i": 2, "msgid": "Bye"}]
    return TranslationRequest(system="sys", user="usr", entries=entries)


def _ok_response(content: str, status: int = 200) -> httpx.Response:
    return httpx.Response(status, json={
        "model": "test-model-1",
        "choices": [{"message": {"content": content}}],
        "usage": {"prompt_tokens": 11, "completion_tokens": 7},
    })


def _provider(handler, **kw):
    return OpenAICompatProvider(
        base_url="https://llm.example/v1/", api_key="secret", model="test-model",
        transport=httpx.MockTransport(handler), sleep=lambda _s: None, **kw,
    )


def test_openai_request_shape_and_parse():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["auth"] = request.headers.get("authorization")
        seen["body"] = json.loads(request.content)
        return _ok_response('{"translations": {"1": "你好", "2": "再见"}}')

    resp = _provider(handler).translate(_request())
    assert seen["url"] == "https://llm.example/v1/chat/completions"
    assert seen["auth"] == "Bearer secret"
    assert seen["body"]["model"] == "test-model"
    assert seen["body"]["response_format"] == {"type": "json_object"}
    assert [m["role"] for m in seen["body"]["messages"]] == ["system", "user"]
    assert seen["body"]["messages"][0]["content"] == "sys"
    assert resp.translations == {1: "你好", 2: "再见"}
    assert (resp.input_tokens, resp.output_tokens, resp.model) == (11, 7, "test-model-1")


def test_openai_retries_5xx_then_succeeds():
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        if calls["n"] < 3:
            return httpx.Response(503, text="overloaded")
        return _ok_response('{"translations": {"1": "你好", "2": "再见"}}')

    resp = _provider(handler, max_attempts=3).translate(_request())
    assert calls["n"] == 3
    assert resp.translations[1] == "你好"


def test_openai_gives_up_after_attempts():
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        return httpx.Response(429, text="slow down")

    with pytest.raises(ProviderError) as exc:
        _provider(handler, max_attempts=2).translate(_request())
    assert exc.value.retryable and calls["n"] == 2


def test_openai_4xx_is_not_retried():
    calls = {"n": 0}

    def handler(request):
        calls["n"] += 1
        return httpx.Response(401, text="bad key")

    with pytest.raises(ProviderError) as exc:
        _provider(handler).translate(_request())
    assert not exc.value.retryable and calls["n"] == 1


def test_openai_invalid_content_raises():
    with pytest.raises(ProviderError):
        _provider(lambda request: _ok_response("sure, here you go")).translate(_request())


def test_openai_requires_model_and_key():
    with pytest.raises(ValueError):
        OpenAICompatProvider(base_url="https://x", api_key="k", model="")
    with pytest.raises(ValueError):
        OpenAICompatProvider(base_url="https://x", api_key="", model="m")


def test_openai_accepts_full_chat_completions_url_and_reports_endpoint_on_error():
    seen = {}

    def handler(request):
        seen["url"] = str(request.url)
        return httpx.Response(404, text="")

    provider = OpenAICompatProvider(
        base_url=" https://llm.example/v1/chat/completions/ ", api_key="k", model="m",
        transport=httpx.MockTransport(handler), sleep=lambda _s: None,
    )
    with pytest.raises(ProviderError) as exc:
        provider.translate(_request())
    assert not exc.value.retryable
    assert seen["url"] == "https://llm.example/v1/chat/completions"
    assert "POST https://llm.example/v1/chat/completions -> HTTP 404" in str(exc.value)


# -- OpenCodeV2Provider ------------------------------------------------------

def _v2_provider(handler, **kw):
    return OpenCodeV2Provider(
        server_url="http://127.0.0.1:4096/", password="pw", model="deepseek-v4.1-flash",
        transport=httpx.MockTransport(handler), sleep=lambda _s: None, **kw,
    )


def _v2_ok(text: str) -> httpx.Response:
    return httpx.Response(200, json={"data": {"text": text}})


def test_opencode_v2_request_shape_and_parse():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["auth"] = request.headers.get("authorization")
        seen["body"] = json.loads(request.content)
        return _v2_ok('{"translations": {"1": "你好", "2": "再见"}}')

    resp = _v2_provider(handler).translate(_request())
    assert seen["url"] == "http://127.0.0.1:4096/api/experimental/generate/text"
    assert seen["auth"] == "Basic " + base64.b64encode(b"opencode:pw").decode()
    assert seen["body"]["model"] == {"providerID": "opencode", "id": "deepseek-v4.1-flash"}
    assert "sys" in seen["body"]["prompt"] and "usr" in seen["body"]["prompt"]
    assert resp.translations == {1: "你好", 2: "再见"}
    assert resp.model == "opencode/deepseek-v4.1-flash"
    assert (resp.input_tokens, resp.output_tokens) == (0, 0)


def test_opencode_v2_model_ref_with_provider_prefix():
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return _v2_ok('{"translations": {"1": "a", "2": "b"}}')

    provider = OpenCodeV2Provider(
        server_url="http://127.0.0.1:4096", model="opencode-go/deepseek-v4.1-flash",
        transport=httpx.MockTransport(handler), sleep=lambda _s: None,
    )
    provider.translate(_request())
    assert seen["body"]["model"] == {"providerID": "opencode-go", "id": "deepseek-v4.1-flash"}
    assert provider.model == "opencode-go/deepseek-v4.1-flash"


def test_opencode_v2_retries_then_succeeds_and_404_is_fatal():
    calls = {"n": 0}

    def flaky(request):
        calls["n"] += 1
        return httpx.Response(503, text="starting") if calls["n"] < 2 else _v2_ok('{"translations": {"1": "a"}}')

    assert _v2_provider(flaky).translate(_request()).translations == {1: "a"}
    assert calls["n"] == 2

    calls["n"] = 0

    def not_found(request):
        calls["n"] += 1
        return httpx.Response(404, json={"_tag": "ModelNotFoundError", "message": "Model not found"})

    with pytest.raises(ProviderError) as exc:
        _v2_provider(not_found).translate(_request())
    assert not exc.value.retryable and calls["n"] == 1
    assert "api/experimental/generate/text" in str(exc.value) and "LLM_MODEL" in str(exc.value)
