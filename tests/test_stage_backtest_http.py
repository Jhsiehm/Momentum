"""Exercise the read-only report on a temporary loopback server without opening any store."""
from contextlib import ExitStack
from http.server import ThreadingHTTPServer
import csv
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import engine
from engine import server


class StageBacktestHTTPTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        (root / 'web').mkdir()
        for asset in ('index.html', 'stage-backtest.js', 'stage-priority.js', 'stage-agenda.js',
                      'stage-expanded.js', 'committee-recall.js'):
            (root / 'web' / asset).write_bytes((server.ROOT / 'web' / asset).read_bytes())
        self.path = root / 'docs/operations/runs/2026-12-18-stage-backtest/summary.json'
        self.path.parent.mkdir(parents=True)
        self.report = dict(version='stage-proxy-v1', mode='retrospective',
                           training=[115, 116], evaluation=[117, 118], stages=[])
        self.path.write_text(json.dumps(self.report))
        for name, replacement in [('ROOT', root), ('Store', self.fail_on_store)]:
            mock = patch.object(server, name, replacement)
            mock.start()
            self.addCleanup(mock.stop)
        self.opened_store = False
        http = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        thread = threading.Thread(target=http.serve_forever, args=(0.01,), daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(http.server_close)
        self.addCleanup(http.shutdown)
        self.url = 'http://127.0.0.1:' + str(http.server_port)
        self.route = self.url + '/api/stage-backtest'

    def fail_on_store(self):
        self.opened_store = True
        raise AssertionError('Report requests must bypass the database')

    def tearDown(self):
        self.assertFalse(self.opened_store)

    def test_fixed_public_summary_only(self):
        self.path.with_name('private.json').write_text('{"secret": true}')
        with urlopen(self.route + '?file=private.json&dataset=official', timeout=5) as response:
            self.assertEqual(response.headers.get_content_type(), 'application/json')
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertEqual(json.load(response), self.report)
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.url + '/docs/operations/runs/2026-12-18-stage-backtest/private.json', timeout=5)
        self.assertEqual(caught.exception.code, 404)

    def test_missing_and_invalid_receipts(self):
        self.path.unlink()
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.route, timeout=5)
        self.assertEqual(caught.exception.code, 404)
        for raw in ['{', 'null', json.dumps(dict(self.report, version='future')),
                    json.dumps(dict(self.report, mode='live')), json.dumps(dict(self.report, stages={}))]:
            with self.subTest(raw=raw):
                self.path.write_text(raw)
                with self.assertRaises(HTTPError) as caught:
                    urlopen(self.route, timeout=5)
                self.assertEqual(caught.exception.code, 503)
                self.assertNotIn(str(self.path), caught.exception.read().decode())

    def test_writes_rejected(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(Request(self.route, data=b'{}', headers={'Content-Type': 'application/json'}), timeout=5)
        self.assertEqual(caught.exception.code, 405)
        self.assertEqual(json.loads(self.path.read_text()), self.report)

    def test_hierarchy_report_is_fixed_and_read_only(self):
        address = self.url + '/api/stage-hierarchy'
        path = self.path.parent.parent / '2026-12-19-stage-hierarchy/summary.json'
        path.parent.mkdir()
        with self.assertRaises(HTTPError) as caught:
            urlopen(address, timeout=5)
        self.assertEqual(caught.exception.code, 404)
        cohorts = [dict(id=k, stages=[dict(n=0, events=0, hierarchy=None, current=None)])
                   for k in ('fresh', 'historical', 'unlisted')]
        report = dict(version='stage-hierarchy-v1', mode='retrospective', release_eligible=False,
                      cohorts=cohorts)
        path.write_text(json.dumps(report))
        with urlopen(address + '?file=../../private.json&dataset=demo', timeout=5) as response:
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertEqual(json.load(response), report)
        with self.assertRaises(HTTPError) as caught:
            urlopen(Request(address, data=b'{}'), timeout=5)
        self.assertEqual(caught.exception.code, 405)
        self.assertEqual(json.loads(path.read_text()), report)
        for change in [dict(version='future'), dict(mode='live'), dict(release_eligible=True),
                       dict(release_eligible=None), dict(cohorts={}), dict(cohorts=cohorts * 2),
                       dict(cohorts=[dict(id='unknown', stages=[])]), dict(cohorts=[dict(id='fresh')])]:
            with self.subTest(change=change):
                path.write_text(json.dumps(dict(report, **change)))
                with self.assertRaises(HTTPError) as caught:
                    urlopen(address, timeout=5)
                self.assertEqual(caught.exception.code, 503)
                self.assertNotIn(str(path), caught.exception.read().decode())

    def test_secondary_navigation_and_module_served(self):
        with urlopen(self.url + '/', timeout=5) as response:
            page = response.read().decode()
            tools = page.split('<details class="nav-advanced">')[1].split('</details>')[0]
            self.assertIn('data-page="stage-backtest"', tools)
            self.assertEqual(page.count('data-page="stage-backtest"'), 1)
        with urlopen(self.url + '/stage-backtest.js', timeout=5) as response:
            content = response.read().decode()
            self.assertIn('createStageBacktest', content)
            self.assertIn('stage-priority.js', content)
            self.assertIn('stage-agenda.js', content)
            self.assertIn('stage-expanded.js', content)
            self.assertIn('committee-recall.js', content)
        with urlopen(self.url + '/committee-recall.js', timeout=5) as response:
            self.assertIn('committeeRecall', response.read().decode())
        with urlopen(self.url + '/stage-expanded.js', timeout=5) as response:
            self.assertIn('expandedComparison', response.read().decode())
        with urlopen(self.url + '/stage-agenda.js', timeout=5) as response:
            self.assertIn('agendaComparison', response.read().decode())
        with urlopen(self.url + '/stage-priority.js', timeout=5) as response:
            self.assertIn('priorityComparison', response.read().decode())

    def test_committee_recall_is_an_isolated_public_study(self):
        path = self.path.parent.parent / '2026-12-19-committee-recall/summary.json'
        path.parent.mkdir()
        url = self.url + '/api/committee-recall'
        with self.assertRaises(HTTPError) as error:
            urlopen(url, timeout=5)
        self.assertEqual(error.exception.code, 404)
        decision = dict(alerts=0, tp=0, fp=0, fn=2, tn=8, precision=None, recall=0)
        rule = dict(expanded108=decision, pooled=decision, delta={})
        sample = dict(n=10, events=2, weeks=3, families=5, arms=dict(expanded108={}, pooled={}),
                      rules={k: rule for k in ('top20', 'top5', 'top10', 'top50', 'p50', 'p25', 'p10')})
        primary = dict(group='119_unscored', rule='top20', metric='recall')
        groups = {key: sample for key in ('119_unscored', '119', '118', '117')}
        report = dict(version='committee-recall-v1', primary=primary, groups=groups)
        path.write_text(json.dumps(report))
        path.with_name('private.json').write_text('{"secret":true}')
        with urlopen(url + '?dataset=demo&file=private.json', timeout=5) as response:
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertEqual(json.load(response), report)
        with self.assertRaises(HTTPError) as error:
            urlopen(Request(url, data=b'{}'), timeout=5)
        self.assertEqual(error.exception.code, 405)
        self.assertEqual(json.loads(path.read_text()), report)
        invalid = dict(rule, pooled=dict(decision, alerts=2))
        bad_sample = dict(sample, rules=dict(sample['rules'], top20=invalid))
        for change in (dict(version='other'), dict(mode='live'), dict(release_eligible=True),
                       dict(primary=dict(primary, rule='top5')), dict(groups={}),
                       dict(groups=dict(groups, other=sample)), dict(groups=dict(groups, **{'117': None})),
                       dict(groups=dict(groups, **{'118': dict(sample, rules={})})),
                       dict(groups=dict(groups, **{'119': bad_sample}))):
            path.write_text(json.dumps(dict(report, **change)))
            with self.subTest(change=change), self.assertRaises(HTTPError) as error:
                urlopen(url, timeout=5)
            self.assertEqual(error.exception.code, 503)
            self.assertNotIn(str(path), error.exception.read().decode())

    def test_official_freeze_reads_current_status_without_store_or_write(self):
        url = self.url + '/api/bill-freeze'
        row = dict(id='hr7-119', issued_at='2026-12-19T01:00:00Z', intro='2026-12-18',
                   classification='prospective', reason=None, private='omit',
                   probabilities=dict(committee_7=0, advance_90=.3, passage_90=None, private='omit'))
        state = dict(version='bill-freeze-v1', release_eligible=False, enabled=True,
                     activated_at='2026-12-17T01:00:00Z', interval_hours=4, last_scan='2026-12-19T01:00:00Z',
                     last_error=None, integrity='verified', baseline=100, discovered=1, frozen=1, prospective=1,
                     pending=0, blocked=0, catchup=0, recent=[row], private='omit')
        service = Mock()
        service.status.return_value = state
        with patch.object(engine, 'bill_freeze', service, create=True):
            for request, code in [(url + '?dataset=demo', 400), (url + '?cutoff=2020-01-01', 400),
                                  (Request(url, data=b'{}'), 405)]:
                with self.subTest(status=code), self.assertRaises(HTTPError) as error:
                    urlopen(request, timeout=5)
                self.assertEqual(error.exception.code, code)
            service.status.assert_not_called()
            with urlopen(url + '?dataset=official&file=private.json', timeout=5) as response:
                self.assertEqual(response.headers['Cache-Control'], 'no-store')
                data = json.load(response)
                self.assertEqual(data['recent'][0]['probabilities'],
                                 dict(committee_7=0, advance_90=.3, passage_90=None))
                self.assertNotIn('private', json.dumps(data))
            service.status.assert_called_once_with()
            blocked = dict(row, classification='blocked', reason='No open targets')
            service.status.return_value = dict(state, discovered=25, blocked=24, recent=[blocked]*25)
            with urlopen(url, timeout=5) as response:
                data = json.load(response)
                self.assertEqual((len(data['recent']), data['discovered']), (20, 25))
                self.assertEqual(set(data['recent'][0]['probabilities'].values()), {None})
            for integrity in ('failed', 'uninitialized'):
                service.status.return_value = dict(state, integrity=integrity)
                with urlopen(url, timeout=5) as response:
                    self.assertEqual(json.load(response)['recent'], [])
            for change in (dict(version='bad'), dict(release_eligible=True), dict(pending=-1),
                           dict(discovered=3), dict(catchup=1),
                           dict(integrity='bad'), dict(recent=[dict(row, id='bad')]),
                           dict(recent=[dict(row, probabilities=dict(passage_90=2))])):
                service.status.return_value = dict(state, **change)
                with self.subTest(change=change), self.assertRaises(HTTPError) as error:
                    urlopen(url, timeout=5)
                self.assertEqual(error.exception.code, 503)
            self.assertTrue(all(c[0] == 'status' for c in service.mock_calls))

    def test_opening_status_cannot_activate_an_uninitialized_ledger(self):
        from engine import bill_freeze
        db = server.ROOT / 'unused/ledger.sqlite'
        with patch.object(bill_freeze, 'DB', db), patch.object(bill_freeze, 'operate') as operate:
            with urlopen(self.url + '/api/bill-freeze?dataset=official', timeout=5) as response:
                self.assertEqual(json.load(response), bill_freeze.blank())
            operate.assert_not_called()
            self.assertFalse(db.parent.exists())

    def test_scheduler_is_tied_to_the_server_lifecycle(self):
        with ExitStack() as patches:
            freeze = Mock()
            patches.enter_context(patch.object(engine, 'bill_freeze', freeze, create=True))
            for name in ('load_env', 'Store', 'seed', 'workspace.recover_interrupted',
                         'collections.recover_import_jobs', 'sampling.recover_bulk_jobs', 'sessions.initialize',
                         'monitoring.initialize', 'monitoring.recover_monitoring', 'autoresearch.recover',
                         'monitoring.start_scheduler', 'autoresearch.start_scheduler'):
                patches.enter_context(patch('engine.server.' + name))
            patches.enter_context(patch('builtins.print'))
            http = patches.enter_context(patch.object(server, 'ThreadingHTTPServer')).return_value
            http.serve_forever.side_effect = KeyboardInterrupt
            with self.assertRaises(KeyboardInterrupt):
                server.serve()
            freeze.start_scheduler.assert_called_once_with()
            freeze.start_scheduler.return_value.set.assert_called_once_with()
            freeze.status.assert_not_called()
            http.server_close.assert_called_once_with()

    def test_expanded_fixed_routes_and_schema(self):
        base = self.path.parent.parent / '2026-12-19-expanded-agenda'
        base.mkdir()
        (base / 'private.json').write_text('{"secret":true}')
        stage = dict(id='intro_next', days=90, n=15, events=2, arms={}, contrasts={})
        group = dict(id='119_unscored', stages=[stage, dict(stage, id='short_committee', days=14)])
        stage_report = dict(version='expanded-agenda-v2', mode='retrospective', release_eligible=False,
                            cohorts=[group, dict(group, id='114')])
        groups = ('all', 'named', 'old_named', 'new_named', 'no_notice', *map(str, range(8)))
        weekly = {k: {g: dict(n=7, events=4, arms={}, pairs={}) for g in groups}
                  for k in ('117', '118', '119', '119_unscored')}
        panel = dict(panel='hsif00', name='Energy and Commerce', chamber='House', introduced=5,
                     work_bills=4, hearings=3, markups=2, meetings=3, named_bills=5, old_named_bills=2)
        coverage = dict(version='expanded-agenda-v2', panels=[panel])
        for suffix, filename, report, bad in [
                ('', 'summary.json', stage_report, [
                    dict(stage_report, mode='live'), dict(stage_report, release_eligible=True),
                    dict(stage_report, version='new'), dict(stage_report, cohorts=[group, group]),
                    dict(stage_report, cohorts=[dict(group, stages=[stage, stage])]),
                    dict(stage_report, cohorts=[dict(group, stages=[dict(stage, days=14)])]),
                    dict(stage_report, cohorts=[dict(group, id='new')]),
                    dict(stage_report, cohorts=[dict(group, stages=[dict(stage, events=16)])])]),
                ('/weekly', 'weekly-summary.json', weekly, [
                    dict(weekly, extra={}), dict(weekly, **{'117': {}}),
                    dict(weekly, **{'117': dict(weekly['117'], all=dict(n=1, events=2))})]),
                ('/committees', 'committee-coverage.json', coverage, [
                    dict(coverage, panels=[panel, panel]), dict(coverage, panels=[dict(panel, meetings=-1)]),
                    dict(coverage, panels=[dict(panel, chamber='unknown')]), dict(coverage, version='other')])]:
            url = self.url + '/api/stage-expanded' + suffix
            path = base / filename
            for request, status in [(url, 404), (Request(url, data=b'{}'), 405)]:
                with self.subTest(suffix=suffix, status=status), self.assertRaises(HTTPError) as error:
                    urlopen(request, timeout=5)
                self.assertEqual(error.exception.code, status)
            path.write_text(json.dumps(report))
            with urlopen(url + '?file=private.json&dataset=official', timeout=5) as response:
                self.assertEqual(response.headers['Cache-Control'], 'no-store')
                self.assertEqual(json.load(response), report)
            for wrong in [None, [], *bad]:
                path.write_text(json.dumps(wrong))
                with self.subTest(suffix=suffix, wrong=wrong), self.assertRaises(HTTPError) as error:
                    urlopen(url, timeout=5)
                self.assertEqual(error.exception.code, 503)
                self.assertNotIn(str(path), error.exception.read().decode())

    def test_expanded_strict_is_optional_and_guarded(self):
        base = self.path.parent.parent / '2026-12-19-expanded-agenda'
        base.mkdir()
        url = self.url + '/api/stage-expanded'
        stage = dict(id='intro', days=90, n=1, events=0, arms={}, contrasts={})
        group = dict(id='119_unscored', bills=1, cases=1, stages=[stage])
        strict = dict(group, id='119_strict')
        summary = dict(version='expanded-agenda-v2', mode='retrospective', release_eligible=False,
                       cohorts=[group])
        source, extra = base / 'summary.json', base / 'strict.json'
        source.write_text(json.dumps(summary))
        with urlopen(url, timeout=5) as res:
            self.assertEqual(json.load(res), summary)
        extra.write_text(json.dumps(strict))
        with urlopen(url + '?extra=other.json', timeout=5) as res:
            self.assertEqual(json.load(res), dict(summary, cohorts=[group, strict]))
        self.assertEqual(json.loads(source.read_text()), summary)
        for wrong in [None, dict(strict, id='119'), dict(strict, private='unrelated'),
                      dict(strict, cases=-1), dict(strict, stages=[stage, stage]), dict(strict, stages=None),
                      dict(strict, stages=[dict(stage, days=14)])]:
            extra.write_text(json.dumps(wrong))
            with self.subTest(wrong=wrong), self.assertRaises(HTTPError) as error:
                urlopen(url, timeout=5)
            self.assertEqual(error.exception.code, 503)
        extra.unlink()
        with urlopen(url, timeout=5) as res:
            self.assertEqual(json.load(res), summary)

    def test_priority_report_is_read_only_and_checks_cohort_windows(self):
        url = self.url + '/api/stage-priority'
        path = self.path.parent.parent / '2026-12-19-stage-priority/summary.json'
        path.parent.mkdir()
        for request, status in [(url, 404), (Request(url, data=b'{}'), 405)]:
            with self.subTest(status=status), self.assertRaises(HTTPError) as error:
                urlopen(request, timeout=5)
            self.assertEqual(error.exception.code, status)
        stage = dict(id='intro_next', n=0, events=0, arms={'current': None}, contrasts={})
        fresh = dict(id='fresh', days=90, stages=[stage])
        late = dict(id='late', days=14, stages=[dict(stage, id='short_intro')])
        report = dict(version='stage-priority-v1', mode='retrospective',
                      release_eligible=False, cohorts=[fresh, late])
        path.write_text(json.dumps(report))
        path.with_name('private.json').write_text('{"secret": true}')
        with urlopen(url + '?file=private.json&dataset=official', timeout=5) as response:
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertEqual(json.load(response), report)
        for change in [dict(version='unexpected'), dict(mode='live'), dict(release_eligible=True),
                       dict(cohorts=None), dict(cohorts=[fresh, fresh]), dict(cohorts=[dict(late, days=90)]),
                       dict(cohorts=[dict(fresh, stages=[stage, stage])]),
                       dict(cohorts=[dict(late, stages=[stage])]), dict(cohorts=[dict(late, id='unlisted')]),
                       dict(cohorts=[dict(fresh, stages=[dict(stage, arms=[])])])]:
            path.write_text(json.dumps(dict(report, **change)))
            with self.subTest(change=change), self.assertRaises(HTTPError) as error:
                urlopen(url, timeout=5)
            self.assertEqual(error.exception.code, 503)
            self.assertNotIn(str(path), error.exception.read().decode())

    def test_agenda_study_checks_modes_terms_and_windows(self):
        url = self.url + '/api/stage-agenda'
        path = self.path.parent.parent / '2026-12-19-stage-agenda/summary.json'
        path.parent.mkdir()
        for request, status in [(url, 404), (Request(url, data=b'{}'), 405)]:
            with self.assertRaises(HTTPError) as error:
                urlopen(request, timeout=5)
            self.assertEqual(error.exception.code, status)
        stage = dict(id='intro_next', n=0, events=0, arms={'current': None}, contrasts={})
        long = dict(id='119', days=90, stages=[stage])
        short = dict(id='117-short', days=14, stages=[dict(stage, id='short_intro')])
        report = dict(version='stage-agenda-v1', mode='retrospective',
                      release_eligible=False, cohorts=[long, short])
        path.write_text(json.dumps(report))
        path.with_name('private.json').write_text('{"secret": true}')
        with urlopen(url + '?file=private.json', timeout=5) as response:
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertEqual(json.load(response), report)
        for change in (dict(version='stage-priority-v1'), dict(mode='live'), dict(release_eligible=True),
                       dict(cohorts=[long, long]), dict(cohorts=[dict(long, id='fresh')]),
                       dict(cohorts=[dict(short, days=90)]), dict(cohorts=[dict(short, stages=[stage])])):
            path.write_text(json.dumps(dict(report, **change)))
            with self.assertRaises(HTTPError) as error:
                urlopen(url, timeout=5)
            self.assertEqual(error.exception.code, 503)
            self.assertNotIn(str(path), error.exception.read().decode())

    def test_weekly_study_is_separate_and_read_only(self):
        url = self.url + '/api/stage-agenda/weekly'
        path = self.path.parent.parent / '2026-12-19-stage-agenda/weekly-summary.json'
        path.parent.mkdir()
        for request, status in [(url, 404), (Request(url, data=b'{}'), 405)]:
            with self.assertRaises(HTTPError) as error:
                urlopen(request, timeout=5)
            self.assertEqual(error.exception.code, status)
        row = dict(n=1, events=0, base={}, enhanced={})
        group = {k: row for k in ('all', 'named', *map(str, range(8)))}
        report = {k: dict(group, named=dict(n=0, events=0)) for k in ('117', '118', '119')}
        path.write_text(json.dumps(report))
        with urlopen(url + '?file=summary.json', timeout=5) as response:
            self.assertEqual(response.headers['Cache-Control'], 'no-store')
            self.assertEqual(json.load(response), report)
        for bad in ({}, {'117': group}, dict(report, **{'119': dict(group, all=dict(n=1, events=2))}),
                    dict(report, **{'117': dict(group, extra={})})):
            path.write_text(json.dumps(bad))
            with self.assertRaises(HTTPError) as error:
                urlopen(url, timeout=5)
            self.assertEqual(error.exception.code, 503)

    def test_hierarchy_category_scores_are_filtered_and_read_only(self):
        route = self.url + '/api/stage-hierarchy/categories'
        path = self.path.parent.parent / '2026-12-19-stage-hierarchy/category-scores.tsv'
        path.parent.mkdir()
        for url, code in [(route, 404), (Request(route, data=b'{}'), 405),
                          (route + '?cohort=unlisted', 400), (route + '?stage=final', 400),
                          (route + '?group=../../secret', 400)]:
            with self.subTest(code=code), self.assertRaises(HTTPError) as error:
                urlopen(url, timeout=5)
            self.assertEqual(error.exception.code, code)
        path.write_text('cohort\tstage\tgroup\n')
        with self.assertRaises(HTTPError) as error:
            urlopen(route, timeout=5)
        self.assertEqual(error.exception.code, 503)
        with path.open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=['extra', *server.SCORE_FIELDS], delimiter='\t')
            writer.writeheader()
            for cohort, stage, group in [('fresh', 'intro_next', 'action'), ('fresh', 'day30', 'action'),
                                         ('historical', 'day30', 'country_action')]:
                writer.writerow(dict(extra='private', cohort=cohort, stage=stage, group=group,
                                     level='China / Trade / Export bans', n='0', specific_brier='NA'))
        for query in ('', '?cohort=historical&stage=day30&group=country_action'):
            with urlopen(route + query, timeout=5) as response:
                data = json.load(response)
            self.assertEqual(len(data['rows']), 1)
            self.assertEqual(data['rows'][0]['specific_brier'], 'NA')
            self.assertNotIn('extra', data['rows'][0])
            self.assertEqual(data['group'], 'country_action' if query else 'action')
        with urlopen(route + '?group=region', timeout=5) as response:
            self.assertEqual(json.load(response)['rows'], [])

    def test_body_tags_must_share_one_version_and_session(self):
        route = self.url + '/api/stage-hierarchy/mentions'
        path = self.path.parent.parent / '2026-12-19-stage-hierarchy/body-versions.tsv'
        path.parent.mkdir()
        for url, code in [(route, 404), (Request(route, data=b'{}'), 405),
                          (route + '?page=0', 400), (route + '?country=-', 400),
                          (route + '?introduced=2', 400)]:
            with self.subTest(code=code), self.assertRaises(HTTPError) as error:
                urlopen(url, timeout=5)
            self.assertEqual(error.exception.code, code)
        path.write_text('missing fields\n')
        with self.assertRaises(HTTPError) as error:
            urlopen(route, timeout=5)
        self.assertEqual(error.exception.code, 503)
        with path.open('w', newline='') as stream:
            tab = csv.writer(stream, delimiter='\t')
            tab.writerow('id version session characters countries areas actions xml_sha256'.split())
            tab.writerows([
                ['hr1-118', 'rh', 1, 12, 'China', '-', '-', 'opaque'],
                ['hr1-118', 'rh', 2, 16, '-', 'Arctic', 'Ban', 'opaque'],
                ['hr1-118', 'ih', 1, 19, 'Ukraine', 'Arctic', 'Ban', 'opaque'],
                ['s1-119', 'is', 1, 90, 'China | Taiwan', 'Arctic', 'Ban | Aid', 'opaque'],
                ['s1-119', 'es', 1, 95, 'China', 'Arctic', 'Ban', 'opaque'],
                ['s2-119', 'es', 2, 97, 'China', 'Arctic', 'Ban', 'opaque'],
                ['s3-119', 'is', 2, 0, 'China', 'Arctic', 'Ban', 'opaque']])
            for n in range(10, 22):
                tab.writerow([f'hr{n}-115', 'ih', 1, 1, 'Taiwan', '-', '-', 'opaque'])

        def get(query=''):
            with urlopen(route + '?' + query, timeout=5) as response:
                return json.load(response)

        self.assertEqual(get()['options']['country'], ['China', 'Taiwan', 'Ukraine'])
        self.assertEqual(get('country=Chin')['total'], 0)
        query = 'country=China&area=Arctic&action=Ban'
        data = get(query)
        self.assertEqual((data['total'], data['versions']), (2, 3))
        self.assertEqual([r['id'] for r in data['rows']], ['s1-119', 's2-119'])
        self.assertNotIn('opaque', str(data))
        self.assertEqual(get(query + '&introduced=1')['rows'],
                         [dict(id='s1-119', versions=[dict(version='is', session=1)])])
        self.assertEqual(get('area=Arctic&introduced=1')['total'], 2)
        self.assertEqual(len(get('country=Taiwan')['rows']), 10)
        self.assertEqual(len(get('country=Taiwan&page=2')['rows']), 3)

    def test_category_filter_is_read_only_and_rejects_bad_files(self):
        url = self.url + '/api/stage-categories'
        path = self.path.parent.parent / '2026-12-18-policy-atlas/rates.tsv'
        path.parent.mkdir()
        for address, status in [(url + '?dimension=../../secret', 400), (url, 404),
                                (Request(url, data=b'{}'), 405)]:
            with self.assertRaises(HTTPError) as caught:
                urlopen(address, timeout=5)
            self.assertEqual(caught.exception.code, status)
        path.write_text("malformed\n")
        with self.assertRaises(HTTPError) as caught:
            urlopen(url, timeout=5)
        self.assertEqual(caught.exception.code, 503)
        fields = ['dimension', 'parent', 'category', 'rankable', 'n', 'families']
        fields.extend(f'{event}_{suffix}' for event in ('movement', 'origin', 'both', 'law')
                      for suffix in ('events', 'rate', 'low', 'high', 'gap'))
        path.write_text('\t'.join(fields) + '\n' + ''.join(
            '\t'.join([d, '', d + ' result'] + ['1'] * (len(fields)-3)) + '\n'
            for d in ('policy', 'topic')))
        for d in ('policy', 'topic'):
            with urlopen(url + '?dimension=' + d, timeout=5) as response:
                result = json.load(response)
                self.assertEqual(result['dimension'], d)
                self.assertEqual([r['category'] for r in result['rows']], [d + ' result'])
