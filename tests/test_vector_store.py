from core.document_loader import PageText
from core.text_chunker import chunk_pages
from core.vector_store import ChromaVectorStore


class FakeCollection:
    def __init__(self):
        self.records = {}
    def add(self, ids, documents, embeddings, metadatas):
        for item_id, doc, meta, embedding in zip(ids, documents, metadatas, embeddings):
            self.records[item_id] = {"document": doc, "metadata": meta, "embedding": embedding}
    def query(self, query_embeddings, n_results, where, include):
        records = [(key, value) for key, value in self.records.items() if value["metadata"].get("workspace_id") == where["workspace_id"]]
        records = records[:n_results]
        return {
            "ids": [[key for key, _ in records]],
            "documents": [[value["document"] for _, value in records]],
            "metadatas": [[value["metadata"] for _, value in records]],
            "distances": [[0.2 for _ in records]],
        }
    def delete(self, where):
        workspace = where["$and"][0]["workspace_id"]
        document = where["$and"][1]["document_id"]
        self.records = {k: v for k, v in self.records.items() if not (v["metadata"].get("workspace_id") == workspace and v["metadata"].get("document_id") == document)}
    def get(self, where, include):
        return {"ids": [k for k, v in self.records.items() if v["metadata"].get("workspace_id") == where["workspace_id"]], "metadatas": []}


class FakeClient:
    def __init__(self): self.collection = FakeCollection()
    def get_or_create_collection(self, **kwargs): return self.collection
    def heartbeat(self): return 1


def test_add_query_is_workspace_filtered_and_delete_is_scoped(tmp_path):
    client = FakeClient()
    vector = ChromaVectorStore(tmp_path / "chroma", client=client)
    chunks = chunk_pages([PageText(2, "A private chunk for this workspace.")], 100, 10)
    ids = vector.add_chunks("workspace_alpha_12345", "doc-a", "a.txt", chunks, [[0.1, 0.2]])
    assert len(ids) == 1
    assert vector.count_workspace("workspace_alpha_12345") == 1
    assert vector.count_workspace("workspace_beta_12345") == 0
    results = vector.query("workspace_alpha_12345", [0.1, 0.2], 3)
    assert results[0]["metadata"]["document_id"] == "doc-a"
    vector.delete_document("workspace_beta_12345", "doc-a")
    assert vector.count_workspace("workspace_alpha_12345") == 1
    vector.delete_document("workspace_alpha_12345", "doc-a")
    assert vector.count_workspace("workspace_alpha_12345") == 0
    assert vector.heartbeat()


def test_rejects_missing_workspace_filter(tmp_path):
    vector = ChromaVectorStore(tmp_path, client=FakeClient())
    try:
        vector.query("", [0.1], 1)
        assert False, "Expected workspace validation"
    except ValueError:
        pass


def test_vector_store_refuses_embedding_model_mismatch(tmp_path):
    class ExistingCollection(FakeCollection):
        def __init__(self):
            super().__init__()
            self.metadata = {"hnsw:space": "cosine", "embedding_model": "old-model"}
        def modify(self, metadata):
            self.metadata = metadata
    class ExistingClient(FakeClient):
        def __init__(self): self.collection = ExistingCollection()
    try:
        ChromaVectorStore(tmp_path / "chroma", client=ExistingClient(), embedding_model="new-model")
        assert False, "Expected embedding model mismatch error"
    except RuntimeError as exc:
        assert "fresh data directory" in str(exc)
