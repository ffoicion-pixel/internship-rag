from functools import lru_cache
from threading import Lock

from llama_cpp import Llama

from .embedding import MODELS

_lock = Lock()


@lru_cache(maxsize=1)
def model():
    return Llama(model_path=str(MODELS / "qwen.gguf"), n_ctx=2048,
                 n_threads=6, verbose=False)


def answer(vs, question):
    hits = vs.search(question, 3)
    if not hits or hits[0]["distance"] > 0.55:
        return "实习资料里没有找到相关说明。可以换个问法，或询问报告、录屏和提交要求。", []
    # 原题命中时直接引用资料，保留“至少”“不超过”等限制条件。
    for hit in hits:
        title, _, reply = hit["text"].partition("\n答：")
        if title == "问：" + question.strip():
            return reply, [hit]
    # 只把与首条相近的资料片段交给模型，避免混入不相关的规定。
    sources = [h for h in hits if h["distance"] <= hits[0]["distance"] + 0.09]
    context = "\n\n".join(h["text"] for h in sources)
    prompt = (
        "你是毕业实习问答助手。仅根据资料回答问题，直接用简洁的中文作答。"
        "准确保留数字、单位和文件格式。如资料不包含答案，回答“资料中未说明”。"
    )
    with _lock:
        response = model().create_chat_completion(
            messages=[{"role": "system", "content": prompt},
                      {"role": "user", "content": f"资料：\n{context}\n\n问题：{question}"}],
            temperature=0, max_tokens=180,
        )
    text = response["choices"][0]["message"]["content"].strip()
    return text, sources
