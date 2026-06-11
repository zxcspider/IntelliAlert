from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, or_
from app.core.database import get_db
from app.models.knowledge import KnowledgeItem
from app.models.user import User
from app.core.auth import get_current_user
from app.services.audit_service import create_audit_log
from typing import Optional

router = APIRouter(prefix="/api/v1/knowledge", tags=["knowledge"])


@router.get("/")
async def list_knowledge(
    search: Optional[str] = Query(None, description="搜索关键词"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """获取知识库列表，支持搜索"""
    stmt = select(KnowledgeItem).order_by(desc(KnowledgeItem.created_at))
    if search:
        stmt = stmt.where(
            or_(
                KnowledgeItem.name.ilike(f"%{search}%"),
                KnowledgeItem.root_cause.ilike(f"%{search}%"),
                KnowledgeItem.suggestion.ilike(f"%{search}%"),
                KnowledgeItem.summary.ilike(f"%{search}%")
            )
        )
    result = await db.execute(stmt.offset(offset).limit(limit))
    items = result.scalars().all()
    return {
        "total": len(items),
        "items": [item.to_dict() for item in items]
    }


@router.get("/{item_id}")
async def get_knowledge(item_id: int, db: AsyncSession = Depends(get_db)):
    """获取单个知识条目详情"""
    item = await db.get(KnowledgeItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="知识条目不存在")
    return item.to_dict()


@router.delete("/{item_id}")
async def delete_knowledge(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)  # 新增：获取当前用户
):
    """删除知识条目"""
    item = await db.get(KnowledgeItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="知识条目不存在")

    # 保存条目名称用于审计日志
    item_name = item.name

    await db.delete(item)
    await db.commit()

    # 记录审计日志
    await create_audit_log(
        current_user,
        "删除知识条目",
        "knowledge",
        str(item_id),
        f"删除知识条目: {item_name}"
    )

    return {"status": "ok", "message": "知识条目已删除"}