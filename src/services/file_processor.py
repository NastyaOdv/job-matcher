import os
import uuid
from datetime import datetime
from pathlib import Path

import aiofiles
from fastapi import UploadFile

from src.conf.config import UploadSettings

settings = UploadSettings()


class FileProcessor:

    def __init__(self, base_dir: Path = settings.dir):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)

    async def save_file(self, file: UploadFile) -> tuple[str, str]:
        ext = os.path.splitext(file.filename)[1].lower()
        unique_id = uuid.uuid4().hex
        timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S")
        file_name = f"{timestamp}_{unique_id}{ext}"
        file_path = self.base_dir / file_name
        content = await file.read()

        async with aiofiles.open(file_path, "wb") as f:
            await f.write(content)

        return str(file_path), file_name

file_processor = FileProcessor()
