import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import external_topics as topics

NOW = datetime(2026, 1, 12, tzinfo=timezone.utc)
ROW = dict(id='one', source_id='36kr', url='https://example.org/a', origin='live',
           target_os=['content'], title='GPT-4发布', signal_time=NOW, summary='公开材料摘要' * 10)


class ExternalTopics(unittest.TestCase):
    def test_event_pairs(self):
        pairs = [
            ('GPT-4发布', 'GPT-4正式发布', True),
            ('Claude 3.5 Sonnet发布', 'Claude 3.5 Sonnet officially released', True),
            ('Midjourney V6更新', 'Midjourney v6 Update Released', True),
            ('可灵AI视频生成上线', 'Kling AI video generation launched', True),
            ('Seed3D三维生成模型发布', 'Seed 3D model released', True),
            ('GPT-4发布', 'GPT-5发布', False),
            ('Claude 3.5发布', 'Claude 3.0发布', False),
            ('Midjourney v6更新', 'Midjourney v5更新', False),
            ('Gemini 2.0发布', 'GPT-4发布', False),
            ('GPT-4 vs Claude 3.5对比评测', 'GPT-4正式发布', False),
            ('Hy ASR语音识别系统上线', 'HyASR更新版本', True),
            ('Seed3D vs Midjourney 3D生成对比', 'Seed3D发布', False),
            ('可灵视频生成', 'Kling图像生成', False),
            ('ＧＰＴ－４发布', 'GPT 4 launch', True),
            ('Kling 4.5发布', '可灵4.5发布', True),
            ('Hy ASR 3.0发布', 'Hy ASR 4.0发布', False),
            ('GPT 3.0发布', 'Gemini 3.0发布', False),
        ]
        for a, b, expected in pairs:
            with self.subTest(a=a, b=b):
                self.assertEqual(topics.similar(a, b), expected)
                self.assertEqual(topics.similar(b, a), expected)

    def test_only_external_content(self):
        for change in [dict(upstream='personal-xhs-evidence'), dict(profile_id='private'),
                       dict(note_id='mine'), dict(archived=True), dict(origin='mock'),
                       dict(target_os=['invest']), dict(source_id='unknown'),
                       dict(signal_time=NOW-timedelta(days=7, seconds=1)),
                       dict(signal_time=NOW+timedelta(seconds=1)), dict(signal_time='bad')]:
            self.assertFalse(topics.eligible({**ROW, **change}, NOW))
        self.assertTrue(topics.eligible(ROW, NOW))

    def test_urls(self):
        for url in ['https://www.xiaohongshu.com/explore/a', 'https://xhslink.cn./x',
                    'https://localhost', 'https://user:pwd@example.org/a',
                    'https://example.org:bad/a', 'https://example.org/?token=a', 'file:///foo']:
            self.assertFalse(topics.url_key(url))
        self.assertEqual(topics.url_key(ROW['url']), topics.url_key(ROW['url']+'/?utm_medium=x#abc'))
        self.assertNotEqual(topics.url_key(ROW['url']+'?id=1'), topics.url_key(ROW['url']+'?id=2'))

    def test_no_personal_fallback_or_rewrite(self):
        for rows in [[], [ROW], [dict(ROW, url='https://xhslink.com/x')]]:
            groups, _ = topics.rank(rows, ['ＧＰＴ４ 正式发布'], NOW)
            self.assertFalse(any(groups.values()))
        groups, _ = topics.rank([ROW], [], NOW, {'example.org/a'})
        self.assertFalse(any(groups.values()))

    def test_single_lane_and_noise(self):
        rows = [ROW, dict(ROW, title='GPT-4盲测', url='https://example.net/b'),
                dict(ROW, title='Kodiak launches daily driverless freight'),
                dict(ROW, title='OpenAI发布新模型，概念股涨停')]
        groups, counts = topics.rank(rows, [], NOW)
        self.assertEqual(sum(map(len, groups.values())), 1)
        self.assertEqual(counts['repeated'], 1)
        self.assertEqual(counts['unrelated'], 2)

    def test_no_recycling_or_mutation(self):
        groups, counts = topics.rank([ROW] * 1000, [], NOW)
        self.assertEqual(counts['repeated'], 999)
        self.assertNotIn('coverage', ROW)
        self.assertEqual(groups['notes'][0]['coverage'], [])
        self.assertFalse(any(topics.shortlist(groups, NOW).values()))
        self.assertNotEqual(topics.evidence_hash(ROW), topics.evidence_hash(dict(ROW, summary='changed')))
