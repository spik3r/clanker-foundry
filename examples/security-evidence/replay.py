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

def obj(value):
    if not isinstance(value, dict):
        raise ValueError('expected JSON object')
    return value


def array(value):
    if not isinstance(value, list):
        raise ValueError('expected JSON array')
    return value


def advisory_ids(values):
    ids = array(values)
    if not all(isinstance(value, str) and ID.fullmatch(value) for value in ids):
        raise ValueError('invalid advisory ID')
    return set(ids)


MAX_PROJECTED_VALUES = 10_000
MAX_PROJECTED_BYTES = 1_000_000


class ProjectionBudgetExceeded(ValueError):
    pass


def charge(total, amount, cap):
    total += amount
    if total > cap:
        raise ProjectionBudgetExceeded
    return total


def observations(entry):
    alias_work = 0
    findings = defaultdict(set)
    for finding in array(entry.get('vulnerabilities', [])):
        vid = obj(finding)['id']
        findings[next(iter(advisory_ids([vid])))].update(
            advisory_ids(finding.get('aliases', [])) | {vid})
    if 'groups' not in entry:
        for vid, aliases in findings.items():
            yield vid, aliases, vid
        return
    covered = set()
    for group in array(entry['groups']):
        obj(group)
        members = advisory_ids(group['ids'])
        aliases = advisory_ids(group['aliases'])
        if not members or not members <= findings.keys() or covered & members or not members <= aliases:
            raise ValueError('inconsistent advisory group membership')
        covered |= members
        # Precharge group expansion before copying aliases into member facts.
        alias_work = charge(alias_work, len(aliases) * len(members), MAX_PROJECTED_VALUES)
        group_id = digest(json.dumps(sorted(members)).encode())
        for vid in members:
            yield vid, aliases | findings[vid], group_id
    if covered != findings.keys():
        raise ValueError('incomplete advisory group membership')


def project(lock, captured):
    """Group advisory observations per tuple and attach exact lockfile occurrence paths.
    """
    obj(lock)
    obj(captured)
    if type(lock['lockfileVersion']) is not int or lock['lockfileVersion'] != 3:
        raise ValueError('unsupported lock format')
    inventory = defaultdict(set)
    ambiguous_inventory = False
    for path, entry in obj(lock['packages']).items():
        obj(entry)
        if path == '':
            continue
        # Walk by index, not pop(0), so path depth does not cause quadratic copying.
        components = path.split('/')
        names = []
        index = 0
        while index + 1 < len(components) and components[index] == 'node_modules':
            name = components[index + 1]
            index += 2
            if name.startswith('@') and index < len(components):
                name += '/' + components[index]
                index += 1
            names.append(name)
        inferred = names[-1] if names else ''
        version = entry.get('version')
        # Workspaces and aliases are unsupported for this first projection.
        if (not names or index != len(components) or any(not NAME.fullmatch(v) for v in names)
                or path != '/node_modules/'.join(['node_modules/' + names[0], *names[1:]])
                or entry.get('link') or entry.get('name', inferred) != inferred
                or not isinstance(version, str) or not VERSION.fullmatch(version)
                or entry.get('inBundle')):
            ambiguous_inventory = True
            continue
        inventory[(inferred, version)].add(path)
    observed = defaultdict(set)
    obligations = defaultdict(set)
    alias_owners = defaultdict(set)
    alias_work = 0
    results = array(captured['results'])
    if len(results) > 1:
        raise ValueError('unexpected source scope')
    for source in results:
        obj(source)
        if obj(source['source']) != {'path':'/fixture/package-lock.json','type':'lockfile'}:
            raise ValueError('wrong source scope')
        for entry in array(source['packages']):
            pkg = obj(obj(entry)['package'])
            tuple_key = (pkg['name'], pkg['version'])
            if pkg['ecosystem'] != 'npm' or tuple_key not in inventory:
                raise ValueError('unattributed package tuple')
            observed.setdefault(tuple_key, set())
            for vid, aliases, group in observations(entry):
                alias_work = charge(alias_work, len(aliases), MAX_PROJECTED_VALUES)
                observed[tuple_key].add(vid)
                for alias in aliases:
                    alias_owners[(tuple_key, alias)].add(group)
                obligations[(tuple_key, vid)].update(aliases)
    locations = {}
    location_cost = {}
    values = 0
    # All emitted identifiers and paths have ASCII allowlists. Reserve for
    # JSON delimiters, fixed keys, digests and the largest status message.
    output_bytes = 1024
    for (key, vid), aliases in obligations.items():
        if key not in locations:
            locations[key] = sorted(inventory[key])
            location_cost[key] = sum(len(path) + 4 for path in locations[key])
        values = charge(values, 1 + len(aliases) + len(locations[key]), MAX_PROJECTED_VALUES)
        cost = 80 + len(key[0]) + len(key[1]) + len(vid) + location_cost[key]
        cost += sum(len(alias) + 4 for alias in aliases)
        output_bytes = charge(output_bytes, cost, MAX_PROJECTED_BYTES)
    collisions = sorted({alias for (_, alias), owners in alias_owners.items() if len(owners) > 1})
    for alias in collisions:
        output_bytes = charge(output_bytes, len(alias) + 4, MAX_PROJECTED_BYTES)
    facts = [{'name': k[0], 'version': k[1], 'id': vid,
              'aliases': sorted(aliases), 'instances': locations[k]}
             for (k, vid), aliases in sorted(obligations.items())]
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
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z', value):
        raise ValueError('expected canonical UTC second')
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
    except ProjectionBudgetExceeded:
        return invalid('projection budget exceeded')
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
