import hashlib
import json
import logging
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

import httpx

logger = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}


@dataclass
class CollectedDocument:
    norm_code: str
    official_number: str
    title: str
    issuing_body: str
    published_date: str
    source_url: str
    content_hash: str
    collected_at: str
    raw_html_path: str
    detected_encoding: str


def decode_planalto_bytes(raw_bytes: bytes, declared_encoding: str | None = None) -> tuple[str, str]:
    """
    Decodifica bytes de páginas legislativas do Planalto com segurança.
    A página l9503compilado.htm historicamente utiliza windows-1252 / iso-8859-1.
    """
    candidates = []
    if declared_encoding:
        candidates.append(declared_encoding)
    candidates.extend(["utf-8", "cp1252", "latin-1"])

    for enc in candidates:
        try:
            text = raw_bytes.decode(enc)
            # Valida se caracteres acentuados típicos do CTB decodificaram sem replacement
            if "\ufffd" not in text and ("Código" in text or "Trânsito" in text or "Art." in text):
                return text, enc
        except (UnicodeDecodeError, LookupError):
            continue

    return raw_bytes.decode("cp1252", errors="replace"), "cp1252"


def fetch_ctb_from_planalto(
    source_url: str,
    raw_dir: Path,
    force_download: bool = False,
    timeout_seconds: float = 45.0,
) -> tuple[str, CollectedDocument]:
    """
    Baixa o CTB compilado diretamente do Planalto, registra hash SHA-256 e salva cache auditável.
    Se já existir cópia local e `force_download=False`, reutiliza o arquivo validado.
    """
    raw_dir.mkdir(parents=True, exist_ok=True)
    html_path = raw_dir / "l9503compilado.html"
    manifest_path = raw_dir / "l9503compilado.manifest.json"

    if html_path.exists() and manifest_path.exists() and not force_download:
        logger.info("Utilizando cópia local auditada do CTB em %s", html_path)
        html_text = html_path.read_text(encoding="utf-8")
        manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
        return html_text, CollectedDocument(**manifest_data)

    logger.info("Coletando CTB oficial em %s ...", source_url)
    with httpx.Client(
        headers=DEFAULT_HEADERS,
        follow_redirects=True,
        timeout=timeout_seconds,
    ) as client:
        response = client.get(source_url)
        response.raise_for_status()
        raw_bytes = response.content
        declared_enc = response.encoding

    html_text, used_encoding = decode_planalto_bytes(raw_bytes, declared_enc)
    sha256_hash = hashlib.sha256(html_text.encode("utf-8")).hexdigest()
    collected_at = datetime.now(UTC).isoformat()

    html_path.write_text(html_text, encoding="utf-8")

    metadata = CollectedDocument(
        norm_code="LEI-9503-1997",
        official_number="Lei nº 9.503, de 23 de setembro de 1997",
        title="Código de Trânsito Brasileiro (CTB)",
        issuing_body="Presidência da República — Casa Civil (Planalto)",
        published_date="1997-09-24",
        source_url=source_url,
        content_hash=sha256_hash,
        collected_at=collected_at,
        raw_html_path=str(html_path),
        detected_encoding=used_encoding,
    )
    manifest_path.write_text(
        json.dumps(asdict(metadata), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    logger.info(
        "CTB coletado com sucesso (encoding=%s, sha256=%s..., chars=%d)",
        used_encoding,
        sha256_hash[:12],
        len(html_text),
    )
    return html_text, metadata
