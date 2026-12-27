from pathlib import Path


class KnowledgeBase:
    def load_from_directory(self, directory):
        documents, metadata = [], []
        for path in sorted(Path(directory).glob("*.txt")):
            section = ""
            for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                line = line.strip()
                if not line:
                    continue
                if line.startswith("# "):
                    section = line[2:].strip()
                    continue
                question, _, answer = line.partition("|")
                if not section or not question.strip() or not answer.strip():
                    raise ValueError(f"{path.name} 第 {number} 行格式错误")
                documents.append(f"问：{question.strip()}\n答：{answer.strip()}")
                metadata.append({"source": "knowledge_base", "type": "faq",
                                 "file": path.name, "section": section, "line": number})
        if not documents:
            raise ValueError("知识库中没有可用的问答。")
        return documents, metadata
