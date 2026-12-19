#!/usr/bin/env python3
"""Detect missing spaces (merged words) in _posts descriptions and abstracts.

Reads the Jekyll posts, extracts the `description:` line and the body
(abstract), finds tokens that are not dictionary words but split cleanly
into dictionary words that also occur standalone in the corpus, and
writes a review report. Nothing in _posts/ is modified.

Output: feedback/missing-spaces.md

  A. lowercase merges, best dictionary split       (high confidence)
  B1. camelCase merges starting lowercase           (high confidence)
  B2. camelCase tokens starting uppercase           (usually brand names)
  C. missing space after punctuation, e.g. "event.The"
"""
import glob
import os
import re
import sys
from collections import Counter

ROOT = os.environ.get('REPO_ROOT',
                      os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
POSTS = os.path.join(ROOT, '_posts', '*.markdown')
DICT_PATHS = ['/usr/share/dict/american-english', '/usr/share/dict/words']
OUT = os.path.abspath(os.path.join(ROOT, 'feedback', 'missing-spaces.md'))

# words that must never be proposed as a split (suffix/prefix look-alikes)
SUFFIX_BLOCK = {
    'able', 'ible', 'ability', 'abilities', 'ment', 'tion', 'ation',
    'ition', 'sion', 'ness', 'less', 'ful', 'ise', 'ize', 'ised',
    'ized', 'ising', 'izing', 'nd', 'ia', 'ef', 'ur', 'ro', 'om',
    'er', 'est', 'ed',
}
PREFIX_BLOCK = {
    'de', 're', 'pre', 'un', 'dis', 'in', 'non', 'meta', 'multi',
    'inter', 'intra', 'sub', 'super', 'auto', 'semi', 'anti', 'micro',
    'macro', 'bio', 'geo', 'neo', 'iso', 'hyper', 'hypo', 'para',
    'poly', 'mono', 'tele', 'trans', 'ultra',
}

# domain terms, brands and abbreviations that are correct as one word
ALLOW = {
    'biohackrxiv', 'preprint', 'preprints', 'opensource', 'workflow',
    'workflows', 'notebook', 'notebooks', 'dataset', 'datasets',
    'metadata', 'jsonld', 'jsonschema', 'xmlns', 'doi', 'dois',
    'orcids', 'orcid', 'wikidata', 'europepmc', 'openalex', 'csv',
    'api', 'apis', 'github', 'gitlab', 'zenodo', 'docker', 'python',
    'javascript', 'backend', 'frontend', 'cloudflare', 'cloudflare',
    'pubmed', 'pubchem', 'linkml', 'wikipathways', 'anndata',
    'duckdb', 'rstudio', 'inaturalist', 'intermine', 'humanmine',
    'huggingface', 'elearning', 'dbgap', 'jpost', 'esupport',
    'zotero', 'nextflow', 'snakemake', 'galaxy', 'biopython',
    'effector', 'effectors', 'endpoint', 'endpoints', 'dataspace',
    'dataspaces', 'foldback', 'knowledgebase', 'knowledgebases',
    'labour', 'ontological', 'pangenome', 'pangenomes', 'runcrate',
    'runtime', 'runtimes', 'insdc', 'namespace', 'namespaces',
    'triplestore', 'triplestores', 'underperform', 'underperforms',
    'underperforming', 'underutilized', 'workspace', 'workspaces',
    'workgroup', 'workgroups', 'workgoups',
}

TOKEN_RE = re.compile(r'[A-Za-zÀ-ÿﬁﬂ]+')
FRONT_MATTER_RE = re.compile(r'\A---\n.*?\n---\n', re.S)
DESCRIPTION_RE = re.compile(r'^description:\s*"(.*)"\s*$', re.M)

COMMON = {
    'the', 'a', 'an', 'and', 'or', 'of', 'to', 'in', 'on', 'for', 'with',
    'is', 'are', 'as', 'at', 'by', 'from', 'that', 'this', 'it', 'its',
    'we', 'our', 'be', 'was', 'were', 'has', 'have', 'not', 'but',
}


def load_dictionary():
    """Return the lowercase dictionary words from the system word lists."""
    words = set()
    for path in DICT_PATHS:
        if os.path.exists(path):
            with open(path, encoding='utf-8', errors='replace') as fh:
                for line in fh:
                    word = line.strip().lower().replace("'", '')
                    if word:
                        words.add(word)
    return words


def ligatures(text):
    """Replace typographic ligatures (fi, fl, ...) with their letters."""
    return (text.replace('ﬁ', 'fi').replace('ﬂ', 'fl')
            .replace('ﬀ', 'ff').replace('ﬃ', 'ffi').replace('ﬄ', 'ffl'))


def extract_text(path):
    """Return (description, body) for a post."""
    text = ligatures(open(path, encoding='utf-8').read())
    body = FRONT_MATTER_RE.sub('', text, count=1)
    match = DESCRIPTION_RE.search(text)
    description = match.group(1) if match else ''
    body_lines = [line for line in body.splitlines()
                  if line.strip() and not line.strip().startswith('<')
                  and not line.strip().startswith('{%')]
    return description, '\n'.join(body_lines)


def corpus_frequencies(texts):
    """Return how often each lowercase word occurs in the given texts."""
    counts = Counter()
    for text in texts:
        for token in TOKEN_RE.findall(text):
            counts[token.lower()] += 1
    return counts


def known(word, dictionary):
    """Return whether the word is in the dictionary or in the allowlist."""
    return word in dictionary or word in ALLOW


def best_split(token, dictionary, freq, freq_min):
    """Return the most credible split of a lowercase token, or None.

    Ranked by: most function words, then fewest parts, then total
    standalone frequency of the parts.
    """
    def rank(parts):
        return (-sum(1 for w in parts if w in COMMON),
                len(parts),
                -sum(freq.get(w, 0) for w in parts))
    candidates = []
    n = len(token)
    for i in range(2, n - 1):
        left, right = token[:i], token[i:]
        if min(len(left), len(right)) < 3 \
                and left not in COMMON and right not in COMMON:
            continue
        if left in PREFIX_BLOCK or right in SUFFIX_BLOCK:
            continue
        if known(left, dictionary) and known(right, dictionary) \
                and freq.get(left, 0) >= freq_min and freq.get(right, 0) >= freq_min:
            candidates.append((left, right))
    for i in range(3, n - 3):
        for j in range(i + 2, n - 1):
            a, b, c = token[:i], token[i:j], token[j:]
            if min(len(a), len(b), len(c)) < 3 \
                    and a not in COMMON and b not in COMMON and c not in COMMON:
                continue
            if a in PREFIX_BLOCK or c in SUFFIX_BLOCK:
                continue
            if all(known(w, dictionary) for w in (a, b, c)) \
                    and all(freq.get(w, 0) >= freq_min for w in (a, b, c)):
                candidates.append((a, b, c))
    if not candidates:
        return None
    return min(candidates, key=rank)


def camel_segments(token):
    """Split a mixed-case token at the case boundaries."""
    return re.findall(r'[A-Z]+(?![a-z])|[A-Z][a-z]*|[a-z]+', token)


def looks_like_brand(token):
    """Heuristic: acronym inside, or e/i/db-style prefix, or all-caps run."""
    segments = camel_segments(token)
    if any(s.isupper() and len(s) <= 4 for s in segments):
        return True
    if len(segments) > 1 and len(segments[0]) <= 2 and segments[0].islower():
        return True
    return False


def context_snippet(text, token, width=60):
    """Return the text around the first occurrence of the token, for review."""
    for match in re.finditer(re.escape(token), text):
        start = max(0, match.start() - width)
        end = min(len(text), match.end() + width)
        snippet = text[start:end].replace('\n', ' ')
        return ('...' if start > 0 else '') + snippet + ('...' if end < len(text) else '')
    return ''


def strip_code(text):
    """Remove inline code spans, entities and link targets so they are not scanned."""
    text = re.sub(r'`[^`]*`', ' ', text)
    text = text.replace('&amp;', ' ').replace('&lt;', ' ').replace('&gt;', ' ')
    text = re.sub(r'\]\([^)]*\)', '](', text)
    return text


# names with an internal dot that the punctuation rules must not split
DOTTED_ALLOW = {
    'de.NBI',      # the German ELIXIR Node
    'Cypher.Key',  # property key of the Neo4j query language
}

PUNCT_RULES = [
    # missing space after a comma or semicolon between letters
    (re.compile(r'[A-Za-z][;,][A-Za-z]'), 'after , or ;'),
    # missing space after a period before a capital (e.g. "event.The")
    (re.compile(r'[a-z]\.[A-Z]'), 'after .'),
    # missing space after a closing parenthesis ("divides)The")
    (re.compile(r'[a-z]\)[A-Z]'), 'after )'),
]


def find_punct_issues(text):
    """Return (rule label, context snippet) for each punctuation hit.

    Hits inside the dotted names of DOTTED_ALLOW are left out.
    """
    allowed = [m.span() for name in DOTTED_ALLOW
               for m in re.finditer(re.escape(name), text)]
    issues = []
    for pattern, label in PUNCT_RULES:
        for match in pattern.finditer(text):
            span = (match.start(), match.end())
            if any(start < span[1] and span[0] < end for start, end in allowed):
                continue
            issues.append((label, context_snippet(text, match.group(0), width=50)))
    return issues


def main():
    """Scan all posts and write the review report to feedback/missing-spaces.md."""
    freq_min = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    dictionary = load_dictionary()
    paths = sorted(glob.glob(POSTS))
    texts = [extract_text(p) for p in paths]
    freq = corpus_frequencies([d + '\n' + b for d, b in texts])

    auto = {}        # token -> {'split': str, 'occurrences': [(name, source, context)]}
    camel_lower = {}  # B1
    camel_other = {}  # B2
    punct = {}        # C: (label, context) -> [files]
    for path, (description, body) in zip(paths, texts):
        name = os.path.basename(path)
        for source, text in (('description', description), ('abstract', body)):
            text = strip_code(text)
            for label, snippet in find_punct_issues(text):
                punct.setdefault((label, snippet), []).append(name)
            text = re.sub(r'\S*(https?://|10\.\d{4,}/|/\S*)\S*', ' ', text)
            for token in TOKEN_RE.findall(text):
                low = token.lower()
                if low in dictionary or low in ALLOW or len(low) < 5:
                    continue
                if token != token.lower() and token != token.capitalize() \
                        and any(c.isupper() for c in token[1:]):
                    segments = camel_segments(token)
                    if len(segments) >= 2 and low not in dictionary:
                        entry = (name, source, context_snippet(text, token))
                        if segments[0].islower():
                            camel_lower.setdefault(token, []).append(entry)
                        elif not looks_like_brand(token):
                            camel_other.setdefault(token, []).append(entry)
                    continue
                split = best_split(low, dictionary, freq, freq_min)
                if split:
                    auto.setdefault(low, {
                        'split': ' '.join(split),
                        'occurrences': [],
                    })['occurrences'].append(
                        (name, source, context_snippet(text, token)))

    lines = ['# Missing spaces in `_posts/` descriptions and abstracts',
             '',
             'Proposed by `scripts/findMissingSpaces.py` (dry run: nothing was changed).',
             'Both parts of a split must be dictionary words that occur at least',
             '%d times standalone in the corpus; suffix and prefix look-alikes' % freq_min,
             'are excluded. Review before applying.',
             '']

    lines += ['## A. Merged lowercase words (dictionary split proposed)', '']
    if not auto:
        lines += ['None found.', '']
    for token in sorted(auto):
        info = auto[token]
        lines.append('- `%s` -> `%s` (%d x)' % (token, info['split'], len(info['occurrences'])))
        seen = set()
        for name, source, context in info['occurrences']:
            if (name, context) in seen:
                continue
            seen.add((name, context))
            lines.append('  - %s (%s): "%s"' % (name, source, context))
        lines.append('')

    lines += ['## B1. Merged words starting lowercase (camelCase)', '']
    if not camel_lower:
        lines += ['None found.', '']
    for token in sorted(camel_lower):
        segments = ' '.join(camel_segments(token))
        entries = camel_lower[token]
        lines.append('- `%s` -> `%s` (%d x)' % (token, segments, len(entries)))
        seen = set()
        for name, source, context in entries:
            if (name, context) in seen:
                continue
            seen.add((name, context))
            lines.append('  - %s (%s): "%s"' % (name, source, context))
        lines.append('')

    lines += ['## B2. CamelCase tokens starting uppercase (probably brand names,',
              'check for BioHackathonEurope-like merges only)', '']
    if not camel_other:
        lines += ['None found.', '']
    for token in sorted(camel_other):
        segments = ' '.join(camel_segments(token))
        where = ', '.join(sorted({n for n, _, _ in camel_other[token]}))
        lines.append('- `%s` -> `%s` — %s' % (token, segments, where))
    lines.append('')

    lines += ['## C. Missing space after punctuation', '']
    if not punct:
        lines += ['None found.', '']
    for (label, snippet), names in sorted(punct.items(), key=lambda kv: kv[1]):
        lines.append('- "%s" (%s) — %s' % (snippet, label, ', '.join(sorted(set(names)))))
    lines.append('')

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    print('report: %s' % OUT)
    print('A: %d tokens, B1: %d tokens, B2: %d tokens, C: %d'
          % (len(auto), len(camel_lower), len(camel_other), len(punct)))


if __name__ == '__main__':
    main()
