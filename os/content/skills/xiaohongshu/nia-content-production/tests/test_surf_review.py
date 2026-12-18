import unittest
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import surf_review as gate


class ReviewTests(unittest.TestCase):
    def test_scope_first(self):
        for scope in [('other','xhs','notes'),('personal_nia_ai','wechat','notes'),('personal_nia_ai','xhs','other')]:
            with self.assertRaisesRegex(ValueError,'wrong_account'):
                gate.preflight('.',scope,None)

    def test_repetition_and_date(self):
        for phrase in ['Nia 批注','Nia的选择','12 月 3 日','2026-02-03']:
            with self.assertRaisesRegex(ValueError,'dateline'):
                gate.review_language(dict(titles=[phrase],body='稿',slides=[]),[])

    def test_page_drift(self):
        with self.assertRaisesRegex(ValueError,'unaudited'):
            gate.review_evidence({},dict(slides=[dict(text='原话')]),[dict(section='来源',lines=['别的话'])])

    def test_counterexample(self):
        claim=dict(core=True,counterevidence=dict(source_ids=['missing']),source_ids=['a'])
        with patch.object(gate.desk,'review_copy',return_value={}):
            with self.assertRaisesRegex(ValueError,'counter'):
                gate.review_evidence(dict(sources=[],claims=[claim]),dict(slides=[]),[])

    def test_no_self_approval(self):
        rev='f'*64
        item=dict(scope=gate.SCOPE,revision=rev,source_ref='review',kind='owner_edit',question='先核实')
        report=gate.follow_up(gate.SCOPE,rev,[item,item])
        self.assertEqual(len(report['queue']),1)
        self.assertFalse(report['human_approved'] or report['automatically_generate'])
        for update in [dict(revision='a'*64),dict(kind='performance'),dict(source_ref='')]:
            with self.assertRaises(ValueError):
                gate.follow_up(gate.SCOPE,rev,[dict(item,**update)])

    def test_empty_results_are_not_real_results(self):
        rev='b'*64
        row=dict(scope=gate.SCOPE,revision=rev,kind='performance',question='收藏',source_ref='receipt',
                 window='7d',published_id='external',reads=100,saves=1,follows=None)
        with self.assertRaisesRegex(ValueError,'incomplete'):
            gate.follow_up(gate.SCOPE,rev,[row])
        self.assertEqual(gate.follow_up(gate.SCOPE,rev,[dict(row,follows=0)])['queue'][0]['action'],'compare_same_window')

    def test_conflicting_analytics(self):
        rev='a'*64
        row=dict(scope=gate.SCOPE,revision=rev,kind='performance',question='反馈',source_ref='receipt',
                 window='24h',published_id='external',reads=100,saves=1,follows=0)
        with self.assertRaisesRegex(ValueError,'conflicting_observation'):
            gate.follow_up(gate.SCOPE,rev,[row,dict(row,saves=2)])

    def test_checker_failure_cannot_pass(self):
        with patch.object(gate.subprocess, 'run') as check:
            check.return_value.returncode=1
            with self.assertRaisesRegex(ValueError, 'language_blocked'):
                gate.check_editorial_text(dict(titles=['稿件'],body='正文',slides=[]),'原文','deai.py')

    def test_changed_policy_cannot_clear_owner_revision(self):
        import tempfile
        import json
        rev='1'*64
        with tempfile.TemporaryDirectory() as tmp:
            record=dict(revision=rev,copy_id='2'*64,items=[dict(scope=gate.SCOPE,revision=rev,
                        kind='owner_edit',source_ref='receipt',question='重写正文')])
            Path(tmp,'feedback.json').write_text(json.dumps(record))
            with patch.object(gate,'preflight',return_value=dict(revision='3'*64,copy_id='2'*64)):
                with self.assertRaisesRegex(ValueError,'revision_requested'):
                    gate.review_folder(tmp,gate.SCOPE,None)
