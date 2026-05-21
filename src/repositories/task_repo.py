from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from models.schemas.tasks import TaskStatus
from models.task import Tasks


async def create_task(db: AsyncSession, cv_id: int) -> Tasks:
    stmt = (
        insert(Tasks)
        .values(
            status=TaskStatus.PENDING,
            cv_id=cv_id,
        )
        .returning(Tasks)
    )

    result = await db.execute(stmt)
    task = result.scalar_one_or_none()

    await db.commit()

    return task


async def get_task_by_id(db: AsyncSession, task_id: int) -> Tasks | None:
    result = await db.execute(select(Tasks).where(Tasks.id == task_id))
    return result.scalar_one_or_none()
