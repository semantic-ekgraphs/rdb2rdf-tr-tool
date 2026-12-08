"""Durable review state. Session identifiers are bearer capabilities; keep them private."""
import json
import sqlite3
import time
import uuid
import os
from contextlib import contextmanager
from pathlib import Path


class ReviewError(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


class ReviewStore:
    def __init__(self, path, ttl=86400, lease=600, output_dir=None):
        self.path, self.ttl, self.lease = str(path), ttl, lease
        self.output_dir = Path(output_dir or os.environ.get('RDB_OUTPUT_DIR') or Path(path).parent / 'generated')
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute('''CREATE TABLE IF NOT EXISTS reviews (
                session TEXT PRIMARY KEY, data TEXT NOT NULL, expires REAL NOT NULL,
                token TEXT, lease_until REAL)''')

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        try:
            with db:
                yield db
        finally:
            db.close()

    def create(self, inputs):
        session = str(uuid.uuid4())
        data = {"session_id": session, "inputs": inputs, "tasks": {}}
        with self.connect() as db:
            db.execute("DELETE FROM reviews WHERE expires < ?", (time.time(),))
            db.execute("INSERT INTO reviews VALUES (?, ?, ?, NULL, NULL)",
                       (session, json.dumps(data), time.time() + self.ttl))
        return session

    def _read(self, db, session):
        row = db.execute("SELECT data, expires, token, lease_until FROM reviews WHERE session=?",
                         (session,)).fetchone()
        if not row or row[1] < time.time():
            raise ReviewError(404, "Session missing or expired. Upload the files again.")
        return row

    def get(self, session):
        with self.connect() as db:
            return json.loads(self._read(db, session)[0])

    def claim(self, session):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._read(db, session)
            if row[2] and row[3] > time.time():
                raise ReviewError(409, "Another operation is already running in this session.")
            token = str(uuid.uuid4())
            db.execute("UPDATE reviews SET token=?, lease_until=? WHERE session=?",
                       (token, time.time() + self.lease, session))
            return json.loads(row[0]), token

    def commit(self, session, token, data):
        with self.connect() as db:
            changed = db.execute("UPDATE reviews SET data=?, token=NULL, lease_until=NULL "
                                 "WHERE session=? AND token=? AND lease_until>? AND expires>?",
                                 (json.dumps(data), session, token, time.time(), time.time())).rowcount
            if not changed:
                raise ReviewError(409, "Operation expired. Reload the current state before retrying.")
            # Disk failures roll back the SQLite transaction: never report an unsaved result as success.
            directory = self.output_dir / session
            directory.mkdir(parents=True, exist_ok=True)
            destination = directory / (token + '.json')
            destination.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
            for task_id, state in data['tasks'].items():
                task_dir = directory / task_id / ('v' + str(state['version']))
                task_dir.mkdir(parents=True, exist_ok=True)
                outputs = [{'title': 'Final result', 'output': state['result']['output']},
                           *state['result'].get('task_outputs', [])]
                for i, item in enumerate(outputs):
                    content = item['output']
                    content = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False, indent=2)
                    target = task_dir / ('output.md' if i == 0 else 'task-' + str(i) + '.md')
                    temporary = target.with_name(target.name + '.' + token + '.tmp')
                    temporary.write_text(content, encoding='utf-8')
                    temporary.replace(target)

    def release(self, session, token):
        with self.connect() as db:
            db.execute("UPDATE reviews SET token=NULL, lease_until=NULL WHERE session=? AND token=?",
                       (session, token))


class ReviewEngine:
    def __init__(self, store, handlers, order, review_tasks=None):
        self.store, self.handlers, self.order = store, handlers, order
        self.review_tasks = set(order if review_tasks is None else review_tasks)

    def snapshot(self, data, task):
        state = data['tasks'].get(task)
        if state is None:
            raise ReviewError(409, "Task has not been executed yet.")
        return {"session_id": data['session_id'], "task_id": task, **state}

    def operate(self, session, task, action, version=None, feedback="", row_scope=None):
        if task not in self.handlers or action not in ('run', 'rerun', 'revise', 'approve'):
            raise ReviewError(422, "Invalid task or action.")
        if action in ('revise', 'approve') and task not in self.review_tasks:
            raise ReviewError(422, "This task does not support human review.")
        if row_scope and action != "revise":
            raise ReviewError(422, "Row selection is supported only for revision.")
        data, token = self.store.claim(session)
        try:
            current = data['tasks'].get(task)
            index = self.order.index(task)
            if index:
                previous = data['tasks'].get(self.order[index - 1])
                if not previous or previous['status'] not in ('approved', 'completed'):
                    raise ReviewError(409, "Complete or approve the previous task before continuing.")
            if action != 'run':
                if not current or version != current['version']:
                    raise ReviewError(409, "Outdated version. Reload the result.")
            elif current:
                raise ReviewError(409, "Task already executed. Use review or rerun.")
            if action == 'approve':
                if current['result'].get('requires_revalidation'):
                    raise ReviewError(409, 'An intermediate output changed. Submit a full-task revision to revalidate before approval.')
                current['status'] = 'approved'
            else:
                if action == 'revise' and not feedback.strip():
                    raise ReviewError(422, "Enter revision instructions.")
                previous_result = current['result'] if current and action == 'revise' else None
                if row_scope:
                    from .row_review import select_row, merge_row
                    import copy
                    text, _, header = select_row(previous_result, row_scope)
                    previous_result = copy.deepcopy(previous_result)
                    previous_result.pop('reviewed_artifact', None)
                    previous_result['output'] = text
                    previous_result['_row_scope'] = {**row_scope, 'header': header}
                result = self.handlers[task](data, feedback.strip(), previous_result)
                if row_scope:
                    result = merge_row(current['result'], row_scope, result)
                if not result or not result.get('output'):
                    raise ReviewError(502, "The agent returned an empty output.")
                data['tasks'][task] = {
                    'result': result, 'version': (current['version'] if current else 0) + 1,
                    'status': 'awaiting_review' if task in self.review_tasks else 'completed',
                    'history': [*(current.get('history', []) if current else []),
                                *([{'feedback': feedback, 'row_scope': row_scope, 'previous_result': current['result']}] if current else [])]}
                for later in self.order[index + 1:]:
                    data['tasks'].pop(later, None)
            self.store.commit(session, token, data)
            return self.snapshot(data, task)
        finally:
            self.store.release(session, token)
