"""Observable publication routing and reusable cover behavior."""
import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
control=load('visual_control',ROOT/'scripts/control.py')
COVER=ROOT.parent/'nia-xhs-cover'
if not (COVER/'scripts/render_cover.py').is_file():
    info=control.DependencyInventory().discover_skill('nia-xhs-cover')
    COVER=Path(info['path'])
cover=load('cover_renderer',COVER/'scripts/render_cover.py')

class VisualProduction(unittest.TestCase):
    def route(self,series,medium='image',role='publication',kind='html'):
        out=io.StringIO()
        with contextlib.redirect_stdout(out):control.cmd_route(SimpleNamespace(series=series,medium=medium,html_role=role,input_kind=kind))
        return json.loads(out.getvalue())

    def test_medium_controls_canvas_and_archive_requires_explicit_choice(self):
        for s in ('surf','explain','build'):
            self.assertEqual(self.route(s)['html_presentation']['canvas'],{'width':1080,'height':1440})
            self.assertEqual(self.route(s,'video')['html_presentation']['canvas'],{'width':1080,'height':1920})
            archive=self.route(s,'image','archive')['html_presentation']
            self.assertFalse(archive['publication_surface']);self.assertEqual(archive['canvas'],{'width':1440,'height':900})

    def test_cover_route_has_cover_canvas_and_no_research_restart(self):
        for s in ('surf','explain','build'):
            r=self.route(s,kind='cover');self.assertEqual(r['html_presentation']['canvas'],{'width':1080,'height':1440})
            self.assertEqual(r['remaining_stages'],['cover-layout','cover-export','independent-cover-qa','author-confirmation'])

    def test_news_without_event_cannot_look_like_verified_news(self):
        spec={'series':'surf','phase':'result','title':'测试'}
        with self.assertRaises(ValueError):cover.validate(spec)
        spec['phase']='template';self.assertEqual(cover.validate(spec)['phase'],'template')

    def test_cover_escapes_text_and_rejects_unsafe_source_and_style(self):
        spec={'series':'explain','phase':'planned','title':'<script>','subtitle':'<img onerror=x>'}
        output=cover.render(cover.validate(spec));self.assertIn('&lt;script&gt;',output);self.assertNotIn('<img onerror=x>',output)
        for field,value in [('source_url','https://user:pass@example.com/'),('image_position','50%;color:red 40%')]:
            with self.assertRaises(ValueError):cover.validate(dict(spec,**{field:value}))

    def test_renderers_create_complete_html_for_each_series_without_input_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for s in ('surf','explain','build'):
                source=root/(s+'.json');data={'series':s,'phase':'template','title':['示例','用户题'],'pages':[{'title':'用户任务','items':['输入','验收标准']}]};source.write_text(json.dumps(data));before=source.read_bytes()
                for script,filename in [(COVER/'scripts/render_cover.py','cover.html'),(ROOT/'scripts/render_publication.py','publication.html')]:
                    dest=root/s/script.stem
                    subprocess.run(['python3',str(script),'--input',str(source),'--output',str(dest)],check=True,capture_output=True)
                    output=(dest/filename).read_text();self.assertIn('<!doctype html>',output);self.assertNotIn(str(root),output);self.assertEqual(source.read_bytes(),before)
                    self.assertEqual(json.loads((dest/'manifest.json').read_text())['public_release'],'unverified')

if __name__=='__main__':unittest.main()
