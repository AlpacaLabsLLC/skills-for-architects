#!/usr/bin/env python3
"""Read-only checker for discovery-research folders (schema/discovery-sources.md).

Usage: python3 -I tools/validators/discovery_sources.py SCOPE_DIR_OR_CSV [...] [--cite FILE.md ...] [--text-dir DIR]

Checks the ledger strictly (encoding, CRLF, header, ids, canonical_url dedupe, enumerations,
access-versus-confidence caps, numbered claims and excerpts, 25-word excerpts) and resolves every
`S001[2]` / `scope/S001[2]` citation in each scope's summary.md, notes/readme-fragment.md and any
--cite file. With --text-dir, excerpts are also looked up in DIR/<id>.txt (retrieved text, kept
outside the destination). Never writes, fetches or changes anything. Exit 0 = no errors, 1 = errors, 2 = usage.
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


def canonical_form(url):
    """Rules of schema/discovery-sources.md 'Canonical URL rules' that can be applied without fetching."""
    if url.startswith('supplied:'):
        return url
    parts = urlsplit(url)
    scheme, host = parts.scheme.lower(), (parts.hostname or '').lower()
    path = parts.path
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
    port = parts.port
    netloc = host if port in (None, {'http': 80, 'https': 443}.get(scheme)) else f'{host}:{port}'
    query = urlencode([(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if not TRACKING.fullmatch(k)])
    return f'{scheme}://{netloc}{path.rstrip("/")}' + (f'?{query}' if query else '')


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
    if r['canonical_url'] and r['canonical_url'] != canonical_form(r['canonical_url']):
        report.warn(where, f'canonical_url not in normalized form (expected {canonical_form(r["canonical_url"])}); '
                           'fine only when it is the source\'s own declared canonical')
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
    if access == 'blocked':
        if confidence != 'unverified':
            report.error(where, 'blocked rows must have confidence unverified')
        if r['claim_extracted'].strip() or r['locator_or_excerpt'].strip():
            report.error(where, 'blocked rows must have empty claim_extracted and locator_or_excerpt')
        if not notes.lstrip().lower().startswith('blocked:'):
            report.error(where, "blocked rows need notes starting 'blocked: <reason>'")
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
    unchecked = 0
    for rid, r in ledger.items():
        path = text_dir / f'{rid}.txt'
        if r['access_level'] == 'blocked' or not r['locator_or_excerpt']:
            continue
        if not path.is_file():
            unchecked += 1
            continue
        haystack = normalize_text(path.read_text(encoding='utf-8', errors='replace'))
        for n, body in numbered(r['locator_or_excerpt'], r'(?:^|(?<=; ))\[(\d+)\](?=\s)') or []:
            match = re.match(r'(.+?):\s+"(.*)"$', body, re.S)
            if not match:
                continue
            for part in re.split(r'\s*(?:\.\.\.|…)\s*', match.group(2)):
                if normalize_text(part) and normalize_text(part) not in haystack:
                    report.error(f'{label}:{rid}', f'[{n}] excerpt not found in {path.name} after normalization')
    if unchecked:
        report.info.append(f'{label}: {unchecked} rows had no {text_dir.name}/<id>.txt and were not checked against text')


def strip_code(text):
    return re.sub(r'`[^`\n]*`', '', re.sub(r'```.*?```', '', text, flags=re.S))


def check_citations(md_path, label, slug, scopes, report, lookup):
    text = strip_code(md_path.read_text(encoding='utf-8'))
    pattern = re.compile(r'(?<![\w/-])(?:(?P<scope>[a-z0-9][a-z0-9-]*)/)?(?P<id>S\d{3,})(?![\w]|\.\w)')
    cited = 0
    for match in pattern.finditer(text):
        scope, rid = match.group('scope') or slug, match.group('id')
        where = f'{label}: {match.group(0)}'
        tail = text[match.end():match.end() + 12]
        claim = re.match(r'\[(\d+)\]', tail)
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


def scan_queries(path, label, report):
    lines = [ln for ln in path.read_text(encoding='utf-8').splitlines() if ln.strip()]
    if not any('pre-read:' in ln.lower() for ln in lines[:6]):
        report.warn(label, "no 'Pre-read:' receipt near the top (host contract, declaration, host adapters)")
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
    report.info.append(f'{label}: {total} logged attempts' + (f' by type {dict(sorted(counts.items()))}' if counts else ''))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('scopes', nargs='+', help='scope folder (with sources.csv) or a sources.csv path')
    parser.add_argument('--cite', action='append', default=[], metavar='FILE.md',
                        help='extra Markdown file whose citations resolve against the FIRST scope (for example the root README)')
    parser.add_argument('--text-dir', metavar='DIR', help='folder of retrieved text, one <id>.txt per row')
    args = parser.parse_args(argv)
    report, scopes, dirs = Report(), {}, {}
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
