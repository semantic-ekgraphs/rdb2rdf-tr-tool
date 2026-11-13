"""Copy existing teams without replacing agent definitions or their tools."""
import threading

_crew_lock = threading.Lock()


def serialize_answer(answer):
    value = getattr(answer, 'raw', answer)
    if isinstance(value, dict) and 'output' in value:
        value = value['output']
    outputs = []
    for index, item in enumerate(getattr(answer, 'tasks_output', []) or []):
        outputs.append({'title': getattr(item, 'name', None) or ('Task ' + str(index + 1)),
                        'output': getattr(item, 'raw', str(item))})
    return {'output': value, 'raw': value, 'task_outputs': outputs}


def run_crew(template, inputs, feedback, previous):
    with _crew_lock:
        team = template.copy()
        for task in team.tasks:
            task.human_input = False
            task.output_file = None
            if previous is not None:
                task.description += ('\nReturn the complete corrected output. Preserve unaffected information.'
                                     '\nPrevious output:\n{previous_output}'
                                     '\nUser revision instructions:\n{review_instructions}')
        if previous is not None:
            inputs.update(previous_output=previous['output'], review_instructions=feedback)
        answer = team.kickoff(inputs=inputs)
    return answer


def run_task(task_id, data, feedback, previous):
    from . import tr_gen_agentic as definitions
    inputs = dict(data['inputs'])
    if task_id != 'task1':
        inputs['extracted_metadata'] = data['tasks']['task1']['result']['output']
        inputs['validated_metadata'] = inputs['extracted_metadata']
    if task_id == 'task3':
        inputs['entity_preservation_analysis'] = data['tasks']['task2']['result']['output']
    template = getattr(definitions, 'transformation_rules_team_task_' + task_id[-1])
    answer = run_crew(template, inputs, feedback, previous)
    return serialize_answer(answer)
