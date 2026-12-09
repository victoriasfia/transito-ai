from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.rag.retriever import retrieve_provisions
from app.schemas.search import SemanticSearchResponse

router = APIRouter(prefix="/search", tags=["Busca Semântica e Normas"])


@router.get("", response_model=SemanticSearchResponse)
async def semantic_search_endpoint(
    q: str = Query("", description="Consulta em linguagem natural ou termo jurídico"),
    article: str | None = Query(None, description="Filtro por artigo (ex: 218, 165-A)"),
    category: str | None = Query(None, description="Filtro por categoria temática"),
    chapter: str | None = Query(None, description="Filtro por capítulo do CTB"),
    only_active: bool = Query(True, description="Retornar apenas dispositivos vigentes"),
    top_k: int = Query(5, ge=1, le=25),
    db: AsyncSession = Depends(get_db),
) -> SemanticSearchResponse:
    results = await retrieve_provisions(
        db=db,
        query=q,
        top_k=top_k,
        only_active=only_active,
        article=article,
        category=category,
        chapter=chapter,
    )
    return SemanticSearchResponse(
        query=q or (article or ""),
        total=len(results),
        only_active=only_active,
        results=results,
    )
