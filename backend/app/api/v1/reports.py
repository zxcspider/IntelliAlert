from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.core.database import get_db
from app.models.report import Report

router = APIRouter(prefix="/api/v1/reports", tags=["reports"])


@router.get("/")
async def list_reports(
    report_type: str = None,  # daily / weekly
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """获取报告列表（按创建时间倒序）"""
    stmt = select(Report).order_by(desc(Report.created_at))
    if report_type:
        stmt = stmt.where(Report.report_type == report_type)
    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    reports = result.scalars().all()
    return {
        "total": len(reports),
        "reports": [r.to_dict() for r in reports]
    }


@router.get("/{report_id}")
async def get_report(report_id: int, db: AsyncSession = Depends(get_db)):
    """获取单篇报告详情"""
    stmt = select(Report).where(Report.id == report_id)
    result = await db.execute(stmt)
    report = result.scalar_one_or_none()
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    return report.to_dict()