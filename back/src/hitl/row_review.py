"""Merge a single reviewed row without accepting changes elsewhere."""
import copy
import re


def cells(line):
    return re.split(r'(?<!\\)\|', line.strip().removeprefix('|').removesuffix('|'))


def select_row(result, scope):
    from .session_store import ReviewError
    try:
        index = scope.get('output_index')
        if index is not None and index < 0:
            raise ValueError()
        artifact = result if index is None else result['task_outputs'][index]
        text = artifact['output']
        lines = text.splitlines(keepends=True)
        number = scope['line']
        row = lines[number].rstrip('\r\n')
        if number < 0 or row != scope['text'] or '|' not in row:
            raise ValueError()
        header = None
        for n in range(number - 1, 0, -1):
            line = lines[n].strip()
            if not line or '|' not in line:
                break
            if all(re.fullmatch(r'\s*:?-+:?\s*', part) for part in cells(line)):
                header = lines[n-1].rstrip('\r\n')
                break
        if header is None or len(cells(row)) != len(cells(header)):
            raise ValueError()
        return text, lines, header
    except (KeyError, IndexError, TypeError, AttributeError, ValueError):
        raise ReviewError(422, 'Invalid or outdated row. Reload and select a table data row.')


def merge_row(original, scope, answer):
    from .session_store import ReviewError
    text, lines, header = select_row(original, scope)
    replacement = answer.get('output', '')
    if not isinstance(replacement, str):
        raise ReviewError(502, 'The agent did not return a Markdown row.')
    rows = [s.strip() for s in replacement.splitlines() if s.strip() and not s.strip().startswith('```')]
    if len(rows) != 1 or '|' not in rows[0] or len(cells(rows[0])) != len(cells(header)):
        raise ReviewError(502, 'The agent must return exactly one row with the original columns. Previous output preserved.')
    ending = '\r\n' if lines[scope['line']].endswith('\r\n') else '\n' if lines[scope['line']].endswith('\n') else ''
    lines[scope['line']] = rows[0] + ending
    updated = ''.join(lines)
    merged = copy.deepcopy(original)
    index = scope.get('output_index')
    if index is None:
        merged.update(output=updated, raw=updated)
        for item in merged.get('task_outputs', []):
            if item.get('output') == text:
                item['output'] = updated
    else:
        merged['task_outputs'][index]['output'] = updated
        if merged.get('output') == text:
            merged.update(output=updated, raw=updated)
        else:
            merged['requires_revalidation'] = True
            merged['reviewed_artifact'] = updated
    return merged
