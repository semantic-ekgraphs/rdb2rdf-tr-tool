"""Reuse the existing agent teams, with session inputs and no terminal review."""
import importlib
import inspect
import os
from .session_store import ReviewError
from src.controllers.r2rml_to_after_trigger.stage_1_tr_gen.review_adapter import run_crew, serialize_answer

def run_stage_task(task_id, data, feedback, previous):
    def output(task):
        return data['tasks'][task]['result']['output']
    inputs = dict(data['inputs'])
    inputs.update(extracted_metadata=output('task1'), validated_metadata=output('task1'),
                  entity_preservation_analysis=output('task2'), transformation_rules=output('task3'),
                  validated_transformation_rules=output('task3'))
    aliases = {'task1_2': ['trigger_execution_plan'], 'task2_2': ['postgresql_after_triggers'],
               'task3_2': ['static_verification', 'trigger_static_verification'],
               'task1_3': ['test_generation', 'test_cases', 'generated_tests'],
               'task2_3': ['runtime_validation', 'runtime_logs', 'validation_logs']}
    for task, keys in aliases.items():
        if task in data['tasks']:
            for key in keys:
                inputs[key] = output(task)
    if task_id == 'task2_3':
        # Hook receives all session inputs; never report placeholder text as validation.
        target = os.environ.get('RDB_RUNTIME_WORKER')
        if not target:
            raise ReviewError(501, 'Set RDB_RUNTIME_WORKER=module:function to connect the runtime worker.')
        module, name = target.split(':', 1)
        answer = getattr(importlib.import_module(module), name)(inputs)
        if inspect.isawaitable(answer):
            import asyncio
            answer = asyncio.run(answer)
    else:
        stage2 = task_id.endswith('_2')
        module = ('src.controllers.r2rml_to_after_trigger.stage_2_after_trigger_gen.after_trigger_gen_agentic'
                  if stage2 else 'src.controllers.r2rml_to_after_trigger.stage_3_triiger_validation_repair.trigger_validation_repair_agentic')
        team_name = ('after_trigger_gen_team_' if stage2 else 'trigger_validation_repair_team_') + task_id[4]
        template = getattr(importlib.import_module(module), team_name)
        answer = run_crew(template, inputs, feedback, previous)
    if answer is None:
        raise ReviewError(502, 'The agent or worker returned an empty output.')
    return serialize_answer(answer)
