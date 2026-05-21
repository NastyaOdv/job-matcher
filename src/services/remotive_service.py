from typing import List

import requests

from models.schemas.jobs import RemotiveJob
from src.conf.config import RemotiveSettings

settings = RemotiveSettings()


def fetch_jobs(limit: int = 50) -> List[RemotiveJob]:
    response = requests.get(settings.url)
    response.raise_for_status()

    jobs = response.json().get("jobs", [])

    return [RemotiveJob(**job) for job in jobs[:limit]]
