import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from datetime import timedelta

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import ops
spec = importlib.util.spec_from_file_location('fallback', SCRIPTS / 'fallback.py')
fallback = importlib.util.module_from_spec(spec)
sys.modules['fallback'] = fallback
spec.loader.exec_module(fallback)


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {'NEXIS_OPS_STATE_ROOT': self.tmp.name})
        self.env.start()
        self.due = ops.parse_due('2026-11-16T00:00:00+08:00')
        self.input = Path(self.tmp.name) / 'input.json'
        self.input.write_text(json.dumps({'sources': [{'id': 'record-1', 'revision': 1}], 'read_at': '2026-11-16', 'scope': 'freeze'}))

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def result(self, status='SUCCESS'):
        return {'period': ops.period('nexus', self.due), 'status': status,
                'summary': '本地虚拟验证', 'postconditions': {'all_tasks_frozen': True, 'equity_verified': True},
                'evidence': [{'source_id': 'fake-record', 'verification': 'fake read back'}], 'blockers': [], 'retryable': False}

    def claim(self):
        return ops.claim('nexus', self.due, 'codex', self.input)

    def test_midnight_maps_to_previous_week(self):
        self.assertEqual(ops.period('nexus', self.due), '2026-11-09~2026-11-15')
        self.assertEqual(ops.period('nexis-10', self.due), '2026-11-16~2026-11-22')

    def test_cross_year_week(self):
        self.assertEqual(ops.period('nexus', ops.parse_due('2027-01-04T00:00:00+08:00')), '2026-12-28~2027-01-03')

    def test_timezone_required(self):
        with self.assertRaises(ValueError): ops.parse_due('2026-11-16T00:00:00')

    def test_status_does_not_create_files(self):
        self.assertEqual(ops.status('nexus', self.due)['status'], 'UNVERIFIED')
        self.assertEqual(list(Path(self.tmp.name).iterdir()), [self.input])

    def test_two_executors_cannot_claim(self):
        first = self.claim()
        self.assertEqual(first['status'], 'CLAIMED')
        self.assertEqual(ops.claim('nexus', self.due, 'cc', self.input)['status'], 'LOCKED')

    def test_expired_claim_requires_review(self):
        first = self.claim()
        self.assertEqual(ops.claim('nexus', self.due, 'cc', self.input, now=ops.datetime.now(ops.TZ)+timedelta(hours=3))['reason'], 'stale_claim_requires_review')
        self.assertFalse(ops.check('nexus', self.due, first['token'], now=ops.datetime.now(ops.TZ)+timedelta(hours=3)))

    def test_wrong_token_cannot_finish(self):
        self.claim()
        with self.assertRaises(ValueError): ops.finish('nexus', self.due, 'wrong', self.result())

    def test_no_false_success_with_five_of_seven_frozen(self):
        r = self.result(); r['postconditions']['all_tasks_frozen'] = False
        with self.assertRaises(ValueError): ops.validate_result(r, 'nexus', r['period'])

    def test_no_success_with_string_false(self):
        r = self.result(); r['postconditions']['equity_verified'] = 'false'
        with self.assertRaises(ValueError): ops.validate_result(r, 'nexus', r['period'])

    def test_success_requires_readback(self):
        r = self.result(); r['evidence'] = []
        with self.assertRaises(ValueError): ops.validate_result(r, 'nexus', r['period'])

    def test_identical_success_is_idempotent(self):
        c = self.claim(); ops.finish('nexus', self.due, c['token'], self.result())
        self.assertEqual(self.claim()['status'], 'ALREADY_VERIFIED')

    def test_fresh_timestamp_does_not_bypass_blocker(self):
        c = self.claim(); r = self.result('BLOCKED')
        r['blockers'] = [{'owner': 'Owner', 'next_action': '核验证据', 'check_at': '待负责人确认'}]
        ops.finish('nexus', self.due, c['token'], r)
        data = json.loads(self.input.read_text()); data['read_at'] = '2026-11-20'; self.input.write_text(json.dumps(data))
        self.assertEqual(self.claim()['reason'], 'fresh_evidence_required')
        data['sources'][0]['revision'] = 2; self.input.write_text(json.dumps(data))
        self.assertEqual(self.claim()['status'], 'CLAIMED')

    def test_blocker_needs_owner_action_and_recheck(self):
        r = self.result('PARTIAL')
        with self.assertRaises(ValueError): ops.validate_result(r, 'nexus', r['period'])

    def test_permission_error_not_retryable(self):
        r = self.result('FAILED'); r['retryable'] = True; r['error_class'] = 'permission'
        with self.assertRaises(ValueError): ops.validate_result(r, 'nexus', r['period'])

    def test_corrupt_receipt_does_not_reset_idempotency(self):
        p=ops.path_for('nexus', self.due); p.parent.mkdir(parents=True); p.write_text('{broken')
        with self.assertRaises(ValueError): self.claim()

    def test_due_receipt_wrong_period_is_rejected(self):
        r = self.result(); r['period'] = '2026-11-16~2026-11-22'
        with self.assertRaises(ValueError): ops.validate_result(r, 'nexus', ops.period('nexus', self.due))

    def test_fallback_same_business_period(self):
        auto = fallback.Automation('nexus', 'freeze', '', 'FREQ=WEEKLY;BYDAY=MO;BYHOUR=0;BYMINUTE=0', 'ACTIVE', Path(self.tmp.name), self.input)
        self.assertEqual(fallback.period_key(auto, self.due), 'v2:nexus:week:2026-11-09')

    def test_native_session_completion_is_not_business_success(self):
        auto = fallback.Automation('nexus', 'freeze', '', '', 'ACTIVE', Path(self.tmp.name), self.input)
        with patch.object(fallback, 'evaluate_trigger', return_value=('codex_success', None)), patch.object(fallback, 'invoke_claude') as invoke:
            result = fallback.run_group(auto, 'nexus:week:2026-11-09', [self.due], self.due, {'runs': {}}, True)
        self.assertEqual(result['reason'], 'business_receipt_missing')
        invoke.assert_not_called()

    def test_no_takeover_of_unconfirmed_running_executor(self):
        auto = fallback.Automation('nexus', 'freeze', '', '', 'ACTIVE', Path(self.tmp.name), self.input)
        with patch.object(fallback, 'evaluate_trigger', return_value=('codex_running_unconfirmed', None)), patch.object(fallback, 'invoke_claude') as invoke:
            result = fallback.run_group(auto, 'key', [self.due], self.due, {'runs': {}}, True)
        self.assertEqual(result['action'], 'wait'); invoke.assert_not_called()

    def test_stale_release_requires_actual_review(self):
        c = self.claim()
        with self.assertRaises(ValueError): ops.release('nexus', self.due, c['token'], {})
        self.assertEqual(self.claim()['status'], 'LOCKED')

    def test_release_preserves_history(self):
        c = self.claim()
        proof = {'executor_stopped': True, 'remote_state_verified': True,
                 'authorization_source': 'fake-user-approval-for-test',
                 'evidence': [{'source_id': 'fake-readback', 'verification': 'test'}]}
        self.assertEqual(ops.release('nexus', self.due, c['token'], proof)['status'], 'RELEASED')
        self.assertEqual(ops.status('nexus', self.due)['status'], 'BLOCKED')
        self.assertTrue(ops.read(ops.path_for('nexus', self.due))['history'])

    def test_transient_attempt_limit(self):
        for attempt in range(3):
            c = self.claim(); self.assertEqual(c['status'], 'CLAIMED')
            r = self.result('FAILED'); r.update(retryable=True, error_class='network')
            ops.finish('nexus', self.due, c['token'], r)
            p=ops.path_for('nexus', self.due); data=ops.read(p)
            data['finished_at']=(ops.datetime.now(ops.TZ)-timedelta(hours=1)).isoformat(); ops.write(p,data)
        self.assertEqual(self.claim()['reason'], 'not_retryable_or_exhausted')

if __name__ == '__main__': unittest.main()
