from app.domain.guardrails import build_verified_sources, has_sufficient_evidence
from app.processing.ctb_parser import parse_ctb_html
from app.processing.infraction_extractor import extract_infractions_from_provisions
from app.schemas.search import ProvisionSearchItem

SAMPLE_PLANALTO_HTML = """
<html><body>
<p>CAPÍTULO II DO SISTEMA NACIONAL DE TRÂNSITO</p>
<p>Art. 7º Compõem o Sistema Nacional de Trânsito os seguintes órgãos:</p>
<p>I - o Conselho Nacional de Trânsito - CONTRAN;</p>
<p>Art. 7 o -A. A autoridade portuária poderá celebrar convênios. (Incluído pela Lei nº 12.058, de 2009)</p>
<p>Art. 11. (VETADO)</p>
<p>Art. 112. (Revogado pela Lei nº 9.792, de 1999)</p>
<p>CAPÍTULO XV DAS INFRAÇÕES</p>
<p>Art. 165-A. Recusar-se a ser submetido a teste que permita certificar influência de álcool: (Incluído pela Lei nº 13.281, de 2016)</p>
<p>Infração - gravíssima;</p>
<p>Penalidade - multa (dez vezes) e suspensão do direito de dirigir por 12 (doze) meses;</p>
<p>Medida administrativa - recolhimento do documento de habilitação, observado o § 4<s>º</s> do art. 270.</p>
<p>Art. 218. Transitar em velocidade superior à máxima permitida:</p>
<p>I - quando a velocidade for superior à máxima em até 20%:</p>
<p>Infração - média;</p>
<p>Penalidade - multa;</p>
<p>III - quando a velocidade for superior à máxima em mais de 50%:</p>
<p>Infração - gravíssima; (Redação dada pela Lei nº 14.071, de 2020)</p>
<p>Penalidade - multa (três vezes) e suspensão do direito de dirigir.</p>
</body></html>
"""


def test_parse_ctb_separates_active_vetoed_and_revoked() -> None:
    provisions = parse_ctb_html(
        SAMPLE_PLANALTO_HTML,
        "https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm",
    )
    by_num = {p.article_number: p for p in provisions}

    assert "7" in by_num and by_num["7"].validity_status == "vigente"
    assert "7-A" in by_num and by_num["7-A"].article_heading == "Art. 7º-A"
    assert by_num["11"].validity_status == "vetado"
    assert by_num["112"].validity_status == "revogado"
    # Garante que <s>º</s> do Planalto foi preservado como "§ 4º" e não descartado
    assert "§ 4º do art. 270" in by_num["165-A"].text_current


def test_infraction_extractor_calculates_fines_multipliers_and_suspension() -> None:
    provisions = parse_ctb_html(
        SAMPLE_PLANALTO_HTML,
        "https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm",
    )
    infractions = extract_infractions_from_provisions(provisions)
    by_uid = {i.infraction_uid: i for i in infractions}

    bafometro = by_uid["CTB:ART-165-A"]
    assert bafometro.severity == "gravissima"
    assert bafometro.multiplier == 10
    assert bafometro.final_fine_brl == 2934.70
    assert bafometro.is_self_suspending is True

    vel_media = by_uid["CTB:ART-218:I"]
    assert vel_media.severity == "media"
    assert vel_media.points == 4
    assert vel_media.final_fine_brl == 130.16
    assert vel_media.is_self_suspending is False

    vel_50 = by_uid["CTB:ART-218:III"]
    assert vel_50.multiplier == 3
    assert vel_50.final_fine_brl == 880.41
    assert vel_50.is_self_suspending is True


def test_guardrails_blocks_low_score_and_formats_sources() -> None:
    low_prov = ProvisionSearchItem(
        provision_uid="CTB:ART-1",
        article_number="1",
        article_heading="Art. 1º",
        chapter="CAPÍTULO I",
        category="Disposições Preliminares",
        validity_status="vigente",
        text_current="O trânsito de qualquer natureza rege-se por este Código.",
        source_url="https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm#art1",
        similarity_score=0.18,
    )
    assert has_sufficient_evidence([low_prov], [], min_score=0.36) is False

    high_prov = low_prov.model_copy(update={"similarity_score": 0.72})
    assert has_sufficient_evidence([high_prov], [], min_score=0.36) is True
    sources = build_verified_sources([high_prov], [])
    assert len(sources) == 1
    assert sources[0].code == "Art. 1º do CTB"



def test_compact_format_and_strict_source_filtering() -> None:
    from app.llm.orchestrator import _synthesize_extractive_markdown, clean_response_formatting
    from app.llm.prompts import build_system_prompt
    from app.llm.tools import ToolExecutionContext
    from app.schemas.infraction import InfractionItemSchema

    prompt = build_system_prompt()
    assert "Sem rodeios ou títulos genéricos" in prompt
    assert "**Natureza:**" in prompt

    inf_252_i = InfractionItemSchema(
        infraction_uid="CTB:ART-252:I",
        article_number="252",
        article_code="Art. 252, I",
        subdivision="I",
        conduct_description="Dirigir o veículo: com o braço do lado de fora",
        severity="media",
        points=4,
        multiplier=1,
        base_fine_brl=130.16,
        final_fine_brl=130.16,
        penalties_raw="multa",
        administrative_measures_raw=None,
        is_self_suspending=False,
        category="Infrações de Circulação",
        validity_status="vigente",
        source_url="https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm#art252",
    )
    inf_252_iv = inf_252_i.model_copy(
        update={
            "infraction_uid": "CTB:ART-252:IV",
            "article_code": "Art. 252, IV",
            "subdivision": "IV",
            "conduct_description": "Dirigir o veículo: usando calçado que não se firme nos pés",
        }
    )
    unrelated_prov = ProvisionSearchItem(
        provision_uid="CTB:ART-181",
        article_number="181",
        article_heading="Art. 181",
        chapter="CAPÍTULO XV",
        category="Estacionamento",
        validity_status="vigente",
        text_current="Estacionar o veículo...",
        source_url="https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm#art181",
        similarity_score=0.52,
    )

    ctx = ToolExecutionContext(db=None)  # type: ignore[arg-type]
    ctx.add_provisions([unrelated_prov])
    ctx.add_infractions([inf_252_iv])
    extractive = _synthesize_extractive_markdown(ctx, user_message="Multa por calçado solto")
    assert extractive.startswith("> **Art. 252, IV do CTB**")
    assert "Dispositivos Legais Vigentes" not in extractive
    assert "Fundamentação no Código de Trânsito Brasileiro" not in extractive

    dirty = "**Sim**, é permitido.\n\n#### Dispositivos Legais Vigentes\nTexto longo..."
    assert clean_response_formatting(dirty) == "**Sim**, é permitido."

    filtered = build_verified_sources(
        [unrelated_prov],
        [inf_252_i, inf_252_iv],
        answer_text="**Sim**, permitido.\n\n- **Art. 252, IV do CTB:** veda apenas calçado solto.",
    )
    assert len(filtered) == 1
    assert filtered[0].code == "Art. 252, IV do CTB"
