import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from research_desk import check_copy
from render_surf_digest import render


class EditorialTests(unittest.TestCase):
    def test_units_and_boundaries(self):
        check_copy('同比增长 20％，1 月 2 日', '20 %\n1月2日')
        for claim in ('增长 20 倍', '增长 2%', '增长 20%', '收入 1 万元', '待补来源'):
            with self.subTest(claim=claim), self.assertRaises(ValueError):
                check_copy(claim, '增长 120%，收入 1 万人。')

    def test_one_source_cannot_pass_as_two(self):
        source = {'url':'https://example.org/a', 'label':'example', 'summary':'release',
                  'kind':'official', 'locator':'p1', 'origin_group':'org'}
        doc = {'date':'2026-01-01','stories':[{'fact':'release','sources':[source,dict(source,url=source['url']+'#p2')]}]}
        with self.assertRaisesRegex(ValueError,'independent'):
            render(doc, Path('.'))

    def test_missing_copy(self):
        for value in ('', 'TODO', '待核实'):
            with self.assertRaises(ValueError):
                check_copy(value, '原文')
