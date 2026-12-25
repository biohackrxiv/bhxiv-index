#!/usr/bin/env python3
"""Add the affiliations of the authors to the posts in _posts/, from the source of the preprint.

The `authors:` and `affiliations:` in the YAML header of paper.md say which author has which
affiliation, often with a ROR identifier. The PDF only has numbers next to the names. paper.md is
read as in checkAuthors.py: from the git repository at the commit in cache/metadata/, or from the
Zenodo record, and it is kept in cache/markdown/ (run findMarkdown.py first).

A post gets the affiliations in the same form as paper.md, with the numbers of paper.md:

    authors:
      - name: Egon Willighagen
        orcid: 0000-0001-7542-0286
        affiliation: 12
    affiliations:
      - index: 12
        name: "Dept of Translational Genomics, NUTRIM, FHML, Maastricht University, ..."
        ror: "02jz4aj89"

The `affiliation:` value can be written with or without square brackets, as a comma-separated
list, or as a list with one number per line; all forms are read the same.

Authors of the post and of paper.md are matched on the name (without case, accents and
punctuation), then on the ORCID, and then on the family name and first initial when those occur
once in both. The order does not matter. An author that cannot be matched gets no affiliation:
nothing is guessed. Affiliations that no matched author has are left out.

Reported per post: authors that are not matched, authors without affiliation or with a number that
is not in `affiliations:`, and ROR identifiers that are not valid (format or check digits; these are
not added). Whether a ROR identifier belongs to the name next to it is not checked.

A post that already has other affiliations is only reported, unless --update-changed is given.
With --dry-run, no post is changed. With --json, the affiliations are also written to the standard
output as JSON, and the messages to the standard error.

Usage: updateAffiliations.py [--update-changed] [--dry-run] [--json] [identifier ...]

Copyright (c) 2026 Egon Willighagen

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

from checkAuthors import (author_lines, clean_name, clean_orcid, family_key, markdown_text,
                          name_key, post_authors)
from git import METADATA, POSTS, preprint_id

# spellings of `affiliation:` and `orcid:` that occur in the sources
AFFILIATION_KEY = re.compile(r'^af+il+i?ations?$')
ORCID_KEY = re.compile(r'^orch?id$')
ROR = re.compile(r'^0[0-9a-hjkmnp-tv-z]{6}[0-9]{2}$')
BASE32 = '0123456789abcdefghjkmnpqrstvwxyz'


# --- the YAML header of paper.md ---------------------------------------------------------------

def scalar(value):
    """The text of a YAML scalar on one line, without quotes and comments."""
    value = value.strip()
    if value[:1] in ('"', "'"):
        quote = value[0]
        match = re.match(r'"((?:[^"\\]|\\.)*)"' if quote == '"' else r"'((?:[^']|'')*)'", value)
        if match:
            text = match.group(1)
            return re.sub(r'\\(["\\/])', r'\1', text) if quote == '"' else text.replace("''", "'")
    value = re.sub(r'(^|\s)#.*$', '', value).strip()
    return '' if value in ('~', 'null', 'Null', 'NULL') else value


def header_items(text, key):
    """The items of a top-level list of mappings in the YAML header, as [{key: value}]. A value is
    a text, or a list when it is a list with one value per line."""
    match = re.match(r'\ufeff?\s*---\s*\n(.*?)\n(---|\.\.\.)\s*(\n|$)', text or '', re.S)
    lines = match.group(1).split('\n') if match else []
    start = next((i for i, line in enumerate(lines) if re.match(key + r':\s*(#.*)?$', line)), None)
    if start is None:
        return []
    items, indent, current = [], None, None
    for line in lines[start + 1:]:
        if not line.strip() or line.lstrip().startswith('#'):
            continue
        dash = re.match(r'^(\s*)-(\s+|$)', line)
        if not line[0].isspace() and not dash:
            break  # the next top-level key
        if dash and (indent is None or len(dash.group(1)) <= indent):
            indent = len(dash.group(1))
            items.append({})
            current = None
            line = line[dash.end():]
            if not line.strip():
                continue
        elif dash and current is not None and \
                (not items[-1][current] or isinstance(items[-1][current], list)):  # a list value
            items[-1][current] = (items[-1][current] or []) + [scalar(line[dash.end():])]
            continue
        found = re.match(r'^\s*([\w-]+)\s*:(?:\s+(.*))?$', line)
        if found and items:
            current = found.group(1).lower()
            items[-1][current] = (found.group(2) or '').strip()
        elif items and current is not None and isinstance(items[-1][current], str):
            items[-1][current] += ' ' + line.strip()  # a value that continues on the next line
    return [{k: v if isinstance(v, list) else scalar(v) for k, v in item.items()}
            for item in items]


def numbers(value):
    """The affiliation numbers in `1`, `1, 6`, `[1, 6]`, or a list. Markers for corresponding
    authors and equal contributions (`1,\\#,\\*`) are left out."""
    values = value if isinstance(value, list) else re.split(r'[,;]', value.strip('[] '))
    values = [re.sub(r'[\\#*^$†‡§]', '', v).strip(' "\'') for v in values]
    return list(dict.fromkeys(v for v in values if v))


def ror_id(value):
    """The bare ROR identifier in a value (`02jz4aj89`, or a URL), None when there is none, and
    False when it is not valid (format, or the check digits: ISO 7064 MOD 97-10)."""
    value = re.sub(r'^(https?://)?(www\.)?ror\.org/', '', (value or '').strip().lower()).strip('/')
    if value in ('', 'none', 'n/a', 'na'):
        return None
    if not ROR.match(value):
        return False
    number = 0
    for character in value[:-2]:
        number = number * 32 + BASE32.index(character)
    return value if 98 - number * 100 % 97 == int(value[-2:]) else False


def source_authors(text):
    """([{'name', 'orcid', 'numbers'}], [{'index', 'name', 'ror'}], [message]) of paper.md."""
    messages, affiliations, authors = [], [], []
    for item in header_items(text, 'affiliations'):
        index, name = item.get('index', ''), re.sub(r'\s+', ' ', item.get('name', '')).strip()
        if not index or not name:
            messages.append('affiliation without number or name: %s' % (name or index or '(empty)'))
            continue
        if any(a['index'] == index for a in affiliations):
            messages.append('more than one affiliation has number %s; the first is used' % index)
            continue
        ror = ror_id(item.get('ror'))
        if ror is False:
            messages.append('ROR of affiliation %s is not valid: %s' % (index, item['ror']))
        affiliations.append({'index': index, 'name': name, 'ror': ror or None})
    known = {a['index'] for a in affiliations}
    for item in header_items(text, 'authors'):
        name = clean_name(item.get('name') or ' '.join(
            item.get(key, '') for key in ('given-names', 'given', 'non-dropping-particle',
                                          'surname', 'family-names', 'family')))
        name = re.sub(r'\s*\([A-Z]{2,4}\)$', '', name)  # initials: "Nick Juty (NJ)"
        if not name:
            continue
        value = next((v for k, v in item.items() if AFFILIATION_KEY.match(k)), '')
        orcid = next((v for k, v in item.items() if ORCID_KEY.match(k)), None)
        found = numbers(value)
        unknown = [n for n in found if n not in known]
        if unknown:
            messages.append('%s has affiliation %s, which is not in the list'
                            % (name, ', '.join(unknown)))
        elif not found:
            messages.append('%s has no affiliation in paper.md' % name)
        authors.append({'name': name, 'orcid': clean_orcid(orcid),
                        'numbers': [n for n in found if n in known]})
    return authors, affiliations, messages


# --- matching and writing ----------------------------------------------------------------------

def match_authors(in_post, in_source):
    """{index in the post: index in the source}, each used once; see the top of this file."""
    def initial_and_family(author):
        return name_key(author['name'])[:1], family_key(author['name'])

    found = {}
    for key in (lambda a: name_key(a['name']), lambda a: a['orcid'], initial_and_family):
        left = [(i, key(a)) for i, a in enumerate(in_post) if i not in found]
        right = [(j, key(a)) for j, a in enumerate(in_source) if j not in found.values()]
        for i, value in left:
            same = [j for j, other in right if other == value]
            if value and len(same) == 1 and [v for _, v in left].count(value) == 1:
                found[i] = same[0]
    return found


def yaml_token(value):
    return value if re.fullmatch(r'0|[1-9]\d*', value) else json.dumps(value, ensure_ascii=False)


def affiliation_lines(affiliations):
    if not affiliations:
        return []
    lines = ['affiliations:']
    for affiliation in affiliations:
        lines.append('  - index: ' + yaml_token(affiliation['index']))
        lines.append('    name: ' + json.dumps(affiliation['name'], ensure_ascii=False))
        if affiliation['ror']:
            lines.append('    ror: "%s"' % affiliation['ror'])
    return lines


def update_post(path, text, update_changed=False, dry_run=False):
    """(status, [message], [author with affiliations]); status: added, changed, ok or nothing."""
    with open(path, encoding='utf-8') as f:
        lines = f.read().split('\n')
    start, stop, in_post = post_authors(lines)
    in_source, affiliations, messages = source_authors(text)
    if start is None or not in_source or not affiliations:
        return 'nothing', ['no authors with affiliations in paper.md'], []
    matched = match_authors(in_post, in_source)
    messages += ['%s is not in paper.md' % a['name']
                 for i, a in enumerate(in_post) if i not in matched]
    messages += ['%s is only in paper.md' % a['name']
                 for j, a in enumerate(in_source) if j not in matched.values()]
    used, result = set(), []
    for i, author in enumerate(in_post):
        own = in_source[matched[i]]['numbers'] if i in matched else []
        used.update(own)
        author['extra'] = [line for line in author.get('extra', [])
                           if not line.startswith('    affiliation:')]
        if own:
            author['extra'].append('    affiliation: %s' % ', '.join(map(yaml_token, own)))
        result.append({'name': author['name'], 'orcid': author['orcid'],
                       'affiliations': [{'name': a['name'], 'ror': a['ror']}
                                        for n in own for a in affiliations if a['index'] == n]})
    if not used:
        return 'nothing', messages + ['no author of the post has an affiliation in paper.md'], result

    end = lines.index('---', 1)
    first = next((i for i in range(stop, end) if lines[i] == 'affiliations:'), None)
    new = lines[:start + 1] + author_lines(in_post) + \
        affiliation_lines([a for a in affiliations if a['index'] in used])
    if first is None:
        new += lines[stop:]
    else:
        last = first + 1
        while last < end and lines[last].startswith(' '):
            last += 1
        new += lines[stop:first] + lines[last:]
    if new == lines:
        return 'ok', messages, result
    has_affiliations = first is not None or any(line.startswith('    affiliation:')
                                                for line in lines[start + 1:stop])
    if (update_changed or not has_affiliations) and not dry_run:
        with open(path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(new))
    return 'changed' if has_affiliations else 'added', messages, result


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--update-changed', action='store_true',
                        help='also replace affiliations that differ from paper.md '
                             '(by default they are only reported)')
    parser.add_argument('--dry-run', action='store_true', help='do not change the posts')
    parser.add_argument('--json', action='store_true',
                        help='write the affiliations as JSON to the standard output')
    parser.add_argument('--metadata', default=METADATA,
                        help='folder with the metadata JSON files (default: cache/metadata)')
    parser.add_argument('ids', nargs='*', help='only these identifiers (default: all)')
    args = parser.parse_args()

    log = sys.stderr if args.json else sys.stdout
    wanted = {i.lower() for i in args.ids}
    counts = dict.fromkeys(('added', 'changed', 'ok', 'nothing', 'no source', 'failed'), 0)
    output = []
    for path in sorted(glob.glob(POSTS)):
        identifier = preprint_id(path)
        if not identifier or (wanted and identifier.lower() not in wanted):
            continue
        messages = []
        try:
            with open(os.path.join(args.metadata, identifier + '.json'), encoding='utf-8') as f:
                text = markdown_text(identifier, json.load(f))
        except FileNotFoundError:
            text = None
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError,
                ValueError) as error:
            counts['failed'] += 1
            print('%s: cannot read paper.md: %s' % (identifier, error), file=log)
            continue
        if not text:
            status = 'no source'
        else:
            status, messages, authors = update_post(path, text, args.update_changed, args.dry_run)
            output.append({'id': identifier, 'authors': authors})
        counts[status] += 1
        if status == 'changed':
            messages.append('affiliations differ from paper.md (%s)' % (
                'updated' if args.update_changed and not args.dry_run else 'not updated'))
        for message in messages:
            print('%s: %s' % (identifier, message), file=log)
    print('Added: %(added)d, different: %(changed)d, unchanged: %(ok)d, no affiliations: '
          '%(nothing)d, no paper.md: %(no source)d, failed: %(failed)d' % counts, file=log)
    if args.json:
        json.dump(output, sys.stdout, indent=2, ensure_ascii=False)
        print()
    return 1 if counts['failed'] else 0


if __name__ == '__main__':
    sys.exit(main())
