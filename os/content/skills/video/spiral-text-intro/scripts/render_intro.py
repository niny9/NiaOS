#!/usr/bin/env python3
"""Render a deterministic, silent spiral title from a JSON recipe."""
import argparse
import json
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DEFAULTS = dict(width=720, height=1280, fps=60, font_size=106, line_gap=36,
                background="#11151D", duration_s=1.1, initial_rotation_deg=720,
                grid=True, scatter_ratio=0.22, stagger_s=0.15, fade_s=0.08,
                hold_s=1.0, font_index=0, color_start_s=0.0, color_duration_s=1.0)


def rgb(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise ValueError(f"Expected #RRGGBB color, got {value!r}")
    return tuple(int(value[i:i + 2], 16) for i in (1, 3, 5))


def read_config(path):
    source = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(source, dict):
        raise ValueError("Recipe must be a JSON object")
    unknown = source.keys() - (DEFAULTS.keys() | {"lines", "font_path"})
    if unknown:
        raise ValueError(f"Unknown fields: {sorted(unknown)}")
    cfg = DEFAULTS | source
    limits = {"width": (64, 4096), "height": (64, 4096), "fps": (1, 120),
              "font_size": (1, 4096), "line_gap": (0, 4096), "font_index": (0, 100),
              "duration_s": (0.001, 10), "initial_rotation_deg": (-3600, 3600),
              "scatter_ratio": (0, 1), "stagger_s": (0, 2), "hold_s": (0, 10),
              "fade_s": (0, 10), "color_start_s": (0, 30), "color_duration_s": (0.001, 30)}
    integers = {"width", "height", "fps", "font_size", "line_gap", "font_index"}
    for key, (lo, hi) in limits.items():
        value = cfg[key]
        if type(value) not in (int, float) or not math.isfinite(value) or not lo <= value <= hi:
            raise ValueError(f"{key} must be finite and between {lo} and {hi}")
        if key in integers and type(value) is not int:
            raise ValueError(f"{key} must be an integer")
    if cfg["width"] % 2 or cfg["height"] % 2:
        raise ValueError("width and height must be even")
    if type(cfg["grid"]) is not bool:
        raise ValueError("grid must be a boolean")
    if cfg["fade_s"] > cfg["duration_s"]:
        raise ValueError("fade_s cannot exceed duration_s")
    rgb(cfg["background"])
    lines = cfg.get("lines")
    if not isinstance(lines, list) or not 1 <= len(lines) <= 8:
        raise ValueError("lines must contain 1 to 8 text objects")
    for line in lines:
        if not isinstance(line, dict) or line.keys() - {"text", "color", "color_end", "font_size", "initial_rotation_deg"}:
            raise ValueError("Each line accepts text, color, color_end, font_size and initial_rotation_deg")
        value = line.get("text")
        if not isinstance(value, str) or not value.strip() or any(c in value for c in "\r\n\t"):
            raise ValueError("Each text must be nonblank and contain no newlines or tabs")
        line.setdefault("color", "#F4F5F7")
        rgb(line["color"])
        if "color_end" in line:
            rgb(line["color_end"])
        if "font_size" in line and (type(line["font_size"]) is not int or not 1 <= line["font_size"] <= 4096):
            raise ValueError("Line font_size must be an integer between 1 and 4096")
        if "initial_rotation_deg" in line:
            angle = line["initial_rotation_deg"]
            if type(angle) not in (int, float) or not math.isfinite(angle) or not -3600 <= angle <= 3600:
                raise ValueError("Line initial_rotation_deg must be finite and between -3600 and 3600")
    if cfg.get("font_path"):
        font = Path(cfg["font_path"]).expanduser()
        font = font if font.is_absolute() else path.parent / font
    else:
        candidates = ["/System/Library/Fonts/STHeiti Medium.ttc",
                      "/System/Library/Fonts/PingFang.ttc",
                      "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
                      "C:/Windows/Fonts/msyh.ttc"]
        font = next((Path(p) for p in candidates if Path(p).is_file()), None)
    if font is None or not font.is_file():
        raise ValueError("No Chinese-capable default font found; provide font_path")
    cfg["font_path"] = str(font.resolve())
    return cfg


class Scene:
    def __init__(self, cfg):
        self.cfg = cfg
        self.layers = []
        for line in cfg["lines"]:
            font = ImageFont.truetype(cfg["font_path"], line.get("font_size", cfg["font_size"]), index=cfg["font_index"])
            left, top, right, bottom = font.getbbox(line["text"])
            w, h = right - left + 8, bottom - top + 8
            if w > cfg["width"] * 0.8:
                raise ValueError("Text exceeds 80% canvas width; split lines or reduce font_size")
            layer = Image.new("RGBA", (w, h))
            ImageDraw.Draw(layer).text((4 - left, 4 - top), line["text"], font=font,
                                      fill=rgb(line["color"]) + (255,))
            tiles = []
            if cfg["grid"]:
                for row in range(3):
                    for col in range(3):
                        x0, x1 = col * w // 3, (col + 1) * w // 3
                        y0, y1 = row * h // 3, (row + 1) * h // 3
                        tiles.append((layer.crop((x0, y0, x1, y1)),
                                      (x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - h / 2,
                                      col - 1, row - 1))
            else:
                tiles.append((layer, 0, 0, 0, 0))
            self.layers.append((layer, tiles))
        total_h = sum(layer.height for layer, _ in self.layers) + cfg["line_gap"] * (len(self.layers) - 1)
        if total_h > cfg["height"] * 0.8:
            raise ValueError("Text group exceeds 80% canvas height; reduce font size or line gap")
        y = (cfg["height"] - total_h) / 2
        self.centers = []
        for layer, _ in self.layers:
            self.centers.append((cfg["width"] / 2, y + layer.height / 2))
            y += layer.height + cfg["line_gap"]

    def tint(self, image, line, local):
        if "color_end" not in line:
            return image
        u = max(0.0, min(1.0, (local - self.cfg["color_start_s"]) / self.cfg["color_duration_s"]))
        # Smoothstep makes both the start and end of a color transition gentle.
        u = u * u * (3 - 2 * u)
        color = tuple(round(a + (b - a) * u) for a, b in zip(rgb(line["color"]), rgb(line["color_end"])))
        result = Image.new("RGBA", image.size, color + (255,))
        result.putalpha(image.getchannel("A"))
        return result

    def frame(self, t, alpha=False):
        c = self.cfg
        color = (0, 0, 0, 0) if alpha else rgb(c["background"]) + (255,)
        canvas = Image.new("RGBA", (c["width"], c["height"]), color)
        for i, ((layer, tiles), (cx, cy)) in enumerate(zip(self.layers, self.centers)):
            line = c["lines"][i]
            local = t - i * c["stagger_s"]
            if local < 0:
                continue
            u = min(1.0, local / c["duration_s"])
            remaining = (1.0 - u) ** 3
            opacity = min(1.0, local / c["fade_s"]) if c["fade_s"] else 1.0
            if opacity == 0:
                continue
            if u >= 1:
                canvas.alpha_composite(self.tint(layer, line, local), (round(cx - layer.width / 2), round(cy - layer.height / 2)))
                continue
            angle = line.get("initial_rotation_deg", c["initial_rotation_deg"]) * remaining
            radians = math.radians(angle)
            co, si = math.cos(radians), math.sin(radians)
            distance = c["width"] * c["scatter_ratio"] * remaining
            for tile, dx, dy, gx, gy in tiles:
                x, y = dx + gx * distance, dy + gy * distance
                px, py = cx + co * x + si * y, cy - si * x + co * y
                rotated = tile.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
                rotated = self.tint(rotated, line, local)
                if opacity < 1:
                    rotated.putalpha(rotated.getchannel("A").point(lambda v: round(v * opacity)))
                canvas.alpha_composite(rotated, (round(px - rotated.width / 2), round(py - rotated.height / 2)))
        return canvas


def render(cfg, output, alpha, overwrite):
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise ValueError(f"Missing dependency: {tool}")
    extension = ".mov" if alpha else ".mp4"
    if output.suffix.lower() != extension:
        raise ValueError(f"Output must end with {extension}")
    report_path = output.with_suffix(".render.json")
    if not overwrite and (output.exists() or report_path.exists()):
        raise ValueError("Output or report exists; select another name or pass --overwrite")
    scene = Scene(cfg)
    total = cfg["duration_s"] + (len(cfg["lines"]) - 1) * cfg["stagger_s"] + cfg["hold_s"]
    frames = math.ceil(total * cfg["fps"] - 1e-9)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".spiral-", dir=output.parent) as tmp:
        temp_output = Path(tmp) / ("render" + extension)
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba",
               "-s:v", f'{cfg["width"]}x{cfg["height"]}', "-r", str(cfg["fps"]),
               "-i", "pipe:0", "-an"]
        if alpha:
            cmd += ["-c:v", "prores_ks", "-profile:v", "4", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16"]
        else:
            cmd += ["-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        cmd += [str(temp_output)]
        with (Path(tmp) / "ffmpeg.log").open("w+b") as log:
            process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log)
            try:
                for n in range(frames):
                    process.stdin.write(scene.frame(n / cfg["fps"], alpha).tobytes())
                process.stdin.close()
                code = process.wait()
            except BaseException:
                process.kill()
                process.wait()
                process.stdin.close()
                log.seek(0)
                error = log.read().decode(errors="replace")
                if error:
                    print(error)
                raise
            if code:
                log.seek(0)
                raise RuntimeError(log.read().decode(errors="replace"))
        probe = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
            "stream=width,height,r_frame_rate,nb_frames,pix_fmt,codec_name:format=duration",
            "-of", "json", str(temp_output)], text=True))
        stream = probe["streams"][0]
        if (stream["width"], stream["height"], int(stream["nb_frames"])) != (cfg["width"], cfg["height"], frames):
            raise RuntimeError("Encoded video dimensions or frame count do not match recipe")
        if abs(float(probe["format"]["duration"]) - frames / cfg["fps"]) > 1 / cfg["fps"]:
            raise RuntimeError("Encoded duration does not match recipe")
        temp_output.replace(output)
    report = {"recipe": cfg, "output": str(output), "alpha": alpha, "audio": False,
              "easing": "1-(1-u)^3", "color_easing": "u*u*(3-2*u)", "grid_scope": "each text line" if cfg["grid"] else "disabled",
              "ideal_duration_s": total, "frames": frames, "encoded_duration_s": frames / cfg["fps"],
              "line_timing": [{"text": line["text"], "start_s": i * cfg["stagger_s"],
                               "end_s": i * cfg["stagger_s"] + cfg["duration_s"]}
                              for i, line in enumerate(cfg["lines"])], "probe": probe}
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "report": str(report_path), "frames": frames,
                      "duration_s": frames / cfg["fps"], "alpha": alpha}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--alpha", action="store_true", help="Export a transparent ProRes 4444 MOV")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    try:
        render(read_config(args.config.resolve()), args.output.resolve(), args.alpha, args.overwrite)
    except (ValueError, OSError, RuntimeError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Render failed: {exc}\n")


if __name__ == "__main__":
    main()
