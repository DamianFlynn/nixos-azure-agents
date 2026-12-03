"""Pure tests only: recorded public fixture and fake streams, no downloads."""
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('discovery', ROOT / 'tools/discover-upstream.py')
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)
FIXTURE = (ROOT / 'tests/fixtures/publisher-manifest.xml').read_bytes()
SEEDS = json.loads((ROOT / 'tools/ama-publisher-manifests.json').read_text())


class Discovery(unittest.TestCase):
    def discover(self, data=FIXTURE, hash_url=lambda uri: 'a' * 64):
        return d.discover_ama(SEEDS, lambda uri: data, hash_url, now='synthetic-time')

    def test_only_latest_listed_version_and_explicit_mirrors(self):
        calls = []
        result = self.discover(hash_url=lambda uri: calls.append(uri) or 'a' * 64)
        self.assertEqual(result['version'], '1.46.1')
        self.assertEqual(calls, d.parse_manifest(FIXTURE)['1.46.1'])
        self.assertTrue(all('1.47.0' not in uri for uri in calls))
        self.assertEqual(result['manifestUrls'], SEEDS)
        self.assertEqual(result['discoveredAt'], 'synthetic-time')
        self.assertIn('not publisher-authenticated', result['archiveHashProvenance'])

    def test_internal_unlisted_newer_archive_is_never_fetched(self):
        # The recorded fixture includes complete InternalPlugins/1.47.0 URIs.
        # A parser widened to .//Plugin would select that newer internal build.
        self.assertIn(b'<Version>1.47.0</Version>', FIXTURE)
        self.assertNotIn('1.47.0', d.parse_manifest(FIXTURE))
        calls = []
        self.assertEqual(self.discover(hash_url=lambda uri: calls.append(uri) or 'a' * 64)['version'], '1.46.1')
        self.assertFalse(any('1.47.0' in uri for uri in calls))

    def test_new_publicly_listed_version_is_discovered(self):
        updated = FIXTURE.replace(b'1.46.1', b'1.46.2')
        calls = []
        result = self.discover(updated, hash_url=lambda uri: calls.append(uri) or 'b' * 64)
        self.assertEqual(result['version'], '1.46.2')
        self.assertEqual(calls, d.parse_manifest(updated)['1.46.2'])
        self.assertTrue(all('1.46.2.zip' in uri for uri in calls))

    def test_numeric_version_order(self):
        self.assertGreater(d.version_key('1.46.1'), d.version_key('1.9.9'))

    def test_manifest_mirror_disagreement_stops_before_archive(self):
        calls = []
        with self.assertRaisesRegex(ValueError, 'manifest mirrors disagree'):
            d.discover_ama(SEEDS, lambda uri: FIXTURE + (b' ' if uri == SEEDS[1] else b''),
                           lambda uri: calls.append(uri))
        self.assertEqual(calls, [])

    def test_manifest_unavailable_fails_closed(self):
        def unavailable(uri):
            raise OSError('synthetic unavailable')
        with self.assertRaises(OSError):
            d.discover_ama(SEEDS, unavailable)

    def test_archive_mirror_disagreement(self):
        hashes = iter(['a' * 64, 'b' * 64])
        with self.assertRaisesRegex(ValueError, 'archive mirrors disagree'):
            self.discover(hash_url=lambda uri: next(hashes))

    def test_archive_unavailable_fails_closed(self):
        def unavailable(uri):
            raise OSError('synthetic unavailable')
        with self.assertRaises(OSError):
            self.discover(hash_url=unavailable)

    def test_credential_query_fragment_and_foreign_uri_rejected(self):
        for uri in [SEEDS[0] + '?sig=synthetic', SEEDS[0] + '#fragment',
                    SEEDS[0].replace('https://', 'https://user@'),
                    SEEDS[0].replace('https://', 'http://'),
                    SEEDS[0].replace('blob.core.windows.net', 'example.com')]:
            with self.subTest(uri=uri), self.assertRaises(ValueError):
                d.validate_publisher_uri(uri, 'manifest.xml')

    def test_duplicate_and_empty_manifest_rejected(self):
        duplicate = FIXTURE.replace(b'<Version>1.46.0</Version>', b'<Version>1.46.1</Version>')
        for data in [duplicate, b'<PluginVersionManifest><Plugins /></PluginVersionManifest>']:
            with self.assertRaises(ValueError):
                d.parse_manifest(data)

    def test_dtd_and_entity_rejected(self):
        with self.assertRaisesRegex(ValueError, 'DTD/entities'):
            d.parse_manifest(b'<!DOCTYPE test [<!ENTITY x "a">]>' + FIXTURE)

    def test_archive_hash_is_stream_computed_without_files(self):
        with patch.object(d, 'open_anonymous', return_value=io.BytesIO(b'synthetic archive')):
            self.assertEqual(d.hash_archive('unused-in-test'), d.hashlib.sha256(b'synthetic archive').hexdigest())
        with patch.object(d, 'open_anonymous', return_value=io.BytesIO(b'')):
            with self.assertRaisesRegex(ValueError, 'Empty'):
                d.hash_archive('unused-in-test')

    def test_no_timestamp_only_pr(self):
        with tempfile.TemporaryDirectory() as temp:
            target = Path(temp) / 'observed.json'
            old = {'ama': self.discover(), 'mdatpRepositoryVersion': 'synthetic'}
            d.write_observation(target, old)
            before = target.read_bytes()
            new = {'ama': self.discover(), 'mdatpRepositoryVersion': 'synthetic'}
            new['ama']['discoveredAt'] = 'later'
            d.write_observation(target, new)
            self.assertEqual(before, target.read_bytes())
            new['ama']['version'] = '1.46.2'
            new['ama']['discoveredAt'] = 'later'
            d.write_observation(target, new)
            self.assertEqual(json.loads(target.read_text())['ama']['discoveredAt'], 'later')


if __name__ == '__main__':
    unittest.main()
