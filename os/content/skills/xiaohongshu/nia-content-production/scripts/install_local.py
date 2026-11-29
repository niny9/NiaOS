#!/usr/bin/env python3
"""Install this single entry without deleting historical skills or runtime data."""
import argparse
import json
import os
from pathlib import Path
import shutil
import time

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--content-root',type=Path,default=Path.home()/'NiaOS/os/content')
    parser.add_argument('--skills-root',type=Path,default=Path.home()/'.codex/skills')
    args=parser.parse_args()
    source=Path(__file__).resolve().parents[1]
    target=args.content_root.expanduser().resolve()/'skills/xiaohongshu/nia-content-production'
    marker=target/'.nia-content-managed.json'
    if target.exists() and target!=source and not marker.exists():
        raise SystemExit('Existing unmanaged target: audit it before replacing any files.')
    if target!=source:
        shutil.copytree(source,target,dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns('__pycache__','*.pyc','.git'))
    marker.write_text(json.dumps({'source':str(source),'status':'migration-work-in-progress'},indent=2))
    root=args.skills_root.expanduser().resolve();root.mkdir(parents=True,exist_ok=True)
    link=root/'nia-content-production'
    previous=None
    if link.is_symlink():previous=os.readlink(link)
    elif link.exists():raise SystemExit('Preserved unmanaged real skill directory; register target manually after audit.')
    if previous is not None and link.resolve()!=target:
        (root/'.nia-content-production-previous-link.json').write_text(json.dumps({'previous':previous},indent=2))
    temporary=root/f'.nia-content-production-link-{os.getpid()}'
    temporary.symlink_to(target);os.replace(temporary,link)
    if link.resolve()!=target or not (link/'SKILL.md').is_file():raise SystemExit('Installation verification failed')
    print(json.dumps({'target':str(target),'discovery_link':str(link),'resolved':str(link.resolve()),
                      'skill_present':True,'previous_link':previous},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
