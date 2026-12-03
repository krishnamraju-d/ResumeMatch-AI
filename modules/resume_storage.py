
from pathlib import Path
import json
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

MASTER_FILE = DATA_DIR / "master_resume.json"


def save_master_resume(resume_text, file_name):

    if not resume_text.strip():
        raise ValueError("Resume cannot be empty.")

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    resume_data = {
        "file_name": file_name,
        "resume_text": resume_text,
        "updated_at": datetime.now().isoformat(
            timespec="seconds"
        )
    }

    temporary_file = MASTER_FILE.with_suffix(".tmp")

    temporary_file.write_text(
        json.dumps(
            resume_data,
            indent=4,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    temporary_file.replace(MASTER_FILE)

    return resume_data


def load_master_resume():

    if not MASTER_FILE.exists():
        return None

    return json.loads(
        MASTER_FILE.read_text(
            encoding="utf-8"
        )
    )


def master_resume_exists():

    return MASTER_FILE.exists()


def delete_master_resume():

    if MASTER_FILE.exists():

        MASTER_FILE.unlink()

        return True

    return False
