from functools import lru_cache
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"


class BGE:
    """BGE-small-zh-v1.5 的 CLS 向量，归一化后用于余弦检索。"""

    def __init__(self):
        self.tokenizer = Tokenizer.from_file(str(MODELS / "tokenizer.json"))
        self.tokenizer.enable_truncation(max_length=512)
        self.tokenizer.enable_padding()
        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        self.session = ort.InferenceSession(
            str(MODELS / "model.onnx"), options, providers=["CPUExecutionProvider"]
        )

    def __call__(self, input):
        tokens = self.tokenizer.encode_batch(list(input))
        inputs = {
            "input_ids": [t.ids for t in tokens],
            "attention_mask": [t.attention_mask for t in tokens],
            "token_type_ids": [t.type_ids for t in tokens],
        }
        feed = {i.name: np.asarray(inputs[i.name], dtype=np.int64)
                for i in self.session.get_inputs()}
        vectors = self.session.run(None, feed)[0][:, 0, :]
        return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

    def embed_query(self, input):
        return self(["为这个句子生成表示以用于检索相关文章：" + q for q in input])

    @staticmethod
    def name():
        return "bge-small-zh-v1.5"

    def get_config(self):
        return {}

    @staticmethod
    def build_from_config(config):
        return bge()

    def is_legacy(self):
        return False


@lru_cache(maxsize=1)
def bge():
    return BGE()
