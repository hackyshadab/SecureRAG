from datetime import datetime, timezone
import uuid
import pytest

from security.access_control import AccessDenied
from core.retriever import SecureRetriever


def add_document(store, workspace_id, document_id=None):
    doc_id = document_id or str(uuid.uuid4())
    store.create_document({
        "id": doc_id, "workspace_id": workspace_id, "filename": "secret.txt", "file_type": "txt",
        "sha256": "a" * 64, "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "processed", "chunks": 1, "processed_path": "/tmp/unused.txt",
    })
    return doc_id


def test_backend_document_access_is_workspace_scoped(store, access, workspace_id):
    other_workspace = "workspace_other_12345"
    doc_id = add_document(store, workspace_id)
    assert access.can_access_document(workspace_id, doc_id)
    assert not access.can_access_document(other_workspace, doc_id)
    with pytest.raises(AccessDenied):
        access.require_document(other_workspace, doc_id)
    assert store.list_security_events(other_workspace)[0]["event_type"] == "access_denied"


def test_invalid_workspace_and_document_ids_are_denied(access):
    with pytest.raises(AccessDenied):
        access.validate_workspace("../other")
    with pytest.raises(AccessDenied):
        access.require_document("workspace_1234567890", "../../etc/passwd")


def test_retriever_checks_vector_metadata_and_metadata_ownership(store, access, workspace_id):
    other_workspace = "workspace_other_12345"
    other_doc_id = add_document(store, other_workspace)
    class Vector:
        def query(self, workspace, embedding, top_k):
            return [
                {"text": "should not leak", "metadata": {"workspace_id": other_workspace, "document_id": other_doc_id}},
                {"text": "missing document", "metadata": {"workspace_id": workspace_id, "document_id": str(uuid.uuid4())}},
            ]
    retrieved = SecureRetriever(Vector(), access).retrieve(workspace_id, [0.1], 5)
    assert retrieved == []
