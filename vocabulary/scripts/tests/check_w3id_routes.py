"""Check the coordinated W3ID rules statically; this is not an HTTP test.

Usage: python vocabulary/scripts/tests/check_w3id_routes.py PATH/TO/.htaccess
       [--baseline PATH/TO/UPSTREAM/.htaccess]
Only the existing DirectKG RewriteEngine/RewriteCond/RewriteRule subset is read.
Apache parsing and eventual live HTTP checks remain separate validation steps.
"""
import argparse
import re
from pathlib import Path


SITE = 'https://pedropaulofb.github.io/ontouml-directkg'
REPO = 'https://github.com/pedropaulofb/ontouml-directkg'
ISSUES_RULE = f'RewriteRule ^issues/?$ {REPO}/issues [R=302,L]'
REPORT_ROOT = f'{REPO}/tree/main/documentation/technical-report/releases'
REPORT_RAW = 'https://raw.githubusercontent.com/pedropaulofb/ontouml-directkg/main/documentation/technical-report/releases'
ACCEPTS = ('', 'text/turtle', 'TEXT/TURTLE', 'text/html', '*/*',
           'application/ld+json', 'text/turtle;q=0', 'text/html;q=1,text/turtle;q=0.1')


def rules(path, expected_counts=(15, 18, 20)):
    result, condition = [], None
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip() or line.startswith('#') or line == 'RewriteEngine on':
            continue
        if line == 'RewriteCond %{HTTP_ACCEPT} text/turtle [NC]':
            assert condition is None
            condition = True
            continue
        parts = line.split()
        assert len(parts) == 4 and parts[0] == 'RewriteRule', (number, line)
        flags = re.fullmatch(r'\[R=(302|303),L\]', parts[3])
        assert flags, (number, line)
        result.append((number, re.compile(parts[1]), parts[2], int(flags[1]), condition))
        condition = None
    assert condition is None and len(result) in expected_counts, 'Unexpected route count'
    return result


def resolve(config, path, accept):
    for line, pattern, target, status, turtle in config:
        if turtle and 'text/turtle' not in accept.lower():
            continue
        match = pattern.search(path)
        if match:
            target = re.sub(r'\$(\d)', lambda m: match[int(m[1])] or '', target)
            return status, target, line, match.groups()
    return None


def check(candidate, baseline=None):
    config = rules(candidate)
    report_count = len(config) - 15
    has_reports = report_count >= 3
    has_pdf = report_count == 5
    checks = 0
    witnesses = {}
    def expect(path, accept, expected):
        nonlocal checks
        observed = resolve(config, path, accept)
        assert (observed[:2] if observed else None) == expected, (path, accept, observed, expected)
        if observed:
            witnesses.setdefault(observed[2], (path, accept, observed[3]))
        checks += 1
    for version in (None, '0.1.0', '0.1.1', '0.0.0', '1.2.3', '10.20.30'):
        route = 'vocab/dkgm' + ('/' + version if version else '')
        ttl = f'{SITE}/vocabulary/versioned/dkgm-vocabulary-v{version}.ttl' if version else f'{SITE}/vocabulary/latest/dkgm-vocabulary.ttl'
        html = f'{SITE}/vocabulary/versioned/dkgm-vocabulary-v{version}.html' if version else f'{SITE}/vocabulary/latest/index.html'
        for suffix in ('', '/ttl', '/docs', '/spec'):
            for slash in ('', '/'):
                for accept in ACCEPTS:
                    target = ttl if suffix == '/ttl' or (not suffix and 'text/turtle' in accept.lower()) else html
                    expect(route + suffix + slash, accept, (302 if suffix else 303, target))
    project = {'': SITE + '/', 'docs': SITE + '/', 'git': REPO,
               'issues': REPO + '/issues',
               'pypi': 'https://pypi.org/project/ontouml-directkg/',
               'releases/latest': REPO + '/releases/latest',
               'releases/v0.1.0': REPO + '/releases/tag/v0.1.0',
               'releases/v12.34.56': REPO + '/releases/tag/v12.34.56'}
    for route, target in project.items():
        for slash in (('', '/') if route else ('',)):
            for accept in ACCEPTS:
                expect(route + slash, accept, (302, target))
    # Require the full report family when present, but keep the historical
    # 15-rule configuration valid for software release checks before deployment.
    reports = {'reports': REPORT_ROOT}
    for version in ('v0.0.0', 'v12.34.56'):
        reports[f'reports/{version}'] = f'{REPORT_ROOT}/{version}'
        for manuscript in ('report-v1', 'report-v23'):
            reports[f'reports/{version}/{manuscript}'] = (
                f'{REPORT_ROOT}/{version}/versions/{manuscript}/final')
    for route, target in reports.items():
        for slash in ('', '/'):
            for accept in ACCEPTS:
                expect(route + slash, accept, (302, target) if has_reports else None)

    pdfs = {}
    for version in ('v0.0.0', 'v1.0.0', 'v12.34.56'):
        for manuscript in ('report-v1', 'report-v2', 'report-v23'):
            filename = f'ontouml-directkg-{version}-technical-{manuscript}.pdf'
            if version == 'v1.0.0' and manuscript == 'report-v1':
                filename = 'ontouml-directkg-v1.0.0-technical-report.pdf'
            pdfs[f'reports/{version}/{manuscript}/pdf'] = (
                f'{REPORT_RAW}/{version}/versions/{manuscript}/final/{filename}')
    for route, target in pdfs.items():
        for slash in ('', '/'):
            for accept in ACCEPTS:
                expect(route + slash, accept, (302, target) if has_pdf else None)

    retired = ['vocab' + version + suffix for version in ('', '/0.1.0', '/0.1.1')
               for suffix in ('', '/ttl', '/docs', '/spec')]
    invalid = ['vocab/dkgm' + suffix for suffix in ('//', '/X.Y.Z', '/01.2.3', '/1.02.3',
               '/1.2.03', '/1.2', '/1.2.3.4', '/v1.2.3', '/1.2.3-beta',
               '/1.2.3/other', '/other', 'Other', '/ttl/other')]
    invalid += ['vocabulary', 'releases/v01.2.3', 'releases/1.2.3', 'docs/other', 'git/other',
                'issues/41', 'issues/other', 'issues-extra', 'ISSUES']
    invalid += ['reports/1.2.3', 'reports/v01.2.3', 'reports/v1.02.3',
                'reports/v1.2.03', 'reports/v1.2', 'reports/v1.2.3.4',
                'reports/v1.2.3-beta', 'reports/latest', 'reports/report-v1',
                'reports/v1.2.3/report-v0', 'reports/v1.2.3/report-v01',
                'reports/v1.2.3/report-v-1', 'reports/v1.2.3/report-v1.2',
                'reports/v1.2.3/report-v1/extra', 'reports-extra', 'REPORTS',
                'reports/pdf', 'reports/v1.2.3/pdf', 'reports/v01.2.3/report-v1/pdf',
                'reports/v1.2.3/report-v0/pdf', 'reports/v1.2.3/report-v01/pdf',
                'reports/v1.2.3/report-v1/PDF', 'reports/v1.2.3/report-v1/pdf/extra']
    for route in retired + invalid:
        for slash in ('', '/'):
            for accept in ACCEPTS:
                expect(route + slash, accept, None)
    assert len(witnesses) == len(config), 'Every rule must have a matching witness'
    if baseline:
        project_lines = lambda path: [s for s in path.read_text().splitlines()
                                      if s.startswith('RewriteRule ') and not s.startswith('RewriteRule ^vocab/')]
        original_lines = project_lines(baseline)
        candidate_lines = project_lines(candidate)
        includes_issues = ISSUES_RULE in original_lines
        original_reports = [line for line in original_lines if line.startswith('RewriteRule ^reports')]
        assert len(original_reports) in (0, 3, 5), 'Incomplete baseline report routes'
        original = rules(baseline, expected_counts=((15 if includes_issues else 14) + len(original_reports),))
        if not includes_issues:
            assert candidate_lines.count(ISSUES_RULE) == 1, 'Expected exactly one new issue-tracker rule'
            candidate_lines.remove(ISSUES_RULE)
        added_reports = [line for line in candidate_lines
                         if line.startswith('RewriteRule ^reports') and line not in original_reports]
        assert len(added_reports) == report_count - len(original_reports), 'Unexpected report rule additions'
        candidate_lines = [line for line in candidate_lines if line not in added_reports]
        assert candidate_lines == original_lines, 'Unrelated project rules changed'
        for route in project:
            for slash in (('', '/') if route else ('',)):
                for accept in ACCEPTS:
                    path = route + slash
                    previous = resolve(original, path, accept)
                    if route == 'issues' and not includes_issues:
                        assert previous is None, (path, accept, previous)
                    else:
                        assert previous is not None and resolve(config, path, accept)[:2] == previous[:2], (path, accept)
    for line, (path, accept, captures) in sorted(witnesses.items()):
        print(f'Rule line {line}: path={path!r}; Accept={accept!r}; captures={captures!r}')
    print(f'PASS: {checks} static route cases; all {len(config)} rules exercised; no legacy routes or unintended matches.')
    if baseline:
        print('PASS: existing project rules are byte-identical and retain their modeled results; only the issue-tracker or complete report-route additions are permitted.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('htaccess', type=Path)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    check(args.htaccess, args.baseline)
