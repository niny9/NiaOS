"""Behavioral routing checks; no claim of completed content production."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
from types import SimpleNamespace
import unittest

spec = importlib.util.spec_from_file_location('series_control', Path(__file__).parents[1] / 'scripts/control.py')
control = importlib.util.module_from_spec(spec)
spec.loader.exec_module(control)


class SeriesRoutes(unittest.TestCase):
    def route(self, series, kind):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(control.cmd_route(SimpleNamespace(series=series, input_kind=kind)), 0)
        return json.loads(out.getvalue())

    def test_series_take_different_production_paths_but_share_gates(self):
        routes = [self.route(s, 'topic') for s in ('surf', 'explain', 'build')]
        self.assertEqual(len({r['next_operation'] for r in routes}), 3)
        self.assertEqual(routes[0]['shared_stages'], routes[1]['shared_stages'])
        self.assertEqual(routes[1]['shared_stages'], routes[2]['shared_stages'])
        for r in routes:
            self.assertIn('topic-gate', r['remaining_stages'])
            self.assertIn('author-confirmation', r['remaining_stages'])
            self.assertIn('nia-xhs-topic-gate', [s['skill'] for s in r['supporting_skills']] + r['missing_dependencies'])

    def test_finished_html_is_respected_even_when_series_normally_uses_video(self):
        for s in ('surf', 'explain', 'build'):
            r = self.route(s, 'html')
            self.assertEqual(r['remaining_stages'][0], 'visual-capture')
            self.assertNotIn('research', r['remaining_stages'])
            self.assertNotIn('topic-gate', r['remaining_stages'])
            self.assertTrue(r['media_policy']['explicit_html_allowed'])
            self.assertNotIn('full_html', r['media_policy']['prohibited'])

    def test_html_presentation_is_specific_to_each_series(self):
        routes = [self.route(s, 'html') for s in ('surf', 'explain', 'build')]
        presentations = [r['html_presentation'] for r in routes]
        self.assertEqual(len({p['format'] for p in presentations}), 3)
        self.assertEqual(len({p['structure'] for p in presentations}), 3)
        self.assertEqual(routes[0]['html_presentation']['canvas'], {'width':1080,'height':1440})
        self.assertEqual(routes[1]['html_presentation']['canvas'], {'width':1080,'height':1920})
        self.assertEqual(routes[2]['html_presentation']['canvas'], {'width':1080,'height':1920})

    def test_image_copy_routes_to_page_plan_and_image_export(self):
        for series in ('surf', 'explain', 'build'):
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                control.cmd_route(SimpleNamespace(series=series, input_kind='script', medium='image'))
            route = json.loads(out.getvalue())
            self.assertIn('image-export', route['remaining_stages'])
            self.assertIn('independent-image-qa', route['remaining_stages'])
            self.assertNotIn('subtitle-sync', route['remaining_stages'])
            self.assertNotIn('independent-video-qa', route['remaining_stages'])

    def test_final_video_cannot_be_sent_to_image_export(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            control.cmd_route(SimpleNamespace(series='surf', input_kind='final_video', medium='image'))
        route = json.loads(out.getvalue())
        self.assertEqual(route['publication_medium'], 'video')
        self.assertEqual(route['remaining_stages'][0], 'independent-video-qa')

    def test_script_and_final_video_continue_without_restarting_research(self):
        plans = [self.route(s, 'script')['next_operation'] for s in ('surf', 'explain', 'build')]
        self.assertEqual(len(set(plans)), 3)
        for s in ('surf', 'explain', 'build'):
            r = self.route(s, 'final_video')
            self.assertEqual(r['remaining_stages'], ['independent-video-qa', 'author-confirmation', 'publish-feedback'])
            self.assertIn('unverified', r['production_status'])
            self.assertNotIn('publishable', r)


if __name__ == '__main__':
    unittest.main()
