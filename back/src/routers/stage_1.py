import logging
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from src.constants import TAG_R2RML_TO_TR
from src.hitl.session_store import ReviewError
from src.hitl.workflow import store, engine, operation, ReviewRequest
from ..controllers.r2rml_to_after_trigger.stage_1_tr_gen import tr_gen_controller
router = APIRouter(prefix='/r2rml-to-tr', tags=[TAG_R2RML_TO_TR])

@router.get("/metadata-extraction/", 
            description="Route to extract R2RML metadata.")
async def extract_metadata():  
   return await tr_gen_controller.extract_metadata("a_r2rml.ttl", "a_schema.sql")


@router.get("/parsing/", 
            description="Route to parsing R2RML with RDB Schema.")
async def parsing_r2rml():  
    return await tr_gen_controller.parsing_r2rml("a_r2rml.ttl", "a_schema.sql")




@router.get("/entitiy-preserving/", 
            description="Route to analyzes entity-preservation from extracted metadata.")
async def entity_preserving():  
   return await tr_gen_controller.analyzes_entity_preserving()



@router.get("/tr-gen/", 
            description="Route to convert R2RML mapping to transformation r ules.")
async def generates_transformation_rules():  
   return await tr_gen_controller.generates_transformation_rules()


class TaskInput(BaseModel):
    task1Result: dict | None = None
    task2Result: dict | None = None


@router.post('/metadata-extraction/')
async def metadata_extraction(file1: UploadFile = File(...), file2: UploadFile = File(...)):
    async def read(upload):
        content = await upload.read(10 * 1024 * 1024 + 1)
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(413, 'Each file must be no larger than 10 MB.')
        try:
            text = content.decode('utf-8-sig')
        except UnicodeDecodeError as exc:
            raise HTTPException(422, 'Upload UTF-8 text files.') from exc
        if not text.strip():
            raise HTTPException(422, 'Empty file.')
        return text
    inputs = {'rdb_schema': await read(file1), 'r2rml_mapping': await read(file2)}
    session = store.create(inputs)
    return await operation(session, 'task1', 'run')


@router.post('/tasks/{task_id}/review/')
async def review(task_id: str, data: ReviewRequest):
    if task_id not in ('task2', 'task3'):
        raise HTTPException(422, 'This task does not support human review in this stage.')
    return await operation(data.session_id, task_id, data.action, data.version, data.feedback,
                           data.row_scope.model_dump() if data.row_scope else None)


@router.get('/hitl/')
async def human_in_the_loop(session_id: str, task_id: str = 'task2'):
    try:
        data = store.get(session_id)
        return engine.snapshot(data, task_id)
    except ReviewError as exc:
        raise HTTPException(exc.status, exc.message) from exc


def session_from(result):
    if not result or not result.get('session_id'):
        raise HTTPException(422, 'session_id is required. Execute the previous task first.')
    return result['session_id']


@router.post('/entitiy-preservation-analysis/')
async def analyzes_entity_preservation(data: TaskInput):
    return await operation(session_from(data.task1Result), 'task2', 'run')


@router.post('/entitiy-preservation-analysis-hitl/')
async def analyzes_entity_preservation_hitl(data: TaskInput):
    return await analyzes_entity_preservation(data)


@router.post('/tr-gen/')
async def generates_transformation_rules(data: TaskInput):
    return await operation(session_from(data.task2Result), 'task3', 'run')
from src.hitl.workflow import RerunRequest

@router.post("/tasks/{task_id}/rerun/")
async def rerun(task_id: str, data: RerunRequest):
    if task_id not in ['task1', 'task2', 'task3']:
        raise HTTPException(422, "Invalid task for this stage.")
    return await operation(data.session_id, task_id, "rerun", data.version)
