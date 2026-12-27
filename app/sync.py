from .embedding import ROOT
from .knowledge_base import KnowledgeBase
from .vector_store import VectorStore


def sync(vs):
    kb = KnowledgeBase()
    documents, metadatas = kb.load_from_directory(ROOT / "knowledge_base")
    vs.clear()
    vs.add_documents(documents, metadatas=metadatas)
    return vs.count()


if __name__ == "__main__":
    store = VectorStore(ROOT / "chroma_db")
    print(f"同步前 count() = {store.count()}")
    print(f"同步后 count() = {sync(store)}")
