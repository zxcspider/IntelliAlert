from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.core.database import init_db

# 路由导入
from app.api.v1 import alerts, events, ws, notification, silence_rules, reports, topology, knowledge
from app.api.v1 import auth, users, audit_logs

# 模型导入（确保数据库表被创建）
from app.models.report import Report
from app.models.topology import TopologyNode, TopologyEdge
from app.models.knowledge import KnowledgeItem
from app.models.user import User
from app.models.audit_log import AuditLog


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"🚀 {settings.app_name} 启动中...")
    print(f"📊 Elasticsearch: {settings.elasticsearch_url}")
    print(f"🗄️  Redis: {settings.redis_url}")
    print(f"🗄️  PostgreSQL: {settings.database_url}")
    await init_db()
    print("✅ 数据库表已初始化")
    yield
    print("应用关闭中...")


app = FastAPI(
    title=settings.app_name,
    version="0.5.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册所有路由
app.include_router(alerts.router)
app.include_router(events.router)
app.include_router(ws.router)
app.include_router(notification.router)
app.include_router(silence_rules.router)
app.include_router(reports.router)
app.include_router(topology.router)
app.include_router(knowledge.router)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(audit_logs.router)


@app.get("/")
async def root():
    return {"name": settings.app_name, "version": "0.5.0", "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}