"""中文编辑校对工具，识别空泛套话和模板化表达。

>>> inspect_copy("总之，我们期待美好未来。")
[{'line': 1, 'match': '总之，我们期待', 'reason': '空泛结语'}]

>>> inspect_copy("首先，让我来解释一下这个问题。")
[{'line': 1, 'match': '首先，让我来解释一下', 'reason': '套话开头'}]

>>> inspect_copy("我们保证100%满足您的需求。")
[{'line': 1, 'match': '保证100%', 'reason': '绝对承诺，请核实依据'}]

>>> inspect_copy("然而，值得注意的是这个问题很重要。")
[{'line': 1, 'match': '然而，值得注意的是', 'reason': '模板化转折'}]

>>> inspect_copy("我们要学习、要进步、要成长、要努力。")
[{'line': 1, 'match': '要学习、要进步、要成长、要努力', 'reason': '重复排比'}]
"""

import re

def inspect_copy(text):
    """检查文本中的空泛表达和套话，返回问题列表。"""
    results = []
    lines = text.split('\n')

    patterns = {
        '空泛结语': [
            r'总之[^。！？]{0,36}期待', r'总而言之[^。！？]{0,36}未来', r'最后[^。！？]{0,36}祝[^。！？]{0,36}顺利',
            r'综上所述[^。！？]{0,36}美好', r'让我们[^。！？]{0,36}携手[^。！？]{0,36}共创', r'展望[^。！？]{0,36}光明'
        ],
        '套话开头': [
            r'^(首先|其次|再次|最后)，?让我[来]?[^。！？]{0,36}一下',
            r'^众所周知', r'^毋庸置疑', r'^不言而喻',
            r'^在[^。！？]{0,36}背景下', r'^随着[^。！？]{0,36}发展'
        ],
        '绝对承诺，请核实依据': [
            r'保证100%', r'绝对(能够|可以|会|保证)', r'完全满足[^。！？]{0,36}所有',
            r'一定(能够|可以|会)[^。！？]{0,36}所有', r'必然[^。！？]{0,36}成功', r'确保[^。！？]{0,36}完美'
        ],
        '模板化转折': [
            r'然而，?值得注意的是', r'但是，?我们必须认识到',
            r'不过，?需要指出的是', r'当然，?我们也要看到'
        ],
        '重复排比': [
            r'([要应需能])[\u4e00-\u9fa5]{1,5}(?:[，、]\1[\u4e00-\u9fa5]{1,5}){3,}'
        ]
    }
    fence = None
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if fence:
            if line.startswith(fence) and not line.strip(fence[0]):
                fence = None
            continue
        opening = re.match(r'(`{3,}|~{3,})', line)
        if opening:
            fence = opening[1]
            continue
        if not line or line.startswith(('>', '#')):
            continue
        line = re.sub(r'“[^”]*”|「[^」]*」|"[^"]*"|`[^`]*`', ' ', line)
        for reason, pattern_list in patterns.items():
            for pattern in pattern_list:
                if match := re.search(pattern, line):
                    results.append({'line': i, 'match': match.group(0), 'reason': reason})
                    break
    return results
