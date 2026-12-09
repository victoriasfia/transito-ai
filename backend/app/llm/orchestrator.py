import json
import logging
import re
from dataclasses import dataclass
from typing import Any, Protocol

from groq import AsyncGroq
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.domain.guardrails import (
    INSUFFICIENT_EVIDENCE_MESSAGE,
    build_verified_sources,
    has_sufficient_evidence,
)
from app.domain.infractions_service import query_infractions
from app.llm.prompts import build_system_prompt
from app.llm.tools import (
    LEGAL_TOOLS_SCHEMA,
    ToolExecutionContext,
    execute_legal_tool,
)
from app.rag.retriever import retrieve_provisions
from app.schemas.chat import ChatHistoryItem, LegalSourceSchema

logger = logging.getLogger(__name__)

GREETING_RE = re.compile(
    r"^(oi|ol[áa]|bom dia|boa tarde|boa noite|tudo bem|opa)\W*$",
    re.IGNORECASE,
)


class ChatCompletionClientProtocol(Protocol):
    async def create_completion(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> Any: ...


class GroqCompletionAdapter:
    """Adaptador oficial para a API GroqCloud com suporte a Function Calling."""

    def __init__(self, settings: Settings) -> None:
        self._client = AsyncGroq(api_key=settings.groq_api_key)
        self._model = settings.groq_model
        self._temperature = settings.llm_temperature
        self._max_tokens = settings.llm_max_tokens

    async def create_completion(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
    ) -> Any:
        kwargs: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            "temperature": self._temperature,
            "max_tokens": self._max_tokens,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        return await self._client.chat.completions.create(**kwargs)


@dataclass
class OrchestratedReply:
    content: str
    sources: list[LegalSourceSchema]
    tools_used: list[str]
    has_sufficient_evidence: bool


def _synthesize_extractive_markdown(
    ctx: ToolExecutionContext,
    response_style: str = "detailed",
) -> str:
    """
    Síntese extrativa determinística fundamentada diretamente nos dispositivos do CTB.
    Utilizada quando GROQ_API_KEY ainda não foi preenchida no ambiente local ou como fallback seguro.
    """
    sections: list[str] = ["### Fundamentação no Código de Trânsito Brasileiro (CTB)"]

    if ctx.retrieved_infractions:
        top_infs = ctx.retrieved_infractions[:4]
        if response_style == "concise":
            inf = top_infs[0]
            pts = "suspensão direta da CNH" if inf.is_self_suspending else f"{inf.points} pontos"
            sections.append(
                f"Conforme o **{inf.article_code} do CTB**, a conduta configura infração **{inf.severity}** "
                f"com multa de **R$ {inf.final_fine_brl:.2f}** ({pts}). Penalidade: *{inf.penalties_raw}*."
            )
            return "\n\n".join(sections)

        sections.append("#### Infrações e Penalidades Identificadas")
        for inf in top_infs:
            pts_txt = (
                "Suspensão direta do direito de dirigir (autossuspensiva)"
                if inf.is_self_suspending
                else f"{inf.points} pontos na CNH"
            )
            mult_txt = f" (fator {inf.multiplier}x)" if inf.multiplier > 1 else ""
            medida_txt = (
                f"\n  * **Medida administrativa:** {inf.administrative_measures_raw}"
                if inf.administrative_measures_raw
                else ""
            )
            sections.append(
                f"* **{inf.article_code} do CTB** — {inf.conduct_description}\n"
                f"  * **Natureza:** {inf.severity.capitalize()}{mult_txt} | **Valor:** R$ {inf.final_fine_brl:.2f} | **Pontuação:** {pts_txt}\n"
                f"  * **Penalidade:** {inf.penalties_raw}{medida_txt}"
            )

    if ctx.retrieved_provisions:
        max_provs = 1 if response_style == "concise" else 3
        sections.append("#### Dispositivos Legais Vigentes")
        for prov in ctx.retrieved_provisions[:max_provs]:
            excerpt = prov.text_current
            if len(excerpt) > 750:
                excerpt = excerpt[:750].rsplit(" ", 1)[0] + "..."
            sections.append(
                f"**{prov.article_heading}** (*{prov.chapter or prov.category}*):\n> {excerpt}"
            )

    sections.append(
        "*Nota: Resposta gerada em modo extrativo local (defina `GROQ_API_KEY` no arquivo `.env` "
        "para ativar a síntese generativa com Function Calling via GroqCloud).*"
    )
    return "\n\n".join(sections)


async def generate_grounded_chat_reply(
    db: AsyncSession,
    user_message: str,
    history: list[ChatHistoryItem] | None = None,
    response_style: str = "detailed",
    settings: Settings | None = None,
    llm_client: ChatCompletionClientProtocol | None = None,
) -> OrchestratedReply:
    """
    Orquestra a resposta conversacional jurídica:
    1. Trata saudações curtas sem desperdiçar chamadas externas.
    2. Executa Function Calling com GroqCloud (ou pipeline híbrido determinístico caso sem chave).
    3. Aplica guardrails de evidência mínima e constrói fontes auditáveis diretamente do banco.
    """
    cfg = settings or get_settings()
    cleaned_msg = user_message.strip()

    if GREETING_RE.match(cleaned_msg):
        return OrchestratedReply(
            content=(
                "Olá! Sou o **TrânsitoAI**, assistente especializado na legislação de trânsito brasileira "
                "(**CTB — Lei nº 9.503/1997**).\n\n"
                "Você pode consultar artigos específicos, infrações, valores de multas, pontuação e suspensão da CNH "
                "ou normas gerais de circulação. Como posso ajudar?"
            ),
            sources=[],
            tools_used=[],
            has_sufficient_evidence=True,
        )

    ctx = ToolExecutionContext(db=db, top_k=cfg.rag_top_k)

    # Caminho 1: LLM via GroqCloud (ou cliente injetado em testes) com Function Calling
    active_llm = llm_client or (GroqCompletionAdapter(cfg) if cfg.has_groq_key else None)

    if active_llm is not None:
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": build_system_prompt(response_style)}
        ]
        for item in (history or [])[-6:]:
            messages.append({"role": item.role, "content": item.content})
        messages.append({"role": "user", "content": cleaned_msg})

        try:
            first_resp = await active_llm.create_completion(
                messages=messages,
                tools=LEGAL_TOOLS_SCHEMA,
            )
            assistant_msg = first_resp.choices[0].message
            tool_calls = getattr(assistant_msg, "tool_calls", None) or []

            if tool_calls:
                messages.append(
                    {
                        "role": "assistant",
                        "content": assistant_msg.content or "",
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments,
                                },
                            }
                            for tc in tool_calls
                        ],
                    }
                )
                for tc in tool_calls:
                    tool_result = await execute_legal_tool(
                        tool_name=tc.function.name,
                        raw_arguments=tc.function.arguments,
                        ctx=ctx,
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "name": tc.function.name,
                            "content": tool_result,
                        }
                    )
            else:
                # Garante fundamentação documental obrigatória mesmo se o modelo não disparar tool call
                provs = await retrieve_provisions(
                    db=db, query=cleaned_msg, top_k=cfg.rag_top_k, only_active=True
                )
                infs = await query_infractions(db=db, q=cleaned_msg, limit=5)
                ctx.add_provisions(provs)
                ctx.add_infractions(infs)
                ctx.tools_used.extend(["buscar_dispositivos_ctb", "consultar_infracoes_ctb"])

                if not has_sufficient_evidence(
                    ctx.retrieved_provisions, ctx.retrieved_infractions, cfg.rag_min_score
                ):
                    return OrchestratedReply(
                        content=INSUFFICIENT_EVIDENCE_MESSAGE,
                        sources=[],
                        tools_used=ctx.tools_used,
                        has_sufficient_evidence=False,
                    )

                evidence_blob = json.dumps(
                    {
                        "dispositivos": [
                            {"artigo": p.article_heading, "texto": p.text_current}
                            for p in ctx.retrieved_provisions[:4]
                        ],
                        "infracoes": [
                            {
                                "artigo": i.article_code,
                                "conduta": i.conduct_description,
                                "gravidade": i.severity,
                                "multa": i.final_fine_brl,
                                "penalidade": i.penalties_raw,
                            }
                            for i in ctx.retrieved_infractions[:4]
                        ],
                    },
                    ensure_ascii=False,
                )
                messages.append(
                    {
                        "role": "system",
                        "content": f"Responda estritamente com base nestas evidências oficiais do CTB:\n{evidence_blob}",
                    }
                )

            # Guardrail anti-alucinação antes da síntese final
            if not has_sufficient_evidence(
                ctx.retrieved_provisions, ctx.retrieved_infractions, cfg.rag_min_score
            ):
                return OrchestratedReply(
                    content=INSUFFICIENT_EVIDENCE_MESSAGE,
                    sources=[],
                    tools_used=ctx.tools_used,
                    has_sufficient_evidence=False,
                )

            final_resp = (
                await active_llm.create_completion(messages=messages, tools=None)
                if tool_calls or not assistant_msg.content
                else first_resp
            )
            final_text = (final_resp.choices[0].message.content or "").strip()
            sources = build_verified_sources(
                ctx.retrieved_provisions, ctx.retrieved_infractions
            )
            return OrchestratedReply(
                content=final_text or _synthesize_extractive_markdown(ctx, response_style),
                sources=sources,
                tools_used=ctx.tools_used,
                has_sufficient_evidence=True,
            )
        except Exception as exc:
            logger.warning(
                "Falha na chamada ao provedor LLM (%s); acionando síntese extrativa fundamentada.",
                exc,
            )

    # Caminho 2: Recuperação híbrida + síntese extrativa fundamentada (sem chave Groq ou em fallback)
    provs = await retrieve_provisions(
        db=db, query=cleaned_msg, top_k=cfg.rag_top_k, only_active=True
    )
    infs = await query_infractions(db=db, q=cleaned_msg, limit=5)
    ctx.add_provisions(provs)
    ctx.add_infractions(infs)
    ctx.tools_used = ["buscar_dispositivos_ctb", "consultar_infracoes_ctb"]

    if not has_sufficient_evidence(
        ctx.retrieved_provisions, ctx.retrieved_infractions, cfg.rag_min_score
    ):
        return OrchestratedReply(
            content=INSUFFICIENT_EVIDENCE_MESSAGE,
            sources=[],
            tools_used=ctx.tools_used,
            has_sufficient_evidence=False,
        )

    return OrchestratedReply(
        content=_synthesize_extractive_markdown(ctx, response_style),
        sources=build_verified_sources(
            ctx.retrieved_provisions, ctx.retrieved_infractions
        ),
        tools_used=ctx.tools_used,
        has_sufficient_evidence=True,
    )
