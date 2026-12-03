import copy
import gzip
import importlib.util
import json
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]

def load(name, file):
    spec = importlib.util.spec_from_file_location(name, ROOT / file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

release = load('release_tools_test', 'tools/release.py')
updater = load('updater_test', 'tools/propose-update.py')


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.meta = release.load_metadata()
        self.ama = self.meta['agents']['azure-monitor-agent']
        self.mde = self.meta['agents']['mdatp']

    def test_exact_native_versions_and_leading_zeroes(self):
        self.assertEqual(release.tag_for('azure-monitor-agent', self.ama), 'azure-monitor-agent-1.46.1-1628-r1')
        self.assertEqual(release.tag_for('mdatp', self.mde), 'mdatp-101.26101.0000-r1')
        release.validate(self.meta, 'refs/tags/azure-monitor-agent-1.46.1-1628-r1')
        release.validate(self.meta, 'refs/tags/mdatp-101.26101.0000-r1')

    def test_numeric_tag_sort(self):
        self.assertLess(release.tag_key('azure-monitor-agent-1.46.9-9-r9'), release.tag_key('azure-monitor-agent-1.46.10-1-r1'))
        self.assertLess(release.tag_key('mdatp-101.26101.0000-r9'), release.tag_key('mdatp-101.26101.0000-r10'))

    def test_wrong_version_revision_agent_or_unsafe_tag_fails(self):
        for ref in ['refs/tags/azure-monitor-agent-1.46.1-r1', 'refs/tags/mdatp-101.26101.0-r1',
                    'refs/tags/mdatp-101.26101.0000-r2', 'refs/tags/x', 'refs/tags/mdatp-1.2.3-r0']:
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                release.validate(self.meta, ref)

    def test_metadata_recipe_disagreement_fails(self):
        self.ama['archiveSha256'] = '0' * 64
        with self.assertRaises(ValueError):
            release.validate(self.meta, '')

    def test_revision_bump_required_after_published_runtime_change(self):
        tag = release.tag_for('azure-monitor-agent', self.ama)
        with patch.object(release.subprocess, 'check_output', side_effect=[(tag+'\n').encode(), b'runtime/generate-collectors.py\n']), self.assertRaises(ValueError):
            release.validate(self.meta, '')

    def test_revision_type_and_publication_gate_are_strict(self):
        for value in [True, '1', 0, -1, 1.5]:
            self.ama['packagingRevision'] = value
            with self.assertRaises(ValueError):
                release.tag_for('azure-monitor-agent', self.ama)
        self.meta['publicationEnabled'] = 'false'
        with self.assertRaises(ValueError):
            release.validate(self.meta, '')

    def test_existing_tags_never_reused_and_revision_sequence(self):
        tag = release.tag_for('mdatp', self.mde)
        release.check_revision(self.meta, tag, [])
        with self.assertRaises(ValueError):
            release.check_revision(self.meta, tag, [tag])
        with self.assertRaises(ValueError):
            release.check_revision(self.meta, tag.replace('-r1', '-r3'), [tag])
        release.check_revision(self.meta, tag.replace('-r1', '-r2'), [tag])

    def test_missing_changelog_refused(self):
        with self.assertRaises(ValueError):
            release.changelog_section('mdatp-1.2.3-r1')

    def fake_fetch(self, url, limit=None):
        if url.endswith('manifest.xml'):
            data = (ROOT / 'tests/fixtures/publisher-manifest.xml').read_bytes()
            return data.replace(b'umsadq312s0p3txd0tmp', b'umsavzn01x3b4bwsnkzb')
        text = f"Package: mdatp\nVersion: {self.mde['upstreamVersion']}\nArchitecture: amd64\nSHA256: {self.mde['archiveSha256']}\nFilename: pool/main/m/mdatp/{self.mde['packageIdentifier']}\n\n"
        return gzip.compress(text.encode())

    def fake_hash(self, url):
        return self.ama['archiveSha256'] if url.endswith('.zip') else self.mde['archiveSha256']

    def test_every_agent_verified_from_two_listed_sources(self):
        result = release.verify_payloads(self.meta, self.fake_fetch, self.fake_hash)
        self.assertEqual(set(result), set(release.AGENTS))
        self.assertTrue(all(len(x) == 2 for x in result.values()))

    def test_archive_mismatch_fails(self):
        with self.assertRaises(ValueError):
            release.verify_payloads(self.meta, self.fake_fetch, lambda _: '0' * 64)

    def test_manifest_disagreement_fails(self):
        count = [0]
        def fetch(url, limit=None):
            value = self.fake_fetch(url, limit)
            count[0] += 1
            return value + (b' ' if count[0] == 1 else b'')
        with self.assertRaises(ValueError):
            release.verify_payloads(self.meta, fetch, self.fake_hash)

    def test_duplicate_mde_distribution_feed_fails(self):
        self.meta['mdatpIndexes'][1] = self.meta['mdatpIndexes'][0]
        with self.assertRaises(ValueError):
            release.verify_payloads(self.meta, self.fake_fetch, self.fake_hash)

    def test_mde_index_path_traversal_refused(self):
        payload = gzip.compress(b'Package: mdatp\nVersion: 1.2.3\nArchitecture: amd64\nSHA256: ' + b'0' * 64 + b'\nFilename: ../../outside.deb\n\n')
        with self.assertRaises(ValueError):
            release.mdatp_records(self.meta['mdatpIndexes'][0], lambda *args: payload)

    def test_notes_and_manifest_include_all_required_facts(self):
        m = release.build_manifest(self.meta, 'azure-monitor-agent', 'a' * 40,
            {'url': 'https://example.test/ci', 'completedAt': '2026-12-03', 'conclusion': 'success'},
            release.verify_payloads(self.meta, self.fake_fetch, self.fake_hash), now='2026-12-03')
        m['dryRun'] = True
        notes = release.render_notes(m)
        for text in ['DRY RUN', '1.46.1-1628', 'extension 1.46.1', '101.26101.0000',
                     'computed by this project', 'eBPF', 'nixpkgs', 'Upgrade notes',
                     'github:DamianFlynn/nixos-azure-agents/azure-monitor-agent-1.46.1-1628-r1']:
            self.assertIn(text, notes)
        self.assertEqual(len(json.loads(json.dumps(m))['agents']), 2)
        self.assertFalse(m['publicationEnabled'])

    def test_repository_identity_api_has_no_invalid_trailing_slash(self):
        with patch.object(release.subprocess, 'check_output', return_value=b'{"id":1482179458}') as run:
            self.assertEqual(release.api('')['id'], release.REPO_ID)
            run.assert_called_once_with(['gh', 'api', 'repos/DamianFlynn/nixos-azure-agents'])

    def test_latest_exact_main_ci_must_pass_all_jobs(self):
        run = dict(id=2, head_sha='a'*40, event='push', head_branch='main', status='completed',
                   conclusion='success', html_url='https://example.test/ci', updated_at='2026-12-03')
        def request(path):
            if path.startswith('actions/workflows/'):
                return {'workflow_runs': [run]}
            return {'jobs': [dict(name=x, conclusion='success') for x in ['source', 'check', 'consumer']]}
        self.assertEqual(release.ci_evidence('a'*40, request)['runId'], 2)
        run['conclusion'] = 'failure'
        with self.assertRaises(ValueError):
            release.ci_evidence('a'*40, request)
        run['conclusion'] = 'success'
        run['head_sha'] = 'b'*40
        with self.assertRaises(ValueError):
            release.ci_evidence('a'*40, request)

    def test_live_preflight_refuses_local_or_fork_execution(self):
        class Args:
            agent = 'mdatp'
        for env in [{}, {'GITHUB_ACTIONS': 'true', 'GITHUB_REPOSITORY': 'someone/fork', 'GITHUB_REF': 'refs/heads/main'}]:
            with patch.dict('os.environ', env, clear=True), self.assertRaises(ValueError):
                release.prepare(Args())

    def test_first_real_publication_is_disabled_before_any_network_call(self):
        class Args:
            agent = 'mdatp'
            expected_version = '101.26101.0000'
            dry_run = False
        env = {'GITHUB_ACTIONS': 'true', 'GITHUB_REPOSITORY': release.REPO, 'GITHUB_REF': 'refs/heads/main'}
        with patch.dict('os.environ', env), patch.object(release, 'api', side_effect=AssertionError('network forbidden')):
            with self.assertRaisesRegex(ValueError, 'First real release requires'):
                release.prepare(Args())

    def test_new_upstream_proposal_resets_revision_and_runtime_evidence(self):
        source = (ROOT / 'pkgs/mdatp.nix').read_text()
        m, text, entry = updater.propose(self.meta, 'mdatp', '101.26102.0000',
            self.mde['archiveUrl'].replace('101.26101.0000', '101.26102.0000'), 'a'*64, source)
        item = m['agents']['mdatp']
        self.assertEqual(item['packagingRevision'], 1)
        self.assertIn('Not runtime tested', item['testedStatus'])
        self.assertTrue(item['limitations'][0].startswith('Prior-tuple limitations, not retested'))
        self.assertEqual(item['priorRuntimeEvidence']['upstreamVersion'], '101.26101.0000')
        self.assertIn('101.26102.0000', text)
        self.assertIn('mdatp-101.26102.0000-r1', entry)
        self.assertIn('a'*64, text)

    def test_same_native_version_new_extension_increments_revision(self):
        source = (ROOT / 'pkgs/azure-monitor-agent.nix').read_text()
        m, text, entry = updater.propose(self.meta, 'azure-monitor-agent', self.ama['upstreamVersion'],
            self.ama['archiveUrl'].replace('1.46.1.zip', '1.46.2.zip'), 'a'*64, source,
            '1.46.2', self.ama['packageIdentifier'], 'b'*64,
            published_tags=[release.tag_for('azure-monitor-agent', self.ama)])
        self.assertEqual(m['agents']['azure-monitor-agent']['packagingRevision'], 2)
        self.assertIn('azure-monitor-agent-1.46.1-1628-r2', entry)
        self.assertIn('b'*64, text)

    def test_unpublished_packaging_proposal_keeps_first_candidate_revision(self):
        source = (ROOT / 'pkgs/azure-monitor-agent.nix').read_text()
        m, _, _ = updater.propose(self.meta, 'azure-monitor-agent', self.ama['upstreamVersion'],
            self.ama['archiveUrl'].replace('1.46.1.zip', '1.46.2.zip'), 'a'*64, source,
            '1.46.2', self.ama['packageIdentifier'], 'b'*64, published_tags=[])
        self.assertEqual(m['agents']['azure-monitor-agent']['packagingRevision'], 1)

    def test_recipe_format_change_fails_closed(self):
        with self.assertRaises(ValueError):
            updater.replace_once('x x', 'x', 'y')


if __name__ == '__main__':
    unittest.main()
