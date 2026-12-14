from core.embeddings import SentenceTransformerEmbedder


class FakeMatrix(list):
    def tolist(self): return list(self)

class FakeModel:
    def encode(self, texts, normalize_embeddings, convert_to_numpy):
        assert normalize_embeddings is True
        assert convert_to_numpy is True
        return FakeMatrix([[float(len(text)), 1.0] for text in texts])


def test_embedding_adapter_uses_local_model_interface():
    adapter = SentenceTransformerEmbedder("local-test-model", download_enabled=False)
    adapter._model = FakeModel()
    assert adapter.embed_texts(["a", "abcd"]) == [[1.0, 1.0], [4.0, 1.0]]
    assert adapter.embed_query("abc") == [3.0, 1.0]
    assert adapter.embed_texts([]) == []
