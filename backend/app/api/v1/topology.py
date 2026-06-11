from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db, async_session
from app.models.topology import TopologyNode, TopologyEdge
from app.models.event import AlertEvent
from typing import Optional
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/topology", tags=["topology"])


# ========== Pydantic 模型 ==========
class NodeCreate(BaseModel):
    id: str
    label: str
    hostname: Optional[str] = None
    type: Optional[str] = "unknown"
    x: int = 0
    y: int = 0


class NodeUpdate(BaseModel):
    label: Optional[str] = None
    hostname: Optional[str] = None
    type: Optional[str] = None
    x: Optional[int] = None
    y: Optional[int] = None


class EdgeCreate(BaseModel):
    source: str
    target: str
    label: Optional[str] = None


class EdgeUpdate(BaseModel):
    label: Optional[str] = None


# ========== 告警状态计算 ==========
async def _get_alert_status(hostname: str) -> dict:
    """根据主机名查询活跃告警数量和最高严重级别"""
    async with async_session() as session:
        # 查询所有活跃事件，然后在 Python 中按 hostname 过滤
        stmt = select(AlertEvent).where(AlertEvent.status == "active")
        result = await session.execute(stmt)
        alerts = result.scalars().all()
        # 过滤 labels 中包含 hostname 且值匹配的事件
        matched_alerts = [a for a in alerts if a.labels and a.labels.get("hostname") == hostname]
        count = len(matched_alerts)
        max_severity = None
        for alert in matched_alerts:
            if alert.severity == "critical":
                max_severity = "critical"
                break
            elif alert.severity == "warning":
                if max_severity != "critical":
                    max_severity = "warning"
            elif alert.severity == "info":
                if not max_severity:
                    max_severity = "info"
        return {"alert_count": count, "status": max_severity}


# ========== 节点管理 ==========
@router.get("/nodes")
async def list_nodes(db: AsyncSession = Depends(get_db)):
    stmt = select(TopologyNode).order_by(TopologyNode.id)
    result = await db.execute(stmt)
    nodes = result.scalars().all()
    enriched = []
    for node in nodes:
        d = node.to_dict()
        if node.hostname:
            alert_info = await _get_alert_status(node.hostname)
            d.update(alert_info)
        else:
            d["alert_count"] = 0
            d["status"] = None
        enriched.append(d)
    return enriched


@router.post("/nodes", status_code=201)
async def create_node(node: NodeCreate, db: AsyncSession = Depends(get_db)):
    existing = await db.get(TopologyNode, node.id)
    if existing:
        raise HTTPException(status_code=409, detail="节点ID已存在")
    db_node = TopologyNode(
        id=node.id,
        label=node.label,
        hostname=node.hostname,
        type=node.type or "unknown",
        x=node.x,
        y=node.y
    )
    db.add(db_node)
    await db.commit()
    await db.refresh(db_node)
    return db_node.to_dict()


@router.put("/nodes/{node_id}")
async def update_node(node_id: str, node: NodeUpdate, db: AsyncSession = Depends(get_db)):
    db_node = await db.get(TopologyNode, node_id)
    if not db_node:
        raise HTTPException(status_code=404, detail="节点不存在")
    update_data = node.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_node, key, value)
    await db.commit()
    await db.refresh(db_node)
    return db_node.to_dict()


@router.delete("/nodes/{node_id}")
async def delete_node(node_id: str, db: AsyncSession = Depends(get_db)):
    db_node = await db.get(TopologyNode, node_id)
    if not db_node:
        raise HTTPException(status_code=404, detail="节点不存在")
    # 删除相关连线
    stmt = select(TopologyEdge).where(
        (TopologyEdge.source == node_id) | (TopologyEdge.target == node_id)
    )
    result = await db.execute(stmt)
    edges = result.scalars().all()
    for edge in edges:
        await db.delete(edge)
    await db.delete(db_node)
    await db.commit()
    return {"status": "ok", "message": f"节点 {node_id} 已删除"}


# ========== 连线管理 ==========
@router.get("/edges")
async def list_edges(db: AsyncSession = Depends(get_db)):
    stmt = select(TopologyEdge).order_by(TopologyEdge.id)
    result = await db.execute(stmt)
    edges = result.scalars().all()
    return [edge.to_dict() for edge in edges]


@router.post("/edges", status_code=201)
async def create_edge(edge: EdgeCreate, db: AsyncSession = Depends(get_db)):
    src = await db.get(TopologyNode, edge.source)
    tgt = await db.get(TopologyNode, edge.target)
    if not src or not tgt:
        raise HTTPException(status_code=400, detail="源节点或目标节点不存在")
    db_edge = TopologyEdge(
        source=edge.source,
        target=edge.target,
        label=edge.label
    )
    db.add(db_edge)
    await db.commit()
    await db.refresh(db_edge)
    return db_edge.to_dict()


@router.put("/edges/{edge_id}")
async def update_edge(edge_id: int, edge: EdgeUpdate, db: AsyncSession = Depends(get_db)):
    db_edge = await db.get(TopologyEdge, edge_id)
    if not db_edge:
        raise HTTPException(status_code=404, detail="连线不存在")
    if edge.label is not None:
        db_edge.label = edge.label
    await db.commit()
    await db.refresh(db_edge)
    return db_edge.to_dict()


@router.delete("/edges/{edge_id}")
async def delete_edge(edge_id: int, db: AsyncSession = Depends(get_db)):
    db_edge = await db.get(TopologyEdge, edge_id)
    if not db_edge:
        raise HTTPException(status_code=404, detail="连线不存在")
    await db.delete(db_edge)
    await db.commit()
    return {"status": "ok", "message": f"连线 {edge_id} 已删除"}


# ========== 聚合接口 ==========
@router.get("/")
async def get_full_topology(db: AsyncSession = Depends(get_db)):
    node_stmt = select(TopologyNode).order_by(TopologyNode.id)
    node_result = await db.execute(node_stmt)
    nodes = node_result.scalars().all()
    enriched_nodes = []
    for node in nodes:
        d = node.to_dict()
        if node.hostname:
            alert_info = await _get_alert_status(node.hostname)
            d.update(alert_info)
        else:
            d["alert_count"] = 0
            d["status"] = None
        enriched_nodes.append(d)

    edge_stmt = select(TopologyEdge).order_by(TopologyEdge.id)
    edge_result = await db.execute(edge_stmt)
    edges = edge_result.scalars().all()

    return {
        "nodes": enriched_nodes,
        "edges": [e.to_dict() for e in edges]
    }