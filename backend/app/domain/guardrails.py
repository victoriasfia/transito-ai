from app.schemas.chat import LegalSourceSchema
from app.schemas.infraction import InfractionItemSchema
from app.schemas.search import ProvisionSearchItem

INSUFFICIENT_EVIDENCE_MESSAGE = (
    "### Evidência Documental Insuficiente\n\n"
    "Não encontrei dispositivos vigentes suficientemente relacionados à sua pergunta "
    "na base oficial indexada (**Código de Trânsito Brasileiro — Lei nº 9.503/1997**).\n\n"
    "Por responsabilidade jurídica, este assistente **não emite respostas sem fundamentação normativa**. "
    "Tente reformular informando o tema de trânsito, a conduta ou o número do artigo do CTB."
)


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


def build_verified_sources(
    provisions: list[ProvisionSearchItem],
    infractions: list[InfractionItemSchema],
    max_sources: int = 5,
) -> list[LegalSourceSchema]:
    """
    Constrói a lista auditável de fontes jurídicas estritamente a partir dos registros oficiais
    recuperados do banco (impedindo que o LLM invente artigos, trechos ou URLs).
    """
    sources: list[LegalSourceSchema] = []
    seen_codes: set[str] = set()

    for inf in infractions:
        code_label = f"{inf.article_code} do CTB"
        if code_label in seen_codes:
            continue
        seen_codes.add(code_label)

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
                title=f"Infração {sev_display}{mult_str} — R$ {inf.final_fine_brl:.2f} ({pts_str})",
                reference=f"Lei nº 9.503/1997 (CTB) • Status: {inf.validity_status.capitalize()}",
                excerpt=inf.conduct_description[:420],
                source_url=inf.source_url,
                validity_status=inf.validity_status,
            )
        )
        if len(sources) >= max_sources:
            return sources

    for prov in provisions:
        code_label = f"{prov.article_heading} do CTB"
        if code_label in seen_codes:
            continue
        seen_codes.add(code_label)

        law_note = (
            f" ({prov.amending_laws[-1]})" if prov.amending_laws else ""
        )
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
