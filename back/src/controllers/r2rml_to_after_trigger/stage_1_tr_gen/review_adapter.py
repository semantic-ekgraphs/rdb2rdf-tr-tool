"""Copy existing teams without replacing agent definitions or their tools."""
import threading
import json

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
            task.description += ('\nWrite explanatory text in English and format the response as Markdown. '
                                 'Preserve schema identifiers and use fenced code blocks for SQL or code.')
            correction_report = (
                '\nInclude a final Markdown section titled "Correction status". '
                'Distinguish "Applied corrections" from "Remaining corrections". '
                'Reassess the complete resulting artifact against this task criteria; do not merely '
                'repeat that the requested changes were applied. List any remaining actionable '
                'corrections with their locations and reasons. If none remain within the scope '
                'you actually checked, write exactly "Remaining corrections: No corrections." '
                'If a check could not be performed or evidence is missing, explicitly report '
                'that limitation instead of claiming there are no corrections. '
                'For an initial run, write "Applied corrections: Not applicable (initial run)." '
                'For a revision, state which requested corrections were applied and which '
                'could not be applied. Preserve the complete main artifact before this section.'
            )
            task.description += correction_report
            task.expected_output += correction_report
            if previous is not None:
                task.description += ('\nReturn the complete corrected output. Preserve unaffected information.'
                                     '\nPrevious output:\n{previous_output}'
                                     '\nUser revision instructions:\n{review_instructions}')
        if previous is not None:
            inputs.update(previous_output=previous.get('reviewed_artifact', previous['output']), review_instructions=feedback)
        if previous and not previous.get('_row_scope'):
            inputs['review_related_outputs'] = json.dumps(previous.get('task_outputs', []), ensure_ascii=False)
            for task in team.tasks:
                task.description += '\nRelated current outputs for recommended corrections:\n{review_related_outputs}'
        if previous and previous.get('_row_scope'):
            scope = previous['_row_scope']
            # Keep arbitrary Markdown/R2RML braces out of the task template.
            # CrewAI substitutes these input values without parsing them as templates.
            inputs.update(review_table_header=scope['header'], review_selected_row=scope['text'])
            for task in team.tasks:
                task.description += (
                    '\nROW-ONLY REVIEW overrides full-document and correction-report formatting. '
                    'Return ONLY one replacement Markdown data row with the same columns. '
                    'No header, separator, explanations or Correction status section. '
                    'Apply user instructions to this row only.\nTable header: {review_table_header}'
                    '\nSelected row: {review_selected_row}')
                task.expected_output = 'Exactly one replacement Markdown data row with the original column count.'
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
