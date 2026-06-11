from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.silence_rule import SilenceRule
from app.models.user import User
from app.core.auth import get_current_user
from app.services.audit_service import create_audit_log
from typing import Optional
from pydantic import BaseModel
from datetime import datetime, timezone
import json

router = APIRouter(prefix="/api/v1/silence-rules", tags=["silence-rules"])


# ========== Pydantic 请求模型 ==========
class CreateRuleRequest(BaseModel):
    name: str
    matchers: dict
    starts_at: str
    ends_at: str
    description: str = ""
    enabled: bool = True


class UpdateRuleRequest(BaseModel):
    name: Optional[str] = None
    matchers: Optional[dict] = None
    starts_at: Optional[str] = None
    ends_at: Optional[str] = None
    description: Optional[str] = None
    enabled: Optional[bool] = None


@router.get("/")
async def list_rules(
    enabled_only: bool = False,
    db: AsyncSession = Depends(get_db)
):
    stmt = select(SilenceRule).order_by(desc(SilenceRule.created_at))
    result = await db.execute(stmt)
    rules = result.scalars().all()
    if enabled_only:
        rules = [r for r in rules if r.enabled]
    return {"total": len(rules), "rules": [r.to_dict() for r in rules]}


@router.post("/")
async def create_rule(
    req: CreateRuleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)  # 新增：获取当前用户
):
    # 转换字符串为 datetime 对象
    try:
        starts_at = datetime.fromisoformat(req.starts_at)
        ends_at = datetime.fromisoformat(req.ends_at)
    except ValueError:
        raise HTTPException(status_code=422, detail="时间格式无效，请使用 ISO 8601 格式")

    rule = SilenceRule(
        name=req.name,
        description=req.description,
        matchers=req.matchers,
        starts_at=starts_at,
        ends_at=ends_at,
        enabled=req.enabled
    )
    db.add(rule)
    await db.commit()
    await db.refresh(rule)

    # 记录审计日志
    await create_audit_log(
        current_user,
        "创建静默规则",
        "silence_rule",
        str(rule.id),
        f"创建规则: {rule.name}"
    )

    return rule.to_dict()


@router.put("/{rule_id}")
async def update_rule(
    rule_id: int,
    req: UpdateRuleRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)  # 新增：获取当前用户
):
    stmt = select(SilenceRule).where(SilenceRule.id == rule_id)
    result = await db.execute(stmt)
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")

    if req.name is not None:
        rule.name = req.name
    if req.matchers is not None:
        rule.matchers = req.matchers
    if req.starts_at is not None:
        try:
            rule.starts_at = datetime.fromisoformat(req.starts_at)
        except ValueError:
            raise HTTPException(status_code=422, detail="starts_at 格式无效")
    if req.ends_at is not None:
        try:
            rule.ends_at = datetime.fromisoformat(req.ends_at)
        except ValueError:
            raise HTTPException(status_code=422, detail="ends_at 格式无效")
    if req.description is not None:
        rule.description = req.description
    if req.enabled is not None:
        rule.enabled = req.enabled

    await db.commit()
    await db.refresh(rule)

    # 记录审计日志
    await create_audit_log(
        current_user,
        "更新静默规则",
        "silence_rule",
        str(rule.id),
        f"更新规则: {rule.name}"
    )

    return rule.to_dict()


@router.delete("/{rule_id}")
async def delete_rule(
    rule_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)  # 新增：获取当前用户
):
    stmt = select(SilenceRule).where(SilenceRule.id == rule_id)
    result = await db.execute(stmt)
    rule = result.scalar_one_or_none()
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    await db.delete(rule)
    await db.commit()

    # 记录审计日志
    await create_audit_log(
        current_user,
        "删除静默规则",
        "silence_rule",
        str(rule_id),
        f"删除规则: {rule.name}"
    )

    return {"status": "ok", "message": "规则已删除"}