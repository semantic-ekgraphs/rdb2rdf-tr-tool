from fastapi import APIRouter, HTTPException
from src.constants import TAG_TRIGGER_VALIDATION_AND_REPAIR
from src.hitl.session_store import ReviewError
from src.hitl.workflow import store, engine, operation, SessionInput, ReviewRequest
from ..controllers.r2rml_to_after_trigger.stage_3_triiger_validation_repair import trigger_validation_repair_controller
router = APIRouter(prefix='/trigger-validation', tags=[TAG_TRIGGER_VALIDATION_AND_REPAIR])

@router.get("/test-generation/", description="Route to plan AFTER trigger.")
async def test_generation():  
   return await trigger_validation_repair_controller.test_generation()

@router.get("/runtime-validation/", description="Route to plan AFTER trigger.")
async def runtime_validation():  
   return await trigger_validation_repair_controller.runtime_validation()

@router.get("/automatic-diagnosis-repair/", description="Route to plan AFTER trigger.")
async def automatic_diagnosis_repair():  
   return await trigger_validation_repair_controller.automatic_diagnosis_repair()


@router.post('/test-generation/')
async def task1_3(data: SessionInput):
    return await operation(data.session_id, 'task1_3')

@router.post('/runtime-validation/')
async def task2_3(data: SessionInput):
    return await operation(data.session_id, 'task2_3')

@router.post('/automatic-diagnosis-repair/')
async def task3_3(data: SessionInput):
    return await operation(data.session_id, 'task3_3')

@router.get('/hitl/')
async def state(session_id: str, task_id: str):
    if task_id not in ["task1_3","task2_3","task3_3"]:
        raise HTTPException(422, 'Invalid task for this stage.')
    try:
        return engine.snapshot(store.get(session_id), task_id)
    except ReviewError as exc:
        raise HTTPException(exc.status, exc.message) from exc

from src.hitl.workflow import RerunRequest

@router.post("/tasks/{task_id}/rerun/")
async def rerun(task_id: str, data: RerunRequest):
    if task_id not in ['task1_3', 'task2_3', 'task3_3']:
        raise HTTPException(422, "Invalid task for this stage.")
    return await operation(data.session_id, task_id, "rerun", data.version)
