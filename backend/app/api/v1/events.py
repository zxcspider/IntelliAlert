from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.event import AlertEvent
from app.models.analysis import AIAnalysisResult
from app.models.knowledge import KnowledgeItem
from app.models.user import User
from app.core.auth import get_current_user
from app.services.audit_service import create_audit_log
from typing import List, Optional
from datetime import datetime, timezone

router = APIRouter(prefix="/api/v1/events", tags=["events"])


@router.get("/")
async def list_events(
    status: Optional[str] = Query(None, description="过滤状态: active, acknowledged, resolved"),
    severity: Optional[str] = Query(None, description="过滤严重级别"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    stmt = select(AlertEvent).order_by(desc(AlertEvent.last_triggered_at))
    if status:
        stmt = stmt.where(AlertEvent.status == status)
    if severity:
        stmt = stmt.where(AlertEvent.severity == severity)
    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    events = result.scalars().all()
    return {
        "total": len(events),
        "limit": limit,
        "offset": offset,
        "events": [event.to_dict() for event in events]
    }


@router.get("/{event_id}")
async def get_event(
    event_id: int,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(AlertEvent).where(AlertEvent.id == event_id)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="事件不存在")
    return event.to_dict()


@router.get("/fingerprint/{fingerprint}")
async def get_event_by_fingerprint(
    fingerprint: str,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(AlertEvent).where(AlertEvent.fingerprint == fingerprint)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="事件不存在")
    return event.to_dict()


# ========== AI分析相关 ==========

@router.get("/{event_id}/analysis")
async def get_event_analysis(
    event_id: int,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(AIAnalysisResult).where(
        AIAnalysisResult.event_id == event_id
    ).order_by(AIAnalysisResult.created_at.desc()).limit(1)
    result = await db.execute(stmt)
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=404, detail="分析结果不存在")
    return analysis.to_dict()


@router.post("/{event_id}/analysis/feedback")
async def submit_analysis_feedback(
    event_id: int,
    useful: bool,
    feedback: str = "",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """提交 AI 分析反馈，标记为有用则自动存入知识库"""
    stmt = select(AIAnalysisResult).where(
        AIAnalysisResult.event_id == event_id
    ).order_by(AIAnalysisResult.created_at.desc()).limit(1)
    result = await db.execute(stmt)
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=404, detail="分析结果不存在")

    analysis.useful = useful
    analysis.user_feedback = feedback
    await db.commit()

    if useful:
        existing_stmt = select(KnowledgeItem).where(
            KnowledgeItem.source_analysis_id == analysis.id
        )
        existing = await db.execute(existing_stmt)
        existing_item = existing.scalar_one_or_none()
        if not existing_item:
            event_stmt = select(AlertEvent).where(AlertEvent.id == event_id)
            event_result = await db.execute(event_stmt)
            event = event_result.scalar_one_or_none()
            knowledge = KnowledgeItem(
                name=event.name if event else "未知告警",
                root_cause=analysis.root_cause,
                suggestion=analysis.suggestion,
                summary=analysis.summary,
                labels=event.labels if event else {},
                source_event_id=event_id,
                source_analysis_id=analysis.id,
                useful_count=1
            )
            db.add(knowledge)
            await db.commit()
            await db.refresh(knowledge)
        else:
            existing_item.useful_count += 1
            await db.commit()

    await create_audit_log(
        current_user,
        "提交反馈",
        "event",
        str(event_id),
        f"标记为{'有用' if useful else '无用'}, 反馈: {feedback}"
    )
    return {"status": "ok", "message": "反馈已提交"}


# ========== 告警处置接口 ==========

@router.patch("/{event_id}/acknowledge")
async def acknowledge_event(
    event_id: int,
    acknowledged_by: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """确认告警事件"""
    stmt = select(AlertEvent).where(AlertEvent.id == event_id)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="事件不存在")

    operator = acknowledged_by or current_user.username
    event.status = "acknowledged"
    event.acknowledged_by = operator
    event.acknowledged_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(event)

    await create_audit_log(
        current_user,
        "确认告警",
        "event",
        str(event_id),
        f"将事件 #{event_id} 确认，操作者: {operator}"
    )
    return event.to_dict()


@router.patch("/{event_id}/resolve")
async def resolve_event(
    event_id: int,
    resolved_by: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """解决告警事件"""
    stmt = select(AlertEvent).where(AlertEvent.id == event_id)
    result = await db.execute(stmt)
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="事件不存在")

    operator = resolved_by or current_user.username
    event.status = "resolved"
    event.resolved_by = operator
    event.resolved_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(event)

    await create_audit_log(
        current_user,
        "解决告警",
        "event",
        str(event_id),
        f"将事件 #{event_id} 标记为已解决，操作者: {operator}"
    )
    return event.to_dict()