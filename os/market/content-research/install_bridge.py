"""Install only the research handoff extension into an existing Market skill."""
import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

START = '<!-- content-research-handoff:start -->'
END = '<!-- content-research-handoff:end -->'
SECTION = '''
## 内容研究交接

为 Nia 新快报、拆 AI 或 Build 的外部研究提供窄交接时，读取 [内容研究交接](references/content-research-handoff.md)。研究范围按问题定界，保留本技能的一手来源、原始口径、独立性、反证和冲突分析；单条内容不机械扩大为完整全球市场调查。输出 research-bundle.json 交给 Content 编辑与图示环节。

运行 `python3 <本目录>/scripts/content_handoff.py --input research-bundle.json`。它与 Content 的 research-check 使用同一校验器，PASS 仅表示结构完整，不证明真实性、分析深度或可发布；不取代作者判断，不自动执行发布。
'''


def install(target, backup):
    source = Path(__file__).resolve().parent
    target = Path(target).expanduser().resolve()
    skill = target / 'SKILL.md'
    if not skill.is_file():
        raise ValueError('An existing market-os-decision-research skill is required')
    text = skill.read_text()
    if START in text:
        before, rest = text.split(START, 1)
        if END not in rest:
            raise ValueError('Existing handoff marker is incomplete; preserve and review it')
        text = before + rest.split(END, 1)[1]
    writes = {
        'SKILL.md': text.rstrip() + '\n\n' + START + '\n' + SECTION.strip() + '\n' + END + '\n',
        'references/content-research-handoff.md': (source / 'bridge.md').read_text().replace('../../content/skills/xiaohongshu/nia-content-production/', '../../nia-content-production/'),
        'scripts/content_handoff.py': (source / 'content_handoff.py').read_text(),
    }
    backup = Path(backup).expanduser().resolve()
    for rel, content in writes.items():
        dest = target / rel
        if dest.is_file():
            old = backup / rel
            old.parent.mkdir(parents=True, exist_ok=True)
            if not old.exists():
                shutil.copy2(dest, old)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content)
    return {'installed': str(target), 'backup': str(backup), 'files': list(writes)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--market-skill', required=True)
    parser.add_argument('--backup', required=True)
    args = parser.parse_args()
    print(json.dumps(install(args.market_skill, args.backup), ensure_ascii=False, indent=2))
