#!/usr/bin/env python3
import unittest
import json
from unittest.mock import patch
from types import SimpleNamespace
import check_build_gate
from check_build_gate import gate_state, green_candidates, publisher_only_compare, resolve

SHA = 'abcd'


def run(status='completed', conclusion='success', **kw):
    return {'id': 1, 'created_at': '2026-01-01', 'head_sha': SHA, 'event': 'push',
            'head_branch': 'main', 'status': status, 'conclusion': conclusion, **kw}


class BuildGateTests(unittest.TestCase):
    def test_success(self):
        self.assertEqual(gate_state({'workflow_runs': [run()]}, SHA), 'success')

    def test_missing_wrong_sha_and_wrong_branch_wait(self):
        for data in ([], [{**run(), 'head_sha': 'other'}], [{**run(), 'head_branch': 'arena/x'}]):
            self.assertEqual(gate_state({'workflow_runs': data}, SHA), 'waiting')

    def test_failure_and_cancel_are_blocked(self):
        for result in ('failure', 'cancelled', 'timed_out', 'skipped', None):
            self.assertEqual(gate_state({'workflow_runs': [run(conclusion=result)]}, SHA), 'failure')

    def test_pending_newer_run_must_not_use_old_success(self):
        newer = {**run(), 'id': 2, 'status': 'in_progress', 'conclusion': None}
        self.assertEqual(gate_state({'workflow_runs': [run(), newer]}, SHA), 'waiting')

    def test_malformed_is_error(self):
        with self.assertRaises(ValueError):
            gate_state({}, SHA)


class GateExitTests(unittest.TestCase):
    def test_uncertain_and_failed_responses_immediately_fail_closed(self):
        cases = [
            SimpleNamespace(returncode=1, stdout=''),
            SimpleNamespace(returncode=0, stdout='not json'),
            SimpleNamespace(returncode=0, stdout=json.dumps({'workflow_runs': []})),
            SimpleNamespace(returncode=0, stdout=json.dumps({'workflow_runs': [run(status='queued', conclusion=None)]})),
            SimpleNamespace(returncode=0, stdout=json.dumps({'workflow_runs': [run(conclusion='cancelled')]})),
        ]
        for response in cases:
            with self.subTest(response=response), patch.dict('os.environ', {'GATE_SHA': SHA, 'GATE_REPOSITORY': 'a/b'}), \
                    patch.object(check_build_gate.subprocess, 'run', return_value=response) as call:
                self.assertEqual(check_build_gate.main(), 1)
                call.assert_called_once()

    def test_exact_commit_success_allows(self):
        response = SimpleNamespace(returncode=0, stdout=json.dumps({'workflow_runs': [run()]}))
        with patch.dict('os.environ', {'GATE_SHA': SHA, 'GATE_REPOSITORY': 'a/b'}), \
                patch.object(check_build_gate.subprocess, 'run', return_value=response):
            self.assertEqual(check_build_gate.main(), 0)

    def test_query_does_not_use_the_broken_server_filters(self):
        """۲ Dec 2026: فیلتر head_sha نقطهٔ پایانی، run سبزِ همان sha را نشان نمی‌داد."""
        response = SimpleNamespace(returncode=0, stdout=json.dumps({'workflow_runs': [run()]}))
        with patch.dict('os.environ', {'GATE_SHA': SHA, 'GATE_REPOSITORY': 'a/b'}), \
                patch.object(check_build_gate.subprocess, 'run', return_value=response) as call:
            self.assertEqual(check_build_gate.main(), 0)
            endpoint = call.call_args.args[0][-1]
            self.assertNotIn('head_sha', endpoint)
            self.assertIn('build-gates.yml/runs', endpoint)


ANCESTOR = 'beef'


def run_for(sha, **kw):
    base = {'id': 1, 'created_at': '2026-01-02', 'head_sha': sha, 'event': 'push',
            'head_branch': 'main', 'status': 'completed', 'conclusion': 'success'}
    base.update(kw)
    return base


def compare(files, status='ahead'):
    return {'status': status, 'files': [{'filename': f} for f in files]}


class AncestorExceptionTests(unittest.TestCase):
    """BUG-20261208-04: کمیت خودکار نتیجه با GITHUB_TOKEN، گردش‌کار push را فعال نمی‌کند."""

    RUNS = {'workflow_runs': [run_for(ANCESTOR)]}

    def test_results_only_gap_is_allowed(self):
        gap = compare(['tools/wp-agent/results/20261208-w25-batch-b-tidy.json'])
        self.assertEqual(resolve(SHA, 'a/b', self.RUNS, compare=lambda *a: gap, log=lambda *_: None), 'success')

    def test_content_change_in_gap_blocks(self):
        for name in ('tools/wp-agent/replace_src/data/bonab.json', '.github/workflows/build-gates.yml',
                     '.memory/wiki/hot.md', 'docs/live-site/wave-plan-w25-plus.md'):
            gap = compare(['tools/wp-agent/results/x.json', name])
            with self.subTest(name=name):
                self.assertEqual(resolve(SHA, 'a/b', self.RUNS, compare=lambda *a: gap, log=lambda *_: None),
                                 'waiting')

    def test_behind_and_missing_file_list_block(self):
        self.assertEqual(resolve(SHA, 'a/b', self.RUNS, compare=lambda *a: compare([], status='behind'),
                                 log=lambda *_: None), 'waiting')
        self.assertEqual(resolve(SHA, 'a/b', self.RUNS, compare=lambda *a: {'status': 'ahead'},
                                 log=lambda *_: None), 'waiting')

    def test_identical_with_no_files_is_allowed(self):
        self.assertEqual(resolve(SHA, 'a/b', self.RUNS, compare=lambda *a: {'status': 'identical', 'files': []},
                                 log=lambda *_: None), 'success')

    def test_failing_head_run_still_blocks_even_with_green_ancestor(self):
        runs = {'workflow_runs': [run_for(SHA, conclusion='failure'), run_for(ANCESTOR)]}
        gap = compare(['tools/wp-agent/results/x.json'])
        self.assertEqual(resolve(SHA, 'a/b', runs, compare=lambda *a: gap, log=lambda *_: None), 'failure')

    def test_pending_head_run_blocks(self):
        runs = {'workflow_runs': [run_for(SHA, status='in_progress', conclusion=None), run_for(ANCESTOR)]}
        gap = compare(['tools/wp-agent/results/x.json'])
        self.assertEqual(resolve(SHA, 'a/b', runs, compare=lambda *a: gap, log=lambda *_: None), 'waiting')

    def test_exact_success_needs_no_compare(self):
        calls = []
        self.assertEqual(resolve(SHA, 'a/b', {'workflow_runs': [run_for(SHA)]},
                                 compare=lambda *a: calls.append(a) or {}, log=lambda *_: None), 'success')
        self.assertEqual(calls, [])

    def test_green_candidates_are_deduped_newest_first(self):
        runs = {'workflow_runs': [
            run_for('old', id=1, created_at='2026-01-01'),
            run_for('new', id=3, created_at='2026-01-03'),
            run_for('new', id=2, created_at='2026-01-02'),
        ]}
        self.assertEqual(green_candidates(runs)[:2], ['new', 'old'])

    def test_publisher_only_compare_ignores_non_dict(self):
        self.assertFalse(publisher_only_compare(None))
        self.assertFalse(publisher_only_compare({'status': 'ahead', 'files': [{}]}))

if __name__ == '__main__':
    unittest.main()
