import uuid

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.llm.orchestrator import generate_grounded_chat_reply
from app.models.conversation import ConversationMessage, ConversationSession
from app.schemas.chat import (
    ChatMessageRequest,
    ChatMessageResponse,
    FeedbackRequest,
)

router = APIRouter(prefix="/chat", tags=["Assistente Conversacional"])


@router.post("/messages", response_model=ChatMessageResponse)
async def post_chat_message(
    payload: ChatMessageRequest,
    db: AsyncSession = Depends(get_db),
) -> ChatMessageResponse:
    conv_id = payload.conversation_id or f"conv-{uuid.uuid4()}"

    # Garante registro da sessão de conversa no PostgreSQL
    existing_session = await db.get(ConversationSession, conv_id)
    if existing_session is None:
        title = payload.message.strip()[:80]
        existing_session = ConversationSession(id=conv_id, title=title)
        db.add(existing_session)
        await db.flush()

    user_msg_record = ConversationMessage(
        message_uid=f"msg-user-{uuid.uuid4()}",
        conversation_id=conv_id,
        role="user",
        content=payload.message.strip(),
        sources=[],
        tools_used=[],
    )
    db.add(user_msg_record)

    reply = await generate_grounded_chat_reply(
        db=db,
        user_message=payload.message,
        history=payload.history,
        response_style=payload.response_style,
    )

    ai_msg_uid = f"msg-ai-{uuid.uuid4()}"
    ai_msg_record = ConversationMessage(
        message_uid=ai_msg_uid,
        conversation_id=conv_id,
        role="assistant",
        content=reply.content,
        sources=[src.model_dump() for src in reply.sources],
        tools_used=reply.tools_used,
    )
    db.add(ai_msg_record)
    await db.commit()

    return ChatMessageResponse(
        conversation_id=conv_id,
        message_id=ai_msg_uid,
        content=reply.content,
        sources=reply.sources,
        tools_used=reply.tools_used,
        has_sufficient_evidence=reply.has_sufficient_evidence,
    )


@router.post("/feedback")
async def post_message_feedback(
    payload: FeedbackRequest,
    db: AsyncSession = Depends(get_db),
) -> dict[str, str | None]:
    stmt = select(ConversationMessage).where(
        ConversationMessage.conversation_id == payload.conversation_id,
        ConversationMessage.message_uid == payload.message_id,
    )
    msg = (await db.execute(stmt)).scalar_one_or_none()
    if msg is not None:
        msg.rating = payload.rating
        await db.commit()
    return {"status": "ok", "message_id": payload.message_id, "rating": payload.rating}
