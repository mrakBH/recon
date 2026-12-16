import contextlib
import io
import json
import ssl
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent / 'skills/recon/scripts'))
import recon
from lib import github, http, rank


class Test(unittest.TestCase):
    def test_limit_with_partial_failure(self):
        def fail(*_):
            raise http.SourceError("HTTP 429")
        def ok(*_):
            return [dict(title=x, score=s) for x,s in [('one', -30), ('two', 10)]]
        buf = io.StringIO()
        with patch.dict(recon.SOURCES, dict(github=ok, reddit=fail)), contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(recon.main(['test','--sources','reddit,github','--limit','1','--json']), 0)
            report = json.loads(buf.getvalue())
            self.assertEqual(report['errors'], {'reddit':'HTTP 429'})
            self.assertEqual([x['title'] for x in report['items']], ['two'])
            self.assertEqual(recon.main(['test','--sources','reddit','--json']), 1)

    def test_no_retry_after_tls_error(self):
        with patch.object(http.urllib.request, 'build_opener') as opener:
            opener.return_value.open.side_effect = ssl.SSLCertVerificationError()
            with self.assertRaises(http.SourceError):
                http.get_json('https://api.github.com/')
            self.assertEqual(opener.return_value.open.call_count, 1)
        with self.assertRaises(http.SourceError):
            http.DirectOnly().redirect_request()
        with self.assertRaises(http.SourceError):
            http.get_json('https://example.org/',headers={'Authorization':'test'})

    def test_public_repos_only(self):
        hit = dict(pushed_at='2025-01-01T10:00:00Z', open_issues_count=70)
        with patch.object(github, 'get_json',return_value={'items':[hit,dict(hit, private=True),{}]}):
            got = github.fetch('web', 1)
        self.assertEqual([r['comments'] for r in got], [0])

    def test_negative_scores_and_long_titles(self):
        items = [dict(title='x'*70+t,score=-5) for t in 'aba']
        self.assertEqual([i['engagement'] for i in rank.rank(dict(source=items))], [0,0])

    def test_no_accidental_fanout(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            recon.parse_args(['test','--sources','unknown'])
