#!/usr/bin/env python3
"""Generate a patch inserting the missing spaces found by findMissingSpaces.

Reads the same regions as scripts/findMissingSpaces.py (the `description:`
value and the prose lines of the body) and inserts a space where the report
proposes one:

  A   merged lowercase words, at the dictionary split of the report
  B1  camelCase merges starting lowercase, at the case boundaries
  C   after a comma, semicolon, period or closing parenthesis

Section B2 (camelCase starting uppercase) is never patched: those are
usually brand names. Use --only to patch selected tokens of any section,
including B2 ones.

Code spans, HTML entities, HTML tags, URLs and Markdown link targets are
masked out first, so they are never changed, and so are the dotted names
in `DOTTED_ALLOW` of findMissingSpaces.py (for example "de.NBI"). Writes
a unified diff that can be applied with `git apply missing-spaces.patch`.

Usage:

  python3 scripts/makeMissingSpacesPatch.py [A|B|B1|C ...]
          [--sections=A,C] [--only=tokens] [--skip=tokens] [--freq-min=N]

  sections default to "A B1 C"; "B" is a synonym of "B1"; the sections
  option takes the same names, comma-separated, and overrides the
  positional ones;
  --only/--skip take a comma-separated list of lowercase tokens;
  --only also patches the named tokens outside the chosen sections.

Output: missing-spaces.patch (repo root)
"""
import argparse
import difflib
import glob
import os
import re

from findMissingSpaces import (ALLOW, DOTTED_ALLOW, TOKEN_RE, best_split,
                               camel_segments, corpus_frequencies,
                               extract_text, load_dictionary)

ROOT = os.environ.get('REPO_ROOT',
                      os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
POSTS = os.path.join(ROOT, '_posts', '*.markdown')
OUT = os.path.join(ROOT, 'missing-spaces.patch')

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


def insertions(line, sections, dictionary, freq, freq_min, only, skip):
    """Return the positions in the line where a space must be inserted."""
    masked = mask(line)
    # paths and identifiers with a slash, as in the token scan of the report
    masked = re.sub(r'\S*(?:https?://|10\.\d{4,}/|/\S*)\S*',
                    lambda m: '\x00' * len(m.group(0)), masked)
    positions = set()

    if 'C' in sections:
        allowed = [m.span() for name in DOTTED_ALLOW
                   for m in re.finditer(re.escape(name), masked)]
        for pattern in RULES:
            for match in pattern.finditer(masked):
                span = (match.start(), match.end())
                if any(start < span[1] and span[0] < end for start, end in allowed):
                    continue
                # the punctuation is the second character of every match
                positions.add(match.start() + 2)

    for match in TOKEN_RE.finditer(masked):
        token = match.group(0)
        low = token.lower()
        if only:
            if low not in only or low in skip:
                continue
            forced = True
        else:
            if low in skip:
                continue
            if low in dictionary or low in ALLOW or len(low) < 5:
                continue
            forced = False

        is_camel = token != token.lower() and token != token.capitalize() \
            and any(c.isupper() for c in token[1:])
        if is_camel:
            segments = camel_segments(token)
            if len(segments) < 2:
                continue
            if not forced and ('B1' not in sections or low in dictionary
                               or not segments[0].islower()):
                continue
            position = match.start()
            for segment in segments[:-1]:
                position += len(segment)
                positions.add(position)
        elif forced or 'A' in sections:
            split = best_split(low, dictionary, freq, freq_min)
            if split:
                position = match.start()
                for part in split[:-1]:
                    position += len(part)
                positions.add(position)
    return sorted(positions)


def apply_insertions(text, positions):
    """Return the text with a space inserted at every given position."""
    for position in reversed(positions):
        text = text[:position] + ' ' + text[position:]
    return text


def main():
    parser = argparse.ArgumentParser(
        description='Patch the missing spaces of the findMissingSpaces report.')
    parser.add_argument('sections', nargs='*', default=[],
                        help='sections to patch: A, B (as B1) or C; default: all')
    parser.add_argument('-s', '--sections-opt', default='', metavar='SECTIONS',
                        help='comma-separated sections to patch; overrides the '
                             'positional sections')
    parser.add_argument('--only', default='',
                        help='comma-separated tokens to patch instead of a section')
    parser.add_argument('--skip', default='',
                        help='comma-separated tokens to leave out')
    parser.add_argument('--freq-min', type=int, default=2,
                        help='minimum corpus frequency of each part of a split')
    args = parser.parse_args()

    names = (args.sections_opt.split(',') if args.sections_opt
             else args.sections) or ['A', 'B1', 'C']
    sections = {'B1' if s.strip().upper() == 'B' else s.strip().upper()
                for s in names if s.strip()}
    unknown = sections - {'A', 'B1', 'C'}
    if unknown:
        parser.error('unknown section(s): %s (B2 is never patched: brand names)'
                     % ', '.join(sorted(unknown)))
    only = {t.strip().lower() for t in args.only.split(',') if t.strip()}
    skip = {t.strip().lower() for t in args.skip.split(',') if t.strip()}

    dictionary, freq = {}, {}
    if 'A' in sections or 'B1' in sections or only:
        dictionary = load_dictionary()
        texts = [extract_text(path) for path in sorted(glob.glob(POSTS))]
        freq = corpus_frequencies([d + '\n' + b for d, b in texts])

    def line_insertions(line):
        return insertions(line, sections, dictionary, freq, args.freq_min,
                          only, skip)

    patches = []
    n_insertions = 0
    for path in sorted(glob.glob(POSTS)):
        rel = os.path.relpath(path, ROOT)
        original = open(path, encoding='utf-8').read()
        updated = original

        # the value of the description: line
        desc = DESCRIPTION_RE.search(updated)
        if desc:
            value_start, value_end = desc.start(1), desc.end(1)
            value = updated[value_start:value_end]
            new_value = apply_insertions(value, line_insertions(value))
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
            positions = line_insertions(line.rstrip('\n'))
            n_insertions += len(positions)
            new_line = apply_insertions(line.rstrip('\n'), positions) + newline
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
    print('patch: %s' % OUT)
    print('sections: %s, files changed: %d, lines changed: %d, spaces: %d'
          % (', '.join(sorted(sections)), len(patches),
             sum(p.count('\n+') - 1 for p in patches), n_insertions))


if __name__ == '__main__':
    main()
