"""Content-led layouts must preserve evidence and fail on missing contracts."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).parents[1]

class PageLogic(unittest.TestCase):
    def run_story(self,data,directory):
        source=directory/'input.json';source.write_text(json.dumps(data))
        return subprocess.run(['python3',str(ROOT/'scripts/render_publication.py'),'--input',str(source),'--output',str(directory/'out')],capture_output=True,text=True)

    def sample(self):
        return json.loads((ROOT/'examples/personal-agent/story-spec.json').read_text())

    def test_six_page_story_preserves_task_and_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=self.sample();result=self.run_story(data,root);self.assertEqual(result.returncode,0,result.stderr)
            document=(root/'out/publication.html').read_text()
            self.assertEqual(document.count('data-page='),6)
            self.assertIn(data['pages'][2]['request'],document)
            self.assertIn(data['pages'][5]['prompt'],document)
            for source in data['pages'][1]['sources']:self.assertIn(source['url'],document)

    def test_missing_page_question_blocks_new_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=self.sample();data['pages'][3]['page_contract'].pop('question');result=self.run_story(data,root)
            self.assertNotEqual(result.returncode,0);self.assertFalse((root/'out/publication.html').exists())

    def test_missing_referenced_image_cannot_silently_remove_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=self.sample();data['pages'][1]['panels'][0]['image']='missing-evidence.png';result=self.run_story(data,root)
            self.assertNotEqual(result.returncode,0);self.assertFalse((root/'out/manifest.json').exists())

    def test_markup_is_escaped_inside_semantic_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);data=self.sample();data['pages'][3]['branches'][0]['reason']='<script>alert(1)</script>';result=self.run_story(data,root)
            self.assertEqual(result.returncode,0,result.stderr);document=(root/'out/publication.html').read_text()
            self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;',document);self.assertNotIn('<script>alert(1)</script>',document)

if __name__=='__main__':unittest.main()
