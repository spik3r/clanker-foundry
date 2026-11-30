"""Synthetic acceptance specification. Not a receipt parser or trust gate."""
from copy import deepcopy

FIELDS = ('repository', 'candidate', 'head', 'base', 'tree', 'producer',
          'foundry', 'executable', 'toolchain', 'inputs', 'manifest',
          'suite', 'policy', 'artifact', 'log')
EXPECTED = {stage: {field: f'expected-{stage}-{field}' for field in FIELDS}
            for stage in ('generate', 'acceptance')}

def verify(expected, observed):
    if type(expected) is not dict or not expected:
        raise ValueError('expected stage inventory must be a nonempty mapping')
    seen = set()
    rows = {}
    for s in observed:
        name = s['stage']
        if name in seen or name not in expected:
            raise ValueError('duplicate or unsupported stage')
        seen.add(name)
        outcome, exit_code = s['outcome'], s['exit']
        if not (
            (outcome == 'passed' and type(exit_code) is int and exit_code == 0)
            or (outcome == 'failed' and type(exit_code) is int and exit_code > 0)
            or (outcome == 'skipped' and exit_code is None)
        ):
            raise ValueError('inconsistent outcome')
        identity = 'matched' if s['identity'] == expected[name] else 'mismatch'
        rows[name] = (identity, outcome, 'unauthenticated')
    for name in expected.keys() - seen:
        rows[name] = ('unavailable', 'missing', 'unavailable')
    return rows, ('offline-match' if all(r[:2] == ('matched','passed')
                 for r in rows.values()) else 'not-qualified'), 'promotion-not-evaluated'

def run():
    try:
        verify({}, [])
    except ValueError as error:
        assert 'nonempty mapping' in str(error)
    else:
        raise AssertionError('empty expected inventory must be refused')
    good = [dict(stage=k, identity=deepcopy(v), outcome='passed', exit=0)
            for k,v in EXPECTED.items()]
    assert verify(EXPECTED,good)[1:] == ('offline-match','promotion-not-evaluated')
    for field in FIELDS:
        bad = deepcopy(good)
        bad[1]['identity'][field] = f'wrong-{field}'
        rows, state, _ = verify(EXPECTED,bad)
        assert (rows['acceptance'],state) == (('mismatch','passed','unauthenticated'),'not-qualified'), field
    for outcome,exit_code in [('failed',1),('skipped',None)]:
        bad=deepcopy(good)
        bad[1].update(outcome=outcome,exit=exit_code)
        assert verify(EXPECTED,bad)[1] == 'not-qualified'
    assert verify(EXPECTED,good[:1])[0]['acceptance'] == ('unavailable','missing','unavailable')
    invalid = [good + good[:1], good + [dict(good[0],stage='unsupported')]]
    invalid += [good[:1]+[dict(good[1],outcome=o,exit=e)] for o,e in
                [('passed',False),('passed',1),('skipped',0),('failed',0)]]
    for case in invalid:
        try: verify(EXPECTED,case)
        except ValueError: pass
        else: raise AssertionError(case)
    print('PASS: positive, empty expected inventory, 15 identity negatives, failed, skipped, missing and 6 malformed cases')

if __name__ == '__main__':
    run()
