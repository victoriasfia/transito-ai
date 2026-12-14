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
    format_brl,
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

SITUATIONAL_QUERY_RE = re.compile(
    r"\b(posso|pode|permitido|proibido|anular|recorrer|depende|se eu|e se|como funciona|quando|quantos pontos)\b",
    re.IGNORECASE,
)

# Remove eventuais seções verbosas caso o modelo tente incluí-las
DISPOSITIVOS_VIGENTES_CLEAN_RE = re.compile(
    r"\n*#{1,4}\s*Dispositivos Legais Vigentes[\s\S]*$",
    re.IGNORECASE,
)
GENERIC_HEADERS_CLEAN_RE = re.compile(
    r"^\s*#{1,4}\s*(?:Fundamenta[çc][ãa]o no C[óo]digo de Tr[âa]nsito Brasileiro(?:\s*\(CTB\))?|Infra[çc][õo]es e Penalidades Identificadas)\s*\n+",
    re.IGNORECASE | re.MULTILINE,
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


def clean_response_formatting(text: str) -> str:
    """Garante remoção de cabeçalhos genéricos e transcrições longas indesejadas."""
    cleaned = DISPOSITIVOS_VIGENTES_CLEAN_RE.sub("", text or "")
    cleaned = GENERIC_HEADERS_CLEAN_RE.sub("", cleaned)
    return cleaned.strip()


def _summarize_text_line(raw_text: str, max_chars: int = 220) -> str:
    single_line = " ".join(raw_text.split())
    if len(single_line) <= max_chars:
        return single_line
    return single_line[:max_chars].rsplit(" ", 1)[0].rstrip(" ,;:") + "..."


def _synthesize_extractive_markdown(
    ctx: ToolExecutionContext,
    user_message: str = "",
    response_style: str = "detailed",
) -> str:
    """
    Formatador compacto para o modo extrativo local (quando GROQ_API_KEY não está ativa).
    Não exibe títulos genéricos nem transcrições de "Dispositivos Legais Vigentes".
    """
    del response_style
    sev_map = {
        "leve": "Leve",
        "media": "Média",
        "grave": "Grave",
        "gravissima": "Gravíssima",
    }

    is_situational = bool(SITUATIONAL_QUERY_RE.search(user_message))

    # Caso 1: Pergunta direta sobre infração/multa/pontos -> bloco compacto único
    if ctx.retrieved_infractions and not is_situational:
        inf = ctx.retrieved_infractions[0]
        sev_label = sev_map.get(inf.severity, inf.severity)
        pts_label = (
            "Suspensão direta da CNH"
            if inf.is_self_suspending
            else f"{inf.points} pontos na CNH"
        )
        mult_label = f" ({inf.multiplier}x)" if inf.multiplier > 1 else ""
        val_label = format_brl(inf.final_fine_brl)
        short_desc = _summarize_text_line(inf.conduct_description, max_chars=180)
        short_pen = _summarize_text_line(inf.penalties_raw, max_chars=140)
        return (
            f"> **{inf.article_code} do CTB** — {short_desc}  \n"
            f"> **Natureza:** {sev_label}{mult_label} | **Valor:** R$ {val_label} | **Pontuação:** {pts_label}  \n"
            f"> **Penalidade:** {short_pen}"
        )

    # Caso 2: Pergunta situacional ou normativa geral -> explicação curta + tópicos enxutos
    if ctx.retrieved_infractions:
        inf = ctx.retrieved_infractions[0]
        sev_label = sev_map.get(inf.severity, inf.severity)
        pts_label = (
            "Suspensão direta da CNH"
            if inf.is_self_suspending
            else f"{inf.points} pontos na CNH"
        )
        val_label = format_brl(inf.final_fine_brl)
        short_desc = _summarize_text_line(inf.conduct_description, max_chars=180)
        return (
            f"**Depende** do enquadramento específico da conduta prevista no CTB. "
            f"Confira o dispositivo diretamente relacionado:\n\n"
            f"- **{inf.article_code} do CTB:** {short_desc} "
            f"(Infração {sev_label.lower()}, {pts_label}, multa de R$ {val_label})."
        )

    if ctx.retrieved_provisions:
        prov = ctx.retrieved_provisions[0]
        short_summary = _summarize_text_line(prov.text_current, max_chars=240)
        return f"- **{prov.article_heading} do CTB:** {short_summary}"

    return INSUFFICIENT_EVIDENCE_MESSAGE


async def _populate_context_directly(
    db: AsyncSession,
    query: str,
    top_k: int,
    ctx: ToolExecutionContext,
) -> None:
    provs = await retrieve_provisions(
        db=db, query=query, top_k=top_k, only_active=True
    )
    infs = await query_infractions(db=db, q=query, limit=4)
    ctx.add_provisions(provs)
    ctx.add_infractions(infs)
    for name in ("buscar_dispositivos_ctb", "consultar_infracoes_ctb"):
        if name not in ctx.tools_used:
            ctx.tools_used.append(name)


def _build_evidence_context_json(ctx: ToolExecutionContext) -> str:
    sev_map = {
        "leve": "Leve",
        "media": "Média",
        "grave": "Grave",
        "gravissima": "Gravíssima",
    }
    return json.dumps(
        {
            "infracoes_relacionadas": [
                {
                    "artigo": i.article_code,
                    "conduta": i.conduct_description,
                    "natureza": sev_map.get(i.severity, i.severity),
                    "pontos": "Suspensão direta da CNH"
                    if i.is_self_suspending
                    else f"{i.points} pontos na CNH",
                    "valor_multa": f"R$ {format_brl(i.final_fine_brl)}",
                    "penalidade": i.penalties_raw,
                }
                for i in ctx.retrieved_infractions[:4]
            ],
            "dispositivos_ctb": [
                {"artigo": p.article_heading, "texto": p.text_current}
                for p in ctx.retrieved_provisions[:4]
            ],
        },
        ensure_ascii=False,
    )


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
    1. Trata saudações curtas diretamente.
    2. Tenta Function Calling via GroqCloud; caso o modelo falhe na sintaxe de tool call
       (erro comum `tool_use_failed` no Llama 3.3), recupera o contexto diretamente e mantém
       a síntese final via GroqCloud (`tools=None`).
    3. Aplica guardrails de evidência mínima e filtra as fontes citadas.
    """
    cfg = settings or get_settings()
    cleaned_msg = user_message.strip()

    if GREETING_RE.match(cleaned_msg):
        return OrchestratedReply(
            content=(
                "Olá! Sou o **TrânsitoAI**. Pergunte diretamente sobre qualquer regra, "
                "multa, pontuação ou situação do **Código de Trânsito Brasileiro (CTB)**."
            ),
            sources=[],
            tools_used=[],
            has_sufficient_evidence=True,
        )

    ctx = ToolExecutionContext(db=db, top_k=cfg.rag_top_k)
    active_llm = llm_client or (GroqCompletionAdapter(cfg) if cfg.has_groq_key else None)

    if active_llm is not None:
        base_messages: list[dict[str, Any]] = [
            {"role": "system", "content": build_system_prompt(response_style)}
        ]
        for item in (history or [])[-6:]:
            base_messages.append({"role": item.role, "content": item.content})
        base_messages.append({"role": "user", "content": cleaned_msg})

        messages = list(base_messages)
        used_native_tool_calls = False
        first_resp = None
        assistant_msg = None

        # Etapa A: Tenta Function Calling nativo (isolado para não abortar o Groq em caso de tool_use_failed)
        try:
            first_resp = await active_llm.create_completion(
                messages=messages,
                tools=LEGAL_TOOLS_SCHEMA,
            )
            assistant_msg = first_resp.choices[0].message
            tool_calls = getattr(assistant_msg, "tool_calls", None) or []

            if tool_calls:
                used_native_tool_calls = True
                messages.append(
                    {
                        "role": "assistant",
                        "content": assistant_msg.content,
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
                            "content": tool_result,
                        }
                    )
        except Exception as tool_exc:
            logger.info(
                "Tool call direto indisponível nesta consulta (%s); recuperando contexto RAG para síntese via Groq.",
                tool_exc,
            )
            messages = list(base_messages)

        # Etapa B: Se não houve tool_calls (ou se tool_use_failed ocorreu), recupera evidências via Python
        if not used_native_tool_calls:
            await _populate_context_directly(db, cleaned_msg, cfg.rag_top_k, ctx)

        if not has_sufficient_evidence(
            ctx.retrieved_provisions, ctx.retrieved_infractions, cfg.rag_min_score
        ):
            return OrchestratedReply(
                content=INSUFFICIENT_EVIDENCE_MESSAGE,
                sources=[],
                tools_used=ctx.tools_used,
                has_sufficient_evidence=False,
            )

        if not used_native_tool_calls:
            evidence_blob = _build_evidence_context_json(ctx)
            messages = [
                base_messages[0],
                {
                    "role": "system",
                    "content": f"Contexto oficial do CTB para fundamentar a resposta:\n{evidence_blob}",
                },
                *base_messages[1:],
            ]

        # Etapa C: Síntese final limpa via Groq (`tools=None`)
        try:
            final_resp = (
                await active_llm.create_completion(messages=messages, tools=None)
                if (used_native_tool_calls or assistant_msg is None or not assistant_msg.content)
                else first_resp
            )
            raw_text = (final_resp.choices[0].message.content or "").strip() if final_resp else ""
            cleaned_text = clean_response_formatting(raw_text)
            rendered_content = cleaned_text or _synthesize_extractive_markdown(
                ctx, cleaned_msg, response_style
            )
            sources = build_verified_sources(
                ctx.retrieved_provisions,
                ctx.retrieved_infractions,
                answer_text=rendered_content,
            )
            return OrchestratedReply(
                content=rendered_content,
                sources=sources,
                tools_used=ctx.tools_used,
                has_sufficient_evidence=True,
            )
        except Exception as synth_exc:
            logger.warning(
                "Falha na síntese final do provedor LLM (%s); acionando formatador compacto local.",
                synth_exc,
            )

    # Caminho 2: Modo extrativo local compacto (sem GROQ_API_KEY ou falha total de rede)
    if not ctx.retrieved_provisions and not ctx.retrieved_infractions:
        await _populate_context_directly(db, cleaned_msg, cfg.rag_top_k, ctx)

    if not has_sufficient_evidence(
        ctx.retrieved_provisions, ctx.retrieved_infractions, cfg.rag_min_score
    ):
        return OrchestratedReply(
            content=INSUFFICIENT_EVIDENCE_MESSAGE,
            sources=[],
            tools_used=ctx.tools_used,
            has_sufficient_evidence=False,
        )

    rendered_fallback = _synthesize_extractive_markdown(
        ctx, cleaned_msg, response_style
    )
    return OrchestratedReply(
        content=rendered_fallback,
        sources=build_verified_sources(
            ctx.retrieved_provisions,
            ctx.retrieved_infractions,
            answer_text=rendered_fallback,
        ),
        tools_used=ctx.tools_used,
        has_sufficient_evidence=True,
    )
