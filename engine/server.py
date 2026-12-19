import csv
import json
import mimetypes
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from . import ai, workspace, rigor, bill_page, collections, sessions, monitoring, product_tools, explore, sampling, sample_research, autoresearch, campaigns, coverage_pipeline, consumer, evidence_audit
from . import intelligence, firm_workspace
from .fixtures import seed
from .ingest import ingest_bill
from .model import forecast, research, resolution, snapshot, locked_snapshot
from .store import ROOT, Store, now, timestamp


STAGE_TARGETS = ('intro_next', 'committee_next', 'floor', 'first', 'second', 'resolve',
                 'intro', 'committee', 'day30')
SCORE_GROUPS = ('all', 'policy', 'type', 'policy_type', 'issue', 'action', 'region',
                'subregion', 'area', 'country', 'country_action', 'policy_type_action')
SCORE_FIELDS = ('cohort', 'stage', 'group', 'level', 'train_n', 'train_events', 'specific_offset',
                'n', 'events', 'families', 'rate', 'wilson_low', 'wilson_high', 'sparse', 'supported',
                'current_brier', 'current_accuracy', 'hierarchy_brier', 'hierarchy_accuracy',
                'type_only_brier', 'type_only_accuracy', 'specific_brier', 'specific_accuracy',
                'hierarchy_minus_current', 'type_only_minus_current', 'hierarchy_minus_type_only',
                'specific_minus_current', 'specific_minus_hierarchy')


EXPANDED_REPORTS = {
    '/api/stage-expanded': 'summary.json',
    '/api/stage-expanded/weekly': 'weekly-summary.json',
    '/api/stage-expanded/committees': 'committee-coverage.json',
}


def expanded_report(route):
    """Read only the three fixed public research results. Never open a workspace store."""
    name = EXPANDED_REPORTS[route]
    source = ROOT / 'docs/operations/runs/2026-12-19-expanded-agenda' / name
    report = json.loads(source.read_text(encoding='utf-8'))
    if not isinstance(report, dict):
        raise ValueError

    def valid_counts(row):
        return (isinstance(row, dict) and type(row.get('n')) is int
                and type(row.get('events')) is int and 0 <= row['events'] <= row['n'])

    if name == 'weekly-summary.json':
        groups = {'all', 'named', 'old_named', 'new_named', 'no_notice', *(str(i) for i in range(8))}
        if set(report) != {'119_unscored', '119', '118', '117'}:
            raise ValueError
        for term in report.values():
            if not isinstance(term, dict) or set(term) != groups:
                raise ValueError
            for row in term.values():
                if not valid_counts(row) or (row['n'] and not isinstance(row.get('arms'), dict)):
                    raise ValueError
            if term['all']['n'] and not isinstance(term['all'].get('pairs'), dict):
                raise ValueError
        return report
    if report.get('version') != 'expanded-agenda-v2':
        raise ValueError
    seen = set()
    if name == 'committee-coverage.json':
        if not isinstance(report.get('panels'), list):
            raise ValueError
        counts = ('introduced', 'work_bills', 'hearings', 'markups', 'meetings', 'named_bills', 'old_named_bills')
        for row in report['panels']:
            if (not isinstance(row, dict) or row.get('chamber') not in ('House', 'Senate', 'Joint')
                    or not isinstance(row.get('name'), str) or not isinstance(row.get('panel'), str)
                    or row['panel'] in seen or any(type(row.get(k)) is not int or row[k] < 0 for k in counts)):
                raise ValueError
            seen.add(row['panel'])
        return report
    if (report.get('mode') != 'retrospective' or report.get('release_eligible') is not False
            or not isinstance(report.get('cohorts'), list)):
        raise ValueError
    allowed = ('119_unscored', '119_repeat', '119', '118', '117', '114')
    strict = source.with_name('strict.json')
    if strict.exists():
        supplement = json.loads(strict.read_text(encoding='utf-8'))
        if (not isinstance(supplement, dict) or supplement.get('id') != '119_strict'
                or set(supplement) != {'id', 'bills', 'cases', 'stages'}
                or any(type(supplement[k]) is not int or supplement[k] < 0 for k in ('bills', 'cases'))):
            raise ValueError
        report['cohorts'].append(supplement)
        allowed += ('119_strict',)
    for group in report['cohorts']:
        if (not isinstance(group, dict) or group.get('id') not in allowed
                or group['id'] in seen or not isinstance(group.get('stages'), list)):
            raise ValueError
        seen.add(group['id'])
        used = set()
        for row in group['stages']:
            if not valid_counts(row):
                raise ValueError
            stage = row.get('id')
            days = 90 if stage in STAGE_TARGETS else 14 if stage in ('short_intro', 'short_committee') else None
            if (not days or row.get('days') != days or stage in used
                    or not isinstance(row.get('arms'), dict) or not isinstance(row.get('contrasts'), dict)):
                raise ValueError
            used.add(stage)
    return report


RECALL_RULES = ('top20', 'top5', 'top10', 'top50', 'p50', 'p25', 'p10')
RECALL_ARMS = ('expanded108', 'pooled')
FREEZE_TARGETS = ('committee_7', 'advance_90', 'passage_90')


def committee_recall_report():
    """Serve a fixed aggregate study independently of personal workspace data."""
    path = ROOT / 'docs/operations/runs/2026-12-19-committee-recall/summary.json'
    report = json.loads(path.read_text(encoding='utf-8'))
    primary = {'group': '119_unscored', 'rule': 'top20', 'metric': 'recall'}
    if (not isinstance(report, dict) or report.get('version') != 'committee-recall-v1'
            or report.get('primary') != primary or report.get('release_eligible', False) is not False
            or report.get('mode', 'retrospective') != 'retrospective'
            or not isinstance(report.get('groups'), dict)
            or set(report['groups']) != {'117', '118', '119', '119_unscored'}):
        raise ValueError
    for group in report['groups'].values():
        if (not isinstance(group, dict) or any(type(group.get(k)) is not int or group[k] < 0
                                               for k in ('n', 'events', 'weeks', 'families'))
                or group['events'] > group['n'] or not isinstance(group.get('rules'), dict)
                or set(group['rules']) != set(RECALL_RULES) or not isinstance(group.get('arms'), dict)
                or (group['n'] and any(not isinstance(group['arms'].get(k), dict) for k in RECALL_ARMS))):
            raise ValueError
        for rule in group['rules'].values():
            if not isinstance(rule, dict) or not isinstance(rule.get('delta'), dict):
                raise ValueError
            for key in RECALL_ARMS:
                row = rule.get(key)
                if (not isinstance(row, dict) or any(type(row.get(k)) is not int or row[k] < 0
                                                     for k in ('alerts', 'tp', 'fp', 'tn', 'fn'))
                        or row['alerts'] != row['tp']+row['fp']
                        or row['tp']+row['fn'] != group['events']
                        or row['fp']+row['tn'] != group['n']-group['events']):
                    raise ValueError
    return report


def official_freeze_status():
    """Only disclose the live official research totals and bounded public bill fields."""
    from . import bill_freeze
    report = bill_freeze.status()
    counts = ('baseline', 'discovered', 'frozen', 'prospective', 'catchup', 'pending', 'blocked')
    if (not isinstance(report, dict) or report.get('version') != 'bill-freeze-v1'
            or report.get('release_eligible') is not False or type(report.get('enabled')) is not bool
            or report.get('integrity') not in ('verified', 'uninitialized', 'failed')
            or any(type(report.get(k)) is not int or report[k] < 0 for k in counts)
            or not isinstance(report.get('recent'), list)):
        raise ValueError
    fields = ('version', 'enabled', 'activated_at', 'last_scan', 'interval_hours', 'integrity',
              'last_error', 'release_eligible', *counts)
    public = {k: report.get(k) for k in fields}
    public['recent'] = []
    if report['integrity'] != 'verified':
        return public
    if (report['prospective'] + report['catchup'] != report['frozen']
            or report['frozen'] + report['pending'] + report['blocked'] != report['discovered']):
        raise ValueError
    for r in report['recent'][:20]:
        if (not isinstance(r, dict) or r.get('classification') not in ('prospective', 'catchup', 'blocked')
                or not isinstance(r.get('id'), str) or not re.fullmatch(r'(hr|s)[1-9]\d*-\d{3}', r['id'])):
            raise ValueError
        values = r.get('probabilities') or {}
        if not isinstance(values, dict):
            raise ValueError
        row = {k: r.get(k) for k in ('id', 'issued_at', 'classification', 'intro', 'reason')}
        row['probabilities'] = {k: values.get(k) if r['classification'] != 'blocked' else None
                                for k in FREEZE_TARGETS}
        if any(v is not None and (type(v) not in (int, float) or not 0 <= v <= 1)
               for v in row['probabilities'].values()):
            raise ValueError
        public['recent'].append(row)
    return public


def category_scores(path, cohort, stage, group):
    with path.open(newline='', encoding='utf-8') as stream:
        records = csv.reader(stream, delimiter='\t', strict=True)
        headers = next(records, [])
        if not set(SCORE_FIELDS).issubset(headers) or len(headers) != len(set(headers)):
            raise ValueError
        indices = [headers.index(key) for key in SCORE_FIELDS]
        rows = []
        for row in records:
            if len(row) != len(headers):
                raise ValueError
            if (row[indices[0]], row[indices[1]], row[indices[2]]) == (cohort, stage, group):
                rows.append({key: row[index] for key, index in zip(SCORE_FIELDS, indices)})
        return dict(cohort=cohort, stage=stage, group=group, rows=rows)


def body_mentions(path, args, page):
    """Match the selected tags on one XML document before grouping bills."""
    keys = ('country', 'area', 'action')
    selected = {key: args[key] for key in keys if args.get(key)}
    available = {key: set() for key in keys}
    matches = {}
    with path.open(newline='', encoding='utf-8') as stream:
        reader = csv.reader(stream, delimiter='\t', strict=True)
        if next(reader, []) != ['id', 'version', 'session', 'characters', 'countries', 'areas',
                                'actions', 'xml_sha256']:
            raise ValueError
        for row in reader:
            if len(row) != 8:
                raise ValueError
            bid, version, session, characters = row[:4]
            if characters == '0':
                continue
            if not selected:
                for key, value in zip(keys, row[4:7]):
                    if value != '-':
                        available[key].update(value.split(' | '))
                continue
            if args.get('introduced') == '1' and version not in ('ih', 'is'):
                continue
            if any(selected[k] not in row[4+i].split(' | ') for i, k in enumerate(keys) if k in selected):
                continue
            match = re.fullmatch(r'(hr|s)([1-9][0-9]*)-(11[5-9])', bid)
            if not match or not re.fullmatch('[a-z][a-z0-9]*', version) or session not in ('1', '2'):
                raise ValueError
            kind, number, congress = match.groups()
            sort_key = (-int(congress), kind, int(number))
            matches.setdefault(sort_key, []).append(dict(version=version, session=int(session)))
    if not selected:
        return dict(options={key: sorted(values) for key, values in available.items()})
    size, start = 10, (page-1)*10
    rows = []
    for key in sorted(matches)[start:start+size]:
        negative_congress, kind, number = key
        rows.append(dict(id=f'{kind}{number}-{-negative_congress}', versions=matches[key]))
    return dict(rows=rows, total=len(matches), offset=start, versions=sum(map(len, matches.values())))


def load_env():
    path = ROOT / '.env'
    if path.exists():
        for line in path.read_text().splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                key, value = line.split('=', 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def coverage(store, dataset):
    bills = store.bills(dataset)
    groups = {}
    for bill in bills:
        key = str(bill['congress'])
        row = groups.setdefault(key, {'congress': bill['congress'], 'bills': 0, 'events': 0, 'resolved': 0, 'archived': 0})
        row['bills'] += 1
        events = store.records('event', dataset, bill['bill_id'])
        row['events'] += len(events)
        row['resolved'] += bool(resolution(store, dataset, bill['bill_id']))
        row['archived'] += bool(bill.get('archive_proof'))
    return {'rows': sorted(groups.values(), key=lambda r: r['congress']),
            'latest_retrieval': max([b['observed_at'] for b in bills], default=None),
            'note': 'Synthetic fixture coverage only.' if dataset == 'demo' else 'Imported subset only. Not a census. Negative outcomes, family links and historical publication times require audit.'}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Paths and provider secrets never appear in routine logs.
        pass

    def respond(self, value, status=200):
        data = json.dumps(value, allow_nan=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(data)

    def context(self):
        host = self.headers.get('Host', '').split(':')[0]
        if host not in ('127.0.0.1', 'localhost'):
            raise ValueError('Use the loopback URL for this local application')
        parsed = urlparse(self.path)
        args = {k: v[0] for k, v in parse_qs(parsed.query).items()}
        dataset = args.get('dataset', 'demo')
        if dataset not in ('demo', 'official'):
            raise ValueError('Unknown dataset')
        cutoff = timestamp(args.get('cutoff', '2023-07-01' if dataset == 'demo' else now()))
        if cutoff[:10] == now()[:10] and cutoff > now():
            cutoff = now()
        if cutoff > now():
            raise ValueError('Future replay cutoffs are not permitted')
        return parsed.path, args, dataset, cutoff

    def do_GET(self):
        store = None
        try:
            path, args, dataset, cutoff = self.context()
            if not path.startswith('/api/'):
                relative = 'index.html' if path == '/' else path.lstrip('/')
                file = (ROOT / 'web' / relative).resolve()
                if ROOT / 'web' not in file.parents or not file.is_file():
                    self.respond({'error': 'Not found'}, 404)
                    return
                self.send_response(200)
                self.send_header('Content-Type', mimetypes.guess_type(str(file))[0] or 'application/octet-stream')
                self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'self'")
                self.send_header('X-Content-Type-Options', 'nosniff')
                self.end_headers()
                self.wfile.write(file.read_bytes())
                return
            if path == '/api/stage-categories':
                dimension = args.get('dimension', 'policy')
                if dimension not in ('policy', 'bill_type', 'industry', 'sector', 'topic',
                                     'referral', 'policy_type', 'policy_topic'):
                    self.respond({'error': 'Unknown comparison group.'}, 400)
                    return
                rates = ROOT / 'docs/operations/runs/2026-12-18-policy-atlas/rates.tsv'
                try:
                    with rates.open(newline='', encoding='utf-8') as stream:
                        records = csv.DictReader(stream, delimiter='\t', strict=True)
                        required = {'dimension', 'parent', 'category', 'rankable', 'n', 'families'}
                        required.update(f'{event}_{field}' for event in ('movement', 'origin', 'both', 'law')
                                        for field in ('events', 'rate', 'low', 'high', 'gap'))
                        if not required.issubset(records.fieldnames or ()):
                            raise ValueError
                        rows = [{k: row[k] for k in sorted(required)} for row in records
                                if row['dimension'] == dimension]
                        if not rows or any(None in row.values() for row in rows):
                            raise ValueError
                    self.respond({'dimension': dimension, 'rows': rows})
                except FileNotFoundError:
                    self.respond({'error': 'The category results are unavailable in this checkout.'}, 404)
                except (ValueError, OSError, csv.Error):
                    self.respond({'error': 'The category results could not be read.'}, 503)
                return
            if path == '/api/stage-hierarchy/mentions':
                page_number = args.get('page', '1')
                if (not re.fullmatch('[1-9][0-9]{0,4}', page_number)
                        or args.get('introduced', '0') not in ('0', '1')
                        or any(args.get(k) == '-' for k in ('country', 'area', 'action'))):
                    self.respond({'error': 'Invalid version or page filter.'}, 400)
                    return
                versions = ROOT / 'docs/operations/runs/2026-12-19-stage-hierarchy/body-versions.tsv'
                try:
                    self.respond(body_mentions(versions, args, int(page_number)))
                except FileNotFoundError:
                    self.respond({'error': 'The published bill text index is unavailable.'}, 404)
                except (ValueError, OSError, csv.Error):
                    self.respond({'error': 'The bill text index could not be read.'}, 503)
                return
            if path == '/api/stage-hierarchy/categories':
                cohort = args.get('cohort', 'fresh')
                stage = args.get('stage', 'intro_next')
                group = args.get('group', 'action')
                if cohort not in ('fresh', 'historical') or stage not in STAGE_TARGETS or group not in SCORE_GROUPS:
                    self.respond({'error': 'Unknown comparison cohort, target or category.'}, 400)
                    return
                scores = ROOT / 'docs/operations/runs/2026-12-19-stage-hierarchy/category-scores.tsv'
                try:
                    self.respond(category_scores(scores, cohort, stage, group))
                except FileNotFoundError:
                    self.respond({'error': 'The saved category scores are unavailable.'}, 404)
                except (ValueError, OSError, csv.Error):
                    self.respond({'error': 'The saved category scores could not be read.'}, 503)
                return
            if path == '/api/committee-recall':
                try:
                    self.respond(committee_recall_report())
                except FileNotFoundError:
                    self.respond({'error': 'The weekly recall study is unavailable in this checkout.'}, 404)
                except (ValueError, OSError):
                    self.respond({'error': 'The saved weekly recall results could not be read.'}, 503)
                return
            if path == '/api/bill-freeze':
                if args.get('dataset', 'official') != 'official' or 'cutoff' in args:
                    self.respond({'error': 'New bill status requires current official records.'}, 400)
                    return
                try:
                    self.respond(official_freeze_status())
                except (ValueError, OSError):
                    self.respond({'error': 'The official freeze ledger is unavailable.'}, 503)
                return
            if path in EXPANDED_REPORTS:
                try:
                    self.respond(expanded_report(path))
                except FileNotFoundError:
                    self.respond({'error': 'The expanded agenda report is unavailable in this checkout.'}, 404)
                except (ValueError, OSError):
                    self.respond({'error': 'The saved expanded agenda report could not be read.'}, 503)
                return
            if path == '/api/stage-agenda/weekly':
                summary = ROOT / 'docs/operations/runs/2026-12-19-stage-agenda/weekly-summary.json'
                try:
                    report = json.loads(summary.read_text(encoding='utf-8'))
                    groups = {'all', 'named', *(str(i) for i in range(8))}
                    if not isinstance(report, dict) or set(report) != {'117', '118', '119'}:
                        raise ValueError
                    for term in report.values():
                        if not isinstance(term, dict) or set(term) != groups:
                            raise ValueError
                        for row in term.values():
                            if (not isinstance(row, dict) or type(row.get('n')) is not int
                                    or type(row.get('events')) is not int or not 0 <= row['events'] <= row['n']
                                    or row['n'] and any(not isinstance(row.get(k), dict) for k in ('base', 'enhanced'))):
                                raise ValueError
                    self.respond(report)
                except FileNotFoundError:
                    self.respond({'error': 'The weekly agenda study is unavailable in this checkout.'}, 404)
                except (ValueError, OSError):
                    self.respond({'error': 'The saved weekly results could not be read.'}, 503)
                return
            if path in ('/api/stage-priority', '/api/stage-agenda'):
                study = 'agenda' if path == '/api/stage-agenda' else 'priority'
                summary = ROOT / f'docs/operations/runs/2026-12-19-stage-{study}/summary.json'
                long_ids, short_ids = (('fresh', 'returning', 'prior119', 'historical'), ('late', 'autumn'))
                if study == 'agenda':
                    long_ids = ('119', '118', '117')
                    short_ids = tuple(term + '-short' for term in long_ids)
                try:
                    report = json.loads(summary.read_text(encoding='utf-8'))
                    if (not isinstance(report, dict) or report.get('version') != f'stage-{study}-v1'
                            or report.get('mode') != 'retrospective' or report.get('release_eligible') is not False
                            or not isinstance(report.get('cohorts'), list)):
                        raise ValueError
                    seen = set()
                    for group in report['cohorts']:
                        if not isinstance(group, dict) or not isinstance(group.get('stages'), list):
                            raise ValueError
                        name = group.get('id')
                        if name in long_ids:
                            days, targets = 90, STAGE_TARGETS
                        elif name in short_ids:
                            days, targets = 14, ('short_intro', 'short_committee')
                        else:
                            raise ValueError
                        if name in seen or group.get('days') != days:
                            raise ValueError
                        seen.add(name)
                        used = set()
                        for stage in group['stages']:
                            if (not isinstance(stage, dict) or stage.get('id') not in targets
                                    or stage['id'] in used or not isinstance(stage.get('arms'), dict)
                                    or not isinstance(stage.get('contrasts'), dict)):
                                raise ValueError
                            used.add(stage['id'])
                    self.respond(report)
                except FileNotFoundError:
                    self.respond({'error': f'The {study} study is unavailable in this checkout.'}, 404)
                except (ValueError, OSError):
                    self.respond({'error': f'The saved {study} comparison could not be read.'}, 503)
                return
            if path == '/api/stage-hierarchy':
                summary = ROOT / 'docs/operations/runs/2026-12-19-stage-hierarchy/summary.json'
                try:
                    report = json.loads(summary.read_text(encoding='utf-8'))
                    if (not isinstance(report, dict) or report.get('version') != 'stage-hierarchy-v1'
                            or report.get('mode') != 'retrospective' or report.get('release_eligible') is not False
                            or not isinstance(report.get('cohorts'), list)):
                        raise ValueError
                    seen = set()
                    for cohort in report['cohorts']:
                        if (not isinstance(cohort, dict) or cohort.get('id') not in ('fresh', 'historical', 'unlisted')
                                or cohort['id'] in seen or not isinstance(cohort.get('stages'), list)):
                            raise ValueError
                        seen.add(cohort['id'])
                    self.respond(report)
                except FileNotFoundError:
                    self.respond({'error': 'The hierarchical comparison is unavailable in this checkout.'}, 404)
                except (ValueError, OSError):
                    self.respond({'error': 'The saved model comparison could not be read.'}, 503)
                return
            if path == '/api/stage-backtest':
                # This public research receipt is separate from local runs and forecasts.
                summary = ROOT / 'docs/operations/runs/2026-12-18-stage-backtest/summary.json'
                try:
                    report = json.loads(summary.read_text(encoding='utf-8'))
                    if (not isinstance(report, dict) or report.get('version') != 'stage-proxy-v1'
                            or report.get('mode') != 'retrospective' or not isinstance(report.get('stages'), list)):
                        raise ValueError
                    self.respond(report)
                except FileNotFoundError:
                    self.respond({'error': 'The saved stage backtest is unavailable in this checkout.'}, 404)
                except (ValueError, OSError):
                    self.respond({'error': 'The saved stage backtest could not be read.'}, 503)
                return
            store = Store()
            workspace.initialize(store)
            if path == '/api/intelligence/capabilities':
                self.respond(intelligence.capabilities(store))
            elif path == '/api/intelligence/reports':
                self.respond(intelligence.reports(store))
            elif path == '/api/intelligence/report':
                self.respond(intelligence.report(store,args['id']))
            elif path == '/api/firm/profiles':
                self.respond(firm_workspace.profiles(store))
            elif path == '/api/firm/dashboard':
                self.respond(firm_workspace.dashboard(store,args['profile_id']))
            elif path == '/api/firm/brief':
                self.respond(firm_workspace.get_brief(store,args['id']))
            elif path == '/api/priorities':
                self.respond(consumer.priorities(store))
            elif path == '/api/activity':
                self.respond(consumer.activity(store))
            elif path == '/api/prospective':
                from . import prospective
                self.respond(prospective.list_receipts(store,dataset,args.get('bill_id')))
            elif path == '/api/campaigns':
                self.respond(campaigns.list_campaigns(store))
            elif path == '/api/campaign':
                self.respond(campaigns.detail(store,args.get('id','')))
            elif path == '/api/discover':
                self.respond(consumer.browse(store,args))
            elif path == '/api/coverage':
                self.respond(coverage_pipeline.summary(store))
            elif path == '/api/coverage/plans':
                self.respond(coverage_pipeline.list_plans(store))
            elif path == '/api/learning':
                from . import learning_workspace
                self.respond(learning_workspace.summary(store,args.get('dataset','official')))
            elif path == '/api/learning/detail':
                from . import learning_workspace
                self.respond(learning_workspace.detail(store,args.get('id','')))
            elif path == '/api/autoresearch':
                self.respond(autoresearch.summary(store))
            elif path == '/api/sampling/inventories':
                self.respond(sampling.list_inventories(store))
            elif path == '/api/sampling/samples':
                self.respond(sampling.list_samples(store))
            elif path == '/api/sampling/sample':
                self.respond(sampling.get_sample(store,args.get('id','')))
            elif path == '/api/sampling/assisted-audit':
                self.respond(evidence_audit.get_audit(store,args.get('id','')))
            elif path == '/api/sampling/assisted-audit.csv':
                report=evidence_audit.get_audit(store,args.get('id',''))
                if report is None:
                    raise ValueError('No machine-assisted audit is saved for this sample.')
                data=evidence_audit.export_audit_csv(report).encode('utf-8-sig')
                self.send_response(200)
                self.send_header('Content-Type','text/csv; charset=utf-8')
                self.send_header('Content-Disposition','attachment; filename="machine-assisted-audit.csv"')
                self.send_header('Cache-Control','no-store')
                self.send_header('X-Content-Type-Options','nosniff')
                self.end_headers()
                self.wfile.write(data)
            elif path == '/api/sampling/jobs':
                self.respond(sampling.list_bulk_jobs(store))
            elif path == '/api/sampling/job':
                self.respond(sampling.get_bulk_job(store,args.get('id','')))
            elif path == '/api/sampling/audit.csv':
                data=sampling.export_audit_csv(store,args.get('id','')).encode('utf-8-sig')
                self.send_response(200)
                self.send_header('Content-Type','text/csv; charset=utf-8')
                self.send_header('Content-Disposition','attachment; filename="sample-audit.csv"')
                self.send_header('Cache-Control','no-store')
                self.send_header('X-Content-Type-Options','nosniff')
                self.end_headers()
                self.wfile.write(data)
            elif path == '/api/explore':
                self.respond(explore.collection_view(store,args.get('collection_id',''),args.get('cutoff'),int(args.get('window_days','90')),int(args['collection_version']) if args.get('collection_version') else None))
            elif path == '/api/collections':
                self.respond(collections.list_collections(store))
            elif path == '/api/collection':
                self.respond(collections.get_collection(store, args.get('id', '')))
            elif path in ('/api/collections/import', '/api/import-job'):
                self.respond(collections.get_import_job(store, args.get('id', '')))
            elif path == '/api/import-jobs':
                self.respond(collections.list_import_jobs(store))
            elif path == '/api/sessions':
                self.respond([product_tools.session_brief(r) for r in sessions.list_sessions(store)])
            elif path == '/api/session':
                self.respond(product_tools.session_brief(sessions.get_session(store, args.get('id', ''))))
            elif path == '/api/session/export':
                self.respond(sessions.export_bundle(store, args.get('id', '')))
            elif path in ('/api/monitoring', '/api/watching'):
                self.respond(monitoring.summary(store))
            elif path == '/api/rigor':
                self.respond({'readiness': rigor.readiness(store, dataset), 'protocols': rigor.list_protocols(store), 'documents': {key: rigor.read_document(key) for key in rigor.DOCUMENTS}})
            elif path == '/api/research-report':
                self.respond(rigor.get_report(store, args.get('id', '')))
            elif path == '/api/research-document':
                self.respond(rigor.read_document(args.get('document', 'plan'), args.get('section')))
            elif path == '/api/chats':
                self.respond(workspace.list_chats(store))
            elif path == '/api/chat':
                self.respond(workspace.get_chat(store, args.get('id', '')))
            elif path == '/api/settings':
                self.respond(workspace.settings())
            elif path == '/api/bill-detail':
                self.respond(bill_page.detail(store,dataset,args.get('bill_id',''),args.get('cutoff') and cutoff))
            elif path == '/api/sources':
                self.respond(workspace.source_list(store, dataset))
            elif path == '/api/experiments':
                self.respond(workspace.experiment_list(store))
            elif path == '/api/experiment':
                self.respond(workspace.get_experiment(store, args.get('id', '')))
            elif path == '/api/config':
                self.respond({'today': now()[:10], 'ai_configured': bool(os.environ.get('OPENROUTER_API_KEY')), 'ai_model': os.environ.get('OPENROUTER_MODEL', 'openai/gpt-4o-mini')})
            elif path == '/api/bills':
                congress = int(args.get('congress', 118 if dataset == 'demo' else 119))
                bills = [b for b in store.bills(dataset) if b['congress'] == congress]
                rows = []
                for bill in bills:
                    snap = snapshot(store, dataset, bill['bill_id'], cutoff)
                    f = forecast(store, dataset, bill['bill_id'], cutoff)
                    if f['status'] == 'available':
                        snap = locked_snapshot(store, f)
                    rows.append({'bill_id': bill['bill_id'], 'title': snap['bill']['title'] if snap else 'Metadata unavailable at cutoff',
                                 'topic': snap['bill'].get('topic') if snap else 'Unknown', 'type': bill['type'],
                                 'stage': snap['stage_name'] if snap else 'Unavailable',
                                 'probability': f.get('probability'), 'forecast_id': f.get('id'),
                                 'reason': f.get('reason'), 'introduced_at': bill['introduced_at']})
                self.respond({'bills': rows, 'cutoff': cutoff, 'watchlist': store.watched(dataset), 'coverage': coverage(store, dataset)})
            elif path == '/api/snapshot':
                bill_id = args.get('bill_id', '')
                snap = snapshot(store, dataset, bill_id, cutoff)
                f = forecast(store, dataset, bill_id, cutoff)
                if f['status'] == 'available':
                    snap = locked_snapshot(store, f)
                previous = [p for p in store.ledger(dataset) if p['bill_id'] == bill_id and p['cutoff'] < cutoff]
                previous.sort(key=lambda p: p['cutoff'])
                self.respond({'snapshot': snap, 'forecast': f, 'previous': previous[-1] if previous else None})
            elif path == '/api/outcome':
                bill_id = args.get('bill_id', '')
                saved = store.saved(dataset, bill_id, cutoff, 'structured-l2-v1')
                result = resolution(store, dataset, bill_id)
                self.respond({'resolution': result, 'brier': (saved['probability'] - result['value']) ** 2 if saved and result else None,
                              'note': 'Outcome revealed separately. Saved forecasts unchanged.'})
            elif path == '/api/research':
                self.respond(research(store, dataset))
            elif path == '/api/discover':
                self.respond(consumer.browse(store,args))
            elif path == '/api/coverage':
                self.respond(coverage(store, dataset))
            elif path == '/api/ledger':
                self.respond(store.ledger(dataset))
            else:
                self.respond({'error': 'Not found'}, 404)
        except (ValueError, KeyError) as error:
            self.respond({'error': str(error)}, 400)
        except Exception:
            self.respond({'error': 'The request could not be completed. Check server data and retry.'}, 500)
        finally:
            if store:
                store.close()

    def do_POST(self):
        store = None
        try:
            path, args, dataset, cutoff = self.context()
            if path in ('/api/committee-recall', '/api/bill-freeze'):
                self.respond({'error': 'This report is read-only.'}, 405)
                return
            if path in EXPANDED_REPORTS or path in (
                        '/api/stage-backtest', '/api/stage-categories', '/api/stage-hierarchy', '/api/stage-priority',
                        '/api/stage-agenda', '/api/stage-agenda/weekly',
                        '/api/stage-hierarchy/categories', '/api/stage-hierarchy/mentions'):
                self.respond({'error': 'This historical report is read-only.'}, 405)
                return
            origin = self.headers.get('Origin')
            if origin and origin != 'http://' + self.headers.get('Host', ''):
                self.respond({'error': 'Cross-origin writes are not allowed'}, 403)
                return
            if not self.headers.get('Content-Type', '').startswith('application/json'):
                raise ValueError('Expected application/json')
            size = int(self.headers.get('Content-Length', '0'))
            if size > (262144 if path.startswith('/api/sampling/') else 16384):
                raise ValueError('Request is too large')
            body = json.loads(self.rfile.read(size) or '{}')
            if not isinstance(body, dict):
                raise ValueError('Expected a JSON object')
            store = Store()
            workspace.initialize(store)
            if path == '/api/intelligence/analyze':
                self.respond(intelligence.analyze(store,body),201)
            elif path == '/api/intelligence/rank':
                self.respond(intelligence.rank(store,body),201)
            elif path == '/api/intelligence/scenario':
                self.respond(intelligence.scenario(store,body),201)
            elif path == '/api/firm/profiles':
                self.respond(firm_workspace.save_profile(store,body),201)
            elif path == '/api/firm/work-item':
                self.respond(firm_workspace.save_work_item(store,body))
            elif path == '/api/firm/positions':
                self.respond(firm_workspace.add_position(store,body),201)
            elif path == '/api/firm/brief':
                self.respond(firm_workspace.create_brief(store,body),201)
            elif path == '/api/priorities':
                self.respond(consumer.priorities(store,body))
            elif path == '/api/prospective/capture':
                from . import prospective
                self.respond(prospective.capture(store,body.get('dataset','official'),body['bill_id']),201)
            elif path == '/api/campaigns':
                self.respond(campaigns.create(store,body),201)
            elif path == '/api/campaign/update':
                self.respond(campaigns.update(store,body['id'],{k:v for k,v in body.items() if k!='id'}))
            elif path == '/api/coverage/plan':
                self.respond(coverage_pipeline.plan_import(store,body),201)
            elif path == '/api/coverage/update':
                action=body.get('action') or {'paused':'pause','active':'resume'}.get(body.get('status'))
                self.respond(coverage_pipeline.update_plan(store,body['id'],{'action':action}))
            elif path == '/api/learning/train':
                from . import learning_workspace
                self.respond(learning_workspace.train(store,body['id']))
            elif path == '/api/autoresearch/settings':
                self.respond(autoresearch.configure(store,body))
            elif path == '/api/sampling/inventory':
                self.respond(sampling.discover_inventory(store,body),201)
            elif path == '/api/sampling/samples':
                self.respond(sampling.create_sample(store,body),201)
            elif path == '/api/sampling/import':
                self.respond(sampling.start_bulk_job(store,body),202)
            elif path == '/api/sampling/retry':
                self.respond(sampling.retry_bulk_job(store,body['id']),202)
            elif path in ('/api/sampling/review','/api/sampling/audit'):
                self.respond(sampling.save_audit(store,body),201)
            elif path == '/api/sampling/propose':
                self.respond(product_tools.session_brief(sample_research.propose(store,body)),201)
            elif path in ('/api/collections', '/api/collections/save'):
                self.respond(collections.save_collection(store, body), 201)
            elif path == '/api/collections/import':
                self.respond(collections.start_import_job(store, body), 202)
            elif path == '/api/sessions/propose':
                self.respond(product_tools.session_brief(sessions.propose(store, body)), 201)
            elif path == '/api/sessions/execute':
                self.respond(product_tools.session_brief(sessions.execute(store, body['id'])))
            elif path == '/api/sessions/revise':
                self.respond(product_tools.session_brief(sessions.revise(store, body['id'], body['changes'])), 201)
            elif path == '/api/sessions/replicate':
                self.respond(product_tools.session_brief(sessions.replicate(store, body['id'])), 201)
            elif path == '/api/sessions/compare':
                self.respond(sessions.compare(store, body['left_id'], body['right_id']))
            elif path == '/api/sessions/reproduce':
                self.respond(sessions.reproduce_bundle(sessions.export_bundle(store, body['id'])))
            elif path in ('/api/monitoring/settings', '/api/watching/settings'):
                self.respond(monitoring.configure(store, body))
            elif path in ('/api/monitoring/refresh', '/api/watching/refresh'):
                self.respond(monitoring.refresh_watched(store))
            elif path == '/api/chats':
                self.respond(workspace.new_chat(store), 201)
            elif path == '/api/chat/send':
                self.respond(workspace.submit_message(store, body['chat_id'], body['message'], body.get('dataset', 'demo'), body['request_id'],body.get('research_context')), 202)
            elif path == '/api/settings':
                self.respond(workspace.save_settings(body))
            elif path == '/api/settings/test':
                self.respond(workspace.connection_test())
            elif path == '/api/experiments':
                self.respond(workspace.start_experiment(store, body), 202)
            elif path == '/api/experiments/rerun':
                previous = workspace.get_experiment(store, body['id'])
                if previous.get('kind') == 'macro_pilot':
                    from . import macro_pilot
                    reproduced = macro_pilot.run(offline=True)
                    if reproduced['reproducibility_hash'] != previous['reproducibility_hash']:
                        raise ValueError('Macro reproduction does not match the saved report')
                    self.respond(dict(previous, reproduced=True))
                else:
                    self.respond(workspace.start_experiment(store, previous['config'], previous['id']), 202)
            elif path == '/api/watchlist':
                if not store.bill(dataset, body['bill_id']):
                    raise ValueError('Unknown bill')
                store.watch(dataset, body['bill_id'], bool(body['enabled']))
                self.respond({'watchlist': store.watched(dataset)})
            elif path == '/api/extract':
                snap = snapshot(store, dataset, body['bill_id'], cutoff)
                if not snap:
                    raise ValueError('No evidence available at cutoff')
                self.respond(ai.extract(store, snap))
            elif path == '/api/import':
                result = ingest_bill(store, int(body['congress']), body['type'], int(body['number']), refresh=True)
                self.respond(result)
            else:
                self.respond({'error': 'Not found'}, 404)
        except (ValueError, KeyError, TypeError) as error:
            self.respond({'error': str(error)}, 400)
        except Exception:
            self.respond({'error': 'Source request failed. Retry the import; successful records are retained.'}, 502)
        finally:
            if store:
                store.close()


def serve(port=8765):
    from . import bill_freeze
    load_env()
    store = Store()
    seed(store)
    workspace.recover_interrupted(store)
    collections.recover_import_jobs(store)
    sampling.recover_bulk_jobs(store)
    sessions.initialize(store)
    monitoring.initialize(store)
    monitoring.recover_monitoring(store)
    autoresearch.recover(store)
    store.close()
    print(f'Legislative research workspace: http://127.0.0.1:{port}', flush=True)
    httpd = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    stop = monitoring.start_scheduler()
    research_stop = autoresearch.start_scheduler()
    freeze_stop = None
    try:
        freeze_stop = bill_freeze.start_scheduler()
        httpd.serve_forever()
    finally:
        stop.set()
        research_stop.set()
        if freeze_stop is not None:
            freeze_stop.set()
        httpd.server_close()
