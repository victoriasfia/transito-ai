import gc
import logging
import pickle
import re
from pathlib import Path
from threading import Lock
from typing import Protocol

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import Normalizer

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Expansão semântica de sinônimos coloquiais -> terminologia normativa do CTB
PORTUGUESE_TRAFFIC_SYNONYMS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bambul[âa]ncias?\b|\bbombeiros?\b|\bviaturas?\b|\bsirene\b|\bsocorro\b|\bemerg[êe]ncia\b", re.I), "ambulâncias socorro incêndio salvamento polícia prioridade trânsito passagem livre art 29 189"),
    (re.compile(r"\bdescal[çc][oa]\b|\bchinelo\b|\bsand[áa]lia\b|\brasteirinha\b|\bsalto\b|\btamanco\b|\bsapato\b", re.I), "usando calçado que não se firme nos pés comprometa utilização dos pedais dirigir art 252"),
    (re.compile(r"\bfumar\b|\bfumando\b|\bcigarro\b|\bcomer\b|\bcomendo\b", re.I), "dirigir veículo com apenas uma das mãos art 252"),
    (re.compile(r"\bbra[çc]o\s+(?:para|pra|do lado de)\s+fora\b", re.I), "dirigir veículo com o braço do lado de fora art 252"),
    (re.compile(r"\bpet\b|\bcachorro\b|\bgato\b|\banimal\b", re.I), "transportando animais esquerda entre braços pernas partes externas art 235 252"),
    (re.compile(r"\bfones?\b|\bheadphone\b|\bairpods?\b", re.I), "fones nos ouvidos conectados aparelhagem sonora telefone celular art 252"),
    (re.compile(r"\binsulfilm\b|\bpel[íi]cula\b|\bvidro escuro\b", re.I), "áreas envidraçadas visibilidade painéis películas refletivas art 230"),
    (re.compile(r"\bescapamento\b|\bdescarga livre\b|\bbarulho\b|\bsilenciador\b", re.I), "descarga livre silenciador de motor de explosão defeituoso deficiente inoperante art 230"),
    (re.compile(r"\bpneu careca\b|\bmau estado\b|\bestepe\b", re.I), "mau estado de conservação comprometendo segurança equipamento obrigatório art 230"),
    (re.compile(r"\bracha\b|\bpega\b|\bempinar\b|\bgrau\b|\bmanobra perigosa\b|\barrancada\b", re.I), "corrida disputa competição manobra perigosa arrancada brusca derrapagem uma roda art 173 174 175 244"),
    (re.compile(r"\bcinto\b|\bsem cinto\b", re.I), "deixar condutor passageiro usar cinto segurança art 65 167"),
    (re.compile(r"\bbanguela\b|\bponto morto\b|\bdesengrenado\b", re.I), "transitar com o veículo desengrenado em declive art 231"),
    (re.compile(r"\bcrlv\b|\blicenciamento\b|\bdocumento atrasado\b|\bipva\b", re.I), "veículo não esteja registrado devidamente licenciado documentos porte obrigatório art 130 133 230 232"),
    (re.compile(r"\bbaf[ôo]metro\b|\betil[ôo]metro\b|\blei seca\b|\bb[êe]bado\b", re.I), "álcool substância psicoativa teste art 165 165-A 277 306"),
    (re.compile(r"\bcadeirinha\b|\bbeb[êe] conforto\b|\bassento de eleva[çc][ãa]o\b", re.I), "crianças idade inferior dez anos banco traseiro retenção art 64 168"),
    (re.compile(r"\bsinal vermelho\b|\bfurar sinal\b|\bsem[áa]foro\b", re.I), "avançar sinal vermelho semáforo parada obrigatória art 208"),
    (re.compile(r"\bcelular\b|\bwhatsapp\b|\bsmartphone\b", re.I), "telefone celular fones ouvidos segurando manuseando art 252"),
    (re.compile(r"\bpontos?\b|\bpontua[çc][ãa]o\b|\bperder a carteira\b|\bsuspens[ãa]o\b", re.I), "pontos suspensão direito dirigir quarenta trinta vinte art 259 261"),
    (re.compile(r"\bvelocidade\b|\bradar\b|\bacima do limite\b", re.I), "velocidade superior máxima permitida vinte cinquenta por cento art 218"),
    (re.compile(r"\bmoto\b|\bmotociclista\b|\bgarupa\b|\bviseira\b", re.I), "motocicleta motoneta ciclomotor capacete segurança viseira art 244"),
    (re.compile(r"\bguincho\b|\bcal[çc]ada\b|\bvaga de idoso\b|\bpcd\b|\bfila dupla\b", re.I), "estacionar veículo passeio remoção vaga reservada art 181 271"),
    (re.compile(r"\bultrapassar\b|\bfaixa cont[íi]nua\b|\bacostamento\b", re.I), "ultrapassar contramão linha divisão fluxo acostamento art 193 202 203"),
    (re.compile(r"\bfarol\b|\bdrl\b|\brodovia de dia\b", re.I), "luz baixa acesa dia rodovias pista simples luzes rodagem diurna art 40 250"),
    (re.compile(r"\brecorrer\b|\brecurso\b|\badvert[êe]ncia\b|\bjari\b", re.I), "recurso defesa autuação jari advertência por escrito art 267 280 281 285"),
    (re.compile(r"\bppd\b|\bprovis[óo]ria\b|\brenovar cnh\b|\bcnh vencida\b", re.I), "permissão para dirigir carteira nacional habilitação validade trinta dias art 147 148 162"),
]


def expand_query_synonyms(text: str) -> str:
    extra_terms: list[str] = []
    for pattern, expansion in PORTUGUESE_TRAFFIC_SYNONYMS:
        if pattern.search(text):
            extra_terms.append(expansion)
    if not extra_terms:
        return text
    return f"{text} {' '.join(extra_terms)}"


class EmbedderProtocol(Protocol):
    @property
    def backend_name(self) -> str: ...

    def fit_and_encode(self, texts: list[str]) -> np.ndarray: ...

    def encode(self, texts: list[str], batch_size: int = 32) -> np.ndarray: ...

    def encode_query(self, query: str) -> np.ndarray: ...


LegalEmbedder = EmbedderProtocol


class LightweightLsaEmbedder:
    """
    Embedder semântico LSA (TF-IDF n-gramas + TruncatedSVD + normalização L2) para FAISS.
    Consome ~20 MB de RAM (contra ~1.3 GB do PyTorch), ideal para o limite de 512 MB do Render Free.
    """

    def __init__(self, indices_dir: Path, n_components: int = 256) -> None:
        self.model_path = indices_dir / "lsa_vectorizer.pkl"
        self.n_components = n_components
        self._pipeline = None
        self._lock = Lock()

    @property
    def backend_name(self) -> str:
        return "lsa_faiss_low_ram"

    def fit_and_encode(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, self.n_components), dtype=np.float32)

        tfidf = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            max_df=0.95,
            sublinear_tf=True,
            strip_accents="unicode",
            max_features=25000,
        )
        tfidf_matrix = tfidf.fit_transform(texts)
        max_k = min(self.n_components, tfidf_matrix.shape[0] - 1, tfidf_matrix.shape[1] - 1)
        max_k = max(max_k, 8)

        svd = TruncatedSVD(n_components=max_k, random_state=42)
        normalizer = Normalizer(copy=False)
        lsa = make_pipeline(svd, normalizer)
        dense_vectors = lsa.fit_transform(tfidf_matrix)

        full_pipeline = make_pipeline(tfidf, lsa)
        self.model_path.parent.mkdir(parents=True, exist_ok=True)
        with self.model_path.open("wb") as fp:
            pickle.dump(full_pipeline, fp)

        with self._lock:
            self._pipeline = full_pipeline

        return np.ascontiguousarray(dense_vectors, dtype=np.float32)

    def _ensure_loaded(self) -> bool:
        if self._pipeline is not None:
            return True
        if not self.model_path.exists():
            return False
        with self._lock:
            if self._pipeline is None and self.model_path.exists():
                with self.model_path.open("rb") as fp:
                    self._pipeline = pickle.load(fp)
        return self._pipeline is not None

    def encode(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        del batch_size
        if not texts:
            return np.empty((0, self.n_components), dtype=np.float32)
        if not self._ensure_loaded():
            return self.fit_and_encode(texts)
        vecs = self._pipeline.transform(texts)
        return np.ascontiguousarray(vecs, dtype=np.float32)

    def encode_query(self, query: str) -> np.ndarray:
        expanded = expand_query_synonyms(query)
        return self.encode([expanded])


class SentenceTransformerEmbedder:
    """
    Embedder denso com SentenceTransformers (imports de PyTorch 100% lazy para não
    consumir RAM caso o modo leve de cloud esteja ativo).
    """

    def __init__(self, model_name: str, low_memory_precision: bool = True) -> None:
        self.model_name = model_name
        self.low_memory_precision = low_memory_precision
        self._model = None
        self._lock = Lock()

    @property
    def backend_name(self) -> str:
        return f"sentence_transformers ({self.model_name})"

    def _ensure_loaded(self):
        if self._model is not None:
            return self._model

        with self._lock:
            if self._model is None:
                import torch
                from sentence_transformers import SentenceTransformer

                logger.info("Carregando SentenceTransformers: %s", self.model_name)
                torch.set_num_threads(2)
                model = SentenceTransformer(self.model_name, device="cpu")
                model.eval()
                if self.low_memory_precision:
                    try:
                        word_emb = model[0].auto_model.embeddings.word_embeddings
                        word_emb.to(dtype=torch.float16)
                        word_emb.register_forward_hook(
                            lambda _m, _i, out: out.to(dtype=torch.float32)
                        )
                    except Exception:
                        pass
                gc.collect()
                self._model = model
        return self._model

    def fit_and_encode(self, texts: list[str]) -> np.ndarray:
        return self.encode(texts, batch_size=24)

    def encode(self, texts: list[str], batch_size: int = 32) -> np.ndarray:
        if not texts:
            return np.empty((0, 384), dtype=np.float32)
        import torch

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


_embedder_instance: EmbedderProtocol | None = None


def get_embedder() -> EmbedderProtocol:
    global _embedder_instance
    if _embedder_instance is None:
        settings = get_settings()
        if settings.embedding_backend == "lsa":
            _embedder_instance = LightweightLsaEmbedder(settings.indices_dir)
        else:
            try:
                import sentence_transformers  # noqa: F401

                _embedder_instance = SentenceTransformerEmbedder(
                    model_name=settings.embedding_model,
                    low_memory_precision=settings.embedding_quantize_int8,
                )
            except ImportError:
                logger.info(
                    "sentence-transformers não instalado; utilizando LightweightLsaEmbedder para baixa RAM."
                )
                _embedder_instance = LightweightLsaEmbedder(settings.indices_dir)
    return _embedder_instance
