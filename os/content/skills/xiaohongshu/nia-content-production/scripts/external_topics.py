"""Offline external story selection. Personal material has veto power only."""
from datetime import datetime, timezone
from functools import lru_cache
from hashlib import sha256
from ipaddress import ip_address
import re
import unicodedata
from urllib.parse import urlsplit, parse_qsl, urlencode

PROVIDERS = frozenset(('36kr', 'ifanr', 'wired', 'theverge', 'techcrunch', 'nexis-aihot',
                       'github_ai_updated', 'hn_official', 'ycombinator', 'arxiv_ai_official',
                       'public-editorial-check', 'nexis-community'))
ALIASES = {
    'kling': r'可灵|kling', 'anthropic-survey': r'(?:claude|anthropic).{0,32}(?:调查|survey|users.{0,20}request)',
    'skydive': r'skydive|openai.{0,20}chatgpt.{0,24}your computer',
    'gemini-agent': r'gemini *(?:ai +)?(?:智能体|agent)|gemini.{1,36}muse-like',
    'nocturne': r'nocturne[_ -]memory', 'seed3d': r'seed *3d', 'hyasr': r'混元.{0,6}语音|hy *asr',
    'agent-permission': r'agent.{0,14}权限|办事权限',
    'assistant-pair': r'(?:(?:claude|(?<![a-z])cc).{0,13}codex|codex.{0,13}(?:claude|cc))',
}
AI = re.compile(r'(?<![a-z])(?:ai|llms?|mcp|asr|gpt|agents?|claude|openai|gemini|codex|copilot|midjourney|chatgpt|anthropic)(?![a-z])|大模型|智能体|人工智能|可灵|混元|生成式|视频模型|语音识别', re.I)
NOISE = re.compile(r'早报[丨｜|]|晨报|晚报|创投|概念股|股价|持股|减持|证券|涨停|融资|注册资本|变更为|基金|股东|投资人|称公司|awesome[-_ ]|hiring', re.I)
TRACKING = {'f', 'from', 'ref', 'source', 'fbclid', 'gclid', 'spm'}


def url_key(raw):
    try:
        if not isinstance(raw, str) or re.search(r'[\s\\\x00-\x1f]', raw):
            return ''
        u = urlsplit(raw)
        host = (u.hostname or '').rstrip('.').removeprefix('www.')
        if u.scheme != 'https' or '.' not in host or u.username is not None or u.port not in (None, 443):
            return ''
        if '%' in host or host.endswith(('.local', '.internal')) or host.replace('.', '').isdigit():
            return ''
        try:
            ip_address(host)
            return ''
        except ValueError:
            pass
        if any(host == h or host.endswith('.'+h) for h in
               ('xiaohongshu.com', 'xhscdn.com', 'xhslink.cn', 'xhslink.com', 'localhost')):
            return ''
        pairs = parse_qsl(u.query, max_num_fields=64)
        if any(re.search(r'token|signature|secret|credential|api_key', k, re.I) for k, _ in pairs):
            return ''
        args = sorted((k, v) for k, v in pairs if not k.lower().startswith('utm_') and k.lower() not in TRACKING)
        path = u.path.rstrip('/')
        return host + (path.lower() if host == 'github.com' else path) + ('?'+urlencode(args) if args else '')
    except ValueError:
        return ''


@lru_cache(maxsize=4096)
def tokens(title):
    s = title.lower()
    terms = set(re.findall(r'[a-z][a-z\d_+.-]{2,}|\d+\.\d+', s))
    terms -= set('the with and for from are how why this that you what new ask show'.split())
    for chunk in re.findall('[一-龥]{2,}', s):
        terms.update(chunk[i:i+2] for i in range(len(chunk)-1))
    return frozenset(terms)


@lru_cache(maxsize=4096)
def event(title):
    s = re.sub(r'[-_—\s]+', ' ', unicodedata.normalize('NFKC', title).casefold())
    keys = {key for key, pat in ALIASES.items() if re.search(pat, s)}
    products = re.findall(r'gpt|claude|gemini|kling|可灵|midjourney|seed *3d|hy *asr|混元', s)
    if len(set(products)) >= 2 and re.search(r'\bvs\b|versus|对比|比较|哪个好|谁更|评测', s):
        return frozenset({'comparison:' + ':'.join(sorted(tokens(s)))})
    for brand, ver in re.findall(r'(gpt|claude|gemini|kling|可灵|midjourney|seed *3d|hy *asr|混元) *v?(\d+(?:\.\d+)*[a-z]?)', s):
        keys.add({'可灵': 'kling', '混元': 'hyasr'}.get(brand, brand.replace(' ', '')) + ':' + ver)
    if 'kling' in keys and re.search('图像|image generation', s) and not re.search('视频|video', s):
        keys.remove('kling')
        keys.add('kling-image')
    return frozenset(keys)


def similar(a, b):
    if not a or not b:
        return False
    if a.casefold() == b.casefold():
        return True
    one, two = event(a), event(b)
    if any(k.startswith('comparison:') for k in one | two):
        return one == two
    versions = [{k for k in group if ':' in k} for group in (one, two)]
    if all(versions) and versions[0].isdisjoint(versions[1]):
        return False
    if one & two:
        return True
    x, y = tokens(a), tokens(b)
    common = len(x & y)
    return common >= 3 and (common/len(x | y) >= .45 or common/min(len(x), len(y)) >= .76)


def eligible(row, now):
    try:
        age = (now - datetime.fromisoformat(str(row['signal_time']).replace('Z', '+00:00'))).total_seconds()
        return bool(row.get('source_id') in PROVIDERS and not row.get('profile_id') and not row.get('note_id')
                    and not re.search('personal|xiaohongshu|xhs|account', row.get('upstream') or '', re.I)
                    and row.get('origin') == 'live' and isinstance(row['target_os'], (tuple, list))
                    and 'content' in row['target_os'] and not row.get('archived')
                    and 0 <= age <= 7*86400 and isinstance(row['title'], str)
                    and 0 < len(row['title'].strip()) <= 500 and url_key(row['url']))
    except (ValueError, KeyError, TypeError, AttributeError):
        return False


def classify(r):
    t, summary = r['title'], r.get('summary') or ''
    if NOISE.search(t) or len(summary.strip()) < 32:
        return None
    if r['source_id'] == 'github_ai_updated':
        return 'build' if AI.search(t + ' ' + summary) else None
    if not AI.search(t) and not event(t):
        return None
    if event(t) & {'skydive', 'gemini-agent'}:
        return 'notes'
    if re.search('实作|教程|搭建|how to|implementation|show hn|构建|统一管理|使用.+实现', t, re.I):
        return 'build'
    if re.search(r'研究|拆解|评测|调查|为什么|怎么|盲测|排名|survey|ask hn|benchmark|evaluat|\?', t, re.I):
        return 'eval'
    if re.search('发布|上[线架]|推出|首发|更新|开放|launch|releas|introduc|preview', t, re.I):
        return 'notes'
    if r['source_id'] == 'arxiv_ai_official':
        return 'eval'
    return None


def rank(rows, history, now=None, used_urls=()):
    """One primary per event across lanes. Corroboration links are not independent proof."""
    now = now or datetime.now(timezone.utc)
    groups = {k: [] for k in ('notes', 'eval', 'build')}
    counts = dict(scanned=len(rows), ineligible=0, repeated=0, unrelated=0, history_excluded=0)
    used, accepted, seen = set(used_urls), [], set()
    candidates = []
    for r in rows:
        if not eligible(r, now):
            counts['ineligible'] += 1
            continue
        lane = classify(r)
        if not lane:
            counts['unrelated'] += 1
            continue
        if url_key(r['url']) in used or any(similar(r['title'], title) for title in history):
            counts['history_excluded'] += 1
            continue
        candidates.append((lane, r))
    for lane, r in sorted(candidates, key=lambda p: (str(p[1]['signal_time']), p[1]['url']), reverse=True):
        url = url_key(r['url'])
        other = next((x for x in accepted if similar(x['title'], r['title'])), None)
        if url in seen or other:
            counts['repeated'] += 1
            if other and url not in seen:
                other['coverage'].append(r)
        else:
            primary = dict(r, coverage=[])
            accepted.append(primary)
            groups[lane].append(primary)
        seen.add(url)
    return groups, counts


def evidence_hash(row):
    return sha256('\n'.join(str(row.get(k) or '') for k in ('id', 'url', 'title', 'summary')).encode()).hexdigest()


def shortlist(groups, now, angles=None, limit=3):
    """Surface a bounded set of different reader decisions. Unverified items stay leads."""
    angles = angles or {}
    result = {lane: [] for lane in groups}
    used_questions, used_entities = set(), set()
    patterns = [
        ('语音控制', r'skydive|语音操控', '口头叫停后，电脑还会执行下一步吗？', '用空白文档下达两步编辑指令，第一步后叫停并回放。'),
        ('代办', r'gemini *(?:智能体|agent)', '把比价交给助手，哪一步需要人接手？', '只查公开报价，标出需要登录、确认或付款之前的停点。'),
        ('接口', r'apiauto|接口测试', '换掉接口的必填字段，自动测试能发现吗？', '本地模拟两次返回，只删除一个必填字段，对照报错。'),
        ('权限', r'撤权|授权|权限|认证|access control|permissions?\b|credential|authentication', '撤销授权后，旧会话还能完成操作吗？', '用只读测试账号记录撤权前后同一请求的结果。'),
        ('成本', r'成本|价格|计费|cost|pricing|price', '算上重试，完成一次任务要花多少？', '固定验收标准，失败和返工也计入总成本。'),
        ('语音', r'语音识别|音频转写|transcrib|speech recognition|asr', '两个人抢话时，谁说了什么还能分清吗？', '拿带时间轴的双人录音，逐句对齐说话人和原文。'),
        ('视频', r'视频生成|生成视频|video generation', '同一段素材，换个镜头次序会怎样？', '只对调两个镜头，核对人物、动作与时间顺序。'),
        ('对照', r'盲测|排名|模型评测|benchmark|arena', '换成自己的任务，排名还成立吗？', '同输入隐藏工具名称，先写验收条件再比结果。'),
        ('隐私', r'local.llm|本地模型|端侧模型|离线模型', '断网后，输入和记录还留在本机吗？', '用无敏感内容的测试输入，离线重开并核对记录。'),
        ('工具', r'工作流|workflow|automation|断点|retry|中断', '流程中断后，哪一步会被执行两次？', '用沙盒任务模拟中断，恢复后清点重复产物。'),
        ('记忆', r'memory|记忆', '两次对话的要求冲突时，以哪次为准？', '只替换一个条件，在新对话里复查引用的版本。'),
        ('代码', r'coding|代码|编程|codex', '改对一个案例后，旧功能还正常吗？', '固定仓库与输入，对比改动前后的回归测试。'),
    ]
    for lane, rows in groups.items():
        options = []
        for row in rows:
            title = row['title']
            material = next((s for s in [row, *row['coverage']] if s['title'] in angles), row)
            seed = angles.get(material['title'])
            text = title + ' ' + (row.get('summary') or '')
            match = next(((k, q, a) for k, pat, q, a in patterns if re.search(pat, text, re.I)), None)
            if not seed and (not match or (lane == 'eval' and match[0] not in ('对照', '成本'))):
                continue
            tag, question, check = seed or match
            when = datetime.fromisoformat(str(row['signal_time']).replace('Z', '+00:00'))
            age = (now-when).total_seconds()/86400
            score = (2 if seed else 0) + min(2, len(row['coverage'])) + (1 if lane == 'build' and row['source_id'] == 'github_ai_updated' else 0) - age
            entry = dict(title=material['title'], url=material['url'], at=str(material['signal_time']),
                         source=urlsplit(material['url']).hostname, question=question, check=check, angle=tag,
                         references=[s['url'] for s in [row, *row['coverage']] if s['url'] != material['url']],
                         signal_id=material.get('id'), evidence_hash=evidence_hash(material))
            options.append((score, entry))
        for _, item in sorted(options, key=lambda o: o[0], reverse=True):
            key = item['question']
            entity = event(item['title'])
            if key in used_questions or entity & used_entities or any(x['angle'] == item['angle'] for x in result[lane]):
                continue
            if len(result[lane]) >= limit:
                break
            used_questions.add(key)
            used_entities.update(entity)
            result[lane].append(item)
    return result
