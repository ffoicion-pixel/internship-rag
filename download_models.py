"""首次运行前下载本地模型，已下载的文件会跳过。"""
from pathlib import Path
from urllib.request import urlretrieve

MODELS = Path(__file__).resolve().parent / "models"
BGE = "https://huggingface.co/Xenova/bge-small-zh-v1.5/resolve/main/"
QWEN = "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/"
FILES = {
    "tokenizer.json": BGE + "tokenizer.json",
    "model.onnx": BGE + "onnx/model_quantized.onnx",
    "qwen.gguf": QWEN + "qwen2.5-1.5b-instruct-q4_k_m.gguf",
}


def main():
    MODELS.mkdir(exist_ok=True)
    for name, url in FILES.items():
        dest = MODELS / name
        if dest.is_file() and dest.stat().st_size:
            continue
        print("下载", name, flush=True)
        temporary = dest.with_suffix(".part")
        urlretrieve(url, temporary)
        temporary.replace(dest)


if __name__ == "__main__":
    main()
