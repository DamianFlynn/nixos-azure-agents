#!/usr/bin/env python3
"""Synthetic offline IMDS failures: no real identity, token or cloud endpoint."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest import mock
import urllib.error

spec = importlib.util.spec_from_file_location('prerequisites', Path(__file__).resolve().parents[1] / 'runtime/ama-prerequisites.py')
prerequisites = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prerequisites)


class PrerequisiteTests(unittest.TestCase):
    def test_real_request_contract_and_no_token_output(self):
        token = 'synthetic-not-a-credential'
        opener = mock.Mock()
        opener.open.return_value = io.BytesIO(json.dumps({'access_token': token}).encode())
        output = io.StringIO()
        selector = '00000000-0000-0000-0000-000000000001'
        with mock.patch.object(prerequisites.urllib.request, 'build_opener', return_value=opener), contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            self.assertIsNone(prerequisites.check(selector))
        request = opener.open.call_args.args[0]
        self.assertIn('client_id=' + selector, request.full_url)
        self.assertIn('resource=https%3A%2F%2Fmonitor.azure.com%2F', request.full_url)
        self.assertEqual(request.get_header('Metadata'), 'true')
        self.assertEqual(opener.open.call_args.kwargs['timeout'], 5)
        self.assertNotIn(token, output.getvalue())

    def test_http_failure_does_not_log_body(self):
        opener = mock.Mock()
        opener.open.side_effect = urllib.error.HTTPError('http://offline.invalid', 400, 'bad', {}, io.BytesIO(b'synthetic-private-response'))
        with mock.patch.object(prerequisites.urllib.request, 'build_opener', return_value=opener):
            error = prerequisites.check(None)
        self.assertIn('HTTP 400', error)
        self.assertNotIn('synthetic-private-response', error)

    def test_invalid_or_empty_responses_fail_closed(self):
        for body in [b'not-json', b'[]', b'null', b'{}', b'{"access_token":""}']:
            with self.subTest(body=body):
                opener = mock.Mock()
                opener.open.return_value = io.BytesIO(body)
                with mock.patch.object(prerequisites.urllib.request, 'build_opener', return_value=opener):
                    self.assertIsNotNone(prerequisites.check(None))

    def test_unreachable_imds(self):
        opener = mock.Mock()
        opener.open.side_effect = urllib.error.URLError('synthetic-network-error')
        with mock.patch.object(prerequisites.urllib.request, 'build_opener', return_value=opener):
            self.assertIn('IMDS unavailable', prerequisites.check(None))


if __name__ == '__main__':
    unittest.main()
