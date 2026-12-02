import html
import re
import base64
from pathlib import Path
from urllib.parse import urlparse

STYLE = """

.wrapper{width:min(100%,1080px);height:auto;overflow:visible}.publication-page[class*="layout-"]{gap:0;padding:64px;overflow:visible;background:var(--paper)}
.page-header{font-size:26px;line-height:1.4;color:var(--muted);margin-bottom:42px;display:flex;justify-content:space-between}
.page-footer{font-size:24px;line-height:1.4;color:var(--muted);margin-top:auto;padding-top:22px}.main-title{font-size:76px;line-height:1.15;letter-spacing:-2px;font-weight:650;margin-bottom:24px;white-space:pre-line;overflow-wrap:anywhere}
.lead{font-size:36px;line-height:1.5;margin-bottom:28px;max-width:850px}.sources{margin-top:18px;display:flex;flex-wrap:wrap;gap:8px 18px;font-size:22px;line-height:1.4}.sources a{color:var(--muted);text-decoration:underline}.note{font-size:24px;line-height:1.45;color:var(--muted);font-style:normal;margin-top:12px}.bridge{font-size:28px;line-height:1.4;border-left:6px solid var(--pink);padding-left:18px;margin-top:20px;color:var(--ink)}
.layout-hero .content-left{width:100%}.layout-hero .main-title{font-size:100px;max-width:950px;line-height:1.14;margin-top:30px}.layout-hero .lead{width:760px;font-size:40px;margin-top:28px}.layout-hero .photo-right{position:absolute;right:64px;bottom:64px;width:410px;height:715px}.layout-hero .photo-right img{width:100%;height:100%;object-fit:cover;object-position:50% 40%}.layout-hero .products{margin-top:85px;width:475px}.layout-hero .product-item{font-size:32px;line-height:1.5;padding:15px 0;border-bottom:2px solid var(--grey)}.layout-hero .product-item strong{font-size:42px;display:block}.layout-hero .bottomline{font-size:36px;line-height:1.4;margin-top:32px;width:475px}.layout-hero .page-footer{max-width:480px}.layout-hero .sources{font-size:20px}
.layout-evidence-map .main-title{font-size:70px}.layout-evidence-map .panel{display:grid;grid-template-columns:300px minmax(0,1fr);gap:28px;padding:25px 0;border-bottom:2px solid var(--grey);align-items:center}.layout-evidence-map .panel-left img{width:300px;height:205px;object-fit:contain;background:var(--white)}.layout-evidence-map .quote{font-size:32px;line-height:1.35;padding:24px;border-left:6px solid var(--pink);background:var(--white)}.layout-evidence-map .panel-name{font-size:48px;line-height:1.15;font-weight:650;margin-bottom:10px}.panel-entry{font-size:30px;line-height:1.4;margin-bottom:8px}.panel-role{font-size:28px;line-height:1.4;color:var(--muted)}.panel-insight{font-size:30px;line-height:1.4;margin-top:12px}
.layout-task-flow .request{font-size:32px;line-height:1.45;padding:26px 30px;border:2px solid var(--ink);margin:4px 0 28px;background:var(--white)}.layout-task-flow .steps{margin:10px 0 0}.layout-task-flow .step{position:relative;padding:10px 0 24px 42px;border-left:3px solid var(--grey);margin-left:15px}.layout-task-flow .step::before{content:'';position:absolute;top:20px;left:-10px;width:17px;height:17px;background:var(--ink)}.step-action{font-size:38px;font-weight:600;line-height:1.3;margin-bottom:10px}.step-detail{font-size:31px;line-height:1.4}.step-owner{font-size:28px;line-height:1.4;color:var(--muted);margin-top:6px}.layout-task-flow .stop{font-size:30px;line-height:1.4;border-left:7px solid var(--pink);padding:12px 20px;margin-top:14px;background:var(--white)}
.layout-decision .branch{padding:27px 0;border-bottom:2px solid var(--grey);display:grid;grid-template-columns:420px minmax(0,1fr);gap:32px;align-items:start}.layout-decision .condition{font-size:36px;line-height:1.45;white-space:pre-line}.layout-decision .product{font-size:58px;font-weight:650;line-height:1.15}.layout-decision .reason{font-size:30px;line-height:1.4;margin-top:12px}.layout-decision .check{font-size:27px;line-height:1.45;border-left:5px solid var(--pink);padding-left:14px;margin-top:14px;color:var(--muted)}
.layout-contrast .request{font-size:32px;line-height:1.45;margin-bottom:28px}.layout-contrast .comparison{display:grid;gap:22px}.layout-contrast .panel{padding:25px 30px}.layout-contrast .before{background:var(--grey)}.layout-contrast .after{background:var(--white);border:2px solid var(--ink)}.panel-label{font-size:36px;line-height:1.3;font-weight:600;margin-bottom:16px}.panel-line{font-size:32px;line-height:1.45;margin-top:9px}.layout-contrast .verdict{font-size:32px;line-height:1.45;border-left:6px solid var(--pink);padding-left:20px;margin-top:24px}
.layout-action-sheet .prompt-box{background:var(--white);border-top:6px solid var(--ink);padding:32px;margin:8px 0 28px}.layout-action-sheet .prompt{font-size:38px;line-height:1.65;white-space:pre-line}.layout-action-sheet .checks{display:flex;gap:20px;margin-bottom:26px}.layout-action-sheet .check-item{flex:1;border-top:5px solid var(--pink);padding-top:16px;font-size:30px;line-height:1.45}.layout-action-sheet .question{font-size:34px;line-height:1.45;font-weight:600}

"""

def validate_layout(p):
    def text(obj,key,limit=300,required=True):
        value=obj.get(key)
        if value is None and not required:return
        if not isinstance(value,str) or (required and not value.strip()) or len(value)>limit:
            raise ValueError('invalid or oversized '+key)
    def objects(key,required_keys,limit):
        values=p.get(key)
        if not isinstance(values,list) or not 1<=len(values)<=limit:raise ValueError('invalid '+key)
        for obj in values:
            if not isinstance(obj,dict):raise ValueError('invalid '+key+' item')
            for field in required_keys:text(obj,field)
    for key in ('layout','title','answer'):text(p,key)
    contract=p.get('page_contract')
    if not isinstance(contract,dict):raise ValueError('page_contract is required before visual composition')
    for key in ('question','takeaway','new_information'):text(contract,key)
    for key in ('note','bridge','evidence_label'):text(p,key,required=False)
    if any(x in str(p).lower() for x in ('niaos','nia content os')):raise ValueError('private system name in story')
    for source in p.get('sources',[]):
        text(source,'label');_validate_url(source['url'])
    layout=p['layout']
    if layout=='hero':
        objects('products',('name','focus'),4);text(p,'bottomline')
    elif layout=='evidence-map':
        objects('panels',('name','entry','role','insight'),4)
        for panel in p['panels']:
            if not panel.get('image') and not panel.get('quote'):raise ValueError('evidence panel needs image or attributed quote')
            source=panel.get('source')
            if not isinstance(source,dict):raise ValueError('evidence panel needs source')
            text(source,'label');_validate_url(source['url'])
    elif layout=='task-flow':
        text(p,'request');text(p,'stop');objects('steps',('action','deliverable','owner'),4)
    elif layout=='decision':
        objects('branches',('condition','product','reason','check'),4)
    elif layout=='contrast':
        text(p,'request');text(p,'verdict')
        for name in ('before','after'):
            box=p.get(name)
            if not isinstance(box,dict):raise ValueError('contrast needs '+name)
            text(box,'label')
            lines=box.get('lines')
            if not isinstance(lines,list) or not 1<=len(lines)<=3 or any(not isinstance(x,str) or len(x)>100 for x in lines):raise ValueError('invalid contrast lines')
    elif layout=='action-sheet':
        text(p,'prompt',260);text(p,'question')
        checks=p.get('checks')
        if not isinstance(checks,list) or not 1<=len(checks)<=3 or any(not isinstance(x,str) or len(x)>100 for x in checks):raise ValueError('invalid checks')
    else:raise ValueError('unknown layout: '+layout)

def _escape(text):
    return html.escape(str(text)) if text else ''

def _validate_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in ['http', 'https'] or not parsed.hostname or any(c.isspace() for c in url):
        raise ValueError("Invalid URL scheme: " + url)
    if parsed.username or parsed.password:
        raise ValueError("URL contains credentials")
    return url

def _image_to_datauri(path, input_dir):
    if not path:
        return None
    full_path = Path(input_dir) / path
    if not full_path.is_file():
        raise ValueError('missing local image')
    ext = full_path.suffix.lower()
    if ext not in ['.png', '.jpg', '.jpeg', '.webp', '.gif']:
        raise ValueError('unsupported local image')
    with open(full_path, 'rb') as f:
        data = base64.b64encode(f.read()).decode()
    mime_map = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif'}
    mime = mime_map.get(ext, 'image/jpeg')
    return "data:" + mime + ";base64," + data

def _render_sources(sources):
    if not sources:
        return ''
    parts = ['<div class="sources">来源：']
    for i, s in enumerate(sources, 1):
        url = _validate_url(s['url'])
        label = _escape(s['label'])
        parts.append('<a href="' + _escape(url) + '" target="_blank">[' + str(i) + '] ' + label + '</a>')
    parts.append('</div>')
    return ''.join(parts)

def render_layout(p, index, series, phase, input_dir):
    validate_layout(p)
    layout = p['layout']
    title_text = _escape(p['title']).replace('\n','<br>')
    header = '<span>' + {'surf':'AI 冲浪速报','explain':'文科生拆 AI','build':'Build in Public'}[series] + '</span><span>' + _escape(p.get('evidence_label','公开资料分析' if series=='explain' else '制作样稿')) + ' · ' + str(index) + '</span>'
    phase_mark = ''
    footer_parts = []
    if p.get('note'):
        footer_parts.append('<div class="note">' + _escape(p['note']) + '</div>')
    if p.get('bridge'):
        footer_parts.append('<div class="bridge">' + _escape(p['bridge']) + '</div>')
    footer = ''.join(footer_parts)
    sources_html = _render_sources(p.get('sources'))

    if layout == 'hero':
        title_lines = p['title'].split('\n')
        title_html = '<br>'.join(_escape(line) for line in title_lines)
        answer = _escape(p['answer'])
        products_html = ''.join('<div class="product-item"><strong>' + _escape(prod['name']) + '</strong>' + _escape(prod['focus']) + '</div>' for prod in p['products'])
        bottomline = _escape(p.get('bottomline', ''))
        photo_html = ''
        if p.get('photo'):
            photo_uri = _image_to_datauri(p['photo'], input_dir)
            if photo_uri:
                photo_html = '<div class="photo-right"><img src="' + photo_uri + '" alt="用户照片"></div>'
        content = '<div class="content-left"><div class="main-title">' + title_html + '</div><div class="lead">' + answer + '</div><div class="products">' + products_html + '</div><div class="bottomline">' + bottomline + '</div></div>' + photo_html
    elif layout == 'evidence-map':
        panels_html = []
        for panel in p['panels']:
            left_html = ''
            if panel.get('image'):
                img_uri = _image_to_datauri(panel['image'], input_dir)
                if img_uri:
                    left_html = '<img src="' + img_uri + '" alt="' + _escape(panel['name']) + '">'
            elif panel.get('quote'):
                left_html = '<div class="quote">' + _escape(panel['quote']) + '</div>'
            insight = _escape(panel.get('insight', ''))
            panels_html.append('<div class="panel"><div class="panel-left">' + left_html + '</div><div class="panel-right"><div class="panel-name">' + _escape(panel['name']) + '</div><div class="panel-entry">' + _escape(panel['entry']) + '</div><div class="panel-role">' + _escape(panel['role']) + '</div><div class="panel-insight">' + insight + '</div></div></div>')
        content = '<div class="main-title">' + title_text + '</div>' + ''.join(panels_html)
    elif layout == 'task-flow':
        request = _escape(p['request'])
        steps_html = []
        for i, step in enumerate(p['steps']):
            is_last = i == len(p['steps']) - 1
            last_class = ' last' if is_last else ''
            action = _escape(step['action'])
            detail = _escape(step.get('deliverable', '')) + '</div><div class="step-owner">' + _escape(step.get('owner', ''))
            steps_html.append('<div class="step' + last_class + '"><div class="step-action">' + action + '</div><div class="step-detail">' + detail + '</div></div>')
        stop = _escape(p.get('stop', ''))
        content = '<div class="main-title">' + title_text + '</div><div class="request">' + request + '</div><div class="steps">' + ''.join(steps_html) + '</div><div class="stop">授权停止点：' + stop + '</div>'
    elif layout == 'decision':
        branches_html = []
        for branch in p['branches']:
            condition = _escape(branch['condition'])
            product = _escape(branch['product'])
            reason = _escape(branch['reason'])
            check = _escape(branch.get('check', ''))
            check_html = '<div class="check">' + check + '</div>' if check else ''
            branches_html.append('<div class="branch"><div class="condition">' + condition + '</div><div><div class="product">' + product + '</div><div class="reason">' + reason + '</div></div></div>' + check_html)
        content = '<div class="main-title">' + title_text + '</div>' + ''.join(branches_html)
    elif layout == 'contrast':
        request = _escape(p['request'])
        before_lines = ''.join('<div class="panel-line">' + _escape(line) + '</div>' for line in p['before']['lines'])
        after_lines = ''.join('<div class="panel-line">' + _escape(line) + '</div>' for line in p['after']['lines'])
        verdict = _escape(p.get('verdict', ''))
        content = '<div class="main-title">' + title_text + '</div><div class="request">' + request + '</div><div class="comparison"><div class="panel before"><div class="panel-label">' + _escape(p['before']['label']) + '</div>' + before_lines + '</div><div class="panel after"><div class="panel-label">' + _escape(p['after']['label']) + '</div>' + after_lines + '</div></div><div class="verdict">' + verdict + '</div>'
    elif layout == 'action-sheet':
        prompt = _escape(p['prompt'])
        checks_html = ''.join('<div class="check-item">' + _escape(check) + '</div>' for check in p['checks'])
        question = _escape(p.get('question', ''))
        content = '<div class="main-title">' + title_text + '</div><div class="prompt-box"><div class="prompt">' + prompt + '</div></div><div class="checks">' + checks_html + '</div><div class="question">' + question + '</div>'

    if layout != 'hero':
        lead='<div class="lead">'+_escape(p.get('answer',''))+'</div>'
        marker='</div>'
        at=content.find(marker)+len(marker)
        content=content[:at]+lead+content[at:]
    content=re.sub(r'<div class="main-title">(.*?)</div>',r'<h1 class="main-title">\1</h1>',content,flags=re.S)
    return '<section class="wrapper"><article class="publication-page layout-' + layout + '" data-page="' + str(index) + '">' + phase_mark + '<div class="page-header">' + header + '</div>' + content + '<div class="page-footer">' + footer + sources_html + '</div></article></section>'
