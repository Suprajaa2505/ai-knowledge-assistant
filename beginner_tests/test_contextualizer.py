
import pytest
from unittest.mock import patch, Mock

from app.retrieval import contextualizer


def test_returns_original_query_when_no_previous_messages():
    result = contextualizer.contextualize_query(
        query="Who created it?",
        recent_messages=[]
    )

    assert result == ("Who created it?", False)


def test_rewrites_follow_up_question():
    fake_response = Mock()
    fake_response.text = "YES Who created Python?"

    with patch.object(
        contextualizer, "call_with_retry", return_value=fake_response
    ) as mock_call:

        result = contextualizer.contextualize_query(
            query="Who created it?",
            recent_messages=[
                {"role": "user", "content": "Tell me about Python."},
                {"role": "assistant", "content": "Python is a programming language."}
            ]
        )

    assert result == ("Who created Python?", True)
    mock_call.assert_called_once()


def test_keeps_original_query_when_rewriting_is_not_needed():
    fake_response = Mock()
    fake_response.text = "NO"

    with patch.object(
        contextualizer, "call_with_retry", return_value=fake_response
    ):

        result = contextualizer.contextualize_query(
            query="What is Java?",
            recent_messages=[
                {"role": "user", "content": "Tell me about Python."}
            ]
        )

    assert result == ("What is Java?", False)


def test_keeps_original_query_when_rewritten_query_is_empty():
    fake_response = Mock()
    fake_response.text = "YES"

    with patch.object(
        contextualizer, "call_with_retry", return_value=fake_response
    ):

        result = contextualizer.contextualize_query(
            query="Who created it?",
            recent_messages=[
                {"role": "user", "content": "Tell me about Python."}
            ]
        )

    assert result == ("Who created it?", False)


def test_raises_error_when_gemini_response_is_empty():
    fake_response = Mock()
    fake_response.text = ""

    with patch.object(
        contextualizer, "call_with_retry", return_value=fake_response
    ):

        with pytest.raises(contextualizer.GeminiServiceError):
            contextualizer.contextualize_query(
                query="Who created it?",
                recent_messages=[
                    {"role": "user", "content": "Tell me about Python."}
                ]
            )
