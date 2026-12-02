#!/usr/bin/env python3
"""Final CHEX-MATE launch edits. Run from the website root with Python 3."""
import argparse
import re
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--apply', action='store_true', help='Write changes (default: preview only).')
args = parser.parse_args()
root = Path.cwd()
if not all((root / name).is_file() for name in ('index.html', 'participants.html', 'registration.html')):
    parser.error('Run from the website root, containing index.html and participants.html.')

# Fixed publication date, in the same format as the existing footer.
DATE = 'December 2, 2026'
footer = re.compile(r'(<div\b[^>]*\bclass\s*=\s*["\'][^"\']*\blast-update\b[^"\']*["\'][^>]*>).*?(</div\s*>)', re.I | re.S)
heading = re.compile(r'<h2\b[^>]*>\s*List of Participants\s*</h2\s*>', re.I)
end = re.compile(r'(\s*</div\s*>\s*</section\s*>)', re.I)
changes = {}
warnings = []
for path in sorted(root.glob('*.html')):
    if path.is_symlink():
        warnings.append(f'{path.name}: symlink skipped')
        continue
    with path.open(encoding='utf-8', newline='') as f:
        text = f.read()
    updated = text
    if path.name == 'participants.html':
        h = heading.search(updated)
        e = end.search(updated, h.end()) if h else None
        if not h or not e:
            parser.error('Participants content block not recognised; no files modified.')
        body = updated[h.end():e.start()]
        if 'participant_list.pdf' in body or 'To be published' in body:
            newline = '\r\n' if '\r\n' in text else '\n'
            updated = updated[:h.end()] + newline + '\t\t\t\t\t<p>To be published.</p>' + updated[e.start():]
        else:
            parser.error('Expected participant PDF or placeholder not found; no files modified.')
        if 'participant_list.pdf' in updated:
            parser.error('Unexpected additional participant PDF reference; no files modified.')
    updated, count = footer.subn(lambda m: m.group(1) + 'Last update on ' + DATE + m.group(2), updated)
    if not count:
        if re.search(r'http-equiv\s*=\s*["\']refresh["\']', text, re.I):
            print(f'SKIP {path.name}: redirect page')
        else:
            warnings.append(f'{path.name}: no last-update footer found; inspect manually')
    if updated != text:
        changes[path] = updated
        print(f'UPDATE {path.name}')
    elif count:
        print(f'OK     {path.name}')

for warning in warnings:
    print('CHECK:', warning)
if not changes:
    print('No changes needed.')
elif args.apply:
    for path, content in changes.items():
        with path.open('w', encoding='utf-8', newline='') as f:
            f.write(content)
    print(f'Updated {len(changes)} HTML file(s). Review with git diff.')
else:
    print(f'Preview: {len(changes)} file(s) would change. Run again with --apply.')
