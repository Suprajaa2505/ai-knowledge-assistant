
import pytest

from app import database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    test_database_path = tmp_path / "test.db"

    monkeypatch.setattr(
        database,
        "DATABASE_PATH",
        str(test_database_path)
    )

    database.initialize_database()

    return database


def test_create_conversation(test_db):
    conversation_id = test_db.create_conversation("Python questions")

    assert conversation_id is not None
    assert test_db.conversation_exists(conversation_id)


def test_get_conversations_returns_created_conversation(test_db):
    conversation_id = test_db.create_conversation("RAG project")

    conversations = test_db.get_conversations()

    assert len(conversations) == 1
    assert conversations[0]["id"] == conversation_id
    assert conversations[0]["title"] == "RAG project"


def test_add_message_and_get_messages(test_db):
    conversation_id = test_db.create_conversation("Test conversation")

    sources = [
        {
            "source": "guide.pdf",
            "page": 2
        }
    ]

    test_db.add_message(
        conversation_id=conversation_id,
        role="assistant",
        content="RAG combines retrieval and generation.",
        sources=sources
    )

    messages = test_db.get_messages(conversation_id)

    assert len(messages) == 1
    assert messages[0]["role"] == "assistant"
    assert messages[0]["content"] == "RAG combines retrieval and generation."
    assert messages[0]["sources"] == sources


def test_get_recent_messages_returns_latest_messages_in_order(test_db):
    conversation_id = test_db.create_conversation()

    test_db.add_message(conversation_id, "user", "First question")
    test_db.add_message(conversation_id, "assistant", "First answer")
    test_db.add_message(conversation_id, "user", "Second question")

    recent_messages = test_db.get_recent_messages(
        conversation_id,
        limit=2
    )

    assert len(recent_messages) == 2
    assert recent_messages[0]["content"] == "First answer"
    assert recent_messages[1]["content"] == "Second question"


def test_delete_conversation_also_deletes_its_messages(test_db):
    conversation_id = test_db.create_conversation("Conversation to delete")

    test_db.add_message(
        conversation_id,
        "user",
        "This message should be deleted"
    )

    deleted = test_db.delete_conversation(conversation_id)

    assert deleted is True
    assert test_db.conversation_exists(conversation_id) is False
    assert test_db.get_messages(conversation_id) == []
