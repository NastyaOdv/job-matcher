from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from models.job import Job
from models.schemas.jobs import RemotiveJob


async def create_job(db: AsyncSession, remotive_job: RemotiveJob) -> Job:
    stmt = (
        insert(Job)
        .values(
            title=remotive_job.title,
            description=remotive_job.description,
            company=remotive_job.company_name,
            tags=remotive_job.tags,
            candidate_location=remotive_job.candidate_required_location,
            job_type=remotive_job.job_type,
            category=remotive_job.category,
            salary=remotive_job.salary,
            remotive_id=remotive_job.id,
        )
        .on_conflict_do_nothing(index_elements=["remotive_id"])
        .returning(Job)
    )

    result = await db.execute(stmt)
    job = result.scalar_one_or_none()

    if job is None:
        result = await db.execute(
            select(Job).where(Job.remotive_id == remotive_job.id)
        )
        job = result.scalar_one()

    await db.commit()

    return job
