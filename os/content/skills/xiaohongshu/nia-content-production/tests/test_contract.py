"""Synthetic behavior tests, not model experiments or editorial acceptance."""
import copy, hashlib, importlib.util, math, tempfile, unittest, json, subprocess, sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('control',Path(__file__).parents[1]/'scripts/control.py')
control=importlib.util.module_from_spec(spec);spec.loader.exec_module(control)

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.path=self.root/'manifest.json'
        (self.root/'review.txt').write_text('Synthetic reviewer evidence, not a real approval.')
        self.manifest={'scope':'article','generator':'synthetic-generator',
            'evidence':[{'id':'e1','path':'review.txt','source':'https://example.com/fixture',
            'type':'Evidence','provenance':'screenshot','license':'CC0-test-fixture',
            'sha256':hashlib.sha256((self.root/'review.txt').read_bytes()).hexdigest()}],
            'reviews':{name:{'status':'PASS','reviewer':'synthetic-reviewer','evidence':'review.txt'}
            for name in ['research','narrative','visual','voice','authenticity','rights']}}
    def reviews(self,m=None):return control.ReleaseChecker(m or self.manifest,self.path).check()
    def evidence(self,m=None):return control.EvidenceChecker(m or self.manifest,self.path).check()
    def test_valid_article_requires_human_confirmation(self):
        self.assertEqual(self.evidence()['status'],'PASS')
        self.assertTrue(self.reviews()['technical_gate_passed']);self.assertFalse(self.reviews()['publishable'])
        self.manifest['human_confirmation']={'confirmed':True,'person':'synthetic-human','evidence':'review.txt'}
        self.assertTrue(self.reviews()['publishable'])
    def test_blocking_unverified(self):
        self.manifest['reviews']['voice']['status']='UNVERIFIED'
        self.assertFalse(self.reviews()['technical_gate_passed'])
    def test_missing_identity_or_evidence_blocks(self):
        for field in ['reviewer','evidence']:
            m=copy.deepcopy(self.manifest);del m['reviews']['visual'][field]
            self.assertFalse(self.reviews(m)['technical_gate_passed'])
    def test_self_review_or_unknown_scope_blocks(self):
        m=copy.deepcopy(self.manifest);m['reviews']['research']['reviewer']=m['generator']
        self.assertFalse(self.reviews(m)['technical_gate_passed'])
        m=copy.deepcopy(self.manifest);m['scope']='unknown'
        self.assertEqual(self.reviews(m)['status'],'FAIL')
    def test_unknown_rights_or_missing_file_blocks(self):
        for field,value in [('license','unknown'),('path','missing.png')]:
            m=copy.deepcopy(self.manifest);m['evidence'][0][field]=value
            self.assertNotEqual(self.evidence(m)['status'],'PASS')
    def test_checksum_or_corrupt_image_blocks(self):
        m=copy.deepcopy(self.manifest);m['evidence'][0]['sha256']='0'*64
        self.assertNotEqual(self.evidence(m)['status'],'PASS')
        (self.root/'bad.png').write_bytes(b'not an image')
        m=copy.deepcopy(self.manifest);m['evidence'][0]['path']='bad.png'
        m['evidence'][0]['sha256']=hashlib.sha256(b'not an image').hexdigest()
        self.assertNotEqual(self.evidence(m)['status'],'PASS')
    def test_traversal_absolute_or_symlink_escape_blocks(self):
        for path in ['../outside','/etc/passwd']:
            with self.assertRaises(ValueError):control.resolve_path(path,self.root)
        (self.root/'escape').symlink_to(self.root.parent)
        with self.assertRaises(ValueError):control.resolve_path('escape/other',self.root)
    def test_generated_art_is_not_experiment_evidence(self):
        self.manifest['evidence'][0]['provenance']='generated'
        self.assertNotEqual(self.evidence()['status'],'PASS')
    def plan(self):
        m=copy.deepcopy(self.manifest)
        m['assets']=[{'id':'source','path':'source.mp4','metadata':{'verified_duration':10}}]
        m['edit_plan']={'canvas':{'width':1080,'height':1920,'fps':30},'shots':[
            {'id':'s1','start':0,'end':3,'narration':'synthetic fixture',
             'source':{'source_id':'source','source_in':0,'source_out':3},
             'purpose':'test','crop':'center','evidence_ids':['e1'],'subtitle':'fixture',
             'motion':'none','audio':'none','reason':'test contract'}]}
        return m
    def test_valid_timeline_fixture(self):
        self.assertEqual(control.EditPlanChecker(self.plan()).check()['status'],'PASS')
    def test_nan_overlap_or_source_overrun_blocks(self):
        for field,value in [('start',math.nan),('end',11)]:
            m=self.plan();m['edit_plan']['shots'][0][field]=value
            self.assertEqual(control.EditPlanChecker(m).check()['status'],'FAIL')
        m=self.plan();m['edit_plan']['shots'].append(copy.deepcopy(m['edit_plan']['shots'][0]))
        self.assertEqual(control.EditPlanChecker(m).check()['status'],'FAIL')
    def test_video_requires_editing_and_sync_reviews(self):
        self.manifest['scope']='video';self.assertFalse(self.reviews()['technical_gate_passed'])
    def test_combined_evidence_failure_cannot_advertise_publishable(self):
        self.manifest['human_confirmation']={'confirmed':True,'person':'synthetic-human','evidence':'review.txt'}
        self.manifest['evidence'][0]['sha256']='0'*64
        self.path.write_text(json.dumps(self.manifest))
        result=subprocess.run([sys.executable,str(Path(control.__file__)),'release-check','--manifest',str(self.path)],capture_output=True,text=True)
        data=json.loads(result.stdout)
        self.assertEqual(result.returncode,1)
        self.assertEqual(data['overall_status'],'FAIL')
        self.assertFalse(data['technical_gate_passed'])
        self.assertFalse(data['publishable'])
        self.assertNotIn('publishable',data['reviews'])

if __name__=='__main__':unittest.main()
