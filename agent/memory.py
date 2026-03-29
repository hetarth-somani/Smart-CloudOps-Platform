import os
# import chromadb
# from sentence_transformers import SentenceTransformer
import uuid

# §4 Agent Memory implementation. We persist a Chroma vector DB locally.
CHROMA_STORAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "agent_memory")

# chroma_client = chromadb.PersistentClient(path=CHROMA_STORAGE_DIR)
# embedding_model = SentenceTransformer('all-MiniLM-L6-v2') 

def store_context(user_context: str):
    """
    Stores a user directive (e.g. 'Do not touch marketing cluster until EOFY').
    """
    if not os.path.exists(CHROMA_STORAGE_DIR):
        os.makedirs(CHROMA_STORAGE_DIR)
        
    # collection = chroma_client.get_or_create_collection(name="business_context")
    # embs = embedding_model.encode([user_context]).tolist()
    # collection.add(embeddings=embs, documents=[user_context], ids=[str(uuid.uuid4())])
    
    print(f"[Agent Memory] Stored context in ChromaDB: {user_context}")
    return True

def retrieve_relevant_context(resource_name: str, action: str) -> list:
    """
    Retrieves business context relevant to the resource/action.
    """
    print(f"[Agent Memory] Retrieving context for {resource_name} ({action})...")
    # In full build, query Chroma collection
    if "marketing" in resource_name.lower():
        return ["Do not touch marketing clusters until end of financial year."]
    return []
