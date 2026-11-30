import copy, json, subprocess, sys, tempfile, unittest
from pathlib import Path
from replay import parse, project

lock = {'lockfileVersion': 3, 'packages': {'':{}, 'node_modules/codec':{'version':'1.2.3'},
    'node_modules/wrapper/node_modules/codec':{'version':'1.2.3'},
    'node_modules/bridge/node_modules/codec':{'version':'2.0.0'}}}
def response(advisories=None):
    entry = {'package':{'name':'codec', 'version':'1.2.3','ecosystem':'npm'}}
    if advisories:
        entry['vulnerabilities'] = advisories
    return {'results':[{'source':{'type':'lockfile','path':'/fixture/package-lock.json'},
       'packages':[entry,{'package':{'name':'codec','version':'2.0.0','ecosystem':'npm'}}]}]}

class Projection(unittest.TestCase):
    def test_multiplicity_not_cross_version(self):
        src = response([{'id':'FA-01','aliases':['FA-03']}])
        a = project(lock, src)
        self.assertEqual(a['count'], 1)
        self.assertEqual(a['facts'][0]['instances'], ['node_modules/codec','node_modules/wrapper/node_modules/codec'])
        src['results'][0]['packages'] += [copy.deepcopy(src['results'][0]['packages'][0])]
        src['results'][0]['packages'].reverse()
        self.assertEqual(project(lock,src), a)
    def test_collision_preserves_all(self):
        a = project(lock, response([{'id':'FA-01','aliases':['FA-03']},
           {'id':'FA-02','aliases':['FA-03']}]))
        self.assertIsNone(a['count'])
        self.assertEqual(a['aliasCollisions'], ['FA-03'])
        self.assertEqual([f['id'] for f in a['facts']], ['FA-01','FA-02'])
    def test_zero_requires_reconciled_inventory(self):
        src = response()
        self.assertEqual(project(lock,src)['count'],0)
        self.assertIsNone(project(lock,{'results':[]})['count'])
        src['results'][0]['packages'].pop()
    def test_duplicate_and_bounded(self):
        for data in [b'{"a":{"b":1,"b":2}}',b' '*1000001,b'{"a":NaN}']:
            with self.assertRaises(ValueError):
                parse(data)


import json, unittest
from replay import bound_project, digest, PIN

def encode(a): return json.dumps(a, sort_keys=True).encode()

class Binding(unittest.TestCase):
    def fixture(self, output=None, age='2026-11-30T09:00:00Z'):
        rawlock=encode(lock); stdout=encode(response() if output is None else output)
        fields=dict(commit='a'*40,tree='b'*40,scope='package-lock.json',scanner='c'*64,
                    config='d'*64,database='e'*64)
        envelope=encode(dict(fields, contract=PIN, collectedAt=age,
             lock=digest(rawlock),stdout=digest(stdout),exit=0))
        context=dict(fields,envelope=digest(envelope),lock=digest(rawlock),
                     asOf='2026-11-30T09:20:00Z',maxAgeSeconds=3600)
        return [context,envelope,rawlock,stdout]
    def test_zero(self):
        self.assertEqual(bound_project(*self.fixture())['count'],0)
    def test_cli_accepts_and_refuses(self):
        with tempfile.TemporaryDirectory() as root:
            files = [Path(root) / name for name in ('expected','envelope','lock','stdout')]
            context, *data = self.fixture()
            for path, raw in zip(files, (encode(context), *data)):
                path.write_bytes(raw)
            args = [sys.executable, '-B', str(Path(__file__).with_name('replay.py')), *files]
            ok = subprocess.run(args, capture_output=True, check=False)
            self.assertEqual(ok.returncode, 0)
            result = json.loads(ok.stdout)
            self.assertEqual(result['count'], 0)
            self.assertEqual(result['rawSha256']['stdout'], digest(data[-1]))
            files[-1].write_bytes(data[-1] + b' ')
            refused = subprocess.run(args, capture_output=True, check=False)
            self.assertEqual(refused.returncode, 2)
            self.assertIsNone(json.loads(refused.stdout)['count'])

    def test_cli_refuses_malformed_bound_structures(self):
        invalid_outputs = []
        for bad in ('', {}, 0, None):
            output = response()
            output['results'][0]['packages'][0]['vulnerabilities'] = bad
            invalid_outputs.append(output)
        output = response([{'id': 'FA-01', 'aliases': 'ABC'}])
        invalid_outputs.append(output)
        invalid_outputs.extend([{'results': {}}, {'results': [None]},
                                {'results': [{'source': {'path': '/fixture/package-lock.json',
                                  'type': 'lockfile'}, 'packages': {}}]}])
        with tempfile.TemporaryDirectory() as root:
            paths = [Path(root) / name for name in ('expected', 'envelope', 'lock', 'stdout')]
            for output in invalid_outputs:
                context, *data = self.fixture(output)
                for path, raw in zip(paths, (encode(context), *data)):
                    path.write_bytes(raw)
                result = subprocess.run([sys.executable, '-B', str(Path(__file__).with_name(
                    'replay.py')), *paths], capture_output=True, check=False)
                self.assertEqual(result.returncode, 2, output)
                self.assertIsNone(json.loads(result.stdout)['count'], output)

    def test_projection_expansion_boundaries(self):
        for n, extra, expected in ((98, '', 100), (99, '', None), (98, 'x' * 100, None)):
            sized_lock = {'lockfileVersion': 3, 'packages': {
                f'node_modules/w{i}{extra}/node_modules/codec': {'version': '1.2.3'}
                for i in range(n)}}
            findings = [{'id': f'FA-{i}'} for i in range(100)]
            source = response(findings)
            source['results'][0]['packages'].pop()
            context, raw_env, _, raw = self.fixture(source)
            raw_lock = encode(sized_lock)
            env = json.loads(raw_env)
            env.update(lock=digest(raw_lock), exit=1)
            raw_env = encode(env)
            context.update(lock=digest(raw_lock), envelope=digest(raw_env))
            out = bound_project(context, raw_env, raw_lock, raw)
            self.assertEqual(out['count'], expected)
            self.assertEqual(out['status'], 'reconciled' if expected else 'projection budget exceeded')

    def test_group_alias_expansion_before_materialization(self):
        findings = [{'id': f'FA-{i}'} for i in range(110)]
        source = response(findings)
        ids = [finding['id'] for finding in findings]
        source['results'][0]['packages'][0]['groups'] = [{'ids': ids, 'aliases': ids}]
        self.assertEqual(bound_project(*self.fixture(source)),
                         {'status': 'projection budget exceeded', 'count': None})

    def test_group_alias_and_orphan(self):
        source = response([{'id': 'FA-01'}])
        package = source['results'][0]['packages'][0]
        package['groups'] = [{'ids': ['FA-01'], 'aliases': ['FA-01', 'FA-02']}]
        self.assertEqual(project(lock, source)['facts'][0]['aliases'], ['FA-01', 'FA-02'])
        del package['vulnerabilities']
        self.assertIsNone(bound_project(*self.fixture(source))['count'])

    def test_noncanonical_date_and_occurrence(self):
        self.assertIsNone(bound_project(*self.fixture(age='2026-11-30T09:5:00Z'))['count'])
        for path in ('node_modules/wrapper//node_modules/codec',
                     'node_modules/wrappernode_modules/codec'):
            malformed = copy.deepcopy(lock)
            malformed['packages'][path] = {'version': '1.2.3'}
            self.assertIsNone(project(malformed, response())['count'])

    def test_wrong_envelope(self):
        a=self.fixture(); a[1]+=b' '
        self.assertEqual(bound_project(*a)['status'],'unexpected envelope bytes')
    def test_stale(self):
        self.assertEqual(bound_project(*self.fixture(age='2026-11-30T08:00:00Z'))['status'],'capture not fresh')
    def test_wrong_bytes(self):
        for n,status in [(2,'lock digest mismatch'),(3,'stdout digest mismatch')]:
            a=self.fixture(); a[n]+=b' '
            self.assertEqual(bound_project(*a)['status'],status)
    def test_insufficient_inventory(self):
        output=response(); output['results'][0]['packages'].pop()
        self.assertIsNone(bound_project(*self.fixture(output))['count'])
    def test_same_commit_wrong_tree(self):
        a=self.fixture(); a[0]['tree']='d'*40
        self.assertEqual(bound_project(*a)['status'],'capture context mismatch')

if __name__=='__main__': unittest.main()
