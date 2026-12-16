
import pytest

from app import gemini_service


class FakeGeminiError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(f"Fake Gemini error: {code}")


def test_call_with_retry_returns_successful_result():
    def successful_call():
        return "Gemini response"

    result = gemini_service.call_with_retry(successful_call)

    assert result == "Gemini response"


def test_call_with_retry_retries_after_rate_limit(monkeypatch):
    monkeypatch.setattr(gemini_service.time, "sleep", lambda delay: None)

    attempts = 0

    def fake_call():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise FakeGeminiError(429)

        return "Success after retry"

    result = gemini_service.call_with_retry(fake_call)

    assert result == "Success after retry"
    assert attempts == 2


def test_call_with_retry_retries_after_service_unavailable(monkeypatch):
    monkeypatch.setattr(gemini_service.time, "sleep", lambda delay: None)

    attempts = 0

    def fake_call():
        nonlocal attempts
        attempts += 1

        if attempts == 1:
            raise FakeGeminiError(503)

        return "Service recovered"

    result = gemini_service.call_with_retry(fake_call)

    assert result == "Service recovered"
    assert attempts == 2


def test_call_with_retry_does_not_retry_non_retryable_error(monkeypatch):
    monkeypatch.setattr(gemini_service.time, "sleep", lambda delay: None)

    attempts = 0

    def fake_call():
        nonlocal attempts
        attempts += 1
        raise FakeGeminiError(400)

    with pytest.raises(gemini_service.GeminiServiceError) as error:
        gemini_service.call_with_retry(fake_call)

    assert attempts == 1
    assert error.value.status_code == 503


def test_call_with_retry_stops_after_maximum_attempts(monkeypatch):
    monkeypatch.setattr(gemini_service.time, "sleep", lambda delay: None)

    attempts = 0

    def fake_call():
        nonlocal attempts
        attempts += 1
        raise FakeGeminiError(429)

    with pytest.raises(gemini_service.GeminiServiceError) as error:
        gemini_service.call_with_retry(fake_call)

    assert attempts == 3
    assert error.value.status_code == 429
