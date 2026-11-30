"""Write only the existing fictional test inputs for the two CLI walkthroughs."""
from copy import deepcopy
import json
from pathlib import Path
import sys

from test_exception_replay import CANDIDATE, EXPECTED
from test_replay import Binding, encode


def main(args):
    if len(args) != 2 or args[0] not in {'snapshot', 'exception'}:
        raise SystemExit('usage: write_demo_inputs.py snapshot|exception NEW_DIRECTORY')
    mode, directory = args
    target = Path(directory)
    if mode == 'snapshot':
        expected, envelope, lock, stdout = Binding().fixture()
        files = {
            'expected.json': encode(expected),
            'envelope.json': envelope,
            'lock.json': lock,
            'stdout.json': stdout,
            'changed-stdout.json': stdout + b' ',
        }
    else:
        modified = deepcopy(CANDIDATE)
        modified['snapshot']['scope'] = [*CANDIDATE['snapshot']['scope'][:-1], 'different-training-environment']
        files = {name: json.dumps(record, sort_keys=True).encode()
                 for name, record in [('expected.json', EXPECTED),
                                      ('candidate.json', CANDIDATE),
                                      ('changed-candidate.json', modified)]}
    # Never accept an input path or refresh an expectation from supplied data.
    target.mkdir(mode=0o700)
    for name, contents in files.items():
        with (target / name).open('xb') as stream:
            stream.write(contents)


if __name__ == '__main__':
    main(sys.argv[1:])
