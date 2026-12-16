import html
import base64
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import urlsplit
import json
LAYOUTS={"evidence-graph","comparison-matrix","research-swimlane"}

STYLE = """
.analysis-page{padding:50px;gap:0;color:#111;font-family:system-ui,-apple-system,sans-serif}
.analysis-page h1{font-size:58px;line-height:1.2;font-weight:700;margin:0 0 20px;white-space:pre-line}
.analysis-page .lead{font-size:28px;line-height:1.45;margin:0 0 40px;color:#111}
.analysis-page header{font-size:22px;color:#53565B;margin-bottom:10px}
.analysis-page footer{font-size:20px;margin-top:40px;color:#53565B}
.sources{margin:20px 0}.source-item{margin:8px 0}.source-link{color:#111;text-decoration:underline;word-wrap:break-word}
.note{margin-top:15px;font-style:italic}
.grid-2col{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin:30px 0}
.node-card{border:2px solid #111;padding:20px;background:white}.node-card.hypothesis{border-style:dashed}
.node-header{font-weight:700;font-size:24px;margin-bottom:10px}
.node-status{display:inline-block;padding:4px 10px;font-size:16px;margin-bottom:10px;background:#F7F7F7;border-radius:4px}
.node-detail{font-size:20px;line-height:1.4;margin-bottom:10px}
.node-reasoning{font-size:18px;color:#53565B;margin-top:8px}
.node-sources{font-size:16px;color:#53565B;margin-top:8px}
.edge-card{padding:15px;background:#F7F7F7;border-left:4px solid #E7CCD9}
.edge-label{font-weight:600;font-size:20px;margin-bottom:6px}
.edge-type{font-size:18px;color:#53565B;margin-bottom:6px}
.edge-sources{font-size:16px;color:#53565B}
table.comparison,table.swimlane{width:100%;border-collapse:collapse;margin:30px 0;font-size:20px}
table.comparison th,table.comparison td,table.swimlane th,table.swimlane td{border:2px solid #111;padding:15px;text-align:left;vertical-align:top}
table.comparison th,table.swimlane th{background:#F7F7F7;font-weight:700}
.implication-row{background:#E7CCD9;font-style:italic}
.cell-sources{font-size:16px;color:#53565B;margin-top:8px}
.status-badge{display:inline-block;padding:3px 8px;font-size:16px;border-radius:3px;margin-left:8px}
.status-done{background:#E7CCD9}.status-planned{background:#F7F7F7;border:1px dashed #53565B}.status-unknown{background:#F7F7F7}
.dependencies{margin:20px 0}.dep-item{padding:12px;background:#F7F7F7;margin:8px 0;border-left:3px solid #111}
.ip-callout{display:flex;gap:15px;align-items:flex-start;margin:30px 0;padding:20px;background:#F7F7F7;border-left:4px solid #E7CCD9}
.ip-image{width:100px;height:100px;object-fit:contain;flex-shrink:0}
.ip-bubble{flex:1}.ip-says{font-size:22px;line-height:1.4;font-weight:600}.ip-target{font-size:18px;color:#53565B;margin-top:8px}

"""

def validate_url(url):
    if not isinstance(url,str) or any(c.isspace() for c in url):raise ValueError('invalid URL')
    u=urlsplit(url)
    if u.scheme not in ('http','https') or not u.hostname or u.username or u.password:raise ValueError('URL requires credential-free HTTP(S) host')


def validate_page(p):
    if not isinstance(p, dict):
        raise ValueError("Page must be dict")
    for f in ['layout', 'title', 'answer', 'page_contract', 'sources']:
        if f not in p:
            raise ValueError(f"Missing: {f}")
    if p['layout'] not in ['evidence-graph', 'comparison-matrix', 'research-swimlane']:
        raise ValueError(f"Invalid layout: {p['layout']}")
    def shape(v):
        if isinstance(v,dict):
            for key,value in v.items():
                if key in ('id','label','text','title','answer','detail','criterion','implication','action','artifact','actor','says','target','image','role','evidence_label','note') and (not isinstance(value,str) or not value.strip()):raise ValueError('invalid text '+key)
                shape(value)
        elif isinstance(v,list):
            for value in v:shape(value)
    shape(p)
    pc = p['page_contract']
    if not isinstance(pc, dict):
        raise ValueError("page_contract must be dict")
    for f in ['question', 'takeaway', 'new_information']:
        if not isinstance(pc.get(f),str) or not pc[f].strip():
            raise ValueError(f"page_contract missing: {f}")
    sources = p['sources']
    if not sources or not isinstance(sources, list):
        raise ValueError("sources must be non-empty list")
    seen = set()
    for s in sources:
        if not isinstance(s, dict) or 'id' not in s or 'label' not in s or 'url' not in s:
            raise ValueError("Source missing fields")
        if s['id'] in seen:
            raise ValueError(f"Duplicate source ID: {s['id']}")
        seen.add(s['id'])
        validate_url(s['url'])
    source_ids = seen
    if 'ip' in p and p['ip']:
        ip = p['ip']
        if not isinstance(ip, dict):
            raise ValueError("ip must be dict")
        for f in ['variant', 'image', 'role', 'says', 'target']:
            if f not in ip:
                raise ValueError(f"ip missing: {f}")
        if ip['role'] not in ('guide','question','reviewer'):raise ValueError('invalid IP role')
        if ip['variant'] not in ['A', 'B', 'NeoOS2']:
            raise ValueError("unknown IP variant")
        if not ip['says'] or len(ip['says']) > 55:
            raise ValueError("ip says must be 1-55 chars")
        if not ip['target']:
            raise ValueError("ip target must be non-empty")
    if p['layout'] == 'evidence-graph':
        _validate_evidence_graph(p, source_ids)
    elif p['layout'] == 'comparison-matrix':
        _validate_comparison_matrix(p, source_ids)
    else:
        _validate_research_swimlane(p, source_ids)

def _validate_evidence_graph(p, source_ids):
    if 'nodes' not in p or 'edges' not in p:
        raise ValueError("evidence-graph needs nodes and edges")
    if p.get('graph_shape','grid') not in ('grid','fan-in'):raise ValueError('unknown graph_shape')
    nodes = p['nodes']
    if not isinstance(nodes, list) or not 3 <= len(nodes) <= 6:
        raise ValueError("nodes must be 3-6 items")
    node_ids = set()
    for n in nodes:
        if not isinstance(n, dict):
            raise ValueError("Node must be dict")
        for f in ['id', 'label', 'detail', 'status', 'source_ids']:
            if f not in n:
                raise ValueError(f"Node missing: {f}")
        if n['id'] in node_ids:
            raise ValueError(f"Duplicate node ID: {n['id']}")
        node_ids.add(n['id'])
        if len(n['label']) > 25 or len(n['detail']) > 85:
            raise ValueError("Node text too long")
        if n['status'] not in ['fact', 'inference', 'opinion', 'unknown']:
            raise ValueError(f"Invalid status: {n['status']}")
        if not isinstance(n['source_ids'], list):
            raise ValueError("source_ids must be list")
        if n['status'] in ['fact', 'opinion'] and not n['source_ids']:
            raise ValueError(f"{n['status']} needs sources")
        for sid in n['source_ids']:
            if sid not in source_ids:
                raise ValueError(f"Unknown source: {sid}")
        if n['status'] == 'inference':
            if not n['source_ids'] or not isinstance(n.get('reasoning'),str) or not n['reasoning'].strip() or len(n['reasoning']) > 80:
                raise ValueError("inference needs reasoning ≤80")
    edges = p['edges']
    if not isinstance(edges, list) or not 2 <= len(edges) <= 8:
        raise ValueError("edges must be 2-8 items")
    has_non_seq = False
    for e in edges:
        if not isinstance(e, dict):
            raise ValueError("Edge must be dict")
        for f in ['from', 'to', 'type', 'label', 'source_ids']:
            if f not in e:
                raise ValueError(f"Edge missing: {f}")
        if e['from'] not in node_ids or e['to'] not in node_ids:
            raise ValueError("Edge references unknown node")
        valid = ['supports', 'contradicts', 'enables', 'constrains', 'hypothesis', 'sequence', 'causes']
        if e['type'] not in valid:
            raise ValueError(f"Invalid edge type: {e['type']}")
        if e['type'] != 'sequence':
            has_non_seq = True
        if len(e['label']) > 28:
            raise ValueError("Edge label too long")
        if not isinstance(e['source_ids'], list):
            raise ValueError("edge source_ids must be list")
        for sid in e['source_ids']:
            if sid not in source_ids:
                raise ValueError(f"Unknown source: {sid}")
        if e['type'] == 'causes':
            if not e['source_ids'] or 'causal_basis' not in e or not e['causal_basis']:
                raise ValueError("causes needs source_ids + causal_basis")
    if not has_non_seq:
        raise ValueError("Need at least one non-sequence edge")
    if 'ip' in p and p['ip'] and p['ip']['target'] not in node_ids:
        raise ValueError(f"IP target not found: {p['ip']['target']}")

def _validate_comparison_matrix(p, source_ids):
    if 'columns' not in p or 'rows' not in p:
        raise ValueError("comparison-matrix needs columns and rows")
    cols = p['columns']
    if not isinstance(cols, list) or not 2 <= len(cols) <= 3:
        raise ValueError("columns must be 2-3 items")
    for c in cols:
        if not isinstance(c, str) or len(c) > 15:
            raise ValueError("Column ≤15 chars")
    rows = p['rows']
    if not isinstance(rows, list) or not 2 <= len(rows) <= 5:
        raise ValueError("rows must be 2-5 items")
    row_ids = set()
    for r in rows:
        if not isinstance(r, dict):
            raise ValueError("Row must be dict")
        for f in ['id', 'criterion', 'cells', 'implication']:
            if f not in r:
                raise ValueError(f"Row missing: {f}")
        if r['id'] in row_ids:
            raise ValueError(f"Duplicate row ID: {r['id']}")
        row_ids.add(r['id'])
        if len(r['criterion']) > 18 or len(r['implication']) > 65:
            raise ValueError("Row text too long")
        cells = r['cells']
        if not isinstance(cells, list) or len(cells) != len(cols):
            raise ValueError(f"Cells must match columns: {len(cols)}")
        for c in cells:
            if not isinstance(c, dict) or 'text' not in c or 'source_ids' not in c:
                raise ValueError("Cell needs text, source_ids")
            if len(c['text']) > 65:
                raise ValueError("Cell text too long")
            if not isinstance(c['source_ids'], list):
                raise ValueError("cell source_ids must be list")
            for sid in c['source_ids']:
                if sid not in source_ids:
                    raise ValueError(f"Unknown source: {sid}")
    if 'ip' in p and p['ip'] and p['ip']['target'] not in row_ids:
        raise ValueError(f"IP target not found: {p['ip']['target']}")

def _validate_research_swimlane(p, source_ids):
    if 'stages' not in p or 'lanes' not in p:
        raise ValueError("research-swimlane needs stages and lanes")
    stages = p['stages']
    if not isinstance(stages, list) or not 2 <= len(stages) <= 3:
        raise ValueError("stages must be 2-3 items")
    for s in stages:
        if not isinstance(s, str) or len(s) > 15:
            raise ValueError("Stage ≤15 chars")
    lanes = p['lanes']
    if not isinstance(lanes, list) or not 2 <= len(lanes) <= 3:
        raise ValueError("lanes must be 2-3 items")
    lane_ids = set()
    for ln in lanes:
        if not isinstance(ln, dict):
            raise ValueError("Lane must be dict")
        for f in ['id', 'actor', 'cells']:
            if f not in ln:
                raise ValueError(f"Lane missing: {f}")
        if ln['id'] in lane_ids:
            raise ValueError(f"Duplicate lane ID: {ln['id']}")
        lane_ids.add(ln['id'])
        if len(ln['actor']) > 15:
            raise ValueError("Actor ≤15 chars")
        cells = ln['cells']
        if not isinstance(cells, list) or len(cells) != len(stages):
            raise ValueError(f"Cells must match stages: {len(stages)}")
        for c in cells:
            if not isinstance(c, dict):
                raise ValueError("Cell must be dict")
            for f in ['action', 'artifact', 'status', 'source_ids']:
                if f not in c:
                    raise ValueError(f"Cell missing: {f}")
            if len(c['action']) > 50 or len(c['artifact']) > 50:
                raise ValueError("Cell text too long")
            if c['status'] not in ['done', 'planned', 'unknown']:
                raise ValueError(f"Invalid status: {c['status']}")
            if not isinstance(c['source_ids'], list):
                raise ValueError("cell source_ids must be list")
            for sid in c['source_ids']:
                if sid not in source_ids:
                    raise ValueError(f"Unknown source: {sid}")
    if 'dependencies' in p and p['dependencies']:
        deps = p['dependencies']
        if not isinstance(deps, list) or len(deps) > 4:
            raise ValueError("dependencies must be ≤4")
        for d in deps:
            if not isinstance(d, dict):
                raise ValueError("Dependency must be dict")
            for f in ['from', 'to', 'label']:
                if f not in d:
                    raise ValueError(f"Dependency missing: {f}")
            for ref in (d['from'],d['to']):
                if not isinstance(ref,str) or '/' not in ref:raise ValueError('handoff needs lane/stageIndex')
                lane,num=ref.rsplit('/',1)
                if lane not in lane_ids or not num.isdigit() or int(num)>=len(stages):raise ValueError('unknown handoff cell')
            if len(d['label']) > 50:
                raise ValueError("Dependency label too long")
    if 'ip' in p and p['ip'] and p['ip']['target'] not in lane_ids:
        raise ValueError(f"IP target not found: {p['ip']['target']}")

def _embed_image(path, input_dir):
    full = Path(input_dir) / path
    if not full.is_file() or full.suffix.lower() not in ('.png','.jpg','.jpeg','.webp'):
        raise ValueError(f"Image not found: {path}")
    mime = {'png': 'image/png', 'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'webp': 'image/webp'}.get(full.suffix.lower().lstrip('.'), 'image/png')
    with open(full, 'rb') as f:
        data = base64.b64encode(f.read()).decode('utf-8')
    return f'data:{mime};base64,{data}'

def _render_evidence_graph(p, input_dir):
    encoded=html.escape(json.dumps(p["edges"],ensure_ascii=False),quote=True)
    shape=' fan-in' if p.get('graph_shape')=='fan-in' else ''
    parts = ['<div class="argument-graph'+shape+'" data-edges="'+encoded+'"><svg aria-hidden="true"></svg>']
    for i, n in enumerate(p['nodes'], 1):
        hyp = ' hypothesis' if any(e['type'] == 'hypothesis' and e['to'] == n['id'] for e in p['edges']) else ''
        parts.append(f'<div class="node-card{hyp}" data-node-id="{html.escape(n["id"])}">')
        parts.append(f'<div class="node-header">{i}. {html.escape(n["label"])}</div>')
        status_map = {'fact': '事实', 'inference': '推断', 'opinion': '观点', 'unknown': '未知'}
        parts.append(f'<div class="node-status">{status_map[n["status"]]}</div>')
        parts.append(f'<div class="node-detail">{html.escape(n["detail"])}</div>')
        if n['status'] == 'inference' and 'reasoning' in n:
            parts.append(f'<div class="node-reasoning">推理：{html.escape(n["reasoning"])}</div>')
        if n['source_ids']:
            parts.append(f'<div class="node-sources">来源：{", ".join(html.escape(str(s)) for s in n["source_ids"])}</div>')
        parts.append('</div>')
    parts.append('</div><div class="graph-legend">实线：有来源的关系　虚线：待验证假设；箭头旁标明关系与来源。</div>')
    return ''.join(parts)

def _render_comparison_matrix(p, input_dir):
    parts = ['<table class="comparison"><thead><tr><th>标准</th>']
    for c in p['columns']:
        parts.append(f'<th>{html.escape(c)}</th>')
    parts.append('</tr></thead><tbody>')
    for r in p['rows']:
        parts.append(f'<tr data-node-id="{html.escape(r["id"])}"><td><strong>{html.escape(r["criterion"])}</strong></td>')
        for c in r['cells']:
            parts.append(f'<td>{html.escape(c["text"])}')
            if c['source_ids']:
                parts.append(f'<div class="cell-sources">来源：{", ".join(html.escape(str(s)) for s in c["source_ids"])}</div>')
            parts.append('</td>')
        parts.append('</tr>')
        parts.append(f'<tr class="implication-row"><td colspan="{len(p["columns"]) + 1}">启示：{html.escape(r["implication"])}</td></tr>')
    parts.append('</tbody></table>')
    return ''.join(parts)

def _render_research_swimlane(p, input_dir):
    parts = ['<table class="swimlane"><thead><tr><th>参与者</th>']
    for s in p['stages']:
        parts.append(f'<th>{html.escape(s)}</th>')
    parts.append('</tr></thead><tbody>')
    for ln in p['lanes']:
        parts.append(f'<tr data-node-id="{html.escape(ln["id"])}"><td><strong>{html.escape(ln["actor"])}</strong></td>')
        for c in ln['cells']:
            parts.append(f'<td><div><strong>行动：</strong>{html.escape(c["action"])}</div>')
            parts.append(f'<div><strong>产出：</strong>{html.escape(c["artifact"])}</div>')
            status_map = {'done': '完成', 'planned': '计划中', 'unknown': '未知'}
            parts.append(f'<span class="status-badge status-{c["status"]}">{status_map[c["status"]]}</span>')
            if c['source_ids']:
                parts.append(f'<div class="cell-sources">来源：{", ".join(html.escape(str(s)) for s in c["source_ids"])}</div>')
            parts.append('</td>')
        parts.append('</tr>')
    parts.append('</tbody></table>')
    if p.get('dependencies'):
        parts.append('<div class="dependencies">')
        actors={ln['id']:ln['actor'] for ln in p['lanes']}
        for d in p['dependencies']:
            actor_from=actors[d['from'].rsplit('/',1)[0]];actor_to=actors[d['to'].rsplit('/',1)[0]]
            parts.append(f'<div class="dep-item">{html.escape(actor_from)} → {html.escape(actor_to)}：{html.escape(d["label"])}</div>')
        parts.append('</div>')
    return ''.join(parts)

def _render_ip(ip, input_dir):
    if not ip:
        return ''
    img = _embed_image(ip['image'], input_dir)
    return f'<div class="ip-callout" data-ip-target="{html.escape(ip["target"])}"><img src="{img}" alt="讲解角色" class="ip-image"><div class="ip-bubble"><div class="ip-says">{html.escape(ip["says"])}</div><div class="ip-target">{ {"guide":"看这里", "question":"追问这一处", "reviewer":"核验这一处"}[ip["role"]] }</div></div></div>'

def render_page(p, index, series, phase, input_dir):
    validate_page(p)
    series_map = {'surf': 'AI冲浪速报', 'explain': '文科生拆AI', 'build': 'Build in Public'}
    series_cn = series_map.get(series, series)
    parts = [f'<section class="wrapper"><article class="publication-page analysis-page layout-{p["layout"]}" data-page="{index}">']
    parts.append(f'<header>{html.escape(series_cn)} · {html.escape(p.get("evidence_label","结构验版"))}</header>')
    parts.append(f'<h1>{html.escape(p["title"])}</h1>')
    parts.append(f'<div class="lead">{html.escape(p["answer"])}</div>')
    if p['layout'] == 'evidence-graph':
        parts.append(_render_evidence_graph(p, input_dir))
    elif p['layout'] == 'comparison-matrix':
        parts.append(_render_comparison_matrix(p, input_dir))
    else:
        parts.append(_render_research_swimlane(p, input_dir))
    if p.get('ip'):
        parts.append(_render_ip(p['ip'], input_dir))
    parts.append('<footer><div class="sources"><strong>信息来源：</strong>')
    for s in p['sources']:
        parts.append(f'<div class="source-item">[{html.escape(str(s["id"]))}] {html.escape(s["label"])}<a href="{html.escape(s["url"])}" class="source-link">↗ 原文</a></div>')
    parts.append('</div>')
    if p.get('note'):
        parts.append(f'<div class="note">{html.escape(p["note"])}</div>')
    parts.append('</footer></article></section>')
    return ''.join(parts)

STYLE += """
.analysis-page{line-height:1.45;background:var(--paper);overflow:visible}
.analysis-page header{display:flex;justify-content:space-between;border-bottom:4px solid var(--ink);padding-bottom:16px;margin-bottom:26px}
.analysis-page h1{font-size:62px;font-weight:650;letter-spacing:-1px}
.analysis-page .lead{font-size:30px;margin-bottom:18px}
.analysis-page footer{margin-top:auto;padding-top:16px}
.analysis-page .sources{display:flex;flex-wrap:wrap;gap:8px 18px;margin:8px 0;font-size:20px;line-height:1.4}
.analysis-page .source-item{margin:0;max-width:100%}.analysis-page .note{font-size:22px;font-style:normal;line-height:1.4}
.analysis-page .grid-2col{margin:15px 0;gap:18px}
.node-header{font-size:32px;line-height:1.25}.node-detail{font-size:28px}.node-status,.node-sources,.cell-sources,.edge-sources{font-size:21px}.node-reasoning{font-size:23px}
.edge-label{font-size:26px}.edge-type{font-size:24px}
.analysis-page table{font-size:28px;line-height:1.45;margin:18px 0;table-layout:fixed}
.analysis-page table th:first-child,.analysis-page table td:first-child{width:155px}
.analysis-page table td,.analysis-page table th{padding:16px 14px;overflow-wrap:anywhere;border-color:var(--grey)}
.analysis-page table th{border-top:5px solid var(--ink)}
.implication-row{background:#F0E8EE;font-style:normal}.implication-row td{font-size:25px!important}
.status-badge{font-size:21px}.dependencies{font-size:24px;line-height:1.4}.dep-item{padding:10px}
.ip-callout{margin:18px 0;align-items:center;padding:14px 18px;background:var(--white)}.ip-image{width:125px;height:115px}.ip-says{font-size:29px}.ip-target{font-size:22px}
.analysis-page [data-ip-highlight]{border-color:#9E798E;box-shadow:inset 5px 0 #E7CCD9}
.argument-graph{position:relative;display:grid;grid-template-columns:1fr 1fr;gap:94px 60px;margin:20px 0 14px}
.argument-graph .node-card{position:relative;z-index:1;min-width:0;background:var(--white);padding:18px;border:2px solid var(--grey)}
.argument-graph svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none}
.argument-graph .graph-label{font-family:var(--font);font-size:21px;fill:var(--ink);paint-order:stroke;stroke:var(--paper);stroke-width:9px;stroke-linejoin:round}
.graph-legend{font-size:22px;color:var(--muted);margin-bottom:15px}
"""

STYLE += """
.publication-page.analysis-page{padding:50px;gap:0}
.analysis-page .lead{max-width:none;width:100%;margin-bottom:14px}
.analysis-page .node-card{padding:16px}.analysis-page .node-header{font-size:31px;margin-bottom:6px}.analysis-page .node-status{padding:0 6px;margin-bottom:6px}
.analysis-page .node-detail{margin-bottom:5px}.analysis-page .node-reasoning{margin-top:5px}.analysis-page .node-sources{margin-top:5px}
.analysis-page .ip-callout{margin:14px 0;padding:10px 16px}.analysis-page .ip-image{height:95px;width:105px}
.analysis-page .graph-legend{margin-bottom:5px;font-size:21px}
.analysis-page .sources{margin:4px 0}.analysis-page .note{margin-top:8px}
.analysis-page table{margin:14px 0}.analysis-page table td,.analysis-page table th{padding:13px 12px}
.analysis-page .dependencies{margin:10px 0}.analysis-page .dep-item{font-size:23px;padding:8px;margin:5px 0}
"""

STYLE += """
.argument-graph.fan-in{grid-template-columns:repeat(3,minmax(0,1fr));gap:105px 22px}
.argument-graph.fan-in .node-card:last-child{grid-column:1/-1}
.argument-graph.fan-in .node-header{font-size:29px}
"""
