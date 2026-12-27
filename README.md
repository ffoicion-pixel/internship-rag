# 毕业实习问答助手

Streamlit 智能客服和三项 Chroma 练习共用一套检索逻辑。使用 BGE-small-zh-v1.5 生成中文向量，ChromaDB 持久化存储，Qwen2.5-1.5B-Instruct 在本地 CPU 上生成回答。在线下载模型后可离线使用。

完全匹配知识库问题时直接引用答案，保留字数、图片数量等限制条件。其他问题由模型根据检索片段回答。

## 资料来源

原始课程项目和 FAQ 未提供。根据实习成果物压缩包中的学生交付清单、毕业实习报告模板、项目实训 AI 使用记录表、路演 PPT 模板整理了首批 87 条问答，之后补充了统计汇总和路演结束页两条问答。退换货和发货政策来自练习题，使用独立的测试库。

## 运行

在项目根目录用 Windows PowerShell 执行以下命令。测试环境为 Python 3.12 x64。

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python download_models.py
.\.venv\Scripts\python -m streamlit run streamlit_app.py
```

首次下载约 1.14 GB。浏览器打开 http://127.0.0.1:8501 。首次启动时自动建库，已有库可用 `python -m app.sync` 重新同步。选择“向量库数据”可以浏览实际的 SQLite 表 `embedding_metadata`，每条 FAQ 的来源、类型、文件、章节、行号各占一行。点击回答下方的来源可查看检索原文。

## 三项练习

以下命令在已激活上述虚拟环境的项目根目录执行。

```powershell
python app/test_chroma_basic.py
python app/test_chroma_basic.py --check
python test_rag_full.py
python test_kb_update.py
```

1. 第一条命令每次清空 `practice_kb`，写入三条政策，查询“怎么退货？”，删除排名第二的记录。第二条命令在新进程中读取同一数据库，检查保留的两条记录。
2. `test_rag_full.py` 验证两条检索结果均含 `source=knowledge_base` 和 `type=faq`。Git 初始提交 e6fa7c3 可查看修改前的实现。
3. 最终版本包含 89 条问答。要重现 87 → 89，请先关闭客服并在独立副本中执行以下命令，使用 Git 历史中的初始 FAQ，再恢复最终版。该测试会重建本地实习库。

```powershell
git restore --source=701e596 -- knowledge_base/faq.txt
python test_kb_update.py
git restore --source=HEAD -- knowledge_base/faq.txt
python test_kb_update.py
```

`knowledge_base/faq.txt` 中每个章节由 `# 章节名` 标识，每行用竖线分隔问题和答案。同步时通过 `KnowledgeBase.load_from_directory` 读取所有文件并检查格式，随后清空集合并重新写入文档及元数据。检索使用余弦距离，数值越小越相近。
