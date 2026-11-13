from fastapi import APIRouter, HTTPException
from src.constants import TAG_TR_TO_TRIGGER
from src.hitl.session_store import ReviewError
from src.hitl.workflow import store, engine, operation, SessionInput, ReviewRequest
from ..controllers.r2rml_to_after_trigger.stage_2_after_trigger_gen import after_trigger_gen_controller
router = APIRouter(prefix='/tr-to-after-trigger', tags=[TAG_TR_TO_TRIGGER])

@router.get("/trigger-planning/", description="Route to plan AFTER trigger.")
async def plan_trigger():  
   return await after_trigger_gen_controller.plan_after_trigger()


@router.get("/trigger-synthesis/", description="Route to generate AFTER trigger.")
async def synthesizes_verifies_trigger():  
   return await after_trigger_gen_controller.synthesizes_verifies_trigger()


@router.get("/trigger-static-verification/", description="Route for trigger static verification.")
async def trigger_static_verification():  
   return await after_trigger_gen_controller.trigger_static_verification()

@router.post('/trigger-planning/')
async def task1_2(data: SessionInput):
    return await operation(data.session_id, 'task1_2')

@router.post('/trigger-synthesis/')
async def task2_2(data: SessionInput):
    return await operation(data.session_id, 'task2_2')

@router.post('/trigger-static-verification/')
async def task3_2(data: SessionInput):
    return await operation(data.session_id, 'task3_2')

@router.get('/hitl/')
async def state(session_id: str, task_id: str):
    if task_id not in ["task1_2","task2_2","task3_2"]:
        raise HTTPException(422, 'Invalid task for this stage.')
    try:
        return engine.snapshot(store.get(session_id), task_id)
    except ReviewError as exc:
        raise HTTPException(exc.status, exc.message) from exc

@router.post('/tasks/{task_id}/review/')
async def review(task_id: str, data: ReviewRequest):
    if task_id not in ('task1_2', 'task2_2'):
        raise HTTPException(422, 'This task does not support human review.')
    return await operation(data.session_id, task_id, data.action, data.version, data.feedback)

from src.hitl.workflow import RerunRequest

@router.post("/tasks/{task_id}/rerun/")
async def rerun(task_id: str, data: RerunRequest):
    if task_id not in ['task1_2', 'task2_2', 'task3_2']:
        raise HTTPException(422, "Invalid task for this stage.")
    return await operation(data.session_id, task_id, "rerun", data.version)
