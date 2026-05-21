import asyncio
from typing import List, Annotated, Optional

from fastapi import APIRouter, UploadFile, File, HTTPException
from starlette import status

from dependencies.database import DBAsyncSessionDep
from models.schemas.cv import ALLOWED_TYPES
from models.schemas.jobs import RemotiveJob
from models.schemas.tasks import Task
from repositories import cv_repo, task_repo
from services.file_processor import file_processor
from services.kafka_producer import kafka_producer
from src.logger.logger_config import logger

router = APIRouter(
    prefix="/api/cv",
    tags=["cv"])


@router.post("",
             status_code=status.HTTP_201_CREATED,
             name="cv:create-cv-and-task",
             response_model=Optional[Task])
async def create_cv_and_task(db: DBAsyncSessionDep, file: Annotated[UploadFile, File(...)]) -> Optional[Task]:
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF and DOCX files are allowed",
        )
    file_path, file_name = await file_processor.save_file(file)
    cv = await cv_repo.create_cv(db, file_path, file_name)
    task = await task_repo.create_task(db, cv.id)
    event = {
        "task_id": task.id,
        "cv_id": cv.id,
        "file_path": file_path,
    }
    logger.info("Kafka: sending event topic=cv_tasks payload=%s", event)
    await asyncio.to_thread(kafka_producer.send_job, "cv_tasks", event)
    logger.info("Kafka: event queued topic=cv_tasks task_id=%s", task.id)
    return task

