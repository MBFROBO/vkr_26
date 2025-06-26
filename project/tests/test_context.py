from project.model import ContextManager

import pytest


@pytest.fixture
def contextManager():
    """Fixture to create an instance of the Model class."""
    return ContextManager()


def test_create_context(contextManager):
    """Test creating a context."""
    session_id = "test_session"
    context = contextManager.create_context(session_id)

    assert context.context_system["content"] != ""
    assert context.context_user["content"] == ""
    assert context.context_assistant["content"] == ""


def test_update_context_system(contextManager):
    """Test updating the system context."""
    session_id = "test_session"
    context = contextManager.create_context(session_id)

    new_content = "New system information."
    context.update_context_system(new_content)

    assert new_content in context.get_context_system()["content"]


def test_update_context_user(contextManager):
    """Test updating the user context."""
    session_id = "test_session"
    context = contextManager.create_context(session_id)

    new_content = "New user information."
    context.update_context_user(new_content)

    assert context.get_context_user()["content"] == new_content


def test_update_context_assistant(contextManager):
    """Test updating the assistant context."""
    session_id = "test_session"
    context = contextManager.create_context(session_id)

    new_content = "New assistant information."
    context.update_context_assistant(new_content)

    assert context.get_context_assistant()["content"] == new_content
