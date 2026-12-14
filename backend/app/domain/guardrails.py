import re

from app.schemas.chat import LegalSourceSchema
from app.schemas.infraction import InfractionItemSchema
from app.schemas.search import ProvisionSearchItem

INSUFFICIENT_EVIDENCE_MESSAGE = (
    "**Não encontrei no Código de Trânsito Brasileiro (CTB) dispositivos relacionados ao tema perguntado.**\n\n"
    "Tente reformular sua dúvida informando a situação de trânsito, a conduta ou o número do artigo que deseja consultar."
)

# Captura menções como "Art. 252, IV", "Art. 252, inciso IV", "Art. 165-A", "artigo 218"
CITED_ARTICLE_RE = re.compile(
    r"\bart(?:igo|\.)?\s*(\d+(?:-[A-Za-z])?)(?:º|°)?(?:\s*,\s*(?:inciso\s+)?([IVXLCDM]+|par[áa]grafo\s+[úu]nico|§\s*\d+º?))?",
    re.IGNORECASE,
)


def format_brl(value: float) -> str:
    """Formata valor monetário no padrão brasileiro (ex: 130.16 -> '130,16')."""
    formatted = f"{value:,.2f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def has_sufficient_evidence(
    provisions: list[ProvisionSearchItem],
    infractions: list[InfractionItemSchema],
    min_score: float,
) -> bool:
    """Verifica se há evidência normativa oficial acima do limiar mínimo de confiança."""
    if infractions:
        return True
    if not provisions:
        return False
    best_score = max(p.similarity_score for p in provisions)
    return best_score >= min_score


def _extract_cited_targets(answer_text: str | None) -> tuple[set[str], dict[str, set[str]]]:
    """
    Extrai quais artigos (e subdivisões/incisos específicos, se houver) foram efetivamente
    citados pelo assistente na resposta final, para filtrar ruídos do contexto nas fontes da UI.
    """
    cited_articles: set[str] = set()
    cited_subdivisions: dict[str, set[str]] = {}

    if not answer_text:
        return cited_articles, cited_subdivisions

    for match in CITED_ARTICLE_RE.finditer(answer_text):
        art_num = match.group(1).upper()
        cited_articles.add(art_num)
        sub = match.group(2)
        if sub:
            norm_sub = re.sub(r"\s+", " ", sub.strip()).upper()
            cited_subdivisions.setdefault(art_num, set()).add(norm_sub)

    return cited_articles, cited_subdivisions


def build_verified_sources(
    provisions: list[ProvisionSearchItem],
    infractions: list[InfractionItemSchema],
    max_sources: int = 5,
    answer_text: str | None = None,
) -> list[LegalSourceSchema]:
    """
    Constrói a lista auditável de fontes jurídicas estritamente a partir dos registros oficiais
    recuperados do banco, filtrando apenas os dispositivos efetivamente citados na resposta
    quando `answer_text` menciona artigos específicos (Regra 2: Filtro Rigoroso de Contexto).
    """
    cited_articles, cited_subdivisions = _extract_cited_targets(answer_text)

    filtered_infractions = infractions
    filtered_provisions = provisions

    if cited_articles:
        matching_infs: list[InfractionItemSchema] = []
        for inf in infractions:
            art = inf.article_number.upper()
            if art not in cited_articles:
                continue
            allowed_subs = cited_subdivisions.get(art)
            if allowed_subs and inf.subdivision:
                if inf.subdivision.upper() not in allowed_subs:
                    continue
            matching_infs.append(inf)

        matching_provs = [
            p for p in provisions if p.article_number.upper() in cited_articles
        ]

        if matching_infs or matching_provs:
            filtered_infractions = matching_infs
            filtered_provisions = matching_provs

    sources: list[LegalSourceSchema] = []
    seen_codes: set[str] = set()
    covered_articles: set[str] = set()

    for inf in filtered_infractions:
        code_label = f"{inf.article_code} do CTB"
        if code_label in seen_codes:
            continue
        seen_codes.add(code_label)
        covered_articles.add(inf.article_number.upper())

        sev_display = {
            "leve": "Leve",
            "media": "Média",
            "grave": "Grave",
            "gravissima": "Gravíssima",
        }.get(inf.severity, inf.severity)

        mult_str = f" ({inf.multiplier}x)" if inf.multiplier > 1 else ""
        pts_str = (
            "Suspensão direta da CNH"
            if inf.is_self_suspending
            else f"{inf.points} pontos"
        )
        sources.append(
            LegalSourceSchema(
                code=code_label,
                title=f"Infração {sev_display}{mult_str} — R$ {format_brl(inf.final_fine_brl)} ({pts_str})",
                reference=f"Lei nº 9.503/1997 (CTB) • Status: {inf.validity_status.capitalize()}",
                excerpt=inf.conduct_description[:420],
                source_url=inf.source_url,
                validity_status=inf.validity_status,
            )
        )
        if len(sources) >= max_sources:
            return sources

    for prov in filtered_provisions:
        # Se um inciso específico desse mesmo artigo já foi listado acima e há filtro de citação, evita redundância
        if cited_articles and prov.article_number.upper() in covered_articles:
            continue

        code_label = f"{prov.article_heading} do CTB"
        if code_label in seen_codes:
            continue
        seen_codes.add(code_label)

        law_note = f" ({prov.amending_laws[-1]})" if prov.amending_laws else ""
        title_text = prov.chapter or prov.category
        sources.append(
            LegalSourceSchema(
                code=code_label,
                title=f"{title_text} — {prov.category}",
                reference=f"Lei nº 9.503/1997{law_note} • Status: {prov.validity_status.capitalize()}",
                excerpt=prov.text_current[:450],
                source_url=prov.source_url,
                validity_status=prov.validity_status,
            )
        )
        if len(sources) >= max_sources:
            break

    return sources
