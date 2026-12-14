"""Subject tagging with a local ONNX image classifier.

No model is bundled. Point it at an ONNX image classifier and a labels file
(one label per line) to enable tags. Without a model, tagging is skipped and
the rest of the app still works.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

INPUT_SIZE = 224
# ImageNet normalization, used by most ONNX image classifiers.
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


class Tagger:
    def __init__(self, model_path: Path, labels_path: Path, top_k: int = 3):
        import onnxruntime as ort
        self.session = ort.InferenceSession(str(model_path),
                                            providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.labels = [l.strip() for l in labels_path.read_text(encoding="utf-8").splitlines()
                       if l.strip()]
        self.top_k = top_k

    def _preprocess(self, rgb: np.ndarray) -> np.ndarray:
        img = Image.fromarray(rgb).resize((INPUT_SIZE, INPUT_SIZE))
        x = (np.asarray(img, dtype=np.float32) / 255.0 - MEAN) / STD
        return x.transpose(2, 0, 1)[None]

    def tag(self, rgb: np.ndarray) -> list[str]:
        logits = self.session.run(None, {self.input_name: self._preprocess(rgb)})[0][0]
        top = np.argsort(logits)[::-1][: self.top_k]
        return [self.labels[i] for i in top if i < len(self.labels)]
