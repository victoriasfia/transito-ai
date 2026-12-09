from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.domain.infractions_service import query_infractions
from app.schemas.infraction import InfractionListResponse

router = APIRouter(prefix="/infractions", tags=["Consulta de Infrações"])


@router.get("", response_model=InfractionListResponse)
async def list_or_search_infractions(
    q: str | None = Query(
        None,
        description="Descrição da infração, situação de trânsito ou palavra-chave",
    ),
    article: str | None = Query(None, description="Artigo do CTB (ex: 218, 165-A, 252)"),
    severity: str | None = Query(
        None,
        description="Gravidade: leve, media, grave ou gravissima",
    ),
    category: str | None = Query(None, description="Categoria (ex: Velocidade, Estacionamento)"),
    self_suspending: bool | None = Query(
        None,
        description="Filtrar infrações autossuspensivas (suspensão direta da CNH)",
    ),
    limit: int = Query(15, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
) -> InfractionListResponse:
    items = await query_infractions(
        db=db,
        q=q,
        article=article,
        severity=severity,
        category=category,
        self_suspending=self_suspending,
        limit=limit,
    )
    return InfractionListResponse(total=len(items), results=items)
