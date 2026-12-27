from pathlib import Path

import chromadb

from .embedding import bge


class VectorStore:
    def __init__(self, path="./chroma_db", name="internship_kb"):
        self.path = Path(path).resolve()
        self.client = chromadb.PersistentClient(path=str(self.path))
        self.collection = self.client.get_or_create_collection(
            name=name, embedding_function=bge(), metadata={"hnsw:space": "cosine"}
        )

    def clear(self):
        ids = self.collection.get(include=[])["ids"]
        if ids:
            self.collection.delete(ids=ids)

    def count(self):
        return self.collection.count()

    def add_documents(self, documents, metadatas=None):
        if metadatas is not None and len(metadatas) != len(documents):
            raise ValueError("文档和元数据数量必须一致")
        if not documents:
            return
        offset = self.count()
        self.collection.add(
            ids=[f"faq-{n:03d}" for n in range(offset + 1, offset + len(documents) + 1)],
            documents=documents,
            metadatas=metadatas,
        )

    def search(self, query, k=2):
        if not query.strip() or k < 1 or not self.count():
            return []
        results = self.collection.query(
            query_texts=[query], n_results=min(k, self.count()),
            include=["documents", "distances", "metadatas"],
        )
        return [
            {
                "text": text,
                "distance": results["distances"][0][i],
                "id": results["ids"][0][i],
                "metadata": results["metadatas"][0][i] or {},
            }
            for i, text in enumerate(results["documents"][0])
        ]
