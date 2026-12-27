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

在项目根目录运行以下命令。练习 1 的第二条命令检查新进程能否读取持久化记录。练习 2 检查两条检索结果的 source 和 type。

```powershell
.\.venv\Scripts\python app/test_chroma_basic.py
.\.venv\Scripts\python app/test_chroma_basic.py --check
.\.venv\Scripts\python test_rag_full.py
.\.venv\Scripts\python test_kb_update.py
```

练习 3 的最终版本包含 89 条问答。若需复现 87 → 89，请关闭客服，在独立副本中先删除 `knowledge_base/faq.txt` 末尾的两组标题及问答，运行 `test_kb_update.py`。再从 Git 恢复原文件，重新运行同一脚本，检查两条新问题与旧问题的命中情况。

每行以 `|` 分隔问题和答案，章节标题以 `# ` 开头。同步会重建实习向量库，检索按余弦距离排序，数值越小越相近。
