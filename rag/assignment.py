from .chunk_docs import chunk_docs
from .embedding import embed_texts
from .store import get_db_collection
from .similarity import retrieve_relevant_chunks
from dotenv import load_dotenv


load_dotenv()

def store(documents):
    chunks = chunk_docs(documents)
    ids_list = [f"chunk_{i}" for i in range(len(chunks))]
    text_list = []
    metadata_list = []
    for chunk in chunks:
        text_list.append(chunk["text"])
        metadata_list.append({
            'source': chunk['source'],
            'doc_id': chunk['doc_id'],
            'chunk_id': chunk['chunk_id']
        })
    vectors_list = embed_texts(text_list)
    collection = get_db_collection()
    collection.upsert(
        ids=ids_list,
        documents=text_list,
        metadatas=metadata_list,
        embeddings=vectors_list
    )
