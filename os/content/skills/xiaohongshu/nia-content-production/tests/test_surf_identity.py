import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import control
import render_publication


class IdentityTests(unittest.TestCase):
    def test_missing_asset_does_not_reuse_archived_cat(self):
        with tempfile.TemporaryDirectory() as directory:
            status, path = control.surf_identity(True, Path(directory))
            self.assertIsNone(path)
            self.assertFalse(status['release_approved'])
            source = ROOT / 'examples/research-upgrade/surf.json'
            page = json.loads(source.read_text())['pages'][0]
            original = page['ip'].copy()
            with patch.object(control, 'surf_identity', return_value=(status, None)):
                doc = render_publication.page_html(page, 1, 'surf', 'template', source.parent)
            self.assertEqual(page['ip'], original)
            self.assertNotIn('data:image/png', doc)

    def test_verified_candidate_is_preview_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ('candidate', 'approved'):
                png = root / (name + '.png')
                png.write_bytes(b'\x89PNG\r\n\x1a\n' + name.encode())
                meta = dict(state=name, version='2.0', owner_approved=name == 'approved',
                            sha256=hashlib.sha256(png.read_bytes()).hexdigest())
                (root / (name + '.json')).write_text(json.dumps(meta))
                status, image = control.surf_identity(True, root)
                self.assertEqual(image, png)
                self.assertFalse(status['release_approved'])
                self.assertEqual(control.surf_identity(False, root)[1],
                                 png if name == 'approved' else None)
            png.write_bytes(b'mismatched')
            with self.assertRaises(ValueError):
                control.surf_identity(True, root)
