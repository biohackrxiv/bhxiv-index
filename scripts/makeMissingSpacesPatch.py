#!/usr/bin/env python3
"""Generate a patch inserting the missing spaces of report section C.

Reads the same regions as scripts/findMissingSpaces.py (the `description:`
value and the prose lines of the body) and inserts a space after a comma,
semicolon, period or closing parenthesis when a letter follows directly.
Code spans, HTML entities, HTML tags, URLs and Markdown link targets are
masked out first, so they are never changed, and so are the dotted names
in `DOTTED_ALLOW` of findMissingSpaces.py (for example "de.NBI"). Writes
a unified diff that can be applied with `git apply missing-spaces-C.patch`.

Output: missing-spaces-C.patch (repo root)
"""
import difflib
import glob
import os
import re

from findMissingSpaces import DOTTED_ALLOW

ROOT = os.environ.get('REPO_ROOT',
                      os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
POSTS = os.path.join(ROOT, '_posts', '*.markdown')
OUT = os.path.join(ROOT, 'missing-spaces-C.patch')

FRONT_MATTER_RE = re.compile(r'\A---\n.*?\n---\n', re.S)
DESCRIPTION_RE = re.compile(r'^description:\s*"(.*)"\s*$', re.M)

RULES = [
    re.compile(r'[A-Za-z][;,][A-Za-z]'),
    re.compile(r'[a-z]\.[A-Z]'),
    re.compile(r'[a-z]\)[A-Z]'),
]

MASKS = [
    re.compile(r'`[^`]*`'),
    re.compile(r'&\w+;'),
    re.compile(r'<[^>]+>'),
    re.compile(r'\S*(?:https?://|10\.\d{4,}/)\S*'),
    re.compile(r'\]\([^)]*\)'),
]


def mask(text):
    """Replace ignored regions with NUL characters, keeping all offsets."""
    for pattern in MASKS:
        text = pattern.sub(lambda m: '\x00' * len(m.group(0)), text)
    return text


def insertions(line):
    """Return the positions in the line where a space must be inserted."""
    masked = mask(line)
    # never insert inside the dotted names of DOTTED_ALLOW
    allowed = [m.span() for name in DOTTED_ALLOW
               for m in re.finditer(re.escape(name), masked)]
    positions = set()
    for pattern in RULES:
        for match in pattern.finditer(masked):
            span = (match.start(), match.end())
            if any(start < span[1] and span[0] < end for start, end in allowed):
                continue
            # the punctuation is the second character of every match
            positions.add(match.start() + 2)
    return sorted(positions)


def fixed(text):
    """Return the text with a space inserted at every found position."""
    for pos in reversed(insertions(text)):
        text = text[:pos] + ' ' + text[pos:]
    return text


def main():
    patches = []
    for path in sorted(glob.glob(POSTS)):
        rel = os.path.relpath(path, ROOT)
        original = open(path, encoding='utf-8').read()
        updated = original

        # the value of the description: line
        desc = DESCRIPTION_RE.search(updated)
        if desc:
            value_start, value_end = desc.start(1), desc.end(1)
            value = updated[value_start:value_end]
            new_value = fixed(value)
            if new_value != value:
                updated = updated[:value_start] + new_value + updated[value_end:]

        # the prose lines of the body
        front = FRONT_MATTER_RE.match(updated)
        body_start = front.end() if front else 0
        lines = updated.splitlines(keepends=True)
        offset = 0
        for index, line in enumerate(lines):
            start, next_offset = offset, offset + len(line)
            offset = next_offset
            if start < body_start or not line.strip():
                continue
            stripped = line.strip()
            if stripped.startswith('<') or stripped.startswith('{%'):
                continue
            newline = '\n' if line.endswith('\n') else ''
            new_line = fixed(line.rstrip('\n')) + newline
            if new_line != line:
                lines[index] = new_line
        updated = ''.join(lines)

        if updated != original:
            diff = difflib.unified_diff(
                original.splitlines(keepends=True),
                updated.splitlines(keepends=True),
                fromfile='a/' + rel, tofile='b/' + rel, lineterm='\n')
            patches.append(''.join(diff))

    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(''.join(patches))
    n_files = len(patches)
    n_hunks = sum(p.count('\n@@') for p in patches)
    print('patch: %s' % OUT)
    print('files changed: %d, hunks: %d' % (n_files, n_hunks))


if __name__ == '__main__':
    main()
