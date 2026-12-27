import json

from app.vector_store import VectorStore


def main():
    vs = VectorStore("./chroma_db_metadata", "policy_faq")
    vs.clear()
    docs = ["退货政策：7天内可无理由退货。", "换货政策：15天内可换货。", "发货时间：24小时内发货。"]
    metadata = {"source": "knowledge_base", "type": "faq"}
    vs.add_documents(docs, metadatas=[metadata.copy() for _ in docs])
    print('vs.search("怎么退货？", 2)')
    results = vs.search("怎么退货？", 2)
    assert len(results) == 2 and results[0]["text"] == docs[0]
    for result in results:
        assert result["metadata"] == metadata
        print(json.dumps(result, ensure_ascii=False, indent=2))
    print("返回字段", ", ".join(results[0]))
    print("两条结果的 source 和 type 均已验证")


if __name__ == "__main__":
    main()
