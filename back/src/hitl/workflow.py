"""Single session and dependency chain shared by all stage routers."""
import logging
import os
from pathlib import Path
from functools import partial
from typing import Literal
from fastapi import HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool
from .session_store import ReviewEngine, ReviewStore, ReviewError
from .agent_dispatch import run_task, run_stage_task

ORDER = ['task1', 'task2', 'task3', 'task1_2', 'task2_2', 'task3_2', 'task1_3', 'task2_3', 'task3_3']
REVIEW_TASKS = {'task2', 'task3', 'task1_2', 'task2_2'}
store = ReviewStore(os.environ.get('HITL_DB_PATH', str(Path(__file__).resolve().parents[2] / 'temp' / 'hitl.sqlite3')),
    ttl=int(os.environ.get('HITL_SESSION_TTL_SECONDS', '86400')),
    lease=int(os.environ.get('HITL_LEASE_SECONDS', '600')))
engine = ReviewEngine(store, {t: partial(run_task if t in ORDER[:3] else run_stage_task, t) for t in ORDER}, ORDER, REVIEW_TASKS)

class RowScope(BaseModel):
    line: int = Field(ge=0)
    text: str = Field(min_length=1, max_length=100000)
    output_index: int | None = Field(default=None, ge=0)

class ReviewRequest(BaseModel):
    session_id: str
    version: int = Field(ge=1)
    action: Literal['revise', 'approve']
    feedback: str = Field(default='', max_length=20000)
    row_scope: RowScope | None = None

class RerunRequest(BaseModel):
    session_id: str
    version: int = Field(ge=1)

class SessionInput(BaseModel):
    session_id: str

async def operation(session, task, action='run', version=None, feedback='', row_scope=None):
    try:
        return await run_in_threadpool(engine.operate, session, task, action, version, feedback, row_scope)
    except ReviewError as exc:
        raise HTTPException(exc.status, exc.message) from exc
    except Exception as exc:
        logging.getLogger(__name__).exception('Task operation failed: %s', task)
        raise HTTPException(502, 'Agent, worker or output storage failed. The previous session state was preserved.') from exc
