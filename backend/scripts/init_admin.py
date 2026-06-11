import sys
import os

# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from app.core.database import async_session
from app.models.user import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def init_admin():
    async with async_session() as session:
        # 检查是否已存在
        from sqlalchemy import select
        stmt = select(User).where(User.username == "admin")
        result = await session.execute(stmt)
        existing = result.scalar_one_or_none()

        if existing:
            print("管理员账号已存在")
            return

        admin = User(
            username="admin",
            password_hash=pwd_context.hash("admin123"),
            role="admin"
        )
        session.add(admin)
        await session.commit()
        print("✅ 管理员账号已创建: admin / admin123")


if __name__ == "__main__":
    asyncio.run(init_admin())