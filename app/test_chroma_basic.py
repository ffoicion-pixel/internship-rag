"""从项目根目录运行 python app/test_chroma_basic.py。"""
import argparse

import chromadb

if __package__:
    from .embedding import bge
else:
    from embedding import bge


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="只检查上次运行的持久化数据")
    args = parser.parse_args()
    client = chromadb.PersistentClient(path="./chroma_db_test")
    collection = client.get_or_create_collection(
        name="practice_kb", embedding_function=bge(),
        metadata={"hnsw:space": "cosine"},
    )
    print("practice_kb  |  ./chroma_db_test  |  BGE-small-zh-v1.5")
    print(f"启动时 count() = {collection.count()}")
    if args.check:
        saved = collection.get()
        print("重启后保留的文档", saved["documents"])
        assert collection.count() == 2 and "return" in saved["ids"]
        print("持久化检查通过")
        return

    old_ids = collection.get(include=[])["ids"]
    if old_ids:
        collection.delete(ids=old_ids)
    print(f"清空后 count() = {collection.count()}")
    docs = [
        "退货政策：7天内可无理由退货。",
        "换货政策：15天内可换货。",
        "发货时间：24小时内发货。",
    ]
    collection.add(ids=["return", "exchange", "shipping"], documents=docs)
    print(f"添加后 count() = {collection.count()}")
    assert collection.count() == 3
    results = collection.query(query_texts=["怎么退货？"], n_results=2)
    print("查询「怎么退货？」  top_k = 2")
    for n, (text, distance) in enumerate(zip(results["documents"][0], results["distances"][0]), 1):
        print(f"  {n}. {text}  distance = {distance:.4f}")
    assert len(results["ids"][0]) == 2 and results["ids"][0][0] == "return"
    removed = results["ids"][0][1]
    collection.delete(ids=[removed])
    print(f"删除第 2 条（id={removed}）后 count() = {collection.count()}")
    assert collection.count() == 2
    print("增删查检查通过")


if __name__ == "__main__":
    main()
