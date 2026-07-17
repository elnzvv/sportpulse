import time
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from sentence_transformers import SentenceTransformer

qdrant_client = QdrantClient(host="qdrant", port=6333)

COLLECTION_NAME = "sportpulse_news"


embedding_model = SentenceTransformer('all-MiniLM-L6-v2')

def get_qdrant_client(retries: int = 10, delay: int = 3) -> QdrantClient:
    for attempt in range(1, retries + 1):
        try:
            client = QdrantClient(host="qdrant", port=6333)
            client.get_collections()
            print(f"Qdrant-a qoşuldu (cəhd {attempt})")
            return client
        except Exception as e:
            print(f"Qdrant-a qoşulma cəhdi {attempt}/{retries} uğursuz oldu: {e}")
            if attempt == retries:
                raise
            time.sleep(delay)

qdrant_client = get_qdrant_client()


def init_collection():
    collections = qdrant_client.get_collections().collections
    exists = any(c.name == COLLECTION_NAME for c in collections)

    if not exists:
        qdrant_client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=384, distance=Distance.COSINE),
        )
        print(f"Qdrant collection '{COLLECTION_NAME}' yaradıldı.")
    else:
        print(f"Qdrant collection '{COLLECTION_NAME}' artıq mövcuddur.")


def get_embedding(text: str) -> list[float]:
    embedding = embedding_model.encode(text)
    return embedding.tolist()
def search_similar_news(query: str, limit: int = 5):
    query_embedding = get_embedding(query)

    results = qdrant_client.search(
        collection_name=COLLECTION_NAME,
        query_vector=query_embedding,
        limit=limit
    )

    return [
        {
            "title": r.payload["title"],
            "content": r.payload["content"],
            "topic": r.payload["topic"],
            "source_url": r.payload["source_url"],
            "score": r.score
        }
        for r in results
    ]