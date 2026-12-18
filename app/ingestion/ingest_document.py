
import uuid
import os

from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct

from ..services.document_processor import (
    extract_text,
    clean_text,
    chunk_text
)

from ..services.embedding_service import generate_embeddings


# ---------------------------------------
# Qdrant Client
# ---------------------------------------

client = QdrantClient(
    host=os.getenv("QDRANT_HOST", "localhost"),
    port=int(os.getenv("QDRANT_PORT", 6333))
)


# ---------------------------------------
# Collection Configuration
# ---------------------------------------

collection_name = "knowledge_v1"


if not client.collection_exists(collection_name):
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(
            size=384,
            distance=Distance.COSINE
        )
    )


# ---------------------------------------
# Document Ingestion
# ---------------------------------------

def ingest_document(file_path, metadata):

    # 1. Extract text
    raw_text = extract_text(file_path)

    # 2. Clean extracted text
    cleaned_text = clean_text(raw_text)

    # 3. Split text into chunks
    chunks = chunk_text(cleaned_text)

    # 4. Extract only text from chunks
    chunk_texts = [
        chunk["text"]
        for chunk in chunks
    ]

    # 5. Generate embeddings
    embeddings = generate_embeddings(chunk_texts)

    # 6. Create Qdrant points
    points = []

    for chunk_index, (chunk, embedding) in enumerate(
        zip(chunks, embeddings)
    ):

        point = PointStruct(
            id=str(uuid.uuid4()),

            vector=embedding.tolist(),

            payload={
                "text": chunk["text"],
                "document_id": metadata["document_id"],
                "chunk_index": chunk_index,
                "department": metadata["department"],
                "source": metadata["source"],
                "file_type": metadata["file_type"],
                "page": chunk["page"]
            }
        )

        points.append(point)

    # 7. Store points in Qdrant
    client.upsert(
        collection_name=collection_name,
        points=points
    )