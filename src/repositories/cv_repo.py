from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from models.cv import CV


async def create_cv(db: AsyncSession, file_path: str, file_name: str) -> CV:
    stmt = (
        insert(CV)
        .values(
            file_name=file_name,
            file_path=file_path,
        )
        .returning(CV)
    )

    result = await db.execute(stmt)
    cv = result.scalar_one_or_none()

    await db.commit()

    return cv
