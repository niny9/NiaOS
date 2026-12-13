
import html
import re
from pathlib import Path
import publication_layouts as base
import analysis_layouts as analysis

STYLE = """
.publication-page.soft-editorial {
    background: #FAFAFA;
    color: #29262B;
    font-family: "PingFang SC", "Helvetica Neue", sans-serif;
    font-weight: 400;
    font-size: 30px;
    line-height: 1.5;
    padding: 60px;
}

.publication-page.soft-editorial * {
    box-sizing: border-box;
}

.publication-page.soft-editorial .page-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    margin-bottom: 60px;
    padding-bottom: 0;
    border-bottom: none;
}

.publication-page.soft-editorial .page-header .series-info {
    font-size: 18px;
    color: #64606A;
    font-weight: 400;
}

.publication-page.soft-editorial .page-header .page-count {
    font-size: 18px;
    color: #64606A;
    font-weight: 400;
}

.publication-page.soft-editorial .page-header .series-info::before {
    content: "N.";
    font-family: Georgia, serif;
    font-size: 16px;
    margin-right: 8px;
    opacity: 0.6;
}

.publication-page.soft-editorial .page-title {
    font-size: 70px;
    font-weight: 500;
    line-height: 1.2;
    color: #29262B;
    margin: 0 0 20px 0;
}

.publication-page.soft-editorial .page-answer {
    font-size: 32px;
    line-height: 1.6;
    color: #64606A;
    margin: 0 0 50px 0;
    font-weight: 400;
}

.publication-page.soft-editorial .evidence-label {
    font-size: 20px;
    color: #64606A;
    margin-bottom: 40px;
    font-weight: 400;
}

.publication-page.soft-editorial .content-status {
    font-size: 16px;
    color: #64606A;
    position: absolute;
    bottom: 70px;
    left: 60px;
    opacity: 0.7;
}

.publication-page.soft-editorial .page-footer {
    position: absolute;
    bottom: 60px;
    left: 60px;
    right: 60px;
    border-top: 1px solid #E7CCD9;
    padding-top: 20px;
}

.publication-page.soft-editorial .footer-sources {
    font-size: 20px;
    line-height: 1.6;
    color: #64606A;
    margin-bottom: 10px;
}

.publication-page.soft-editorial .footer-sources a {
    color: #64606A;
    text-decoration: none;
    border-bottom: 1px solid #E7CCD9;
}

.publication-page.soft-editorial .footer-sources a:hover {
    color: #29262B;
}

.publication-page.soft-editorial .footer-note {
    font-size: 20px;
    line-height: 1.5;
    color: #64606A;
    font-style: italic;
}

.publication-page.soft-editorial .comparison-stories {
    display: flex;
    flex-direction: column;
    gap: 50px;
}

.publication-page.soft-editorial .story-item {
    display: grid;
    grid-template-columns: 180px 1fr 240px;
    gap: 30px;
    padding-bottom: 50px;
    border-bottom: 1px solid #E7CCD9;
}

.publication-page.soft-editorial .story-item:last-child {
    border-bottom: none;
    padding-bottom: 0;
}

.publication-page.soft-editorial .criterion-label {
    font-size: 24px;
    color: #29262B;
    font-weight: 500;
    padding-top: 4px;
}

.publication-page.soft-editorial .story-columns {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 30px;
}

.publication-page.soft-editorial .story-column {
    position: relative;
}

.publication-page.soft-editorial .column-label {
    font-size: 20px;
    color: #64606A;
    margin-bottom: 12px;
    font-weight: 500;
}

.publication-page.soft-editorial .cell-text {
    font-size: 30px;
    line-height: 1.5;
    color: #29262B;
}

.publication-page.soft-editorial .cell-sources {
    font-size: 20px;
    color: #64606A;
    margin-top: 8px;
}

.publication-page.soft-editorial .story-implication {
    font-size: 22px;
    line-height: 1.5;
    color: #64606A;
    padding: 15px;
    background: rgba(231, 204, 217, 0.15);
    border-radius: 8px;
    align-self: start;
}

.publication-page.soft-editorial .argument-graph {
    margin-bottom: 40px;
    position: relative;
}

.publication-page.soft-editorial .argument-graph svg {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
    z-index: 1;
}

.publication-page.soft-editorial .argument-graph.fan-in {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 105px 30px;
    padding-bottom: 150px;
}

.publication-page.soft-editorial .argument-graph .node-card {
    background: white;
    padding: 24px;
    border-radius: 12px;
    position: relative;
    z-index: 2;
    border: 1px solid #E7CCD9;
}

.publication-page.soft-editorial .argument-graph .node-card.hypothesis {
    border: 1.5px solid #E7CCD9;
}

.publication-page.soft-editorial .node-header {
    font-size: 28px;
    font-weight: 500;
    color: #29262B;
    margin-bottom: 12px;
    line-height: 1.3;
}

.publication-page.soft-editorial .node-header::before {
    content: "";
    display: none;
}

.publication-page.soft-editorial .node-status {
    font-size: 18px;
    color: #64606A;
    margin-bottom: 10px;
    font-weight: 400;
}

.publication-page.soft-editorial .node-detail {
    font-size: 26px;
    line-height: 1.5;
    color: #29262B;
    margin-bottom: 10px;
}

.publication-page.soft-editorial .node-reasoning {
    font-size: 22px;
    line-height: 1.5;
    color: #64606A;
    margin-top: 10px;
    padding-left: 12px;
    border-left: 2px solid #E7CCD9;
}

.publication-page.soft-editorial .node-sources {
    font-size: 20px;
    color: #64606A;
    margin-top: 10px;
}

.publication-page.soft-editorial .graph-legend {
    font-size: 20px;
    color: #64606A;
    line-height: 1.6;
    margin-top: 20px;
}

.publication-page.soft-editorial .ip-integration {
    position: relative;
    margin-top: 30px;
    padding: 20px;
    background: rgba(231, 204, 217, 0.08);
    border-radius: 12px;
    display: flex;
    align-items: center;
    gap: 20px;
}

.publication-page.soft-editorial .ip-cat {
    width: 80px;
    height: 80px;
    flex-shrink: 0;
}

.publication-page.soft-editorial .ip-annotation {
    font-size: 24px;
    line-height: 1.5;
    color: #29262B;
    flex: 1;
}

.publication-page.soft-editorial .swimlane-container {
    display: flex;
    flex-direction: column;
    gap: 50px;
}

.publication-page.soft-editorial .stage-headers {
    display: grid;
    grid-template-columns: 200px 1fr;
    gap: 30px;
    margin-bottom: 30px;
}

.publication-page.soft-editorial .stage-header {
    font-size: 26px;
    font-weight: 500;
    color: #29262B;
    text-align: center;
}

.publication-page.soft-editorial .stage-header:first-child {
    grid-column: 2;
}

.publication-page.soft-editorial .stage-columns {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 30px;
}

.publication-page.soft-editorial .lane-row {
    display: grid;
    grid-template-columns: 200px 1fr;
    gap: 30px;
    padding: 30px 0;
    border-bottom: 1px solid #E7CCD9;
}

.publication-page.soft-editorial .lane-row:last-child {
    border-bottom: none;
}

.publication-page.soft-editorial .actor-label {
    font-size: 24px;
    font-weight: 500;
    color: #29262B;
    padding-top: 4px;
}

.publication-page.soft-editorial .lane-cells {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 30px;
}

.publication-page.soft-editorial .cell-item {
    background: white;
    padding: 20px;
    border-radius: 8px;
    border: 1px solid #E7CCD9;
    position: relative;
}

.publication-page.soft-editorial .cell-item::after {
    content: "→";
    position: absolute;
    right: -20px;
    top: 50%;
    transform: translateY(-50%);
    color: #E7CCD9;
    font-size: 24px;
}

.publication-page.soft-editorial .lane-cells .cell-item:last-child::after {
    display: none;
}

.publication-page.soft-editorial .cell-action {
    font-size: 28px;
    line-height: 1.4;
    color: #29262B;
    margin-bottom: 8px;
}

.publication-page.soft-editorial .cell-artifact {
    font-size: 24px;
    line-height: 1.5;
    color: #64606A;
    margin-bottom: 8px;
}

.publication-page.soft-editorial .cell-status {
    font-size: 18px;
    color: #64606A;
    font-style: italic;
}

.publication-page.soft-editorial .cell-sources-inline {
    font-size: 20px;
    color: #64606A;
    margin-top: 6px;
}

.publication-page.soft-editorial .dependencies-note {
    font-size: 22px;
    line-height: 1.6;
    color: #64606A;
    margin-top: 30px;
    padding: 20px;
    background: rgba(231, 204, 217, 0.1);
    border-radius: 8px;
}

.publication-page.soft-editorial .action-container {
    display: flex;
    flex-direction: column;
    gap: 40px;
}

.publication-page.soft-editorial .experiment-brief {
    background: white;
    padding: 40px;
    border-radius: 0 20px 0 0;
    border: 1px solid #E7CCD9;
}

.publication-page.soft-editorial .brief-paragraph {
    font-size: 30px;
    line-height: 1.6;
    color: #29262B;
    margin-bottom: 30px;
}

.publication-page.soft-editorial .brief-paragraph:last-child {
    margin-bottom: 0;
}

.publication-page.soft-editorial .brief-paragraph:first-child {
    font-size: 32px;
    font-weight: 500;
}

.publication-page.soft-editorial .brief-middle {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 30px;
}

.publication-page.soft-editorial .brief-middle .brief-paragraph {
    margin-bottom: 0;
}

.publication-page.soft-editorial .experiment-question {
    font-size: 32px;
    font-weight: 500;
    line-height: 1.4;
    color: #29262B;
    margin-bottom: 30px;
}

.publication-page.soft-editorial .checks-list {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

.publication-page.soft-editorial .check-item {
    font-size: 28px;
    line-height: 1.5;
    color: #29262B;
    padding-left: 40px;
    position: relative;
}

.publication-page.soft-editorial .check-item::before {
    content: "1.";
    font-family: Georgia, serif;
    position: absolute;
    left: 0;
    font-size: 24px;
    color: #64606A;
}

.publication-page.soft-editorial .check-item:nth-child(2)::before {
    content: "2.";
}

.publication-page.soft-editorial .check-item:nth-child(3)::before {
    content: "3.";
}
"""

def render_page(p, index, series, phase, input_dir):
    layout = p.get("layout")
    
    if layout not in ["comparison-matrix", "evidence-graph", "research-swimlane", "action-sheet"]:
        raise ValueError(f"Unsupported layout: {layout}")
    
    page_title = base._escape(p.get("title", ""))
    page_answer = base._escape(p.get("answer", ""))
    evidence_label = base._escape(p.get("evidence_label", ""))
    
    series_info = base._escape({"surf":"AI 冲浪速报","explain":"文科生拆 AI","build":"Build in Public"}[series])
    page_count = f"{index:02d}"
    
    sources = p.get("sources", [])
    note = p.get("note", "")
    
    content_html = ""
    
    if layout == "comparison-matrix":
        content_html = _render_comparison_matrix(p)
        if p.get("proof_pair"):
            content_html = _render_proof_pair(p["proof_pair"], input_dir) + content_html
    elif layout == "evidence-graph":
        content_html = _render_evidence_graph_soft(p, input_dir)
    elif layout == "research-swimlane":
        content_html = _render_swimlane(p)
    elif layout == "action-sheet":
        content_html = _render_action_sheet(p)
    
    sources_html = ""
    if sources:
        source_items = []
        for s in sources:
            sid = base._escape(s.get("id", ""))
            label = base._escape(s.get("label", ""))
            url = s.get("url", "")
            if url and base._validate_url(url):
                source_items.append(f'{sid} <a href="{base._escape(url)}" target="_blank">{label}</a>')
            else:
                source_items.append(f'{sid} {label}')
        sources_html = f'<div class="footer-sources">{" · ".join(source_items)}</div>'
    
    note_html = ""
    if note:
        note_html = f'<div class="footer-note">{base._escape(note)}</div>'
    
    footer_html = f"""
    <div class="page-footer">
        <div class="evidence-label">{evidence_label}</div>
        {sources_html}
        {note_html}
    </div>
    """
    
    return f"""
    <section class="wrapper">
        <article class="publication-page soft-editorial" data-page="{index}" data-layout="{layout}" data-series="{series}">
            <div class="page-header">
                <div class="series-info">{series_info}</div>
                <div class="page-count">{page_count}</div>
            </div>
            
            <h1 class="page-title">{page_title}</h1>
            <div class="page-answer">{page_answer}</div>

            
            {content_html}
            {_render_ip_soft(p.get("ip"), input_dir)}
            
            {footer_html}
        </article>
    </section>
    """

def _render_proof_pair(pair, input_dir):
    """Embed two real, comparable output images with their captions."""
    figures = []
    root = Path(input_dir).resolve()
    for item in pair:
        path = (root / item['image']).resolve()
        if not path.is_relative_to(root):
            raise ValueError('proof_pair image must stay in the input folder')
        uri = base._image_to_datauri(path, root)
        figures.append(
            f'<figure><img src="{uri}" alt="{base._escape(item["alt"])}">'
            f'<figcaption>{base._escape(item["label"])}</figcaption></figure>'
        )
    return '<div class="proof-pair">' + ''.join(figures) + '</div>'


def _render_comparison_matrix(p):
    rows = p.get("rows", [])
    columns = p.get("columns", [])
    
    stories_html = []
    
    for row in rows:
        criterion = base._escape(row.get("criterion", ""))
        cells = row.get("cells", [])
        implication = base._escape(row.get("implication", ""))
        
        columns_html = []
        for i, cell in enumerate(cells):
            if i < len(columns):
                col_label = base._escape(columns[i])
                cell_text = base._escape(cell.get("text", ""))
                source_ids = cell.get("source_ids", [])
                
                sources_str = ""
                if source_ids:
                    sources_str = f'<div class="cell-sources">{", ".join(base._escape(str(s)) for s in source_ids)}</div>'
                
                columns_html.append(f"""
                <div class="story-column">
                    <div class="column-label">{col_label}</div>
                    <div class="cell-text">{cell_text}</div>
                    {sources_str}
                </div>
                """)
        
        story_html = f"""
        <div class="story-item" data-node-id="{base._escape(row["id"])}">
            <div class="criterion-label">{criterion}</div>
            <div class="story-columns" data-count="{len(columns)}">
                {"".join(columns_html)}
            </div>
            <div class="story-implication">{implication}</div>
        </div>
        """
        stories_html.append(story_html)
    
    return f'<div class="comparison-stories">{"".join(stories_html)}</div>'

def _render_evidence_graph_soft(p, input_dir):
    nodes = p.get("nodes", [])
    edges = p.get("edges", [])
    
    import json
    encoded = html.escape(json.dumps(edges, ensure_ascii=False), quote=True)
    shape = ' fan-in' if p.get('graph_shape') == 'fan-in' else ''
    
    parts = [f'<div class="argument-graph{shape}" data-edges="{encoded}"><svg aria-hidden="true"></svg>']
    
    for n in nodes:
        hyp = ' hypothesis' if any(e['type'] == 'hypothesis' and e['to'] == n['id'] for e in edges) else ''
        parts.append(f'<div class="node-card{hyp}" data-node-id="{base._escape(n["id"])}">')
        parts.append(f'<div class="node-header">{base._escape(n["label"])}</div>')
        
        status_map = {'fact': '事实', 'inference': '推断', 'opinion': '观点', 'unknown': '未知'}
        parts.append(f'<div class="node-status">{status_map[n["status"]]}</div>')
        parts.append(f'<div class="node-detail">{base._escape(n["detail"])}</div>')
        
        if n['status'] == 'inference' and 'reasoning' in n:
            parts.append(f'<div class="node-reasoning">推理：{base._escape(n["reasoning"])}</div>')
        
        if n['source_ids']:
            parts.append(f'<div class="node-sources">来源：{", ".join(base._escape(str(s)) for s in n["source_ids"])}</div>')
        
        parts.append('</div>')
    
    parts.append('</div>')
    parts.append(f'<div class="graph-legend">实线：有来源的关系　虚线：待验证假设；箭头旁标明关系与来源。</div>')
    
    return ''.join(parts)


def _render_ip_soft(ip, input_dir):
    if not ip:
        return ''
    image = base._image_to_datauri(ip['image'], input_dir)
    role = {'guide': '讲解', 'question': '追问', 'reviewer': '核验'}[ip['role']]
    return (f'<aside class="ip-integration" data-ip-target="{base._escape(ip["target"])}">'
            f'<img src="{image}" alt="{role}角色" class="ip-cat">'
            f'<div class="ip-annotation">{base._escape(ip["says"])}</div></aside>')


def _render_swimlane(p):
    stages = p.get("stages", [])
    lanes = p.get("lanes", [])
    dependencies = p.get("dependencies", [])
    
    stage_headers_html = f'<div class="stage-headers" data-count="{len(stages)}">'
    for stage in stages:
        stage_headers_html += f'<div class="stage-header">{base._escape(stage)}</div>'
    stage_headers_html += '</div>'
    
    lanes_html = []
    for lane in lanes:
        actor = base._escape(lane.get("actor", ""))
        cells = lane.get("cells", [])
        
        cells_html = []
        for cell in cells:
            action = base._escape(cell.get("action", ""))
            artifact = base._escape(cell.get("artifact", ""))
            status = base._escape(cell.get("status", ""))
            source_ids = cell.get("source_ids", [])
            
            sources_str = ""
            if source_ids:
                sources_str = f'<div class="cell-sources-inline">{", ".join(base._escape(str(s)) for s in source_ids)}</div>'
            
            status_map = {'planned': '计划中', 'unknown': '未知', 'done': '完成'}
            status_label = status_map.get(status, status)
            
            cells_html.append(f"""
            <div class="cell-item">
                <div class="cell-action">{action}</div>
                <div class="cell-artifact">{artifact}</div>
                <div class="cell-status">{status_label}</div>
                {sources_str}
            </div>
            """)
        
        lane_html = f"""
        <div class="lane-row" data-node-id="{base._escape(lane["id"])}">
            <div class="actor-label">{actor}</div>
            <div class="lane-cells" data-count="{len(stages)}">
                {"".join(cells_html)}
            </div>
        </div>
        """
        lanes_html.append(lane_html)
    
    deps_html = ""
    if dependencies:
        dep_texts = []
        for dep in dependencies:
            from_ref = dep.get("from", "")
            to_ref = dep.get("to", "")
            label = base._escape(dep.get("label", ""))
            
            from_parts = from_ref.split("/")
            to_parts = to_ref.split("/")
            
            from_lane_id = from_parts[0] if len(from_parts) > 0 else ""
            to_lane_id = to_parts[0] if len(to_parts) > 0 else ""
            
            from_actor = ""
            to_actor = ""
            for lane in lanes:
                if lane.get("id") == from_lane_id:
                    from_actor = lane.get("actor", "")
                if lane.get("id") == to_lane_id:
                    to_actor = lane.get("actor", "")
            
            dep_texts.append(f"{base._escape(from_actor)} → {base._escape(to_actor)}：{label}")
        
        deps_html = f'<div class="dependencies-note">{"　".join(dep_texts)}</div>'
    
    return f"""
    {stage_headers_html}
    <div class="swimlane-container">
        {"".join(lanes_html)}
    </div>
    {deps_html}
    """

def _render_action_sheet(p):
    prompt = p.get("prompt", "")
    question = base._escape(p.get("question", ""))
    checks = p.get("checks", [])
    
    paragraphs = [line.strip() for line in prompt.split("\n") if line.strip()]
    
    brief_html = '<div class="experiment-brief">'
    
    if len(paragraphs) > 0:
        brief_html += f'<div class="brief-paragraph">{base._escape(paragraphs[0])}</div>'
    
    if len(paragraphs) >= 3:
        brief_html += '<div class="brief-middle">'
        brief_html += f'<div class="brief-paragraph">{base._escape(paragraphs[1])}</div>'
        brief_html += f'<div class="brief-paragraph">{base._escape(paragraphs[2])}</div>'
        brief_html += '</div>'
    elif len(paragraphs) == 2:
        brief_html += f'<div class="brief-paragraph">{base._escape(paragraphs[1])}</div>'
    
    if len(paragraphs) > 3:
        brief_html += f'<div class="brief-paragraph">{"<br>".join(base._escape(x) for x in paragraphs[3:])}</div>'
    
    brief_html += '</div>'
    
    question_html = f'<div class="experiment-question">{question}</div>'
    
    checks_html = '<div class="checks-list">'
    for check in checks:
        checks_html += f'<div class="check-item">{base._escape(check)}</div>'
    checks_html += '</div>'
    
    return f"""
    <div class="action-container">
        {brief_html}
        {question_html}
        {checks_html}
    </div>
    """

STYLE += """
.publication-page.soft-editorial{padding:58px 60px;gap:0;overflow:visible}
.publication-page.soft-editorial .page-header{margin-bottom:28px;line-height:1.4}
.publication-page.soft-editorial .page-header .series-info,.publication-page.soft-editorial .page-header .page-count{font-size:22px}
.publication-page.soft-editorial .page-title{font-size:68px;font-weight:500;letter-spacing:-1px;margin-bottom:22px}
.publication-page.soft-editorial .page-answer{font-size:31px;line-height:1.5;margin-bottom:32px}
.publication-page.soft-editorial .page-footer{position:static;left:auto;right:auto;bottom:auto;margin-top:auto;padding-top:14px;border-top:1px solid #DED8DD;font-size:20px;line-height:1.45}
.publication-page.soft-editorial .evidence-label{font-size:20px;margin:0 0 8px;line-height:1.4;color:#79727C}
.publication-page.soft-editorial .footer-note{font-style:normal;font-size:21px;line-height:1.45}
.publication-page.soft-editorial .footer-sources{line-height:1.45;margin-bottom:8px}
.publication-page.soft-editorial .comparison-stories{gap:22px}
.publication-page.soft-editorial .story-item{grid-template-columns:125px minmax(0,1fr);gap:14px 26px;padding-bottom:24px;border-color:#E4DDE2}
.publication-page.soft-editorial .story-columns{gap:36px}
.publication-page.soft-editorial .criterion-label{font-size:27px;font-weight:500}
.publication-page.soft-editorial .cell-text{font-size:30px;line-height:1.45}
.publication-page.soft-editorial .column-label{font-size:22px;line-height:1.4;margin-bottom:10px}
.publication-page.soft-editorial .story-implication{grid-column:2;background:transparent;border-radius:0;padding:2px 0 2px 16px;border-left:3px solid #E7CCD9;font-size:24px;line-height:1.45}
.publication-page.soft-editorial .argument-graph.fan-in{padding-bottom:0;gap:100px 22px;margin:5px 0 10px}
.publication-page.soft-editorial .argument-graph .node-card{border:none;background:#F2EFF2;border-radius:24px;padding:20px;min-width:0}
.publication-page.soft-editorial .argument-graph .node-card.hypothesis{border:none;background:#FFFFFF;border-radius:24px 24px 24px 4px;padding:24px}
.publication-page.soft-editorial .node-header{font-size:28px;line-height:1.35;margin-bottom:10px}
.publication-page.soft-editorial .node-detail{font-size:28px;line-height:1.45;margin-bottom:6px}
.publication-page.soft-editorial .node-status{font-size:20px;background:transparent;padding:0;margin-bottom:8px}
.publication-page.soft-editorial .node-reasoning{font-size:22px;line-height:1.45;padding-left:0;border:0;margin-top:12px}
.publication-page.soft-editorial .node-sources{font-size:20px;margin-top:12px}
.publication-page.soft-editorial .graph-legend{font-size:20px;margin:10px 0 14px;line-height:1.4}
.publication-page.soft-editorial .argument-graph svg path[stroke]{stroke:#B49EAA}
.publication-page.soft-editorial .argument-graph svg marker path{fill:#B49EAA}
.publication-page.soft-editorial .argument-graph svg .graph-label{font-size:20px;fill:#625762;stroke:#FAFAFA}
.publication-page.soft-editorial .ip-integration{background:transparent;padding:0 12px;margin:12px 0 18px;border-radius:0;gap:24px}
.publication-page.soft-editorial .ip-cat{width:115px;height:105px;object-fit:contain}
.publication-page.soft-editorial .ip-annotation{font-size:28px;line-height:1.5;max-width:760px}
.publication-page.soft-editorial [data-ip-highlight]{box-shadow:inset 4px 0 #E7CCD9}
.publication-page.soft-editorial .stage-headers{grid-template-columns:1fr 1fr;margin:0 0 14px 174px;gap:30px}
.publication-page.soft-editorial .stage-header:first-child{grid-column:auto}
.publication-page.soft-editorial .stage-header{text-align:left;font-size:24px;color:#79727C}
.publication-page.soft-editorial .swimlane-container{gap:0}
.publication-page.soft-editorial .lane-row{grid-template-columns:150px minmax(0,1fr);gap:24px;padding:24px 0;border-color:#DED8DD}
.publication-page.soft-editorial .actor-label{font-size:27px;font-weight:500}
.publication-page.soft-editorial .cell-item{border:0;border-radius:0;background:transparent;padding:0 12px 0 0}
.publication-page.soft-editorial .cell-action{font-size:30px;font-weight:400;line-height:1.4;margin-bottom:13px}
.publication-page.soft-editorial .cell-artifact{font-size:25px;line-height:1.4;margin-bottom:8px}
.publication-page.soft-editorial .cell-status{font-size:20px;font-style:normal;color:#8B7181}
.publication-page.soft-editorial .cell-item::after{color:#A68B9A;font-size:26px}
.publication-page.soft-editorial .dependencies-note{font-size:23px;line-height:1.55;background:#F2EFF2;padding:18px 22px;border-radius:18px 18px 18px 3px;margin:16px 0}
.publication-page.soft-editorial .action-container{gap:26px}
.publication-page.soft-editorial .experiment-brief{padding:26px 30px;border:0;background:#F2EFF2;border-radius:0 30px 4px 4px}
.publication-page.soft-editorial .brief-paragraph{font-size:30px;line-height:1.5;margin-bottom:26px}
.publication-page.soft-editorial .brief-paragraph:first-child{font-size:32px;font-weight:500}
.publication-page.soft-editorial .brief-middle{gap:28px;margin:0 0 26px}
.publication-page.soft-editorial .brief-middle .brief-paragraph{font-size:28px;font-weight:400;line-height:1.5}
.publication-page.soft-editorial .experiment-question{font-size:32px;line-height:1.45;margin:0}
.publication-page.soft-editorial .checks-list{gap:12px}
.publication-page.soft-editorial .check-item{font-size:26px;line-height:1.45;padding-left:24px}
.publication-page.soft-editorial .check-item::before,.publication-page.soft-editorial .check-item:nth-child(2)::before,.publication-page.soft-editorial .check-item:nth-child(3)::before{content:'';width:6px;height:6px;background:#B49EAA;border-radius:50%;top:15px;left:0}
"""

STYLE += """
.publication-page.soft-editorial .page-title{font-weight:300;font-size:66px;letter-spacing:1px;line-height:1.25;margin-bottom:24px}
.publication-page.soft-editorial .page-header .series-info::before{font-size:29px;font-style:italic;opacity:1;color:#A48798;margin-right:14px}
.publication-page.soft-editorial .page-header .page-count{width:42px;height:42px;border:1px solid #E7CCD9;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:19px;color:#8A7080}
.publication-page.soft-editorial .criterion-label{font-weight:400;font-size:26px;align-self:start;padding-bottom:10px;border-bottom:3px solid #E7CCD9;max-width:108px}
.publication-page.soft-editorial .story-item:nth-child(n+2) .column-label{margin-bottom:8px;font-weight:400;color:#8B808B}
.publication-page.soft-editorial .argument-graph .node-card:not(:last-child){background:transparent;border:0;border-top:2px solid #E7CCD9;border-radius:0;padding:18px 14px 20px}
.publication-page.soft-editorial .argument-graph .node-card:last-child{background:#F4EAF0;border-radius:25px 25px 25px 4px;box-shadow:none;padding:24px 28px}
.publication-page.soft-editorial .node-header{font-weight:400;font-size:28px}
.publication-page.soft-editorial .node-status{color:#8A7080}
.publication-page.soft-editorial .node-reasoning{color:#726B75;font-size:22px}
.publication-page.soft-editorial .ip-annotation{font-weight:400;color:#5C4C58}
.publication-page.soft-editorial .actor-label{font-weight:400}
.publication-page.soft-editorial .experiment-brief{background:#F6F0F4;border-radius:0 32px 4px 4px}
.publication-page.soft-editorial .brief-paragraph:first-child{font-weight:400}
.publication-page.soft-editorial .experiment-question{font-weight:400}
"""

STYLE += """
.publication-page.soft-editorial .story-columns[data-count="3"],
.publication-page.soft-editorial .stage-headers[data-count="3"],
.publication-page.soft-editorial .lane-cells[data-count="3"] {grid-template-columns:repeat(3,minmax(0,1fr));gap:21px}
.publication-page.soft-editorial .story-item:has([data-count="3"]) {padding-bottom:16px;gap:10px 20px}
.publication-page.soft-editorial .story-columns[data-count="3"] .cell-text {font-size:26px}
.publication-page.soft-editorial .story-columns[data-count="3"] .column-label {font-size:20px}
.publication-page.soft-editorial[data-layout="comparison-matrix"] .ip-integration,
.publication-page.soft-editorial[data-layout="research-swimlane"] .ip-integration {margin:4px 0 10px}
.publication-page.soft-editorial[data-layout="comparison-matrix"] .ip-cat,
.publication-page.soft-editorial[data-layout="research-swimlane"] .ip-cat {width:88px;height:68px}
.publication-page.soft-editorial[data-series="surf"] .page-header {margin-bottom:18px}
.publication-page.soft-editorial[data-series="surf"] .page-answer {margin-bottom:20px}
.publication-page.soft-editorial[data-series="surf"] .argument-graph:not(.fan-in) {gap:80px 32px;margin-top:4px}
.publication-page.soft-editorial[data-series="surf"] .argument-graph .node-card {padding:12px 18px}
.publication-page.soft-editorial[data-series="surf"] .ip-integration {margin:2px 0 6px}
.publication-page.soft-editorial[data-series="surf"] .ip-cat {height:80px}
.publication-page.soft-editorial[data-series="build"] .lane-row {border-bottom-color:#E7CCD9}
"""

STYLE += """
.publication-page.soft-editorial .proof-pair {display:grid;grid-template-columns:1fr 1fr;gap:28px;margin:5px 0 30px}
.publication-page.soft-editorial .proof-pair figure {margin:0;min-width:0}
.publication-page.soft-editorial .proof-pair img {width:100%;height:550px;object-fit:contain;background:#f5eff3;border:1px solid #e7dce3}
.publication-page.soft-editorial .proof-pair figcaption {font-size:24px;color:#64535f;margin-top:12px;line-height:1.4}
"""
