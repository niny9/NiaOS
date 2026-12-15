import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import render_publication as render
import analysis_layouts as layouts
import control

spec = importlib.util.spec_from_file_location('market_handoff', control.market_provider_path())
market = importlib.util.module_from_spec(spec)
spec.loader.exec_module(market)


def fixture():
    # Synthetic evidence exercises constraints; it is not an experiment result.
    return {'schema_version': '1.0', 'series': 'surf', 'question': '合成测试问题',
            'as_of': '2026-12-03', 'stage': 'research',
            'sources': [{'id': 'S1', 'url': 'https://example.org/report', 'kind': 'official',
                         'origin_group': 'original-report', 'published_at': None,
                         'retrieved_at': '2026-12-03T10:00:00+08:00', 'limitations': '合成样例'}],
            'claims': [{'id': 'C1', 'text': '合成断言', 'kind': 'fact', 'status': 'reported',
                        'source_ids': ['S1'], 'limitations': '不是实际发现', 'core': True,
                        'counter_search': 'not_searched'}]}


class ResearchHandoff(unittest.TestCase):
    def test_valid_structure_does_not_authorize_publication(self):
        result = market.validate_bundle(fixture())
        self.assertEqual(result['status'], 'PASS')
        self.assertFalse(result['publication_ready'])
        self.assertTrue(result['warnings'])

    def test_reposted_report_is_not_independent_corroboration(self):
        b = fixture()
        b['sources'].append(dict(b['sources'][0], id='S2', url='https://example.org/repost'))
        b['claims'][0].update(source_ids=['S1', 'S2'], independent_required=True)
        self.assertEqual(market.validate_bundle(b)['status'], 'FAIL')
        b['sources'][1]['origin_group'] = 'independent-original'
        self.assertEqual(market.validate_bundle(b)['status'], 'PASS')

    def test_plan_cannot_claim_verified_build_outcome(self):
        b = fixture()
        b.update(series='build', stage='plan')
        b['claims'][0].update(outcome=True, status='verified')
        self.assertEqual(market.validate_bundle(b)['status'], 'FAIL')
        b['stage'] = 'observed'
        self.assertEqual(market.validate_bundle(b)['status'], 'FAIL')
        b['claims'][0]['artifact_refs'] = ['actual-record.json']
        self.assertEqual(market.validate_bundle(b)['status'], 'PASS')

    def test_metrics_require_snapshot_and_scope(self):
        b = fixture()
        b['sources'][0]['engagement'] = {'views': 1000000, 'likes': 10}
        self.assertEqual(market.validate_bundle(b)['status'], 'FAIL')
        b['sources'][0]['engagement'].update(captured_at='2026-12-03T12:00:00+08:00',
                                              url='https://example.org/metrics', provider='synthetic')
        b['claims'][0]['numeric'] = {'value': 1000000, 'unit': 'views'}
        self.assertEqual(market.validate_bundle(b)['status'], 'FAIL')

    def test_bad_references_and_credentials_do_not_silently_pass(self):
        for refs in ([{}], ['MISSING']):
            b = fixture()
            b['claims'][0]['counterevidence'] = {'source_ids': refs}
            self.assertEqual(market.validate_bundle(b)['status'], 'FAIL')
        b = fixture()
        b['sources'][0]['url'] = 'https://user:secret@example.org/data'
        self.assertEqual(market.validate_bundle(b)['status'], 'FAIL')

    def test_invalid_shapes_fail_without_traceback(self):
        for b in (None, [], {'sources': None}, dict(fixture(), question=99)):
            self.assertEqual(market.validate_bundle(b)['status'], 'FAIL')

    def test_real_examples_render_distinct_diagram_grammars(self):
        results = {}
        for series in ('surf', 'explain', 'build'):
            source = ROOT / 'examples/research-upgrade' / (series + '.json')
            data = json.loads(source.read_text())
            render.validate(data)
            results[series] = render.page_html(data['pages'][0], 1, series, data['phase'], source.parent)
        self.assertIn('argument-graph', results['surf'])
        self.assertIn('class="comparison-stories"', results['explain'])
        self.assertIn('class="swimlane-container"', results['build'])
        self.assertTrue(all('class="publication-page soft-editorial"' in page for page in results.values()))
        source = ROOT / "examples/research-upgrade/explain.json"
        data = json.loads(source.read_text())
        legacy = render.page_html(data["pages"][0], 1, "explain", data["phase"], source.parent, "legacy")
        self.assertIn('table class="comparison"', legacy)
        self.assertIn('计划中', results['build'])

    def test_cat_must_point_to_visible_element_and_causality_needs_basis(self):
        data = json.loads((ROOT / 'examples/research-upgrade/surf.json').read_text())
        page = data['pages'][0]
        page['ip']['target'] = 'MISSING'
        with self.assertRaises(ValueError): layouts.validate_page(page)
        page['ip']['target'] = 'N4'
        page['edges'][0]['type'] = 'causes'
        with self.assertRaises(ValueError): layouts.validate_page(page)

    def test_surf_page_count_follows_content_without_skipping_last_page(self):
        data = json.loads((ROOT / 'examples/research-upgrade/surf.json').read_text())
        data['pages'] = [copy.deepcopy(data['pages'][0]) for _ in range(9)]
        for i, page in enumerate(data['pages']):
            page['title'] = f'独立阅读任务 {i}'
        for cover in (0, 1):
            data['external_cover_pages'] = cover
            render.validate(data)
        data['pages'][-1]['title'] = ''
        with self.assertRaises(ValueError):
            render.validate(data)
        b = fixture()
        b['pages'] = [dict(role=p['title'], claim_ids=['C1'], diagram_type='other')
                      for p in data['pages'][:-1]]
        self.assertEqual(market.validate_bundle(b)['status'], 'PASS')
        b['pages'][-1]['claim_ids'] = ['missing']
        self.assertEqual(market.validate_bundle(b)['status'], 'FAIL')

    def test_news_needs_dated_evidence_and_distinct_reasoning(self):
        import research_desk
        b = fixture()
        b['sources'][0]['published_at'] = '2026-12-02T15:00:00+08:00'
        b['claims'].append(dict(id='C2', kind='inference', core=True,
            text='先比较两条草案', source_ids=['S1'], reasoning='对象重名会误改',
            counterevidence=dict(source_ids=['S1'], description='若已锁定对象则可省略'),
            limitations='模拟任务'))
        b['pages'] = [dict(claim_ids=[c['id']]) for c in b['claims']]
        research_desk.validate_surf_argument(b)
        for field, value in [('reasoning', '合成断言。'), ('text', '合成断言'),
                             ('counterevidence', {}), ('core', False)]:
            bad = copy.deepcopy(b)
            bad['claims'][1][field] = value
            with self.assertRaises(ValueError):
                research_desk.validate_surf_argument(bad)
        for stamp in (None, '2026-12-04T10:00:00+08:00'):
            b['sources'][0]['published_at'] = stamp
            with self.assertRaises(ValueError):
                research_desk.validate_surf_argument(b)


if __name__ == '__main__':
    unittest.main()
