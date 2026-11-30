#!/usr/bin/env python3
"""Restore sourced photographs, keeping provenance and licenses. No photo editing."""
import urllib.request,json,hashlib
from pathlib import Path
from PIL import Image
r=Path(__file__).resolve().parents[1]/'benchmarks/hfe/assets'
items=[{'id':'station','filename':'station-departure.jpg','url':'https://upload.wikimedia.org/wikipedia/commons/7/78/Central_Station_Departure_Board.jpg','source':'https://commons.wikimedia.org/wiki/File:Central_Station_Departure_Board.jpg','author':'JustARandomEditor123','date':'2024-12-01','license':'CC BY-SA 4.0','license_url':'https://creativecommons.org/licenses/by-sa/4.0/','role':'Context','meaning':'真实车站信息显示场景；不证明任何AI任务结果'}, {'id':'tickets','filename':'ticket-machines.jpg','url':'https://upload.wikimedia.org/wikipedia/commons/0/0f/Ticket_machines_at_Roma_Termini.jpg','source':'https://commons.wikimedia.org/wiki/File:Ticket_machines_at_Roma_Termini.jpg','author':'Wikibob','date':'2005-10-30','license':'Public domain','license_url':'https://commons.wikimedia.org/wiki/File:Ticket_machines_at_Roma_Termini.jpg#Licensing','role':'Context','meaning':'真实售票机照片；不证明Nia亲历或模型实测'}]
pins={'station-departure.jpg': '2378afe2f548fce73669c3f6e14212aae39153af617df723f7d57e269b0da078', 'ticket-machines.jpg': 'a01637401054c85ce6ea370b4d35a149845214f161a90a25b4644ae1f4ba02e4'}
r.mkdir(parents=True,exist_ok=True)
for x in items:
 req=urllib.request.Request(x['url'],headers={'User-Agent':'NIA-Content-Research/1.0 (local editorial research)'})
 data=urllib.request.urlopen(req,timeout=60).read()
 if hashlib.sha256(data).hexdigest()!=pins[x['filename']]:raise SystemExit('Source changed: re-audit photograph')
 p=r/x['filename'];p.write_bytes(data)
 with Image.open(p) as im:im.verify()
 with Image.open(p) as im:x['dimensions']=list(im.size)
 x['path']='assets/'+x['filename'];x['sha256']=hashlib.sha256(data).hexdigest();x['modifications']='None to file; CSS fit/crop only where noted'
 print(x['id'],len(data),x['dimensions'])
(r.parent/'web-image-registry.json').write_text(json.dumps(items,ensure_ascii=False,indent=2))
