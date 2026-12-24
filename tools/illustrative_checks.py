"""Match illustrative-case records to explicit report headings."""
import re

def missing_illustrative_sections(content, cases):
    headings = {
        match.group(1)
        for page in content['pages']
        for block in page['blocks']
        if block['type'] == 'paragraph' and block.get('style') in {'h1', 'h2'}
        for match in [re.match(r'^(I\d{2}[a-z]?)\.', block['text'])]
        if match
    }
    missing = []
    for case in cases:
        if case.get('subcases'):
            missing.extend(missing_illustrative_sections(content, case['subcases']))
        elif case['id'] not in headings:
            missing.append(case['id'])
    return missing
