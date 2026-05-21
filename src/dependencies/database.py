from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.async_session_manager import get_db_async_session

DBAsyncSessionDep = Annotated[AsyncSession, Depends(get_db_async_session, use_cache=False)]