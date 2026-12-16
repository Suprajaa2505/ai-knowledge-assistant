
from unittest.mock import patch

from app.retrieval import retriever


def fake_chroma_results():
    return {
        "documents": [[
            "RAG combines retrieval and generation.",
            "Embeddings represent text as vectors."
        ]],
        "metadatas": [[
            {"source": "rag_guide.pdf", "page": 2},
            {"source": "rag_guide.pdf", "page": 3}
        ]],
        "distances": [[0.15, 0.30]]
    }



def test_retrieve_documents_returns_chunks_and_metadata():
    with patch.object(
        retriever, "create_embeddings", return_value=[[0.1, 0.2]]
    ):
        with patch.object(
            retriever.collection,
            "query",
            return_value=fake_chroma_results()
        ):
            documents, metadatas = retriever.retrieve_documents(
                "What is RAG?"
            )

    assert len(documents) == 2
    assert "RAG combines retrieval and generation." in documents
    assert metadatas[0]["source"] == "rag_guide.pdf"
    assert metadatas[0]["page"] == 2


def test_retrieve_documents_creates_embedding_from_user_query():
    with patch.object(
        retriever, "create_embeddings", return_value=[[0.1, 0.2]]
    ) as mock_embedding:
        with patch.object(
            retriever.collection,
            "query",
            return_value=fake_chroma_results()
        ):
            retriever.retrieve_documents("What is RAG?")

    mock_embedding.assert_called_once_with(["What is RAG?"])


def test_retrieve_documents_uses_requested_top_k():
    with patch.object(
        retriever, "create_embeddings", return_value=[[0.1, 0.2]]
    ):
        with patch.object(
            retriever.collection,
            "query",
            return_value=fake_chroma_results()
        ) as mock_query:
            retriever.retrieve_documents("What is RAG?", top_k=5)

    assert mock_query.call_args.kwargs["n_results"] == 5


def test_retrieve_documents_filters_by_document_id():
    with patch.object(
        retriever, "create_embeddings", return_value=[[0.1, 0.2]]
    ):
        with patch.object(
            retriever.collection,
            "query",
            return_value=fake_chroma_results()
        ) as mock_query:
            retriever.retrieve_documents(
                "What is RAG?",
                document_id="document-123"
            )

    assert mock_query.call_args.kwargs["where"] == {
        "document_id": "document-123"
    }


def test_retrieve_documents_returns_distances_when_requested():
    with patch.object(
        retriever, "create_embeddings", return_value=[[0.1, 0.2]]
    ):
        with patch.object(
            retriever.collection,
            "query",
            return_value=fake_chroma_results()
        ):
            documents, metadatas, distances = (
                retriever.retrieve_documents(
                    "What is RAG?",
                    include_distances=True
                )
            )

    assert len(documents) == 2
    assert len(metadatas) == 2
    assert distances == [0.15, 0.30]
