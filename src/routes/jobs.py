import asyncio
from typing import List

from fastapi import APIRouter
from starlette import status

from models.schemas.jobs import RemotiveJob
from services.clean_text_service import clean_description
from services.kafka_producer import kafka_producer
from services.remotive_service import fetch_jobs

router = APIRouter(
    prefix="/api/jobs",
    tags=["Jobs"])


@router.get(
    "/remotive",
    status_code=status.HTTP_200_OK,
    name="jobs:sync-remotive",
    response_model=List[RemotiveJob],
)
async def get_jobs_remotive() -> List[RemotiveJob]:
    remotive_jobs = await asyncio.to_thread(fetch_jobs)
    out: List[RemotiveJob] = []
    for rj in remotive_jobs:
        cleaned = clean_description(rj.description or "")
        rj_clean = rj.model_copy(update={"description": cleaned})
        await asyncio.to_thread(kafka_producer.send_job, "job", rj_clean.model_dump())
        out.append(rj_clean)
    return out
