import chromadb
import os

_vector_db_client = None
_my_db_collection = None
PERSIST_DIR = os.path.abspath("chroma_persist")
def get_vector_db_client():
    global _vector_db_client

    if _vector_db_client is None:
        _vector_db_client = chromadb.PersistentClient(path=PERSIST_DIR)

    return _vector_db_client

def get_db_collection(my_db_collection_name = "my_demo_rag_collection"):
    global _my_db_collection
    
    if _my_db_collection is None:
        client = get_vector_db_client()
        existing_collections = [c.name for c in client.list_collections()]

        if my_db_collection_name in existing_collections:
            _my_db_collection = client.get_collection(name=my_db_collection_name)
        else:
            _my_db_collection = client.create_collection(name=my_db_collection_name)

    return _my_db_collection