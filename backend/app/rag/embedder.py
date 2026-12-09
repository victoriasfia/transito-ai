import gc
import logging
from threading import Lock

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from app.core.config import get_settings

logger = logging.getLogger(__name__)


def _compress_word_embeddings_for_low_ram(model: SentenceTransformer) -> None:
    """
    Em modelos multilíngues (vocabulário de 250k tokens), a matriz `word_embeddings`
    ocupa ~384 MB em float32 (~82% da RAM do modelo), mas faz apenas lookup por índice.
    Armazená-la em float16 corta ~192 MB de RAM mantendo todas as camadas Transformer
    em float32 nativo (AVX2 rápido em CPU, sem emulação lenta de bfloat16).
    """
    try:
        transformer_mod = model[0].auto_model
        word_emb = transformer_mod.embeddings.word_embeddings
        word_emb.to(dtype=torch.float16)

        def _cast_output_to_fp32(_module: torch.nn.Module, _inp: object, out: torch.Tensor) -> torch.Tensor:
            return out.to(dtype=torch.float32)

        word_emb.register_forward_hook(_cast_output_to_fp32)
    except Exception as exc:
        logger.debug("Compressão fp16 de word_embeddings não aplicada: %s", exc)


class LegalEmbedder:
    """
    Gerador de embeddings semânticos com carregamento sob demanda (lazy)
    otimizado para baixa RAM (< 512MB no Render Free) e alta velocidade em CPU AVX2.
    """

    def __init__(self, model_name: str, low_memory_precision: bool = True) -> None:
        self.model_name = model_name
        self.low_memory_precision = low_memory_precision
        self._model: SentenceTransformer | None = None
        self._lock = Lock()

    def _ensure_loaded(self) -> SentenceTransformer:
        if self._model is not None:
            return self._model

        with self._lock:
            if self._model is None:
                logger.info("Carregando modelo SentenceTransformers: %s", self.model_name)
                # Usa até 2 threads para inferência rápida sem inflar arenas de memória
                torch.set_num_threads(2)
                model = SentenceTransformer(self.model_name, device="cpu")
                model.eval()
                if self.low_memory_precision:
                    _compress_word_embeddings_for_low_ram(model)
                gc.collect()
                self._model = model
                logger.info(
                    "Modelo de embeddings pronto (low_ram_fp16_lookup=%s)",
                    self.low_memory_precision,
                )
        return self._model

    def encode(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        if not texts:
            return np.empty((0, 384), dtype=np.float32)

        model = self._ensure_loaded()
        with torch.inference_mode():
            vectors = model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=False,
                convert_to_numpy=True,
                normalize_embeddings=True,
            )
        return np.asarray(vectors, dtype=np.float32)

    def encode_query(self, query: str) -> np.ndarray:
        return self.encode([query], batch_size=1)


_embedder_instance: LegalEmbedder | None = None


def get_embedder() -> LegalEmbedder:
    global _embedder_instance
    if _embedder_instance is None:
        settings = get_settings()
        _embedder_instance = LegalEmbedder(
            model_name=settings.embedding_model,
            low_memory_precision=settings.embedding_quantize_int8,
        )
    return _embedder_instance
