#!/usr/bin/env python3
"""Write a report of possible problems with the affiliations in the posts to feedback/affiliations.md.

The affiliations that updateAffiliations.py added to the posts in _posts/ come from paper.md. This
script compares them with the PDF of the preprint in cache/pdfs/ (see cachePdfs.py), read with
`pdftotext` and `pdftohtml` (Poppler). The authors are matched on the name, the ORCID, and the
family name. Affiliations are compared on their name, not on their number. The report lists:

  * authors with another affiliation in the PDF than in the post;
  * authors without affiliation in the post, with the affiliation that the PDF has;
  * preprints with affiliations in paper.md, but not in the post;
  * ROR identifiers that the ROR registry (https://ror.org) has for an organization with another
    name or in another country than the affiliation;
  * notes in the list of affiliations ("Corresponding authors"), and names with markup;
  * affiliations in the PDF that no author has.

These are possible problems, to be checked by hand: the comparison of names is not exact, and the
numbers in some PDFs can be read in more than one way (2,3 is sometimes printed as 23). Differences
in the names of the authors are reported by checkAuthors.py.

The records of the ROR registry are kept in cache/ror/; remove that folder to get them again. With
--no-ror, the ROR identifiers are not checked. The posts are never changed. The report is only
written when all posts are checked, and leaves out unlisted posts. The page
feedback/affiliations.html shows the report on the website.

Usage: affiliationsReport.py [--no-ror] [--jobs N] [--output FILE] [identifier ...]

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
import concurrent.futures
import datetime
import difflib
import glob
import html
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

from checkAuthors import (PDFS, SITE, family_key, markdown_escape, markdown_text, name_key,
                          pdf_authors, post_authors, post_info)
from git import METADATA, POSTS, preprint_id
from openalex import USER_AGENT
from updateAffiliations import header_items, match_authors, numbers, source_authors

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(HERE, '..', 'feedback', 'affiliations.md')
ROR_CACHE = os.path.join(HERE, '..', 'cache', 'ror')
ROR_API = 'https://api.ror.org/v2/organizations'
# the kinds of findings, in the order of the report: (key, heading, explanation)
SECTIONS = [
    ('differs', 'Affiliations that differ between the index and the PDF',
     'The index has what paper.md says; the PDF says something else. The numbers are those in the '
     'index and in the PDF.'),
    ('missing', 'Authors without affiliation in the index',
     'The PDF has an affiliation for these authors, or a number for one. Either the name in the '
     'index differs too much from the name in paper.md, or paper.md has no (valid) affiliation '
     'for them.'),
    ('none', 'Preprints without affiliations in the index',
     'The Markdown source (paper.md) has affiliations, but they could not be added to any author.'),
    ('ror', 'ROR identifiers that may be of another organization',
     'The identifiers are valid, but the ROR registry has them for an organization with another '
     'name, or in another country. They come from paper.md. The suggestions are from the ROR '
     'registry too, and must be checked.'),
    ('note', 'Notes in the list of affiliations',
     'These are notes about the authors, not affiliations.'),
    ('markup', 'Affiliations with markup',
     'The names have markup that should not be shown.'),
    ('unused', 'Affiliations that no author has',
     'These affiliations are in the list in the PDF, but no author has their number. The number of '
     'an author may be wrong.'),
    ('pdf', 'PDFs that could not be checked', ''),
]
NOTE = re.compile(r'\b(these|corresponding|equal\w*)\b.*\b(authors?|contribut\w+)\b'
                  r'|\bauthors?\b.*\b(contributed|equal\w*)\b', re.I)
MARKUP = re.compile(r'&#?\w+;|\\[^\w\s]|</?\w+[^>]*>|\]\(')
END = re.compile(r'\n[^\n]*\bseries:|\nSubmitted:')
# spellings of countries that the ROR registry does not have
COUNTRIES = {'uk': 'GB', 'england': 'GB', 'scotland': 'GB', 'usa': 'US', 'us': 'US',
             'united states of america': 'US', 'czech republic': 'CZ', 'czechia': 'CZ',
             'the netherlands': 'NL', 'netherlands': 'NL', 'germany': 'DE'}


# --- comparing names ---------------------------------------------------------------------------

def compact(text):
    return name_key(text).replace(' ', '')


def words(text):
    return set(name_key(text).split()) - {'the', 'of', 'and', 'for', 'in', 'at', 'de', 'und', 'et'}


def same_affiliation(a, b):
    """True when two names are the same affiliation: only small differences in the spelling, or one
    has details (such as the address) that the other does not have."""
    first, second = compact(html.unescape(a)), compact(html.unescape(b))
    if not first or not second:
        return False
    if first in second or second in first:
        return True
    words_a, words_b = words(html.unescape(a)), words(html.unescape(b))
    return difflib.SequenceMatcher(None, first, second, autojunk=False).ratio() >= 0.85 or \
        (min(len(words_a), len(words_b)) > 2 and (words_a <= words_b or words_b <= words_a))


def only_in(first, second):
    """The (number, name) in `first` for which `second` does not have the same affiliation."""
    return [(n, a) for n, a in first if not any(same_affiliation(a, b) for _, b in second)]


# --- the PDF -----------------------------------------------------------------------------------

def pdf_text(pdf):
    """The text of the first pages, without the glyphs of the ORCID icons."""
    text = subprocess.run(['pdftotext', '-raw', '-l', '3', pdf, '-'], check=True,
                          capture_output=True, text=True, timeout=120).stdout
    return re.sub('[\ue000-\uf8ff\x00-\x08\x0e-\x1f]', ' ', text)


def split_list(text):
    """{number: name} of a list such as `1 First, Country 2 Second, Country a A note`. A number is
    only the next one when it is the lowest that is higher than the previous one, so that most
    numbers in addresses are skipped."""
    tokens = [(m.group(1), m.start(), m.end())
              for m in re.finditer(r'(?<!\S)(\d{1,2}|[a-e])(?=\s+\d*[^\W\d_]|\s+[“"\'(]|\s+\d+\s|\s*$)', text)]
    order = [str(i) for i in range(1, 100)] + list('abcde')
    found, position, start = [], 0, -1
    while position < len(order):
        # allow gaps in the numbers, but prefer the next one
        ahead = order[position:position + 4]
        if position and position < 99:
            ahead += ['a']
        token = next((t for number in ahead for t in tokens if t[0] == number and t[1] > start), None)
        if not token:
            break
        found.append(token)
        start, position = token[1], order.index(token[0]) + 1
    names = {}
    for index, (number, _, end) in enumerate(found):
        stop = found[index + 1][1] if index + 1 < len(found) else len(text)
        names[number] = re.sub(r'\s+', ' ', text[end:stop]).strip()
    return names


def readings(digits, known, joined):
    """The ways to read the numbers of an author: `710` can be 7,10 when the PDF never has
    commas between the numbers (joined). The first one is the most likely."""
    result = [[]]
    for value in digits:
        options = [[value]] if value in known or len(value) == 1 else []
        if joined and len(value) > 1:
            def split(rest, last):
                if not rest:
                    return [[]]
                return [[rest[:n]] + tail for n in (1, 2) if len(rest) >= n and rest[:n] in known
                        and int(rest[:n]) > last for tail in split(rest[n:], int(rest[:n]))]
            options += split(value, 0)
        result = [r + o for r in result for o in (options or [[value]])]
    return result


def pdf_affiliations(pdf):
    """([{'name', 'orcid', 'readings'}], {number: name}) of the first pages, or None."""
    authors, text = pdf_authors(pdf), pdf_text(pdf)
    end = END.search(text)
    head = text[:end.start()] if end else text[:6000]
    if not authors:
        return None
    position, commas = 0, False
    for author in authors:
        author['name'] = re.sub(r'\s*\([A-Z]{2,4}\)$', '', author['name'])
        pattern = r'[\W_]*'.join(map(re.escape, re.findall(r'[^\W_]+', author['name'])))
        match = re.compile('(?i:%s)' % pattern + r'\s*(?:\([A-Z]{2,4}\))?(?:[^\w,]|(?i:ORCID)\b)*'
                           r'((?:\d+(?:\s*,\s*(?=\d|[a-e]\b))?|[a-e]\b(?:\s*,\s*(?=\d))?)*)').search(head, position)
        author['digits'] = re.findall(r'\d+', match.group(1)) if match else []
        commas = commas or len(author['digits']) > 1
        if match:
            position = match.end()
    if not position:
        return None
    affiliations = split_list(head[position:])
    for author in authors:
        author['readings'] = readings(author.pop('digits'), affiliations, not commas)
    return authors, affiliations


def match_with_pdf(in_post, in_pdf):
    """{index in the post: index in the PDF}: as in updateAffiliations.py, and then on a family
    name that occurs once in both, or a name that is a part of the other or spelled almost the same."""
    found = match_authors(in_post, in_pdf)
    for close in (False, True):
        left = [i for i in range(len(in_post)) if i not in found]
        right = [j for j in range(len(in_pdf)) if j not in found.values()]
        for i in left:
            family = family_key(in_post[i]['name'])
            own = set(name_key(in_post[i]['name']).split())
            same = [j for j in right if family == family_key(in_pdf[j]['name']) or close and
                    (len(own) > 1 and own <= set(name_key(in_pdf[j]['name']).split()) or difflib.SequenceMatcher(None, name_key(in_post[i]['name']),
                                            name_key(in_pdf[j]['name'])).ratio() >= 0.75)]
            if len(same) == 1 and same[0] not in found.values():
                found[i] = same[0]
    return found


# --- the ROR registry --------------------------------------------------------------------------

def ror_json(url, name):
    """The JSON of a ROR API call, kept in cache/ror/."""
    path = os.path.join(ROR_CACHE, name + '.json')
    if os.path.exists(path):
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    request = urllib.request.Request(url, headers={'Accept': 'application/json',
                                                   'User-Agent': USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            data = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        data = {}
    os.makedirs(ROR_CACHE, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    return data


def ror_record(ror):
    return ror_json(ROR_API + '/' + ror, ror)


def ror_suggestions(name):
    """The records that fit the name of an affiliation best, according to the ROR registry."""
    key = 'affiliation-' + re.sub(r'\W+', '-', name_key(name))[:150]
    data = ror_json(ROR_API + '?' + urllib.parse.urlencode({'affiliation': name}), key)
    items = data.get('items') or []
    return [i['organization'] for i in items if i.get('chosen')] or \
        [i['organization'] for i in items if i['score'] >= 1]


def ror_name(record):
    return next((n['value'] for n in record['names'] if 'ror_display' in n['types']),
                record['names'][0]['value'])


def ror_places(record):
    return [location['geonames_details'] for location in record.get('locations') or []]


def country_of(name, known):
    """The code of the country at the end of an affiliation, or None."""
    last = name_key(html.unescape(name).rstrip('. ').rsplit(',', 1)[-1])
    return known.get(last)


def ror_problem(name, record, known, rare=()):
    """Why the record does not fit the name of the affiliation, or None. The words in `rare` are
    enough to recognize the organization ("Janelia")."""
    if not record:
        return 'is not in the ROR registry'
    where = ', '.join('%s, %s' % (p['name'], p['country_name']) for p in ror_places(record)[:1])
    text, name_words = ' %s ' % name_key(html.unescape(name)), words(html.unescape(name))
    fits = False
    for entry in record['names']:
        key = name_key(entry['value'])
        own = words(entry['value'])
        if key and (' %s ' % key in text or own & name_words & set(rare) or own and len(own & name_words) >= 0.75 * len(own)
                    and len(own) > 1):
            fits = True
    if not fits:
        return 'is %s (%s) in the ROR registry' % (ror_name(record), where)
    country = country_of(name, known)
    if country and country not in {p['country_code'] for p in ror_places(record)}:
        return 'is %s in %s in the ROR registry' % (ror_name(record), where)
    return None


def check_rors(posts, pool):
    """Add the findings for the ROR identifiers to the posts."""
    rors = sorted({a['ror'] for post in posts for a in post['affiliations'] if a.get('ror')})
    records = dict(zip(rors, pool.map(ror_record, rors)))
    known = dict(COUNTRIES)
    for record in records.values():
        for place in ror_places(record) if record else []:
            known[name_key(place['country_name'])] = place['country_code']
            known[place['country_code'].lower()] = place['country_code']
    # words that are in the names of only one of the organizations, and are not a place
    in_records = {ror: {w for n in record['names'] for w in words(n['value'])}
                  for ror, record in records.items() if record}
    places = {w for record in records.values() if record for p in ror_places(record)
              for w in words('%s %s' % (p['name'], p['country_name']))}
    rare = {w for own in in_records.values() for w in own if len(w) > 5 and w not in places and
            sum(w in other for other in in_records.values()) == 1}
    problems = []
    for post in posts:
        for affiliation in post['affiliations']:
            ror = affiliation.get('ror')
            problem = ror_problem(affiliation['name'], records[ror], known, rare) if ror else None
            if problem:
                problems.append((post, affiliation, problem))
    suggestions = pool.map(lambda p: ror_suggestions(p[1]['name']), problems)
    for (post, affiliation, problem), others in zip(problems, suggestions):
        name, ror = affiliation['name'], affiliation['ror']
        text = '%s (%s): %s %s' % (name, affiliation['index'], ror, problem)
        fitting = [o for o in others if not o['id'].endswith(ror) and not ror_problem(name, o, known)]
        if len(fitting) == 1:
            text += '. Suggestion: %s (%s)' % (fitting[0]['id'].rsplit('/', 1)[-1],
                                              ror_name(fitting[0]))
        post['findings'].append(('ror', text))


# --- the posts ---------------------------------------------------------------------------------

def show(affiliations):
    return '; '.join('%s (%s)' % (name or 'no name', number) for number, name in affiliations)


def compare(in_post, affiliations, in_pdf, pdf_list):
    """[(kind, text)] of the authors of a post and of the PDF."""
    names = {a['index']: a['name'] for a in affiliations}
    findings, differing = [], {}
    matched = match_with_pdf(in_post, in_pdf)
    for i, author in enumerate(in_post):
        own = [(n, names[n]) for n in author['numbers'] if n in names and not NOTE.search(names[n])]
        if i not in matched:
            if not own:
                findings.append(('missing', '%s is not in the PDF' % author['name']))
            continue
        other = in_pdf[matched[i]]
        options = [[(n, pdf_list.get(n, '')) for n in reading if not NOTE.search(pdf_list.get(n, ''))]
                   for reading in other['readings']]
        if not own:
            if options[0]:
                name = author['name']
                if name_key(name) != name_key(other['name']):
                    name += ' (%s in the PDF)' % other['name']
                text = '; '.join(a and '%s (%s)' % (a, n) or
                                 'number %s, which is not in the list of affiliations in the PDF' % n
                                 for n, a in options[0])
                findings.append(('missing', '%s: %s' % (name, text)))
            continue
        if not options[0]:
            findings.append(('pdf', 'no affiliation number found for %s' % author['name']))
            continue
        # the reading of the numbers that is most like the post
        best = min(options, key=lambda o: len(only_in(own, o)) + len(only_in(o, own)))
        if only_in(own, best) or only_in(best, own):
            differing.setdefault((show(own), show(best)), []).append(author['name'])
    for (own, other), authors in differing.items():
        findings.append(('differs', '%s in the index: %s, in the PDF: %s'
                         % (', '.join(authors), own, other)))
    used = {n for a in in_pdf for reading in a['readings'] for n in reading}
    if used:
        for number, name in pdf_list.items():
            if number.isdigit() and number not in used and name and not NOTE.search(name):
                findings.append(('unused', '%s (%s)' % (name, number)))
    return findings


def check_post(path, metadata_folder, pdf_folder):
    """{'path', 'authors', 'affiliations', 'findings', 'compared'} of a post."""
    with open(path, encoding='utf-8') as f:
        text = f.read()
    identifier = preprint_id(path)
    _, _, authors = post_authors(text.split('\n'))
    affiliations = [a for a in header_items(text, 'affiliations') if a.get('index') and a.get('name')]
    post = {'path': path, 'authors': authors, 'affiliations': affiliations, 'findings': [],
            'compared': False}
    findings = post['findings']
    if not identifier:
        return post
    if not affiliations:
        try:
            with open(os.path.join(metadata_folder, identifier + '.json'), encoding='utf-8') as f:
                source = markdown_text(identifier, json.load(f))
        except (OSError, ValueError, subprocess.SubprocessError):
            source = None
        in_source, listed, _ = source_authors(source) if source else ([], [], [])
        if listed and any(a['numbers'] for a in in_source):
            text = 'In paper.md: ' + show([(a['index'], a['name']) for a in listed])
            keys = [name_key(a['name']) for a in in_source]
            twice = sorted({a['name'] for a in in_source if keys.count(name_key(a['name'])) > 1})
            if twice:
                text += '. More than once in the authors of paper.md: ' + ', '.join(twice)
            findings.append(('none', text))
        return post

    for author, item in zip(authors, header_items(text, 'authors')):
        author['numbers'] = numbers(item.get('affiliation', ''))
    for affiliation in affiliations:
        label = '%s (%s)' % (affiliation['name'], affiliation['index'])
        if NOTE.search(affiliation['name']):
            findings.append(('note', label))
        if MARKUP.search(affiliation['name']):
            findings.append(('markup', label))
    pdf = os.path.join(pdf_folder, identifier + '.pdf')
    if not os.path.exists(pdf):
        findings.append(('pdf', 'no cached PDF (%s.pdf); run `make cachePdfs`' % identifier))
        return post
    try:
        found = pdf_affiliations(pdf)
    except (subprocess.SubprocessError, OSError) as error:
        findings.append(('pdf', 'cannot read the PDF: %s' % error))
        return post
    if not found or not found[1]:
        findings.append(('pdf', 'cannot find the affiliations in the PDF'))
        return post
    post['compared'] = True
    findings += compare(authors, affiliations, *found)
    return post


# --- the report --------------------------------------------------------------------------------

def report(posts, today, with_ror):
    """The text of feedback/affiliations.md: the findings per kind, per preprint."""
    listed = [post for post in posts if not post_info(post['path'])[3]]
    compared = [post for post in listed if post['compared']]
    out = ['# Affiliations in BioHackrXiv preprints: possible problems', '',
           'Generated on %s by `make affiliationsReport` in the [BioHackrXiv index](%s). The index '
           'has affiliations for %d of its %d preprints, taken from the YAML header of their '
           'Markdown source (paper.md). For %d of them, with %d authors, they are compared with the '
           'first pages of the PDF of the latest version. Something unexpected was found for %d '
           'preprints. The comparison is automatic, so check a finding before changing something. '
           'Numbers in parentheses after an affiliation are the numbers used in the preprint. '
           'Differences in the authors are in the [report about the author metadata](%s/feedback/'
           'biohackrxiv.html).'
           % (today, SITE, sum(1 for p in listed if p['affiliations']), len(listed), len(compared),
              sum(len(p['authors']) for p in compared),
              sum(1 for p in listed if p['findings']), SITE), '']
    for key, heading, explanation in SECTIONS:
        if key == 'ror' and not with_ror:
            continue
        entries = [(p['path'], [t for k, t in p['findings'] if k == key]) for p in listed]
        entries = [(path, texts) for path, texts in entries if texts]
        out += ['## %s' % heading, '']
        if explanation:
            out += [explanation, '']
        if not entries:
            out += ['None found.', '']
            continue
        out += ['%d preprint%s.' % (len(entries), '' if len(entries) == 1 else 's'), '']
        for path, texts in entries:
            title, url, identifier, _ = post_info(path)
            out.append('* [%s](%s) (%s)' % (markdown_escape(title), url, identifier))
            out += ['  * ' + markdown_escape(text).replace('&', '&amp;') for text in texts]
        out.append('')
    return '\n'.join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--no-ror', action='store_true',
                        help='do not check the ROR identifiers in the ROR registry')
    parser.add_argument('--metadata', default=METADATA,
                        help='folder with the metadata JSON files (default: cache/metadata)')
    parser.add_argument('--pdfs', default=PDFS, help='folder with the PDFs (default: cache/pdfs)')
    parser.add_argument('--jobs', type=int, default=4, help='parallel jobs (default: 4)')
    parser.add_argument('--output', default=OUTPUT,
                        help='the report (default: feedback/affiliations.md)')
    parser.add_argument('ids', nargs='*', help='only these identifiers (default: all)')
    args = parser.parse_args()

    paths = sorted(glob.glob(POSTS))
    if args.ids:
        wanted = {i.lower() for i in args.ids}
        paths = [p for p in paths if (preprint_id(p) or '').lower() in wanted]
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        posts = list(pool.map(lambda path: check_post(path, args.metadata, args.pdfs), paths))
        if not args.no_ror:
            try:
                check_rors(posts, pool)
            except (urllib.error.URLError, TimeoutError, ValueError) as error:
                raise SystemExit('Cannot check the ROR identifiers: %s; the report is not written '
                                 '(use --no-ror to skip this check)' % error)
    for post in posts:
        for kind, text in post['findings']:
            print('%s: [%s] %s' % (preprint_id(post['path']), kind, text))
    print('Posts: %d, with affiliations: %d, compared with the PDF: %d, with findings: %d' % (
        len(posts), sum(1 for p in posts if p['affiliations']),
        sum(1 for p in posts if p['compared']), sum(1 for p in posts if p['findings'])))
    if args.ids:
        print('Not written: %s (only for a check of all posts)' % os.path.relpath(args.output))
    else:
        os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(report(posts, datetime.date.today().isoformat(), not args.no_ror) + '\n')
        print('Written: %s' % os.path.relpath(args.output))
    return 0


if __name__ == '__main__':
    sys.exit(main())
