"""Verify the locally installed NEXIS column assets and publisher without network or API keys."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

LOCK = Path(__file__).with_name('nexis-lock.json')

def verify(root):
    lock = json.loads(LOCK.read_text())
    skills = json.loads((root/'config/content-skills.json').read_text())['skills']
    catalog = {x['id']: x for x in skills}
    errors = []
    for name, expected in lock['columns'].items():
        skill = catalog.get('nexis-column-' + name)
        if not skill or skill['revision'] != lock['revision']:
            errors.append(name + ' registry revision')
            continue
        for rel, checksum in expected.items():
            for base in (root/skill['directory'], root/'skills/nexis-flow-columns/wechat'/name):
                path = base/rel
                if not path.is_file() or sha256(path.read_bytes()).hexdigest() != checksum:
                    errors.append(name + '/' + rel)
    publisher = root/'native_skill_assets/wechat_publisher'
    for rel, checksum in lock['publisher'].items():
        path = publisher/rel
        if not path.is_file() or sha256(path.read_bytes()).hexdigest() != checksum:
            errors.append('publisher/' + rel)
    if errors:
        raise SystemExit('Asset mismatch: ' + ', '.join(errors))
    print('Local files match the pinned version. Platform access and delivery are separate checks.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('root', type=Path, nargs='?', default=Path.home()/'content-os')
    verify(parser.parse_args().root)
