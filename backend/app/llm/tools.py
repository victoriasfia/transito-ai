import json
from dataclasses import dataclass, field
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.guardrails import format_brl
from app.domain.infractions_service import query_infractions
from app.rag.retriever import retrieve_provisions
from app.schemas.infraction import InfractionItemSchema
from app.schemas.search import ProvisionSearchItem

LEGAL_TOOLS_SCHEMA: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "buscar_dispositivos_ctb",
            "description": (
                "Busca semântica e por artigo nos dispositivos oficiais do Código de Trânsito Brasileiro (CTB). "
                "Use para consultar normas de circulação, habilitação (CNH/PPD), suspensão, recursos, crimes e regras gerais."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "consulta": {
                        "type": "string",
                        "description": "Pergunta ou termos jurídicos para busca semântica no CTB.",
                    },
                    "artigo": {
                        "type": "string",
                        "description": "Número opcional do artigo caso mencionado (ex: '218', '165-A', '261').",
                    },
                    "apenas_vigentes": {
                        "type": "boolean",
                        "description": "Filtra apenas normas vigentes (padrão: true).",
                    },
                },
                "required": ["consulta"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "consultar_infracoes_ctb",
            "description": (
                "Consulta estruturada de infrações de trânsito no Capítulo XV do CTB. "
                "Retorna natureza (leve, média, grave, gravíssima), pontos na CNH, fator multiplicador, "
                "valor exato da multa em R$, penalidades e medidas administrativas."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "situacao_ou_termo": {
                        "type": "string",
                        "description": "Conduta, situação de trânsito ou palavra-chave (ex: 'velocidade', 'bafômetro', 'celular', 'calçada').",
                    },
                    "artigo": {
                        "type": "string",
                        "description": "Número opcional do artigo da infração (ex: '218', '165-A', '252').",
                    },
                    "gravidade": {
                        "type": "string",
                        "enum": ["leve", "media", "grave", "gravissima"],
                        "description": "Filtro opcional pela gravidade da infração.",
                    },
                },
                "required": ["situacao_ou_termo"],
            },
        },
    },
]


@dataclass
class ToolExecutionContext:
    db: AsyncSession
    top_k: int = 5
    retrieved_provisions: list[ProvisionSearchItem] = field(default_factory=list)
    retrieved_infractions: list[InfractionItemSchema] = field(default_factory=list)
    tools_used: list[str] = field(default_factory=list)

    def add_provisions(self, items: list[ProvisionSearchItem]) -> None:
        existing = {p.provision_uid for p in self.retrieved_provisions}
        for item in items:
            if item.provision_uid not in existing:
                self.retrieved_provisions.append(item)
                existing.add(item.provision_uid)

    def add_infractions(self, items: list[InfractionItemSchema]) -> None:
        existing = {i.infraction_uid for i in self.retrieved_infractions}
        for item in items:
            if item.infraction_uid not in existing:
                self.retrieved_infractions.append(item)
                existing.add(item.infraction_uid)


async def execute_legal_tool(
    tool_name: str,
    raw_arguments: str | dict[str, Any],
    ctx: ToolExecutionContext,
) -> str:
    """Executa uma ferramenta de Function Calling solicitada pelo LLM e serializa as evidências."""
    if isinstance(raw_arguments, str):
        try:
            args = json.loads(raw_arguments) if raw_arguments.strip() else {}
        except json.JSONDecodeError:
            args = {}
    else:
        args = raw_arguments or {}

    if tool_name not in ctx.tools_used:
        ctx.tools_used.append(tool_name)

    if tool_name == "buscar_dispositivos_ctb":
        provisions = await retrieve_provisions(
            db=ctx.db,
            query=str(args.get("consulta") or ""),
            article=args.get("artigo"),
            only_active=bool(args.get("apenas_vigentes", True)),
            top_k=ctx.top_k,
        )
        ctx.add_provisions(provisions)
        payload = [
            {
                "artigo": p.article_heading,
                "capitulo": p.chapter,
                "status_vigencia": p.validity_status,
                "leis_alteradoras": p.amending_laws,
                "similaridade": p.similarity_score,
                "texto_oficial": p.text_current,
            }
            for p in provisions
        ]
        return json.dumps({"dispositivos_encontrados": payload}, ensure_ascii=False)

    if tool_name == "consultar_infracoes_ctb":
        infractions = await query_infractions(
            db=ctx.db,
            q=args.get("situacao_ou_termo"),
            article=args.get("artigo"),
            severity=args.get("gravidade"),
            limit=8,
        )
        ctx.add_infractions(infractions)
        payload = [
            {
                "dispositivo": i.article_code,
                "conduta": i.conduct_description,
                "natureza": {
                    "leve": "Leve",
                    "media": "Média",
                    "grave": "Grave",
                    "gravissima": "Gravíssima",
                }.get(i.severity, i.severity),
                "pontos_cnh": "Suspensão direta da CNH (autossuspensiva)" if i.is_self_suspending else f"{i.points} pontos na CNH",
                "fator_multiplicador": f"{i.multiplier}x",
                "valor_multa_reais": f"R$ {format_brl(i.final_fine_brl)}",
                "penalidade": i.penalties_raw,
                "medida_administrativa": i.administrative_measures_raw,
                "status_vigencia": i.validity_status,
            }
            for i in infractions
        ]
        return json.dumps({"infracoes_encontradas": payload}, ensure_ascii=False)

    return json.dumps({"erro": f"Ferramenta desconhecida: {tool_name}"}, ensure_ascii=False)
