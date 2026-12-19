"""Exercise the read-only report on a temporary loopback server without opening any store."""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from engine import server


class StageBacktestHTTPTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        (root / 'web').mkdir()
        for asset in ('index.html', 'stage-backtest.js'):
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

    def test_secondary_navigation_and_module_served(self):
        with urlopen(self.url + '/', timeout=5) as response:
            page = response.read().decode()
            tools = page.split('<details class="nav-advanced">')[1].split('</details>')[0]
            self.assertIn('data-page="stage-backtest"', tools)
            self.assertEqual(page.count('data-page="stage-backtest"'), 1)
        with urlopen(self.url + '/stage-backtest.js', timeout=5) as response:
            self.assertIn('createStageBacktest', response.read().decode())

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
