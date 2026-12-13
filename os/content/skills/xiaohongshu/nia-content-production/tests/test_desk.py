import importlib.util
import unittest
import json
import subprocess
import sys
from pathlib import Path

CONTROL = Path(__file__).resolve().parents[1] / "scripts/control.py"
spec = importlib.util.spec_from_file_location("production_control", CONTROL)
control = importlib.util.module_from_spec(spec)
spec.loader.exec_module(control)


class DeskTests(unittest.TestCase):
    def test_route_inputs(self):
        for name, kind, series in [
            ("模拟搭建业务 Benchmark", "topic", "explain"), ("版本更新", "topic", "surf"), ("机制解析.md", "script", "explain"),
            ("复盘.html", "html", "build"), ("新版本封面", "cover", "surf"),
            ("实操.mov", "raw_video", "build"), ("参考视频.mp4", "reference_video", "explain"),
            ("混剪", "mixed", "explain"), ("成片.mp4", "final_video", "explain")
        ]:
            self.assertEqual(control.infer_route(name), (kind, series))

    def test_no_automatic_approval(self):
        for material in ["混剪", "成片.mp4", "更新.html"]:
            result = json.loads(subprocess.check_output([
                sys.executable, str(CONTROL), "route", "--material", material, "--series", "build"
            ]))
            self.assertEqual(result["series_code"], "build")
            self.assertFalse(result["brand_identity"]["neoos"]["release_approved"])
            if not material.endswith("html"):
                self.assertEqual(result["publication_medium"], "video")

    def test_channel_handoff(self):
        registry = CONTROL.parents[4] / "scripts/skill_registry.py"
        for prompt, expected in [("微信图文", "wechat"), ("品牌合作", "brand-collab"),
                                 ("访谈音频.wav", "podcast"), ("独立视频", "video"),
                                 ("实操复盘.html", "xiaohongshu")]:
            data = json.loads(subprocess.check_output([sys.executable, str(registry),
                                                     "--material", prompt]))
            self.assertEqual(data["workflow"], expected)
            self.assertFalse(data["executed"])
