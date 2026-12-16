
import pytest
from unittest.mock import patch, Mock

from app.generation import generator


def test_generate_answer_uses_question_and_context():
    fake_response = Mock()
    fake_response.text = "Python is a programming language."

    with patch.object(generator, "call_with_retry", return_value=fake_response) as mock_call:
        result = generator.generate_answer(
            query="What is Python?",
            context="Python is a programming language."
        )

    assert result == "Python is a programming language."

    # Check that the prompt contains the question and context
    prompt = mock_call.call_args.kwargs["contents"]
    assert "What is Python?" in prompt
    assert "Python is a programming language." in prompt


def test_generate_answer_passes_gemini_function_to_retry():
    fake_response = Mock()
    fake_response.text = "Generated answer"

    with patch.object(
        generator, "call_with_retry", return_value=fake_response
    ) as mock_call:

        generator.generate_answer(
            query="What is RAG?",
            context="RAG combines retrieval with generation."
        )

    assert mock_call.call_args.args[0] == generator.client.models.generate_content
    
def test_generate_answer_includes_conversation_context():
    fake_response = Mock()
    fake_response.text = "The answer is Paris."

    with patch.object(generator, "call_with_retry", return_value=fake_response) as mock_call:
        generator.generate_answer(
            query="What is its capital?",
            context="France is a country in Europe.",
            conversation_context="User: Tell me about France."
        )

    prompt = mock_call.call_args.kwargs["contents"]

    assert "Relevant conversation context:" in prompt
    assert "Tell me about France." in prompt


def test_generate_answer_without_conversation_context():
    fake_response = Mock()
    fake_response.text = "The answer is 42."

    with patch.object(generator, "call_with_retry", return_value=fake_response) as mock_call:
        generator.generate_answer(
            query="What is the answer?",
            context="The answer is 42."
        )

    prompt = mock_call.call_args.kwargs["contents"]

    assert "No previous conversation context is needed" in prompt
    assert "Relevant conversation context:" not in prompt


def test_generate_answer_raises_error_for_empty_response():
    fake_response = Mock()
    fake_response.text = ""

    with patch.object(generator, "call_with_retry", return_value=fake_response):
        with pytest.raises(generator.GeminiServiceError) as error:
            generator.generate_answer(
                query="What is Python?",
                context="Python is a programming language."
            )

    assert error.value.status_code == 503
