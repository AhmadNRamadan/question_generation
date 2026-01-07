from sentence_transformers import SentenceTransformer
import numpy as np

_model = None

def get_embedder(model_name="all-MiniLM-L6-v2"):
    global _model
    if _model is None:
        _model = SentenceTransformer(model_name)
    return _model

def embed_texts(texts):
    """Return list of vectors (numpy arrays) for a list of texts."""
    model = get_embedder()

    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        batch_size=32
        )
    
    return embeddings