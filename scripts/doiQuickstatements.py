#!/usr/bin/env python3
"""Create QuickStatements (version 1, one command per line) for a DOI of a
preprint.

Where scripts/createQuickstatements.py enriches the items that the posts
already link to with a `wikidata:` line, this script starts from a DOI and
finds the Wikidata item with that DOI (P356) itself. When no item has the
DOI, a new-item block (QuickStatements "LAST") is written, so one run per
DOI just works; a freshly created item may take a moment to show up in the
SPARQL endpoint, and `--qid DOI=QID` forces the item to use.

The metadata comes from the matching post in `_posts/` (found via its
`doi:` line); fields the post does not have are filled from the DOI itself,
as CSL JSON from doi.org. For each item, the missing statements of the full
set are added: DOI (P356), instance of preprint (P31, Q580922), published
in BioHackrXiv (P1433, Q115450084), title (P1476), publication date (P577),
OpenAlex ID (P10283), Europe PMC preprint ID (P13529), and the authors:
P50 where the ORCID of the post resolves to a Wikidata item (via P496),
with the name from the metadata as "object named as" (P1932) qualifier,
otherwise the author name string (P2093), with the ORCID (P496) qualifier
when the metadata has it. Statements that are already there
are not touched; a statement with a different value is reported as a
mismatch. New-item blocks put the title in the English label and in P1476. Every row is referenced with reference URL (S854, the post page, or
the https://doi.org/ URL when the value comes from Crossref), retrieved
(S813, today) and, for the post-based values, stated in (S248)
BioHackrXiv (Q115450084).

The output is not uploaded; paste the V1 commands into QuickStatements.

Usage:

  python3 scripts/doiQuickstatements.py DOI [DOI ...]
          [--qid DOI=QID ...] [--output=FILE]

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
import datetime
import glob
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from createQuickstatements import (API_URL, SITE_URL, STATED_IN, quote,
                                   read_post)
from updateFromOSF import fetch_metadata
from wikidata import QUERY, SPARQL_URL, USER_AGENT, normalize_doi

POSTS = os.path.join(os.path.dirname(__file__), '..', '_posts', '*.markdown')
OUTPUT = 'quickstatements-doi.tsv'
USER_AGENT_QS = 'bhxiv-index/doiQuickstatements-0.1'
# the Wikidata data is still split inconsistently over the next-generation
# SPARQL endpoints, so the P356 queries run against the scholarly one first
# and the general one when the first gives no hit; the ORCID lookups run
# against the general one; on rate-limiting, the endpoints alternate
NEXT_SPARQL_URL = 'https://query-next.wikidata.org/sparql'
SCHOLARLY_SPARQL_URL = 'https://query-scholarly-next.wikidata.org/sparql'
DOI_ENDPOINTS = [SCHOLARLY_SPARQL_URL, NEXT_SPARQL_URL, SPARQL_URL]
ORCID_ENDPOINTS = [NEXT_SPARQL_URL, SPARQL_URL]

DOI_PROP = 'P356'
INSTANCE_OF = 'P31'
PREPRINT = 'Q580922'
PUBLISHED_IN = 'P1433'
TITLE = 'P1476'
PUB_DATE = 'P577'
AUTHOR = 'P50'
AUTHOR_STRING = 'P2093'
ORCID_PROP = 'P496'
NAMED_AS = 'P1932'
CLAIM_PROPS = [DOI_PROP, INSTANCE_OF, PUBLISHED_IN, TITLE, PUB_DATE, AUTHOR,
               AUTHOR_STRING]
# post front matter key -> Wikidata property
ID_PROPERTIES = {'openalex': 'P10283', 'europepmc': 'P13529'}


def sparql(query, urls):
    """Return the bindings of a SPARQL query, running it against the given
    endpoints in turn. An endpoint that answers without bindings makes the
    next endpoint be tried, because the data is still split inconsistently
    over the endpoints; when an endpoint rate-limits the request
    (HTTP 429), the query is retried on the next endpoint after a minute,
    up to three rounds over the endpoints."""
    params = urllib.parse.urlencode({'query': query})
    headers = {'User-Agent': USER_AGENT_QS,
               'Accept': 'application/sparql-results+json'}
    bindings = []
    empty = 0
    for attempt in range(3 * len(urls)):
        url = urls[attempt % len(urls)]
        try:
            request = urllib.request.Request(url + '?' + params,
                                             headers=headers)
            with urllib.request.urlopen(request, timeout=120) as response:
                bindings = json.load(response)['results']['bindings']
            if bindings:
                return bindings
            empty += 1
            if empty >= len(urls):
                return []
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 3 * len(urls) - 1:
                raise
            empty = 0
            print('%s is rate-limiting; retrying after a minute on the '
                  'next endpoint...' % urllib.parse.urlsplit(url).netloc)
            time.sleep(65)
    return bindings


def read_authors(path):
    """Return the [(name, orcid)] of the `authors:` block of the post."""
    authors = []
    with open(path, encoding='utf-8') as f:
        lines = f.read().split('\n')
    in_authors = False
    name = orcid = None
    for line in lines:
        if not line.startswith(' '):
            if name:
                authors.append((name, orcid))
                name = orcid = None
            in_authors = line.startswith('authors:')
            continue
        if not in_authors:
            continue
        match = re.match(r'\s*- name:\s*(.+)$', line)
        if match:
            if name:
                authors.append((name, orcid))
            name, orcid = match.group(1).strip().strip('"'), None
        else:
            match = re.match(r'\s*orcid:\s*(\S.*)$', line)
            if match:
                orcid = re.sub(r'^https?://orcid\.org/', '',
                               match.group(1).strip())
    if name:
        authors.append((name, orcid))
    return authors


def read_posts():
    """Return {doi: post} for all posts, where the post has the simple
    front matter keys, the post URL as `url`, and the [(name, orcid)] of
    the authors as `authors`."""
    posts = {}
    for path in sorted(glob.glob(POSTS)):
        post = read_post(path)
        if post.get('doi'):
            post['doi'] = normalize_doi(post['doi'])
            post['authors'] = read_authors(path)
            posts[post['doi']] = post
    return posts


def fetch_item_for_doi(doi):
    """Return the lowest QID of the item with the DOI (P356), or None.
    The DOI is compared in lower case: Wikidata stores them in any case."""
    query = ('SELECT ?item WHERE { ?item wdt:%s ?doi . '
             'FILTER(LCASE(STR(?doi)) = "%s") }' % (DOI_PROP, doi.lower()))
    qids = sorted(str(b['item']['value']).rsplit('/', 1)[-1]
                  for b in sparql(query, DOI_ENDPOINTS))
    return qids[0] if qids else None


def fetch_items_for_dois(dois):
    """Return {doi: QID} of the items that have one of the DOIs (P356).

    The BioHackrXiv DOIs (prefix 10.37044/) all come from one SPARQL query,
    as in scripts/wikidata.py, so that the P356 queries do not multiply
    with the number of DOIs; the other DOI prefixes are looked up one
    query per DOI. DOIs without an item in the table are looked up per
    DOI as well, because the data is split inconsistently over the
    endpoints. The P356 queries run against the scholarly next-generation
    endpoint first, then the general next-generation one when the first
    gives no hit, and on rate-limiting the retries alternate with the
    classic endpoint. If several items have the same DOI, the lowest QID
    is used."""
    table = {}
    for binding in sparql(QUERY, DOI_ENDPOINTS):
        doi = normalize_doi(str(binding['doi']['value']))
        qid = str(binding['item']['value']).rsplit('/', 1)[-1]
        if doi not in table or int(qid[1:]) < int(table[doi][1:]):
            table[doi] = qid
    for doi in dois:
        if doi in table:
            continue
        qid = fetch_item_for_doi(doi)
        if qid:
            table[doi] = qid
    return table


def fetch_orcid_to_qid(orcids):
    """Return {orcid: QID} of the Wikidata items with these ORCIDs (P496).
    The general next-generation endpoint is used first, with the classic
    endpoint as the alternate when it rate-limits."""
    mapping = {}
    if not orcids:
        return mapping
    values = ' '.join('"%s"' % orcid for orcid in sorted(orcids))
    query = ('SELECT ?orcid ?item WHERE { VALUES ?orcid { %s } '
             '?item wdt:%s ?orcid . }' % (values, ORCID_PROP))
    for binding in sparql(query, ORCID_ENDPOINTS):
        orcid = str(binding['orcid']['value'])
        qid = str(binding['item']['value']).rsplit('/', 1)[-1]
        mapping.setdefault(orcid, qid)
    return mapping


def fetch_claims(qids, properties):
    """Return {(qid, property): set of values} of the current claims, where
    item values are QIDs, monolingual texts their string, and times their
    "+YYYY-MM-DD..." string. Deprecated ranks are ignored."""
    claims = {}
    qids = sorted(qids)
    for start in range(0, len(qids), 50):
        params = urllib.parse.urlencode({
            'action': 'wbgetentities', 'format': 'json', 'props': 'claims',
            'ids': '|'.join(qids[start:start + 50])})
        request = urllib.request.Request(
            API_URL + '?' + params, headers={'User-Agent': USER_AGENT})
        with urllib.request.urlopen(request, timeout=60) as response:
            entities = json.load(response)['entities']
        for qid, entity in entities.items():
            for prop in properties:
                values = claims.setdefault((qid, prop), set())
                for claim in entity.get('claims', {}).get(prop, []):
                    if claim['rank'] == 'deprecated':
                        continue
                    snak = claim['mainsnak']
                    if snak['snaktype'] != 'value':
                        continue
                    value = snak['datavalue']['value']
                    if isinstance(value, dict):
                        value = value.get('id', value.get(
                            'text', value.get('time', '')))
                    values.add(value)
    return claims


def fetch_crossref(doi):
    """Return {title, date, authors} from the CSL JSON of the DOI, for the
    fields that the post does not provide; the values are None or empty
    when Crossref has no answer either."""
    try:
        metadata = fetch_metadata(doi)
    except Exception as error:
        print('Crossref: %s: %s' % (doi, error))
        return {'title': None, 'date': None, 'authors': []}
    date = None
    for key in ('issued', 'created'):
        parts = metadata.get(key, {}).get('date-parts', [[None]])
        if parts and parts[0] and parts[0][0]:
            date = '%04d-%02d-%02d' % tuple(list(parts[0]) + [1, 1])[:3]
            break
    authors = []
    for author in metadata.get('authors', []) or metadata.get('author', []):
        name = ' '.join(part for part in (author.get('given'),
                                          author.get('family')) if part)
        orcid = re.sub(r'^https?://orcid\.org/', '',
                       author.get('ORCID') or '') or None
        if name:
            authors.append((name, orcid))
    return {'title': metadata.get('title'), 'date': date, 'authors': authors}


def references(values, retrieved):
    """The reference pairs (QuickStatements V1) shared by all statements of
    one DOI: reference URL (S854) is the post page, or the https://doi.org/
    URL when all values came from Crossref, which is then also not
    referenced as "stated in" (S248) BioHackrXiv."""
    return [('S854', quote(values['url'])), ('s813', retrieved),
            ('s248', '' if values.get('crossref') else STATED_IN)]


def v1_line(subject, pairs=()):
    """A QuickStatements V1 command line: the subject, then the property
    and value pairs, tab-separated; empty values are left out."""
    fields = [subject]
    for prop, value in pairs:
        if value:
            fields.extend([prop, value])
    return '\t'.join(fields)


def rows_for_item(qid, doi, values, existing, today):
    """Return the V1 lines that add the missing statements of an existing
    item, one statement per line with its references, and the list of
    mismatch reports. `values` has the metadata of the preprint: title,
    date, openalex, europepmc, and the [(name, orcid)] of the authors."""
    lines, mismatches = [], []
    retrieved = '+%sT00:00:00Z/11' % today.isoformat()

    def add(prop, cell, qualifiers=()):
        lines.append(v1_line(qid, [(prop, cell)] + list(qualifiers)
                             + references(values, retrieved)))

    current = existing.get((qid, DOI_PROP), set())
    if not current:
        add(DOI_PROP, quote(doi.upper()))
    elif doi.upper() not in {c.upper() for c in current}:
        mismatches.append('%s: Wikidata has DOI %s' % (qid, ', '.join(
            sorted(current))))

    if not existing.get((qid, INSTANCE_OF), set()):
        # only when the item has no classification at all
        add(INSTANCE_OF, PREPRINT)

    # other values of "published in" (a meeting, for example) are fine
    if STATED_IN not in existing.get((qid, PUBLISHED_IN), set()):
        add(PUBLISHED_IN, STATED_IN)

    for key, prop in ID_PROPERTIES.items():
        value = values.get(key)
        if not value:
            continue
        current = existing.get((qid, prop), set())
        if value.lower() in {c.lower() for c in current}:
            continue
        if current:
            mismatches.append('%s: %s is %s in the post but %s in Wikidata'
                              % (qid, prop, value, ', '.join(sorted(current))))
        else:
            add(prop, quote(value))

    title = values.get('title')
    if title:
        current = existing.get((qid, TITLE), set())
        if not current:
            add(TITLE, 'en:' + quote(title))
        elif title not in current:
            mismatches.append('%s: Wikidata has title %s'
                              % (qid, ' | '.join(sorted(current))))

    date = values.get('date')
    if date:
        current = existing.get((qid, PUB_DATE), set())
        if not current:
            add(PUB_DATE, '+%sT00:00:00Z/11' % date)
        elif '+%sT00:00:00Z' % date not in current:
            mismatches.append('%s: Wikidata has publication date %s'
                              % (qid, ', '.join(sorted(current))))

    current_authors = existing.get((qid, AUTHOR), set())
    current_names = {n.lower() for n in existing.get((qid, AUTHOR_STRING),
                                                     set())}
    for name, orcid in values.get('authors', []):
        qid_author = values['orcid_to_qid'].get(orcid) if orcid else None
        if qid_author:
            if qid_author not in current_authors:
                add(AUTHOR, qid_author, [(NAMED_AS, quote(name))])
        elif name.lower() not in current_names:
            qualifiers = [(ORCID_PROP, quote(orcid))] if orcid else []
            add(AUTHOR_STRING, quote(name), qualifiers)
    return lines, mismatches


def rows_for_new_item(doi, values, today):
    """Return the V1 lines that create the new item (QuickStatements LAST):
    the CREATE command, the title as English label and as P1476, then the
    full statement set, one statement per line with its qualifiers and
    references, and the list of notes."""
    notes = ['no Wikidata item has DOI %s: a new item is created (a freshly '
             'created item can take a while to show up in the SPARQL '
             'endpoint; use --qid %s=<QID> to force an existing item)'
             % (doi, doi)]
    retrieved = '+%sT00:00:00Z/11' % today.isoformat()
    refs = references(values, retrieved)
    lines = []
    lines.append(v1_line('CREATE'))
    if values['title']:
        # the label: a label command takes no references
        lines.append(v1_line('LAST', [('Len', quote(values['title']))]))
    statements = [(INSTANCE_OF, PREPRINT, ()), (PUBLISHED_IN, STATED_IN, ()),
                  (DOI_PROP, quote(doi.upper()), ())]
    if values.get('title'):
        statements.append((TITLE, 'en:' + quote(values['title']), ()))
    if values.get('date'):
        statements.append(
            (PUB_DATE, '+%sT00:00:00Z/11' % values['date'], ()))
    for name, orcid in values.get('authors', []):
        qid_author = values['orcid_to_qid'].get(orcid) if orcid else None
        if qid_author:
            statements.append(
                (AUTHOR, qid_author, [(NAMED_AS, quote(name))]))
        else:
            qualifiers = [(ORCID_PROP, quote(orcid))] if orcid else ()
            statements.append((AUTHOR_STRING, quote(name), qualifiers))
    for prop, cell, qualifiers in statements:
        lines.append(v1_line('LAST', [(prop, cell)] + list(qualifiers)
                             + refs))
    return lines, notes


def collect_values(doi, post, today):
    """Return the metadata of the DOI: the post when the repo has one, with
    the missing title, date and authors filled from Crossref. Also fetches
    the QIDs of the ORCIDs of the authors."""
    values = {
        'title': None, 'date': None, 'authors': [],
        'openalex': post.get('openalex') if post else None,
        'europepmc': post.get('europepmc') if post else None,
        'url': post['url'] if post else 'https://doi.org/' + doi,
    }
    if values['europepmc'] and values['europepmc'].startswith('PPR'):
        # the Europe PMC preprint ID without the "PPR" prefix
        values['europepmc'] = values['europepmc'][len('PPR'):]
    if post:
        title = post.get('title', '')
        values['title'] = re.sub(r'^"(.*)"$', r'\1', title).strip()
        match = re.match(r'^(\d{4})-(\d\d)-(\d\d)$', post.get('date', ''))
        if match:
            values['date'] = '-'.join(match.groups())
        values['authors'] = post.get('authors', [])
    if not values['title'] or not values['date'] or not values['authors']:
        from_crossref = fetch_crossref(doi)
        values['title'] = values['title'] or from_crossref['title']
        values['date'] = values['date'] or from_crossref['date']
        if not values['authors']:
            values['authors'] = from_crossref['authors']
        if not post:
            # the whole row comes from Crossref: reference the DOI itself
            values['url'] = 'https://doi.org/' + doi
            values['crossref'] = True
    orcids = {orcid for _, orcid in values['authors'] if orcid}
    values['orcid_to_qid'] = fetch_orcid_to_qid(orcids)
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('dois', nargs='+', help='DOI of one or more preprints')
    parser.add_argument('--qid', action='append', default=[],
                        metavar='DOI=QID',
                        help='use this Wikidata item for the DOI, instead of '
                             'the item found with a SPARQL lookup')
    parser.add_argument('--output', default=OUTPUT,
                        help='QuickStatements V1 file to write '
                             '(default: %(default)s)')
    args = parser.parse_args()

    overrides = {}
    for pair in args.qid:
        doi, _, qid = pair.partition('=')
        if not doi or not qid:
            parser.error('--qid takes DOI=QID, for example '
                         '--qid 10.37044/osf.io/jh3m7=Q123')
        overrides[normalize_doi(doi)] = qid

    posts = read_posts()
    # the SPARQL lookup is only needed for DOIs that neither --qid nor the
    # wikidata: line of the post resolves
    found = fetch_items_for_dois([
        doi for doi in map(normalize_doi, args.dois)
        if not overrides.get(doi)
        and not posts.get(doi, {}).get('wikidata')])
    today = datetime.date.today()
    rows, reports = [], []
    for doi in args.dois:
        doi = normalize_doi(doi)
        post = posts.get(doi)
        values = collect_values(doi, post, today)
        qid = (overrides.get(doi) or post.get('wikidata')
               or found.get(doi))
        if qid:
            existing = fetch_claims([qid], CLAIM_PROPS + list(
                ID_PROPERTIES.values()))
            new_rows, reports_doi = rows_for_item(
                qid, doi, values, existing, today)
        else:
            new_rows, reports_doi = rows_for_new_item(doi, values, today)
        rows.extend(new_rows)
        reports.extend(reports_doi)
        print('%s: %s, %d statement(s)' % (
            doi, qid if qid else 'new item', len(new_rows)))

    with open(args.output, 'w', encoding='utf-8', newline='') as f:
        f.write('\n'.join(rows) + '\n')
    for report in reports:
        print('Mismatch: ' + report)
    print('DOIs: %d, commands: %d (written to %s)'
          % (len(args.dois), len(rows), args.output))


if __name__ == '__main__':
    main()
