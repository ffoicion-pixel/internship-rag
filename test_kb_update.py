from app.embedding import ROOT
from app.sync import sync
from app.vector_store import VectorStore

OLD = "实习报告至少要写多少字、配几张图？"
NEW = ["统计汇总页需要手工录入每次协作吗？", "路演最后一页应该放什么内容？"]


def check(vs, question):
    result = vs.search(question, 1)[0]
    print(f'查询 {question}  →  {result["id"]}  距离 {result["distance"]:.4f}')
    print(result["text"].splitlines()[1])
    assert result["text"].splitlines()[0] == "问：" + question


def main():
    vs = VectorStore(ROOT / "chroma_db")
    before = vs.count()
    print(f"同步前 count() = {before}")
    print("knowledge_base/faq.txt  |  clear → load_from_directory → add_documents")
    count = sync(vs)
    print(f"同步后 count() = {count}")
    assert count in (87, 89)
    if count == 89:
        if before == 87:
            print(f"新增 {count - before} 条")
        for question in NEW:
            check(vs, question)
    check(vs, OLD)
    print("知识库检索检查通过")


if __name__ == "__main__":
    main()
