"""Replay one fictional finding and its independently supplied approval context."""
import json
import re
import sys
from datetime import timedelta

from replay import array, digest, obj, parse, read_bounded, utc

TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9._:@/-]{0,127}')
PACKAGE = re.compile(r'(?:@[a-z0-9._-]+/)?[a-z0-9][a-z0-9._-]{0,127}')
HASH = re.compile(r'[0-9a-f]{64}')
VERSION = re.compile(r'[0-9]+\.[0-9]+\.[0-9]+(?:[-+][A-Za-z0-9.+-]+)?')
POLICY = 'exceptions/v1'
DECISION = ('reference', 'state', 'scope', 'approver', 'control', 'policy',
            'approvedAt', 'expiresAt', 'fallback')


def exact(value, keys):
    if set(obj(value)) != set(keys):
        raise ValueError('unexpected record fields')
    return value


def token(value):
    if not isinstance(value, str) or not TOKEN.fullmatch(value) or '..' in value:
        raise ValueError('invalid token')
    return value


def scope(value):
    if len(array(value)) != 6:
        raise ValueError('invalid finding scope')
    advisory, ecosystem, name, version, service, environment = value
    for identifier in (advisory, ecosystem, version, service, environment):
        token(identifier)
    # npm is the sole fixture ecosystem which can qualify, but well-shaped wrong
    # ecosystem observations still produce a scoped refusal, not a family match.
    if not VERSION.fullmatch(version) or not isinstance(name, str) or not PACKAGE.fullmatch(name) or '..' in name:
        raise ValueError('expected one exact version')
    return advisory, ecosystem, name, version, service, environment


def check_decision(value, protected=False):
    exact(value, (*DECISION, 'revision', 'authorityState') if protected else DECISION)
    scope(value['scope'])
    start, expires = utc(value['approvedAt']), utc(value['expiresAt'])
    if start >= expires:
        raise ValueError('invalid approval window')
    for field in ('reference', 'state', 'approver', 'control', 'policy', 'fallback'):
        token(value[field])
    if protected:
        token(value['revision'])
        token(value['authorityState'])
    return value


def snapshot_digest(snapshot):
    return digest(json.dumps(snapshot, sort_keys=True, separators=(',', ':')).encode())


def evaluate(expected, candidate):
    exact(expected, ('asOf', 'policy', 'reviewRevision', 'controlMaxAgeSeconds',
                     'protectedReviews', 'observedControl', 'snapshotSha256'))
    exact(candidate, ('snapshot', 'decisions'))
    now = utc(expected['asOf'])
    token(expected['reviewRevision'])
    age_cap = expected['controlMaxAgeSeconds']
    if expected['policy'] != POLICY or type(age_cap) is not int or not 0 < age_cap <= 3600:
        raise ValueError('unsupported expected policy or freshness')
    snapshot = exact(candidate['snapshot'], ('scope', 'state', 'unresolvedAliases'))
    wanted = scope(snapshot['scope'])
    token(snapshot['state'])
    for alias in array(snapshot['unresolvedAliases']):
        token(alias)
    observed = expected['observedControl']
    if observed is not None:
        exact(observed, ('scope', 'control', 'state', 'observedAt'))
        scope(observed['scope'])
        token(observed['control'])
        token(observed['state'])
        utc(observed['observedAt'])
    choices, protected = array(candidate['decisions']), array(expected['protectedReviews'])
    if len(choices) > 100 or len(protected) > 100:
        raise ValueError('too many decision records')
    matching = [row for row in map(check_decision, choices) if tuple(row['scope']) == wanted]
    authority = [row for row in protected if tuple(check_decision(row, True)['scope']) == wanted]

    def result(reason, applied=False):
        return {'exceptionApplied': applied, 'reason': reason,
                'findingScope': list(wanted), 'findingState': 'unresolved'}

    expected_digest = expected['snapshotSha256']
    if not isinstance(expected_digest, str) or not HASH.fullmatch(expected_digest):
        raise ValueError('invalid reviewed snapshot digest')
    if expected_digest != snapshot_digest(snapshot):
        return {'exceptionApplied': False, 'reason': 'snapshot_mismatch',
                'findingState': 'unresolved'}
    if snapshot['state'] != 'reconciled':
        return result('evidence_incomplete')
    if snapshot['unresolvedAliases']:
        return result('advisory_ambiguous')
    if wanted[1] != 'npm' or not matching:
        return result('no_exact_decision')
    if len(matching) != 1:
        return result('conflicting_decisions')
    decision = matching[0]
    if decision['state'] != 'approved':
        return result('decision_not_approved')
    if not authority:
        return result('authority_missing')
    if len(authority) != 1:
        return result('conflicting_authority')
    review = authority[0]
    if review['authorityState'] != 'approved':
        return result('authority_not_current')
    if review['revision'] != expected['reviewRevision']:
        return result('authority_wrong_revision')
    if decision['policy'] != POLICY or any(decision[k] != review[k] for k in DECISION):
        return result('review_unmatched')
    if not utc(decision['approvedAt']) <= now < utc(decision['expiresAt']):
        return result('outside_approval_window')
    if observed is None:
        return result('control_missing')
    if not timedelta(0) <= now - utc(observed['observedAt']) <= timedelta(seconds=age_cap):
        return result('control_not_fresh')
    if (tuple(observed['scope']), observed['control'], observed['state']) != (wanted, decision['control'], 'verified'):
        return result('required_control_not_verified')
    return result('approved_exception_active', True)


def main(args):
    if len(args) != 2:
        print('usage: exception_replay.py EXPECTED CANDIDATE', file=sys.stderr)
        return 2
    try:
        print(json.dumps(evaluate(*(parse(read_bounded(path)) for path in args)), sort_keys=True))
        return 0
    except (TypeError, KeyError, OSError, ValueError, RecursionError):
        print(json.dumps({'exceptionApplied': False, 'reason': 'malformed_input',
                          'findingState': 'unresolved'}, sort_keys=True))
        return 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
