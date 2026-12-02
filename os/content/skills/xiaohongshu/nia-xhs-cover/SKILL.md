---
name: nia-xhs-cover
description: 为Nia小红书按栏目制作或修改封面，接收已有标题、内容承诺和真人/产品素材，输出可编辑HTML、封面图与缩略图。作为总内容流程的封面环节自动接续。
---

# nia-xhs-cover

## 描述

小红书封面生成与修改工具。自动接收内容入口已有的受众、核心承诺、系列、媒介、标题、可用肖像证据和状态，无需用户重新记忆名字或再做选题。

## 工作方式

1. **输入契约**：受众 / 核心承诺 / 系列 / 媒介 / 标题 / 可用肖像证据 / 状态
2. **三栏对应构图**：根据系列类型（surf / explain / build）匹配对应布局模板
3. **运行脚本**：生成可编辑的 HTML 封面文件
4. **实际浏览器导出**：导出 PNG 和手机缩略图预览
5. **文字溢出与来源核验**：检查标题是否适配 270x360 缩略图，核对引用来源

## 注意事项

- 脚本完整不等于审美通过
- 无后台数据支持，不承诺点击率提升
- 真人照片仅在用户本地运行时传入，不打包到仓库
- 封面使用原生 HTML/CSS 排版，保持原图原色
- 不生成或修改人物像素
- 如需换背景/抠图/人物改造，需另外调用 imagegen 工具
- PNG 由实际浏览器截图导出，不由程序伪造 UI

## 交付内容

- 可编辑 HTML 文件
- 本地素材（如有）
- PNG 导出（需浏览器环境）
- 缩略图预览
- manifest.json 元数据

## 参考文档

- `references/input.md` - 输入规范与字段说明
- `scripts/render_cover.py` - 封面渲染脚本

## 使用方式

```bash
python3 scripts/render_cover.py --input spec.json --output out-dir
```

输出目录将包含 cover.html、处理后的 spec.json、manifest.json 和 assets 文件夹。

实际导出：`python3 scripts/export_cover.py --directory out-dir`。需要本机Playwright及Chromium；缺依赖时如实报告，不声称PNG已生成。先生成再运行浏览器导出。图文正文由主入口的 `scripts/render_publication.py` 负责，封面Skill不重写正文选题。
