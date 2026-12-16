
from unittest.mock import patch

from app import main


def create_test_conversation(client):
    response = client.post(
        "/conversations",
        json={"title": "Test conversation"}
    )
    assert response.status_code == 200
    return response.json()["conversation_id"]


def test_chat_returns_answer_with_citations(client):
    conversation_id = create_test_conversation(client)

    metadata = [{
        "document_id": "doc-123",
        "source": "rag_guide.pdf",
        "page": 2,
        "chunk_index": 0
    }]

    with patch.object(
        main, "contextualize_query",
        return_value=("What is RAG?", False)
    ), patch.object(
        main, "retrieve_documents",
        return_value=(["RAG combines retrieval and generation."], metadata)
    ), patch.object(
        main, "build_context",
        return_value="RAG combines retrieval and generation."
    ), patch.object(
        main, "generate_answer",
        return_value="RAG combines retrieval and generation."
    ):

        response = client.post(
            f"/conversations/{conversation_id}/chat",
            json={"query": "What is RAG?"}
        )

    assert response.status_code == 200

    data = response.json()
    assert data["answer"] == "RAG combines retrieval and generation."
    assert len(data["sources"]) == 1
    assert data["sources"][0]["source"] == "rag_guide.pdf"
    assert data["sources"][0]["page"] == 2


def test_chat_returns_no_sources_for_refusal(client):
    conversation_id = create_test_conversation(client)

    with patch.object(
        main, "contextualize_query",
        return_value=("Who is the president of Mars?", False)
    ), patch.object(
        main, "retrieve_documents",
        return_value=(
            ["RAG combines retrieval and generation."],
            [{
                "document_id": "doc-123",
                "source": "rag_guide.pdf",
                "page": 2,
                "chunk_index": 0
            }]
        )
    ), patch.object(
        main, "build_context",
        return_value="Some unrelated document context."
    ), patch.object(
        main, "generate_answer",
        return_value=main.REFUSAL_TEXT
    ):

        response = client.post(
            f"/conversations/{conversation_id}/chat",
            json={"query": "Who is the president of Mars?"}
        )

    assert response.status_code == 200
    assert response.json()["answer"] == main.REFUSAL_TEXT
    assert response.json()["sources"] == []


def test_chat_returns_404_for_unknown_conversation(client):
    response = client.post(
        "/conversations/unknown-id/chat",
        json={"query": "What is RAG?"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversation not found."


def test_chat_returns_error_when_contextualization_fails(client):
    conversation_id = create_test_conversation(client)

    error = main.GeminiServiceError(
        "AI service unavailable",
        status_code=429
    )

    with patch.object(
        main, "contextualize_query", side_effect=error
    ):
        response = client.post(
            f"/conversations/{conversation_id}/chat",
            json={"query": "What is RAG?"}
        )

    assert response.status_code == 429
    assert response.json()["detail"] == "AI service unavailable"


def test_chat_returns_error_when_generation_fails(client):
    conversation_id = create_test_conversation(client)

    metadata = [{
        "document_id": "doc-123",
        "source": "rag_guide.pdf",
        "page": 2,
        "chunk_index": 0
    }]

    error = main.GeminiServiceError(
        "AI service unavailable",
        status_code=503
    )

    with patch.object(
        main, "contextualize_query",
        return_value=("What is RAG?", False)
    ), patch.object(
        main, "retrieve_documents",
        return_value=(["RAG context"], metadata)
    ), patch.object(
        main, "build_context",
        return_value="RAG context"
    ), patch.object(
        main, "generate_answer", side_effect=error
    ):

        response = client.post(
            f"/conversations/{conversation_id}/chat",
            json={"query": "What is RAG?"}
        )

    assert response.status_code == 503
    assert response.json()["detail"] == "AI service unavailable"
