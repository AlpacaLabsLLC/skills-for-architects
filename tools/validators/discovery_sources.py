#!/usr/bin/env python3
"""Read-only checker for discovery-research folders (schema/discovery-sources.md).

Usage: python3 -I tools/validators/discovery_sources.py SCOPE_DIR_OR_CSV [...] [--cite FILE.md ...] [--text-dir DIR] [--pairs]
       [--index README.md [--supplied-terms a,b]]

Checks the ledger strictly (encoding, CRLF, header, ids, canonical_url dedupe, enumerations,
access-versus-confidence caps, numbered claims and excerpts, 25-word excerpts) and resolves every
`S001[2]` / `scope/S001[2]` citation in each scope's summary.md, notes/readme-fragment.md and any
--cite file. It recomputes the coverage table (type x access level, target met or unmet) from the ledger and
fails when summary.md disagrees or calls an unmet target met, and requires the summary sections the skill names.
With --text-dir, excerpts are also looked up in DIR/<id>.txt and DIR/<id>.json (retrieved text, kept outside the
destination) and the checked and unchecked row counts are reported.
With --pairs, every claim and its excerpt are printed side by side for a human pairing check; claim/excerpt
pairs with no shared content word, or whose excerpt fits another claim better, are warned about.
With --index, the root README's numbered `## Findings` points must each cite <scope>/S###[n] claims that resolve,
and a `## Supplied context` section must exist (--supplied-terms flags listed terms used outside it).
Never writes, fetches or changes anything. Exit 0 = no errors, 1 = errors, 2 = usage.
"""
import argparse
import csv
import datetime
import io
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import parse_qsl, urlencode, urlsplit

HEADER = ['id', 'url', 'canonical_url', 'title', 'author_org', 'published', 'retrieved', 'source_type',
          'access_level', 'claim_extracted', 'relevance_to_scope', 'confidence', 'locator_or_excerpt',
          'license_or_usage', 'notes']
SOURCE_TYPES = {'paper', 'oss', 'app', 'article', 'other'}
ACCESS = {'full', 'partial', 'abstract', 'snippet', 'blocked'}
CONFIDENCE = {'high', 'medium', 'low', 'unverified'}
RANK = {'unverified': 0, 'low': 1, 'medium': 2, 'high': 3}
TRACKING = re.compile(r'(utm_.*|fbclid|gclid|mc_cid|mc_eid|ref|ref_src)', re.I)
X_HOSTS = {'x.com', 'www.x.com', 'twitter.com', 'www.twitter.com', 'mobile.twitter.com', 'fxtwitter.com',
           'api.fxtwitter.com'}
ID = re.compile(r'S\d{3,}')
MAX_WORDS = 25
CONTRACT = 4  # printed so a run can say which revision of the rules it satisfied
MAX_ROUTES = 4
BLOCK_REASONS = {'bot-challenge', 'timeout', 'login', 'paywall', 'http-403', 'http-404', 'empty-page'}
REQUIRED_SECTIONS = ('coverage', 'supplied context', 'facts', 'inferences', 'open questions')
COUNTED = ('full', 'partial', 'abstract')
NAMES = {'paper': r'papers?', 'oss': r'oss|open-source', 'app': r'apps?', 'article': r'articles?'}
LEVELS = ('full', 'partial', 'abstract', 'snippet', 'blocked')


def normalize_url(url):
    """Rule 6 of the schema, applied to every canonical_url: lower-case scheme and host, no fragment, default
    port, trailing slash or tracking parameter."""
    if url.startswith('supplied:'):
        return url
    parts = urlsplit(url)
    scheme, host = parts.scheme.lower(), (parts.hostname or '').lower()
    port = parts.port
    netloc = host if port in (None, {'http': 80, 'https': 443}.get(scheme)) else f'{host}:{port}'
    query = urlencode([(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not TRACKING.fullmatch(k)])
    return f'{scheme}://{netloc}{parts.path.rstrip("/")}' + (f'?{query}' if query else '')


def canonical_form(url):
    """Identity rules 2-5 of the schema (arXiv, DOI, X posts), then rule 6 for everything."""
    if url.startswith('supplied:'):
        return url
    parts = urlsplit(url)
    host, path = (parts.hostname or '').lower(), parts.path
    if host in X_HOSTS:
        match = re.match(r'/([^/]+)/status/(\d+)', path)
        if match:
            return f'https://x.com/{match.group(1)}/status/{match.group(2)}'
    if host in ('arxiv.org', 'www.arxiv.org'):
        match = re.match(r'/(?:abs|pdf|html)/(.+?)(?:v\d+)?(?:\.pdf)?/?$', path)
        if match:
            return f'https://arxiv.org/abs/{match.group(1)}'
    if host in ('doi.org', 'dx.doi.org'):
        return 'https://doi.org' + path.lower().rstrip('/')
    return normalize_url(url)


def normalize_text(text):
    """Allowed excerpt normalization: whitespace, quote and dash variants, Markdown link/emphasis syntax."""
    text = unicodedata.normalize('NFKC', text)
    text = text.translate({ord(c): "'" for c in '‘’‚‛'})
    text = text.translate({ord(c): '"' for c in '“”„‟'})
    text = text.translate({ord(c): '-' for c in '‐‑‒–—−'})
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    text = re.sub(r'[*`]', '', text)
    return re.sub(r'\s+', ' ', text).strip()


def raw_endings_ok(raw):
    """True when every record terminator outside quoted fields is CRLF."""
    quoted = False
    for i, ch in enumerate(raw):
        if ch == '"':
            quoted = not quoted
        elif not quoted and ch == '\n' and raw[i - 1:i] != '\r':
            return False
        elif not quoted and ch == '\r' and raw[i + 1:i + 2] != '\n':
            return False
    return True


def numbered(text, separator):
    """Split '[1] a [2] b' into [(1, 'a'), (2, 'b')]; None when text does not start with a marker."""
    marks = list(re.finditer(separator, text))
    if not marks or marks[0].start() != 0:
        return None
    out = []
    for i, mark in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out.append((int(mark.group(1)), text[mark.end():end].strip().rstrip(';').strip()))
    return out


class Report:
    def __init__(self):
        self.errors, self.warnings, self.info = [], [], []

    def error(self, where, message):
        self.errors.append(f'{where}: {message}')

    def warn(self, where, message):
        self.warnings.append(f'{where}: {message}')


def load_ledger(csv_path, report, label):
    """Return {id: row dict plus 'claims': set of claim numbers}; reports structural errors."""
    raw_bytes = csv_path.read_bytes()
    if raw_bytes.startswith(b'\xef\xbb\xbf'):
        report.error(label, 'file starts with a byte-order mark (UTF-8 without BOM required)')
    try:
        raw = raw_bytes.decode('utf-8-sig')
    except UnicodeDecodeError as exc:
        report.error(label, f'not valid UTF-8 ({exc.reason})')
        return {}, []
    if not raw_endings_ok(raw):
        report.error(label, 'record endings must be CRLF (bare LF or CR found outside quoted fields)')
    try:
        rows = list(csv.reader(io.StringIO(raw, newline=''), strict=True))
    except csv.Error as exc:
        report.error(label, f'CSV does not parse strictly: {exc}')
        return {}, []
    if not rows or rows[0] != HEADER:
        report.error(label, 'header is not the exact 15-column header of schema/discovery-sources.md')
        return {}, []
    ledger, order, seen_canonical = {}, [], {}
    for line, row in enumerate(rows[1:], start=2):
        where = f'{label}:{line}'
        if not row:
            report.error(where, 'empty record')
            continue
        if len(row) != len(HEADER):
            report.error(where, f'{len(row)} fields, expected {len(HEADER)}')
            continue
        r = dict(zip(HEADER, row))
        where = f'{label}:{r["id"] or line}'
        check_row(r, where, report)
        if not ID.fullmatch(r['id']):
            continue
        if r['id'] in ledger:
            report.error(where, 'duplicate id')
            continue
        key = canonical_form(r['canonical_url']) if r['canonical_url'] else ''
        if key and key in seen_canonical:
            report.error(where, f'canonical_url duplicates {seen_canonical[key]}')
        elif key:
            seen_canonical[key] = r['id']
        r['claims'] = {n for n, _ in (numbered(r['claim_extracted'], r'(?:^|(?<=\s))\[(\d+)\](?=\s)') or [])}
        r['canonical_key'] = key
        ledger[r['id']] = r
        order.append(r['id'])
    return ledger, order


def date_ok(value, partial):
    patterns = (r'\d{4}', r'\d{4}-\d{2}', r'\d{4}-\d{2}-\d{2}') if partial else (r'\d{4}-\d{2}-\d{2}',)
    if not any(re.fullmatch(p, value) for p in patterns):
        return False
    try:
        datetime.date.fromisoformat({4: value + '-01-01', 7: value + '-01'}.get(len(value), value))
    except ValueError:
        return False
    return True


def check_row(r, where, report):
    if not ID.fullmatch(r['id']):
        report.error(where, f'id {r["id"]!r} is not S plus at least three digits')
    for name in ('url', 'canonical_url', 'title', 'retrieved', 'source_type', 'access_level', 'relevance_to_scope',
                 'confidence'):
        if not r[name].strip():
            report.error(where, f'{name} is required')
    for name in ('url', 'canonical_url'):
        value = r[name]
        if value.startswith('supplied:'):
            if re.search(r'[\\/]|^supplied:[A-Za-z]:', value[len('supplied:'):]) or not value[len('supplied:'):]:
                report.error(where, f'{name} must be supplied:<short label>, never a path')
        elif value and not re.match(r'https?://[^\s/]+', value):
            report.error(where, f'{name} is not an http(s) URL or supplied:<label>')
        elif re.search(r'\s', value):
            report.error(where, f'{name} contains whitespace')
    if r['canonical_url'] and r['canonical_url'] != normalize_url(r['canonical_url']):
        report.error(where, f'canonical_url must be normalized (rule 6: no trailing slash, fragment, default port, '
                            f'tracking parameter or upper-case host); expected {normalize_url(r["canonical_url"])}')
    elif r['canonical_url'] and r['canonical_url'] != canonical_form(r['canonical_url']):
        report.warn(where, f'canonical_url differs from the arXiv, DOI or X identity rule (expected '
                           f'{canonical_form(r["canonical_url"])}); fine only for a source-declared canonical')
    if r['source_type'] and r['source_type'] not in SOURCE_TYPES:
        report.error(where, f'source_type {r["source_type"]!r} not in {sorted(SOURCE_TYPES)}')
    if r['access_level'] and r['access_level'] not in ACCESS:
        report.error(where, f'access_level {r["access_level"]!r} not in {sorted(ACCESS)}')
    if r['confidence'] and r['confidence'] not in CONFIDENCE:
        report.error(where, f'confidence {r["confidence"]!r} not in {sorted(CONFIDENCE)}')
    if r['retrieved'] and not date_ok(r['retrieved'], False):
        report.error(where, 'retrieved must be a real YYYY-MM-DD date')
    if r['published'] and not date_ok(r['published'], True):
        report.error(where, 'published must be blank or a real YYYY, YYYY-MM or YYYY-MM-DD date')
    access, confidence, notes = r['access_level'], r['confidence'], r['notes']
    if r['source_type'] == 'oss' and r['published'] and 'release:' not in notes:
        report.warn(where, "oss published must be the latest release date: say which in notes ('release: <tag>'); "
                           'never a push, commit or URL date')
    if re.search(r'ua-retry|user-agent|\bUA\b', notes, re.I) and not re.search(r'UA:\s*\S+/\S+', notes):
        report.warn(where, "a user-agent retry needs the exact string recorded: 'ua-retry [UA: Mozilla/5.0 ...]'")
    for n_, body in (numbered(r['locator_or_excerpt'], r'(?:^|(?<=; ))\[(\d+)\](?=\s)') or []):
        fields = re.match(r'(?:API|GraphQL)\b(.+?):\s+"(.*)"$', body, re.I | re.S)
        if fields:
            count = max(len(re.split(r'\s*(?:\||,|\+|\band\b)\s*', fields.group(1).strip())),
                        len(re.split(r'\s*\|\s*', fields.group(2))))
            if count > 2:
                report.warn(where, f'[{n_}] bundles {count} API fields in one claim: quote one field per claim')
    if access == 'blocked':
        if confidence != 'unverified':
            report.error(where, 'blocked rows must have confidence unverified')
        if r['claim_extracted'].strip() or r['locator_or_excerpt'].strip():
            report.error(where, 'blocked rows must have empty claim_extracted and locator_or_excerpt')
        shape = re.match(r'\s*blocked: ([a-z0-9-]+); tried: (.+)', notes)
        if not shape or shape.group(1) not in BLOCK_REASONS:
            report.error(where, "blocked rows need notes 'blocked: <reason>; tried: <route> + <route>' "
                                f'with reason one of {sorted(BLOCK_REASONS)}')
        else:
            routes = [x for x in re.split(r'\s\+\s', shape.group(2).split('. ')[0]) if x.strip()]
            if len(routes) < 2:
                report.error(where, 'blocked rows must name at least two routes tried (the first plus one alternate), '
                                    "separated by ' + '")
            elif len(routes) > MAX_ROUTES:
                report.warn(where, f'{len(routes)} routes tried; the cap is {MAX_ROUTES} attempts per blocked source')
        return
    if confidence == 'unverified':
        report.error(where, 'confidence unverified is only for blocked rows')
    caps = {'snippet': 'low', 'abstract': 'medium', 'partial': 'medium'}
    if access in caps and confidence in RANK and RANK[confidence] > RANK[caps[access]]:
        report.error(where, f'{access} rows are capped at {caps[access]} confidence')
    if 'tool-summarized' in notes and confidence in RANK and RANK[confidence] > RANK['medium']:
        report.error(where, 'tool-summarized rows are capped at medium confidence')
    if access == 'partial' and not re.search(r'\bread:', notes):
        report.warn(where, "partial rows should say what was read in notes ('read: ...')")
    if access == 'full' and r['source_type'] == 'oss' and r['locator_or_excerpt'] and all(
            re.match(r'\[\d+\]\s*(API|GraphQL)\b', e, re.I)
            for e in re.split(r';\s+(?=\[\d+\])', r['locator_or_excerpt'])):
        report.error(where, 'every locator is an API field: an API record alone is abstract, or partial with part of '
                            'the README read, never full')
    claims = numbered(r['claim_extracted'], r'(?:^|(?<=\s))\[(\d+)\](?=\s)')
    if claims is None:
        report.error(where, 'claim_extracted must be numbered [1] ... [2] ...')
        return
    if [n for n, _ in claims] != list(range(1, len(claims) + 1)):
        report.error(where, 'claim numbers must run 1..n in order')
    entries = numbered(r['locator_or_excerpt'], r'(?:^|(?<=; ))\[(\d+)\](?=\s)')
    if entries is None:
        report.error(where, 'locator_or_excerpt must be numbered [1] <locator>: "<excerpt>"; [2] ...')
        return
    if [n for n, _ in entries] != [n for n, _ in claims]:
        report.error(where, f'locator/excerpt numbers {[n for n, _ in entries]} do not match claim numbers '
                            f'{[n for n, _ in claims]}')
    for n, body in entries:
        match = re.match(r'(.+?):\s+"(.*)"$', body, re.S)
        if not match or not match.group(2).strip():
            report.error(where, f'[{n}] must read <locator>: "<excerpt>" with a non-empty quoted excerpt')
        elif len(match.group(2).split()) > MAX_WORDS:
            report.error(where, f'[{n}] excerpt is {len(match.group(2).split())} words (limit {MAX_WORDS})')


def check_text(ledger, text_dir, label, report):
    checked = unchecked = 0
    for rid, r in ledger.items():
        if r['access_level'] == 'blocked' or not r['locator_or_excerpt']:
            continue
        paths = [p for p in (text_dir / f'{rid}.txt', text_dir / f'{rid}.json') if p.is_file()]
        if not paths:
            unchecked += 1
            continue
        checked += 1
        haystack = normalize_text(' '.join(p.read_text(encoding='utf-8', errors='replace') for p in paths))
        for n, body in numbered(r['locator_or_excerpt'], r'(?:^|(?<=; ))\[(\d+)\](?=\s)') or []:
            match = re.match(r'(.+?):\s+"(.*)"$', body, re.S)
            if not match:
                continue
            for part in re.split(r'\s*(?:\.\.\.|\u2026)\s*', match.group(2)):
                if normalize_text(part) and normalize_text(part) not in haystack:
                    report.error(f'{label}:{rid}', f'[{n}] excerpt not found in {paths[0].stem}.txt/.json after normalization')
    report.info.append(f'{label}: excerpts text-checked for {checked} rows; {unchecked} rows had no {text_dir.name}/<id>.txt '
                       'or .json and need a hand check')


STOP = set('the and for with that this from are was were has have had not but its their they them than then into onto over '
           'per via any all can may one two each only also which when where what who how does did out use used using '
           'about after before between under more most less other such these those will would could should there here'.split())


def words(text):
    return {w for w in re.findall(r'[a-z0-9][a-z0-9.%$,-]*[a-z0-9%]|[a-z0-9]', text.lower().replace('\u2019', "'"))
            if w not in STOP and (len(w) >= 3 or w.isdigit())}


def pairs_of(r):
    """[(n, claim, locator, excerpt)] for a row with well-formed numbering, else []."""
    claims = numbered(r['claim_extracted'], r'(?:^|(?<=\s))\[(\d+)\](?=\s)') or []
    entries = dict(numbered(r['locator_or_excerpt'], r'(?:^|(?<=; ))\[(\d+)\](?=\s)') or [])
    out = []
    for n, claim in claims:
        match = re.match(r'(.+?):\s+"(.*)"$', entries.get(n, ''), re.S)
        out.append((n, claim, match.group(1) if match else '', match.group(2) if match else ''))
    return out


def check_pairing(ledger, label, report, show):
    """Each excerpt must share content words with its own claim and fit it at least as well as any sibling claim."""
    for rid, r in ledger.items():
        items = pairs_of(r)
        for n, claim, locator, excerpt in items:
            if show:
                print(f'pair   {label[:-12]}/{rid}[{n}]\n         claim:   {claim}\n         locator: {locator}\n'
                      f'         excerpt: "{excerpt}"')
            if not excerpt:
                continue
            own, cw = len(words(claim) & words(locator + ' ' + excerpt)), words(claim)
            better = [m for m, _, loc2, ex2 in items if m != n and len(cw & words(loc2 + ' ' + ex2)) > own]
            if own == 0:
                report.warn(f'{label}:{rid}[{n}]', 'claim and its excerpt share no content word: check the pairing')
            elif better:
                report.warn(f'{label}:{rid}[{n}]', f'claim fits the excerpt of [{better[0]}] better than its own: '
                                                   'check for a swapped pair')


def heading_sections(text):
    """{lower-case heading text: body} for ## headings."""
    parts = re.split(r'^##+\s+(.+?)\s*$', text, flags=re.M)
    return {parts[i].strip().lower(): parts[i + 1] for i in range(1, len(parts) - 1, 2)}


def source_types(text):
    match = re.search(r'Source types:\**\s*([a-z, ]+)', text, re.I)
    found = [t.strip() for t in (match.group(1).split(',') if match else []) if t.strip() in SOURCE_TYPES - {'other'}]
    return found or ['paper', 'oss', 'app', 'article']


def coverage(ledger):
    table = {}
    for r in ledger.values():
        if r['relevance_to_scope'].lower().startswith('out of scope'):
            continue
        row = table.setdefault(r['source_type'], dict.fromkeys(LEVELS, 0))
        if r['access_level'] in row:
            row[r['access_level']] += 1
    return table


def check_summary(summary, label, slug, ledger, report):
    text = summary.read_text(encoding='utf-8')
    sections = heading_sections(text)
    for name in REQUIRED_SECTIONS:
        body = next((v for k, v in sections.items() if k.startswith(name)), None)
        if body is None:
            report.error(label, f"missing required section '## {name.title()}'")
        elif not body.strip():
            report.error(label, f"section '## {name.title()}' is empty (write 'None supplied.' or 'None.' if so)")
    body = next((v for k, v in sections.items() if k.startswith('coverage')), '')
    declared = {}
    for ln in body.splitlines():
        cells = [c.strip().lower() for c in ln.strip().strip('|').split('|')]
        if ln.lstrip().startswith('|') and cells and cells[0] in SOURCE_TYPES:
            declared[cells[0]] = cells[1:]
    ledger_cov, unmet, header = coverage(ledger), [], list(LEVELS)
    for t in source_types(text):
        row = ledger_cov.get(t, dict.fromkeys(header, 0))
        counted = sum(row[a] for a in COUNTED)
        cells = declared.get(t)
        if cells is None:
            report.error(label, f'coverage table has no row for source type {t!r}')
            continue
        want = [str(row[a]) for a in header] + [str(counted)]
        if cells[:len(want)] != want or len(cells) != len(want) + 3 or not cells[-3].isdigit() \
                or not cells[-2].isdigit() or cells[-1] not in ('yes', 'no'):
            report.error(label, f'coverage row {t!r} must read | {t} | ' + ' | '.join(want) +
                                f' | <independent> | <target> | yes/no | (columns {header} + counted + independent + '
                                f'target + met); got {cells}')
            continue
        independent, target = int(cells[-3]), int(cells[-2])
        tagged = sum(1 for r in ledger.values() if r['source_type'] == t and r['access_level'] in COUNTED
                     and not r['relevance_to_scope'].lower().startswith('out of scope')
                     and re.search(r'\b(vendor-authored|sponsored|own-subject)\b', r['notes']))
        if independent > counted - tagged:
            report.error(label, f'coverage row {t!r}: independent {independent} exceeds counted {counted} minus '
                                f'{tagged} rows tagged vendor-authored, sponsored or own-subject in notes')
        met = 'yes' if counted >= target else 'no'
        if met != cells[-1]:
            report.error(label, f'coverage row {t!r}: {counted} counted against target {target} is {met!r}, '
                                f'summary says {cells[-1]!r}')
        if met == 'no':
            unmet.append(t)
        elif independent == 0 and not re.search(r'met, vendor-only', '\n'.join(
                ln for ln in text.splitlines() if not ln.lstrip().startswith('|') and re.search(
                    r'\b(' + NAMES[t] + r')\b', ln.lower()))):
            report.error(label, f"coverage row {t!r} is met with independent 0: say 'met, vendor-only' beside the type")
        report.info.append(f'{label}: coverage {t}: counted {counted} (' +
                           ', '.join(f'{a} {row[a]}' for a in header) + f'), independent {independent}, target {target} -> '
                           + ('met' if met == 'yes' else 'UNMET'))
    prose = '\n'.join(ln for ln in text.splitlines() if not ln.lstrip().startswith('|'))
    names = NAMES
    for ln in prose.splitlines():
        low = ln.lower()
        if not re.search(r'\b(met|reached|achieved|satisfied)\b', low) or re.search(
                r"\b(not|unmet|un-met|short|missed|fell|below|fail\w*|n't)\b", low):
            continue
        for t in unmet:
            if re.search(r'\b(' + names[t] + r')\b', low):
                report.error(label, f'text says the {t} target is met but the ledger counts it unmet: {ln.strip()[:100]}')
        if unmet and re.search(r'\b(target|targets|coverage)\b', low) and not any(
                re.search(r'\b(' + n + r')\b', low) for n in names.values()):
            report.error(label, f'text says the coverage target is met but unmet types remain ({", ".join(unmet)}): '
                                f'{ln.strip()[:100]}')


def strip_code(text):
    return re.sub(r'`[^`\n]*`', '', re.sub(r'```.*?```', '', text, flags=re.S))


def check_citations(md_path, label, slug, scopes, report, lookup, text=None, strict=False):
    """Resolve S001[2] / scope/S001[2] citations; strict (index findings) needs the scope prefix and a claim number."""
    text = strip_code(md_path.read_text(encoding='utf-8') if text is None else text)
    pattern = re.compile(r'(?<![\w/-])(?:(?P<scope>[a-z0-9][a-z0-9-]*)/)?(?P<id>S\d{3,})(?![\w]|\.\w)')
    cited = 0
    for match in pattern.finditer(text):
        scope, rid = match.group('scope') or slug, match.group('id')
        where = f'{label}: {match.group(0)}'
        tail = text[match.end():match.end() + 12]
        claim = re.match(r'\[(\d+)\]', tail)
        if strict and (not match.group('scope') or not claim):
            report.error(where, 'index citations must read <scope-slug>/S###[n]')
            continue
        if tail.startswith('[') and not claim:
            report.error(where, 'malformed claim citation (use one number per bracket, e.g. S001[1], S001[2])')
            continue
        ledger = lookup(scope)
        if ledger is None:
            report.error(where, f'cannot resolve scope {scope!r} (no sources.csv loaded or beside this scope)')
            continue
        cited += 1
        if rid not in ledger:
            report.error(where, 'no such ledger row')
        elif claim and int(claim.group(1)) not in ledger[rid]['claims']:
            report.error(where, f'row {rid} has no claim [{claim.group(1)}]')
    return cited


def check_index(path, report, lookup, first, terms):
    label = path.name
    text = path.read_text(encoding='utf-8')
    sections = heading_sections(text)
    findings = next((v for k, v in sections.items() if k.startswith('findings')), None)
    supplied = next((v for k, v in sections.items() if k.startswith('supplied context')), None)
    if findings is None:
        report.error(label, "index has no numbered '## Findings' section")
    else:
        points = re.split(r'(?m)^\s*(?=\d+\.\s)', findings)
        points = [p for p in points if re.match(r'\d+\.\s', p)]
        if not points:
            report.error(label, "'## Findings' has no numbered points")
        for point in points:
            number = point.split('.', 1)[0]
            scoped = re.findall(r'(?<![\w/-])[a-z0-9][a-z0-9-]*/S\d{3,}\[\d+\]', point)
            if not scoped:
                report.error(f'{label}: finding {number}', 'cites no <scope-slug>/S###[n] claim')
            check_citations(path, f'{label}: finding {number}', first, {}, report, lookup, text=point, strict=True)
        report.info.append(f'{label}: {len(points)} numbered findings checked for citations')
    if supplied is None:
        report.error(label, "index has no '## Supplied context' section ('None supplied.' if empty)")
    elif not supplied.strip():
        report.error(label, "'## Supplied context' is empty")
    for term in terms:
        outside = re.sub(r'(?ms)^##+\s+supplied context.*?(?=^##+\s|\Z)', '', text, flags=re.I)
        if re.search(r'(?i)\b' + re.escape(term) + r'\b', outside):
            report.error(label, f'supplied term {term!r} appears outside the Supplied context section')


def scan_queries(path, label, report):
    lines = [ln for ln in path.read_text(encoding='utf-8').splitlines() if ln.strip()]
    head = ' '.join(lines[:6])
    if 'pre-read:' not in head.lower():
        report.warn(label, "no 'Pre-read:' receipt near the top (documents with the extent read, e.g. '(partial: lines "
                           "1-150)')")
    elif not re.search(r'Skill revision:\s*[0-9a-f]{7,}|Skill revision:\s*v?\d+(\.\d+)+', head):
        report.warn(label, "the Pre-read receipt names no 'Skill revision: <short sha or plugin version>'")
    text = path.read_text(encoding='utf-8')
    allowance = [int(m.group(1)) for ln in lines[:14] for m in [re.match(r'(?:pass \d+ )?budget:\s*\+?(\d+)', ln.strip(), re.I)] if m]
    if '[redacted]' in text:
        if not re.search(r'^Redaction:', '\n'.join(lines[:8]), re.M | re.I):
            report.warn(label, "'[redacted]' appears but no 'Redaction: <date>, n<k>' line sits under the first line")
        report.info.append(f'{label}: {text.count("[redacted]")} redacted markers')
    header = next((ln for ln in lines if ln.lstrip().startswith('|') and re.search(r'\|\s*n\s*\|', ln)), '')
    cells = [c.strip().lower() for c in header.strip().strip('|').split('|')]
    type_col = cells.index('type') if 'type' in cells else None
    counts, total, numbers = {}, 0, []
    for ln in lines:
        row = [c.strip() for c in ln.strip().strip('|').split('|')]
        if ln.lstrip().startswith('|') and row and row[0].isdigit():
            total += 1
            numbers.append(int(row[0]))
            if type_col is not None and type_col < len(row):
                counts[row[type_col]] = counts.get(row[type_col], 0) + 1
    if numbers != list(range(1, total + 1)):
        report.warn(label, 'attempt numbers in the log are not 1..n in order')
    if type_col is None:
        report.warn(label, "query log has no 'type' column; per-type attempts cannot be counted")
    if not allowance:
        report.warn(label, "no 'Budget: <n>' line under the receipt (a later pass adds 'Pass 2 budget: <n> (authorized by ...)')")
    elif total > sum(allowance):
        report.error(label, f'{total} logged attempts exceed the stated allowance {sum(allowance)} ({allowance})')
    report.info.append(f'{label}: {total} logged attempts' + (f' by type {dict(sorted(counts.items()))}' if counts else ''))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('scopes', nargs='+', help='scope folder (with sources.csv) or a sources.csv path')
    parser.add_argument('--cite', action='append', default=[], metavar='FILE.md',
                        help='extra Markdown file whose citations resolve against the FIRST scope (for example the root README)')
    parser.add_argument('--index', metavar='README.md', help='root README index: check findings citations and Supplied context')
    parser.add_argument('--supplied-terms', default='', help='comma-separated brief terms that must stay inside Supplied context')
    parser.add_argument('--pairs', action='store_true', help='print every claim and its excerpt side by side')
    parser.add_argument('--text-dir', metavar='DIR', help='folder of retrieved text, one <id>.txt per row')
    args = parser.parse_args(argv)
    report, scopes, dirs = Report(), {}, {}
    report.info.append(f'checker contract {CONTRACT} (schema/discovery-sources.md)')
    for item in args.scopes:
        path = Path(item)
        csv_path = path if path.suffix == '.csv' else path / 'sources.csv'
        if not csv_path.is_file():
            print(f'usage: no sources.csv at {csv_path}', file=sys.stderr)
            return 2
        slug = csv_path.resolve().parent.name
        label = f'{slug}/sources.csv'
        ledger, order = load_ledger(csv_path, report, label)
        scopes[slug], dirs[slug] = ledger, csv_path.resolve().parent
        counts = {}
        for rid in order:
            key = f'{ledger[rid]["source_type"]}/{ledger[rid]["access_level"]}'
            counts[key] = counts.get(key, 0) + 1
        report.info.append(f'{label}: {len(order)} rows {dict(sorted(counts.items()))}')
        check_pairing(ledger, label, report, args.pairs)
        if args.text_dir:
            check_text(ledger, Path(args.text_dir), label, report)

    def lookup(scope):
        if scope in scopes:
            return scopes[scope]
        sibling = next(iter(dirs.values())).parent / scope / 'sources.csv'
        if sibling.is_file():
            scopes[scope], dirs[scope] = load_ledger(sibling, Report(), scope)[0], sibling.parent
            return scopes[scope]
        return None

    for slug in list(dirs):
        base = dirs[slug]
        summary = base / 'summary.md'
        if summary.is_file():
            cited = check_citations(summary, f'{slug}/summary.md', slug, scopes, report, lookup)
            report.info.append(f'{slug}/summary.md: {cited} citations resolved')
            check_summary(summary, f'{slug}/summary.md', slug, scopes[slug], report)
            last = [ln for ln in summary.read_text(encoding='utf-8').splitlines() if ln.strip()]
            if not last or not last[-1].startswith('Knowledge gaps:'):
                report.error(f'{slug}/summary.md', "last non-empty line must start with 'Knowledge gaps:'")
        else:
            report.warn(slug, 'no summary.md beside the ledger')
        fragment = base / 'notes' / 'readme-fragment.md'
        if fragment.is_file():
            check_citations(fragment, f'{slug}/notes/readme-fragment.md', slug, scopes, report, lookup)
        queries = base / 'notes' / 'queries.md'
        if queries.is_file():
            scan_queries(queries, f'{slug}/notes/queries.md', report)
        else:
            report.warn(slug, 'no notes/queries.md')
    first = next(iter(dirs))
    for extra in args.cite:
        check_citations(Path(extra), extra, first, scopes, report, lookup)
    if args.index:
        check_index(Path(args.index), report, lookup, first, [t.strip() for t in args.supplied_terms.split(',') if t.strip()])
    if len(scopes) > 1:
        seen = {}
        for slug, ledger in scopes.items():
            for rid, r in ledger.items():
                seen.setdefault(r['canonical_key'], []).append(f'{slug}/{rid}')
        shared = {k: v for k, v in seen.items() if k and len(v) > 1}
        for key, ids in sorted(shared.items()):
            report.info.append(f'shared source {key}: {", ".join(ids)}')
        if not shared:
            report.info.append('shared sources: none')
    for line in report.info:
        print('info   ', line)
    for line in report.warnings:
        print('warning', line)
    for line in report.errors:
        print('ERROR  ', line)
    print(f'result: {len(report.errors)} errors, {len(report.warnings)} warnings')
    return 1 if report.errors else 0


if __name__ == '__main__':
    sys.exit(main())
