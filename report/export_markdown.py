"""Export the human-readable Markdown edition from report-content.json."""
from pathlib import Path
import html
import json
import re

ROOT = Path(__file__).resolve().parent

def markdown(text):
    text = re.sub(r'<link href="([^"]+)"[^>]*>(.*?)</link>', r'[\2](\1)', text)
    text = re.sub(r'<b>(.*?)</b>', r'**\1**', text)
    return html.unescape(text.replace('<br/>', '\n'))

def export(content):
    sections = []
    for page in content['pages']:
        blocks = ['# ' + page['title']]
        for block in page['blocks']:
            kind = block['type']
            if kind == 'paragraph':
                blocks.append(('## ' if block['style'] == 'h2' else '') + markdown(block['text']))
            elif kind == 'code':
                blocks.append('```text\n' + block['text'] + '\n```')
            elif kind == 'timeline':
                blocks.append('\n'.join(f'{n}. **{title}** - {detail}' for n, title, detail in block['rows']))
            elif kind == 'table':
                rows = [block['headers'], ['---'] * len(block['headers']), *block['rows']]
                blocks.append('\n'.join('| ' + ' | '.join(markdown(str(c)).replace('|', '\\|') for c in row) + ' |' for row in rows))
            else:
                raise ValueError(kind)
        sections.append('\n\n'.join(blocks))
    return '\n\n'.join(sections) + '\n'

if __name__ == '__main__':
    (ROOT / 'report.md').write_text(export(json.loads((ROOT / 'report-content.json').read_text())))
