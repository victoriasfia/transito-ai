import json
import logging
from pathlib import Path
from threading import Lock

import faiss
import numpy as np

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class FaissVectorStore:
    """Gerencia o índice vetorial FAISS (similaridade de cosseno via IndexFlatIP)."""

    def __init__(self, indices_dir: Path, prefix: str = "ctb") -> None:
        self.indices_dir = indices_dir
        self.index_path = indices_dir / f"{prefix}.faiss"
        self.meta_path = indices_dir / f"{prefix}_meta.json"
        self._index: faiss.Index | None = None
        self._provision_uids: list[str] = []
        self._lock = Lock()

    @property
    def is_loaded(self) -> bool:
        return self._index is not None and len(self._provision_uids) > 0

    @property
    def total_vectors(self) -> int:
        if self._index is None:
            return 0
        return int(self._index.ntotal)

    def build_and_save(self, embeddings: np.ndarray, provision_uids: list[str]) -> None:
        if len(provision_uids) == 0 or embeddings.shape[0] == 0:
            raise ValueError("Não é possível criar índice FAISS sem vetores.")
        if embeddings.shape[0] != len(provision_uids):
            raise ValueError("Quantidade de embeddings difere da quantidade de UIDs.")

        vectors = np.ascontiguousarray(embeddings, dtype=np.float32)
        dimension = vectors.shape[1]

        index = faiss.IndexFlatIP(dimension)
        index.add(vectors)

        self.indices_dir.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(self.index_path))
        self.meta_path.write_text(
            json.dumps(
                {"dimension": dimension, "provision_uids": provision_uids},
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        with self._lock:
            self._index = index
            self._provision_uids = list(provision_uids)

        logger.info(
            "Índice FAISS salvo em %s (%d vetores, dim=%d)",
            self.index_path,
            index.ntotal,
            dimension,
        )

    def load_if_exists(self) -> bool:
        if self.is_loaded:
            return True
        if not self.index_path.exists() or not self.meta_path.exists():
            return False

        with self._lock:
            if self.is_loaded:
                return True
            self._index = faiss.read_index(str(self.index_path))
            meta = json.loads(self.meta_path.read_text(encoding="utf-8"))
            self._provision_uids = meta.get("provision_uids", [])
            logger.info(
                "Índice FAISS carregado de %s (%d vetores, dim=%d)",
                self.index_path.name,
                self._index.ntotal,
                self._index.d,
            )
            return True

    def search(self, query_vector: np.ndarray, top_k: int = 10) -> list[tuple[str, float]]:
        if not self.load_if_exists() or self._index is None:
            return []

        q_vec = np.ascontiguousarray(query_vector, dtype=np.float32)
        if q_vec.ndim == 1:
            q_vec = q_vec.reshape(1, -1)

        if q_vec.shape[1] != self._index.d:
            logger.warning(
                "Dimensão da query (%d) difere do índice FAISS (%d).",
                q_vec.shape[1],
                self._index.d,
            )
            return []

        k = min(top_k, int(self._index.ntotal))
        if k <= 0:
            return []

        scores, indices = self._index.search(q_vec, k)
        results: list[tuple[str, float]] = []
        for idx, score in zip(indices[0], scores[0], strict=False):
            if 0 <= idx < len(self._provision_uids):
                results.append((self._provision_uids[idx], float(score)))
        return results


_vector_store: FaissVectorStore | None = None


def get_vector_store() -> FaissVectorStore:
    global _vector_store
    if _vector_store is None:
        settings = get_settings()
        prefix = "ctb_lsa" if settings.embedding_backend == "lsa" else "ctb"
        _vector_store = FaissVectorStore(settings.indices_dir, prefix=prefix)
        _vector_store.load_if_exists()
    return _vector_store
