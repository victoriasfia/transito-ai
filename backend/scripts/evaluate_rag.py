import asyncio
import logging

from app.core.logging import configure_logging
from app.db.session import AsyncSessionLocal, engine
from app.rag.retriever import retrieve_provisions

logger = logging.getLogger("scripts.evaluate_rag")

# Conjunto ouro de avaliação da qualidade da recuperação semântica (RAG) no CTB
GOLDEN_CTB_QUERIES = [
    ("Qual a multa por recusar o teste do bafômetro?", {"165-A", "165", "277"}),
    ("Excesso de velocidade acima de 50% da máxima permitida", {"218"}),
    ("Com quantos pontos na carteira a CNH é suspensa?", {"261", "259"}),
    ("Segurar ou manusear celular parado no sinal", {"252"}),
    ("Regras para transportar crianças na cadeirinha no banco traseiro", {"64", "168"}),
    ("Ultrapassar pela contramão em faixa contínua ou curva", {"203", "202"}),
    ("Pilotar motocicleta sem capacete de segurança", {"244"}),
    ("Estacionar em vaga reservada para idoso ou pessoa com deficiência", {"181"}),
    ("Farol baixo aceso durante o dia em rodovias de pista simples", {"40", "250"}),
    ("Converter multa leve ou média em advertência por escrito", {"267"}),
]


async def evaluate() -> None:
    configure_logging("development")
    hits_at_5 = 0
    reciprocal_ranks: list[float] = []
    non_active_leaks = 0

    async with AsyncSessionLocal() as session:
        for query, expected_articles in GOLDEN_CTB_QUERIES:
            results = await retrieve_provisions(
                db=session, query=query, top_k=5, only_active=True
            )
            returned_articles = [r.article_number for r in results]
            if any(r.validity_status != "vigente" for r in results):
                non_active_leaks += 1

            hit_rank = None
            for idx, art in enumerate(returned_articles, start=1):
                if art in expected_articles:
                    hit_rank = idx
                    break

            if hit_rank is not None:
                hits_at_5 += 1
                reciprocal_ranks.append(1.0 / hit_rank)
            else:
                reciprocal_ranks.append(0.0)

            logger.info(
                "Query: %-62s | Esperado: %-15s | Top-5: %s | Rank: %s",
                query[:62],
                sorted(expected_articles),
                returned_articles,
                hit_rank or "MISS",
            )

    await engine.dispose()
    total = len(GOLDEN_CTB_QUERIES)
    hit_rate = (hits_at_5 / total) * 100.0
    mrr = sum(reciprocal_ranks) / total
    logger.info(
        "RESULTADO RAG (%d consultas) -> HitRate@5: %.1f%% | MRR: %.3f | Vazamento de revogados: %d",
        total,
        hit_rate,
        mrr,
        non_active_leaks,
    )


if __name__ == "__main__":
    asyncio.run(evaluate())
