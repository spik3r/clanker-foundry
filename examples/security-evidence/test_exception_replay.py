import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from exception_replay import evaluate, snapshot_digest

SCOPE = ['FIX-01', 'npm', 'fixture-codec', '1.2.3', 'sample-service', 'training']
NOW = '2026-11-30T11:00:00Z'
EXPIRES = '2026-11-30T11:30:00Z'
DECISION = dict(reference='EX-01', state='approved', scope=SCOPE, approver='reviewer-fixture',
                control='control-v2', policy='exceptions/v1', approvedAt='2026-11-30T10:00:00Z',
                expiresAt=EXPIRES, fallback='fallback-v1')
EXPECTED = dict(asOf=NOW, policy='exceptions/v1', reviewRevision='review-002',
                controlMaxAgeSeconds=1800,
                protectedReviews=[dict(DECISION, authorityState='approved', revision='review-002')],
                observedControl=dict(scope=SCOPE, control='control-v2', state='verified', observedAt=NOW))
CANDIDATE = dict(snapshot=dict(scope=SCOPE, state='reconciled', unresolvedAliases=[]), decisions=[DECISION])
EXPECTED['snapshotSha256'] = snapshot_digest(CANDIDATE['snapshot'])


class ExceptionReplay(unittest.TestCase):
    def test_literal_controls(self):
        changes = [
            ('approval', 'asOf', EXPIRES, 'outside_approval_window'),
            ('candidate', 'snapshot', dict(CANDIDATE['snapshot'], state='partial'), 'evidence_incomplete'),
            ('candidate', 'snapshot', dict(CANDIDATE['snapshot'], unresolvedAliases=['FIX-02']), 'advisory_ambiguous'),
            ('candidate', 'decisions', [dict(DECISION, scope=SCOPE[:-1]+['other'])], 'no_exact_decision'),
            ('candidate', 'decisions', [DECISION,dict(DECISION,state='revoked')], 'conflicting_decisions'),
            ('candidate', 'decisions', [dict(DECISION,state='requested')], 'decision_not_approved'),
            ('candidate', 'decisions', [dict(DECISION,expiresAt='2026-11-30T12:00:00Z')], 'review_unmatched'),
            ('approval', 'protectedReviews', [], 'authority_missing'),
            ('approval', 'protectedReviews', [dict(EXPECTED['protectedReviews'][0],authorityState='revoked')], 'authority_not_current'),
            ('approval', 'protectedReviews', EXPECTED['protectedReviews']+[dict(EXPECTED['protectedReviews'][0],authorityState='revoked')], 'conflicting_authority'),
            ('approval', 'observedControl', None, 'control_missing'),
            ('approval', 'observedControl', dict(EXPECTED['observedControl'],observedAt='2026-11-30T10:29:59Z'), 'control_not_fresh'),
            ('approval', 'observedControl', dict(EXPECTED['observedControl'],state='revoked'), 'required_control_not_verified'),
        ]
        self.assertEqual(evaluate(EXPECTED, CANDIDATE)['reason'], 'approved_exception_active')
        for side, key, replacement, reason in changes:
            with self.subTest(side=side,key=key,reason=reason):
                expected,candidate=copy.deepcopy(EXPECTED),copy.deepcopy(CANDIDATE)
                (candidate if side == 'candidate' else expected)[key] = replacement
                expected['snapshotSha256'] = snapshot_digest(candidate['snapshot'])
                self.assertEqual(evaluate(expected,candidate), dict(
                    exceptionApplied=False,reason=reason,findingScope=SCOPE,findingState='unresolved'))

    def test_snapshot_tamper(self):
        candidate = copy.deepcopy(CANDIDATE)
        candidate['snapshot']['scope'] = [*SCOPE[:-1], 'unreviewed-scope']
        result = evaluate(EXPECTED, candidate)
        self.assertEqual(result, {'exceptionApplied': False, 'reason': 'snapshot_mismatch',
                                  'findingState': 'unresolved'})

    def test_public_cli(self):
        with tempfile.TemporaryDirectory() as root:
            paths = [Path(root) / file for file in ('expected','candidate')]
            for path,data in zip(paths, (EXPECTED,CANDIDATE)):
                path.write_text(json.dumps(data), encoding='utf-8')
            cmd = [sys.executable,'-B',str(Path(__file__).with_name('exception_replay.py')),*paths]
            applied = subprocess.run(cmd,capture_output=True,check=False)
            self.assertEqual(applied.returncode,0)
            self.assertEqual(json.loads(applied.stdout),dict(exceptionApplied=True,
                reason='approved_exception_active',findingScope=SCOPE,findingState='unresolved'))
            paths[1].write_text('{"snapshot":{},"snapshot":{}}',encoding='utf-8')
            refused = subprocess.run(cmd,capture_output=True,check=False)
            self.assertEqual(refused.returncode,2)
            self.assertEqual(json.loads(refused.stdout)['reason'],'malformed_input')
