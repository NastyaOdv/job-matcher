from fastapi import APIRouter, HTTPException
from starlette import status

from dependencies.database import DBAsyncSessionDep
from models.schemas.tasks import Task
from repositories import task_repo

router = APIRouter(
    prefix="/api/tasks",
    tags=["Tasks"],
)


@router.get(
    "/{task_id}",
    status_code=status.HTTP_200_OK,
    name="tasks:get-by-id",
    response_model=Task,
)
async def get_task(task_id: int, db: DBAsyncSessionDep) -> Task:
    task = await task_repo.get_task_by_id(db, task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found",
        )
    return task
