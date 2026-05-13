from fastapi import APIRouter

from app.celery_worker import process_large_report

router = APIRouter()


@router.post("/tasks/report")
def run_report_task():

    task = process_large_report.delay()

    return {
        "task_id": task.id,
        "status": "Processing started"
    }