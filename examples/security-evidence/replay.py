"""Replay only: project pre-supplied fictional npm lockfile evidence."""
import json, re
from collections import defaultdict

NAME = re.compile(r'(?:@[a-z0-9._-]+/)?[a-z0-9][a-z0-9._-]*')
VERSION = re.compile(r'[0-9]+\.[0-9]+\.[0-9]+(?:[-+][a-zA-Z0-9.+-]+)?')
ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9._-]{0,99}')

def parse(data):
    if len(data) > 1_000_000:
        raise ValueError('oversized input')
    def object_pairs(entries):
        result = {}
        for k, v in entries:
            if k in result:
                raise ValueError('duplicate member')
            result[k] = v
        return result
    def invalid(_):
        raise ValueError('non-JSON constant')
    return json.loads(data.decode('utf-8'), object_pairs_hook=object_pairs, parse_constant=invalid)

def project(lock, captured):
    """Group advisory observations per tuple and attach exact lockfile occurrence paths.
    """
    if type(lock['lockfileVersion']) is not int or lock['lockfileVersion'] != 3:
        raise ValueError('unsupported lock format')
    inventory = defaultdict(set)
    ambiguous_inventory = False
    for path, entry in lock['packages'].items():
        if path == '':
            continue
        components = path.split('node_modules/')
        inferred = components[-1]
        version = entry.get('version')
        # Workspaces and aliases are unsupported for this first projection.
        if (not path.startswith('node_modules/') or any(not NAME.fullmatch(v.rstrip('/'))
                for v in components[1:]) or not NAME.fullmatch(inferred)
                or entry.get('link') or entry.get('name', inferred) != inferred
                or not isinstance(version, str) or not VERSION.fullmatch(version)
                or entry.get('inBundle')):
            ambiguous_inventory = True
            continue
        inventory[(inferred, version)].add(path)
    observed = defaultdict(set)
    obligations = defaultdict(set)
    alias_owners = defaultdict(set)
    results = captured['results']
    if len(results) > 1:
        raise ValueError('unexpected source scope')
    for source in results:
        if source['source'] != {'path':'/fixture/package-lock.json','type':'lockfile'}:
            raise ValueError('wrong source scope')
        for entry in source['packages']:
            pkg = entry['package']
            tuple_key = (pkg['name'], pkg['version'])
            if pkg['ecosystem'] != 'npm' or tuple_key not in inventory:
                raise ValueError('unattributed package tuple')
            observed.setdefault(tuple_key, set())
            for finding in entry.get('vulnerabilities', ()):
                vid = finding['id']
                aliases = set(finding.get('aliases', ())) | {vid}
                if not all(isinstance(a, str) and ID.fullmatch(a) for a in aliases):
                    raise ValueError('invalid advisory ID')
                observed[tuple_key].add(vid)
                for alias in aliases:
                    alias_owners[(tuple_key, alias)].add(vid)
                obligations[(tuple_key, vid)].update(aliases)
    facts = [{'name': k[0], 'version': k[1], 'id': vid,
              'aliases': sorted(aliases), 'instances': sorted(inventory[k])}
             for (k, vid), aliases in sorted(obligations.items())]
    collisions = sorted({alias for (_, alias), owners in alias_owners.items() if len(owners) > 1})
    covered = bool(inventory and not ambiguous_inventory
                   and set(inventory) == set(observed))
    return {'facts': facts, 'aliasCollisions': collisions,
            'count': len(facts) if covered and not collisions else None}

from datetime import datetime, timedelta
from hashlib import sha256
import re


FIELDS = ('commit','tree','scope','scanner','config','database')
HEX = re.compile(r'[0-9a-f]{64}')
GIT = re.compile(r'[0-9a-f]{40}')
PIN = 'osv-scanner/v2.7.1+npm-lock/v3'

def invalid(reason):
    return {'status': reason, 'count': None}

def digest(raw):
    return sha256(raw).hexdigest()

def utc(value):
    return datetime.strptime(value, '%Y-%m-%dT%H:%M:%SZ')

def bound_project(context, envelope_bytes, lock_bytes, stdout_bytes):
    if not isinstance(context, dict) or set(context) != {*FIELDS,'envelope','asOf','maxAgeSeconds','lock'}:
        return invalid('invalid verifier context')
    if (any(not isinstance(context[key], str) or not HEX.fullmatch(context[key]) for key in ('envelope','lock','scanner','config','database'))
            or any(not isinstance(context[key], str) or not GIT.fullmatch(context[key]) for key in ('commit','tree'))
            or context['scope'] != 'package-lock.json'):
        return invalid('invalid verifier context')
    if any(len(raw)>1_000_000 for raw in (envelope_bytes,lock_bytes,stdout_bytes)):
        return invalid('oversized input')
    if digest(envelope_bytes) != context['envelope']:
        return invalid('unexpected envelope bytes')
    try:
        env = parse(envelope_bytes)
        if set(env) != {*FIELDS,'contract','collectedAt','lock','stdout','exit'} or env['contract'] != PIN:
            return invalid('unrecognized capture contract')
        if any(env[k] != context[k] for k in FIELDS):
            return invalid('capture context mismatch')
        if digest(lock_bytes) != env['lock'] or env['lock'] != context['lock']:
            return invalid('lock digest mismatch')
        if digest(stdout_bytes) != env['stdout']:
            return invalid('stdout digest mismatch')
        age = utc(context['asOf']) - utc(env['collectedAt'])
        bound = context['maxAgeSeconds']
        if type(bound) is not int or not 0 < bound <= 86400:
            return invalid('invalid verifier context')
        if age < timedelta(0) or age > timedelta(seconds=bound):
            return invalid('capture not fresh')
        exit_code = env['exit']
        if type(exit_code) is not int or exit_code not in (0,1):
            return invalid('collection did not complete')
        out = project(parse(lock_bytes),parse(stdout_bytes))
        observed = len(out['facts'])
        if exit_code != (1 if observed else 0):
            out.update(status='exit conflicts with observations',count=None)
        else:
            out.update(status='reconciled' if out['count'] is not None else 'incomplete inventory or alias conflict')
        out['rawSha256'] = {'envelope': digest(envelope_bytes), 'lock': digest(lock_bytes),
                            'stdout': digest(stdout_bytes)}
        out['canonicalSha256'] = digest(json.dumps(out['facts'], sort_keys=True,
                                                   separators=(',', ':')).encode())
        return out
    except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
        return invalid('invalid capture input')


def read_bounded(path):
    with open(path, 'rb') as stream:
        return stream.read(1_000_001)


def main(argv):
    if len(argv) != 4:
        print('usage: replay.py EXPECTED ENVELOPE LOCK STDOUT', file=sys.stderr)
        return 2
    try:
        expected, envelope, lock_bytes, stdout_bytes = map(read_bounded, argv)
        out = bound_project(parse(expected), envelope, lock_bytes, stdout_bytes)
    except (ValueError, OSError, RecursionError):
        out = invalid('unreadable or malformed input')
    print(json.dumps(out, sort_keys=True))
    return 0 if out['status'] == 'reconciled' else 2


if __name__ == '__main__':
    import sys
    raise SystemExit(main(sys.argv[1:]))
