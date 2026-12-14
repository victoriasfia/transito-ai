import os

os.environ.setdefault("APP_ENV", "test")

from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, patch

from httpx import ASGITransport, AsyncClient

from app.db.session import get_db
from app.llm.orchestrator import generate_grounded_chat_reply
from app.main import app
from app.schemas.infraction import InfractionItemSchema
from app.schemas.search import ProvisionSearchItem


class FakeGroqFunctionCallingClient:
    """Mock determinístico do GroqCloud validando o fluxo de Function Calling."""

    def __init__(self) -> None:
        self.calls = 0

    async def create_completion(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> Any:
        self.calls += 1
        if self.calls == 1 and tools:
            tool_call = SimpleNamespace(
                id="call_ctb_218",
                function=SimpleNamespace(
                    name="consultar_infracoes_ctb",
                    arguments='{"situacao_ou_termo": "velocidade acima de 50%", "artigo": "218"}',
                ),
            )
            msg = SimpleNamespace(content="", tool_calls=[tool_call])
            return SimpleNamespace(choices=[SimpleNamespace(message=msg)])

        msg = SimpleNamespace(
            content=(
                "Conforme o **Art. 218, III do CTB**, transitar em velocidade superior à máxima "
                "em mais de 50% configura infração **gravíssima (3x)** no valor de **R$ 880,41** "
                "e suspensão imediata do direito de dirigir."
            ),
            tool_calls=None,
        )
        return SimpleNamespace(choices=[SimpleNamespace(message=msg)])


SAMPLE_INF_218 = InfractionItemSchema(
    infraction_uid="CTB:ART-218:III",
    article_number="218",
    article_code="Art. 218, III",
    subdivision="III",
    conduct_description="Transitar em velocidade superior à máxima em mais de 50%",
    severity="gravissima",
    points=0,
    multiplier=3,
    base_fine_brl=293.47,
    final_fine_brl=880.41,
    penalties_raw="multa (três vezes) e suspensão do direito de dirigir",
    administrative_measures_raw=None,
    is_self_suspending=True,
    category="Velocidade",
    validity_status="vigente",
    source_url="https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm#art218",
)

SAMPLE_PROV_261 = ProvisionSearchItem(
    provision_uid="CTB:ART-261",
    article_number="261",
    article_heading="Art. 261",
    chapter="CAPÍTULO XVI - DAS PENALIDADES",
    category="Penalidades",
    validity_status="vigente",
    text_current="Art. 261. A penalidade de suspensão do direito de dirigir será imposta...",
    amending_laws=["Lei nº 14.071, de 2020"],
    has_revoked_history=True,
    source_url="https://www.planalto.gov.br/ccivil_03/leis/l9503compilado.htm#art261",
    similarity_score=0.84,
)


async def test_function_calling_orchestrator_with_mocked_groq() -> None:
    fake_db = AsyncMock()
    mock_llm = FakeGroqFunctionCallingClient()

    with patch(
        "app.llm.tools.query_infractions",
        new=AsyncMock(return_value=[SAMPLE_INF_218]),
    ):
        reply = await generate_grounded_chat_reply(
            db=fake_db,
            user_message="Qual a multa por exceder a velocidade em mais de 50%?",
            llm_client=mock_llm,
        )

    assert mock_llm.calls == 2
    assert "consultar_infracoes_ctb" in reply.tools_used
    assert reply.has_sufficient_evidence is True
    assert "Art. 218, III" in reply.content
    assert len(reply.sources) == 1
    assert reply.sources[0].code == "Art. 218, III do CTB"


async def test_api_search_and_infractions_endpoints_with_overrides() -> None:
    async def _override_db():
        yield AsyncMock()

    app.dependency_overrides[get_db] = _override_db
    try:
        with (
            patch(
                "app.api.v1.search.retrieve_provisions",
                new=AsyncMock(return_value=[SAMPLE_PROV_261]),
            ),
            patch(
                "app.api.v1.infractions.query_infractions",
                new=AsyncMock(return_value=[SAMPLE_INF_218]),
            ),
        ):
            transport = ASGITransport(app=app)
            async with AsyncClient(transport=transport, base_url="http://test") as client:
                s_resp = await client.get("/api/v1/search?q=suspensao+pontos+cnh")
                assert s_resp.status_code == 200
                assert s_resp.json()["results"][0]["article_number"] == "261"

                i_resp = await client.get("/api/v1/infractions?article=218")
                assert i_resp.status_code == 200
                assert i_resp.json()["results"][0]["final_fine_brl"] == 880.41
    finally:
        app.dependency_overrides.clear()



async def test_groq_synthesis_survives_tool_use_failed_error() -> None:
    """Se a etapa de tool_calls da Groq falhar (400 tool_use_failed), a síntese final na Groq ainda deve ocorrer."""

    class ToolFailThenSynthesizeClient:
        def __init__(self) -> None:
            self.calls = 0

        async def create_completion(
            self,
            messages: list[dict[str, Any]],
            tools: list[dict[str, Any]] | None = None,
        ) -> Any:
            self.calls += 1
            if tools:
                raise RuntimeError("tool_use_failed")
            msg = SimpleNamespace(
                content=(
                    "**Sim**, a autuação pode ser questionada em recurso administrativo caso a manobra "
                    "tenha ocorrido exclusivamente para abrir passagem a veículo de socorro em serviço de urgência.\n\n"
                    "- **Art. 29, VII do CTB:** ambulâncias em serviço de urgência gozam de prioridade de trânsito, sendo dever dos demais condutores deixar livre a passagem."
                ),
                tool_calls=None,
            )
            return SimpleNamespace(choices=[SimpleNamespace(message=msg)])

    fake_db = AsyncMock()
    client = ToolFailThenSynthesizeClient()

    with (
        patch(
            "app.llm.orchestrator.retrieve_provisions",
            new=AsyncMock(return_value=[SAMPLE_PROV_261]),
        ),
        patch(
            "app.llm.orchestrator.query_infractions",
            new=AsyncMock(return_value=[]),
        ),
    ):
        reply = await generate_grounded_chat_reply(
            db=fake_db,
            user_message="Se eu fizer uma conversão proibida para dar passagem a uma ambulância, posso anular a multa?",
            llm_client=client,
        )

    assert client.calls == 2
    assert reply.content.startswith("**Sim**")
    assert "Dispositivos Legais Vigentes" not in reply.content
