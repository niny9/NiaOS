#!/usr/bin/env python3
"""Local claims and business receipts; never calls Feishu or sends messages."""
from __future__ import annotations
import argparse
from contextlib import contextmanager
from datetime import datetime, timedelta
import fcntl
import hashlib
import json
import os
from pathlib import Path
import tempfile
import uuid
from zoneinfo import ZoneInfo

TZ = ZoneInfo('Asia/Shanghai')
SKILL = Path(__file__).resolve().parents[1]
IDS = {'nexis-17': 'remind', 'nexus-2': 'meeting', 'nexus': 'freeze',
       'nexis-10': 'week-plan', 'nexis-18': 'month-close', 'nexis-12': 'month-plan'}
REQUIRED = {
    'nexis-17': {'submissions_checked', 'notification_resolved'},
    'nexus-2': {'snapshot_verified', 'agenda_read_back'},
    'nexus': {'all_tasks_frozen', 'equity_verified'},
    'nexis-10': {'sources_verified', 'unique_tasks_read_back', 'views_verified', 'notification_resolved'},
    'nexis-18': {'all_weeks_covered', 'monthly_results_read_back', 'archive_read_back'},
    'nexis-12': {'sources_verified', 'unique_targets_read_back', 'views_verified', 'notification_resolved'},
}

def parse_due(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('due必须带时区')
    return dt.astimezone(TZ)


def period(automation_id, due):
    if automation_id in {'nexis-18', 'nexis-12'}:
        return due.strftime('%Y-%m')
    day = (due - timedelta(days=1)).date() if automation_id == 'nexus' else due.date()
    monday = day - timedelta(days=day.weekday())
    return f'{monday}~{monday + timedelta(days=6)}'


def root():
    return Path(os.environ.get('NEXIS_OPS_STATE_ROOT', str(Path.cwd() / '.nexis-ops')))


def path_for(automation_id, due):
    return root() / automation_id / (period(automation_id, due) + '.json')


def read(path):
    return json.loads(path.read_text()) if path.exists() else {}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.receipt-')
    try:
        with os.fdopen(fd, 'w') as out:
            json.dump(data, out, ensure_ascii=False, indent=2)
            out.write('\n')
        os.chmod(name, 0o600)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


@contextmanager
def guard():
    root().mkdir(parents=True, exist_ok=True)
    with (root() / 'guard.lock').open('a+') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def skill_hash():
    parts = []
    for p in sorted(SKILL.rglob('*')):
        if p.is_file() and p.suffix in {'.md', '.json', '.py'} and '__pycache__' not in p.parts:
            parts.append(str(p.relative_to(SKILL)).encode() + b'\0' + p.read_bytes())
    return hashlib.sha256(b'\n'.join(parts)).hexdigest()


def validate_result(result, automation_id, expected_period):
    statuses = {'SUCCESS', 'PARTIAL', 'BLOCKED', 'WAITING', 'FAILED', 'NOOP'}
    if result.get('period') != expected_period or result.get('status') not in statuses:
        raise ValueError('结果周期或状态无效')
    if not isinstance(result.get('summary'), str) or not result['summary'].strip():
        raise ValueError('缺少实际结果摘要')
    post = result.get('postconditions')
    evidence = result.get('evidence')
    blockers = result.get('blockers')
    if not isinstance(post, dict) or not all(type(v) is bool for v in post.values()):
        raise ValueError('postconditions须为布尔值')
    if not isinstance(evidence, list) or not all(isinstance(e, dict) and e.get('source_id') and e.get('verification') for e in evidence):
        raise ValueError('evidence须含来源与读回核验')
    if not isinstance(blockers, list) or type(result.get('retryable')) is not bool:
        raise ValueError('缺少blockers或retryable')
    status = result['status']
    if status == 'SUCCESS' and (not REQUIRED[automation_id].issubset(post) or not all(post.values()) or not evidence or blockers):
        raise ValueError('SUCCESS缺少阶段后置条件/读回证据或仍有阻塞')
    if status in {'BLOCKED', 'PARTIAL', 'WAITING'}:
        if not blockers or not all(isinstance(b, dict) and all(b.get(k) for k in ['owner', 'next_action', 'check_at']) for b in blockers):
            raise ValueError('未结事项须有Owner、动作、复查时间')
    if status == 'PARTIAL' and (not evidence or not any(post.values())):
        raise ValueError('PARTIAL须有已验证步骤')
    if status == 'NOOP':
        if result.get('reason') not in {'ALREADY_VERIFIED', 'NOT_APPLICABLE'}:
            raise ValueError('NOOP必须说明已验证或不适用')
        if result.get('reason') == 'ALREADY_VERIFIED' and (not evidence or not REQUIRED[automation_id].issubset(post) or not all(post.values()) or blockers):
            raise ValueError('ALREADY_VERIFIED需要完整的阶段核验')
    if result['retryable'] and (status != 'FAILED' or result.get('error_class') not in {'network', 'rate_limit', 'service_unavailable'}):
        raise ValueError('只有明确瞬态技术失败可自动重试')
    return result


def claim(automation_id, due, executor, input_file, now=None):
    now = now or datetime.now(TZ)
    raw = Path(input_file).read_bytes()
    inputs = json.loads(raw)
    if not isinstance(inputs, dict) or not all(inputs.get(k) for k in ['sources', 'read_at', 'scope']):
        raise ValueError('输入摘要缺sources/read_at/scope')
    digest = hashlib.sha256(json.dumps({k: v for k, v in inputs.items() if k != 'read_at'}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    policy = read(SKILL / 'references/policy.json')
    p = path_for(automation_id, due)
    with guard():
        old = read(p)
        if old.get('claim'):
            expired = parse_due(old['claim']['expires_at']) <= now
            return {'status': 'LOCKED', 'reason': 'stale_claim_requires_review' if expired else 'another_executor', 'period': period(automation_id, due)}
        last = old.get('result', {})
        unchanged = old.get('input_sha256') == digest and old.get('skill_sha256') == skill_hash()
        if unchanged and (last.get('status') == 'SUCCESS' or (last.get('status') == 'NOOP' and last.get('reason') == 'ALREADY_VERIFIED')):
            return {'status': 'ALREADY_VERIFIED', 'period': period(automation_id, due)}
        if unchanged and last.get('status') in {'BLOCKED', 'PARTIAL', 'WAITING'}:
            return {'status': 'BLOCKED', 'reason': 'fresh_evidence_required', 'period': period(automation_id, due)}
        attempts = old.get('transient_attempts', 0)
        if last.get('status') == 'FAILED' and unchanged:
            if not last.get('retryable') or attempts >= policy['max_transient_attempts']:
                return {'status': 'BLOCKED', 'reason': 'not_retryable_or_exhausted'}
            if now < parse_due(old['finished_at']) + timedelta(minutes=30):
                return {'status': 'WAITING', 'reason': 'retry_delay'}
        token = uuid.uuid4().hex
        history = old.get('history', [])
        if old:
            history.append({k: v for k, v in old.items() if k != 'history'})
        data = {'automation_id': automation_id, 'stage': IDS[automation_id], 'period': period(automation_id, due),
                'due': due.isoformat(), 'input_sha256': digest, 'skill_sha256': skill_hash(),
                'transient_attempts': attempts if unchanged else 0, 'history': history,
                'claim': {'token': token, 'executor': executor, 'started_at': now.isoformat(),
                          'expires_at': (now + timedelta(seconds=policy['lease_seconds'])).isoformat()}}
        write(p, data)
        return {'status': 'CLAIMED', 'token': token, 'period': data['period'], 'receipt': str(p)}


def check(automation_id, due, token, now=None):
    data = read(path_for(automation_id, due))
    lease = data.get('claim', {})
    return bool(lease.get('token') == token and lease.get('expires_at') and parse_due(lease['expires_at']) > (now or datetime.now(TZ)))


def finish(automation_id, due, token, result):
    p = path_for(automation_id, due)
    validate_result(result, automation_id, period(automation_id, due))
    with guard():
        data = read(p)
        if data.get('claim', {}).get('token') != token:
            raise ValueError('claim token不匹配，拒绝写回')
        data.pop('claim')
        data['result'] = result
        data['finished_at'] = datetime.now(TZ).isoformat()
        if result['status'] == 'FAILED' and result['retryable']:
            data['transient_attempts'] += 1
        write(p, data)
    return {'status': result['status'], 'receipt': str(p)}


def release(automation_id, due, token, proof):
    if proof.get('executor_stopped') is not True or proof.get('remote_state_verified') is not True or not proof.get('authorization_source') or not proof.get('evidence'):
        raise ValueError('释放需原执行器已停止、远端核验及明确授权来源')
    with guard():
        p = path_for(automation_id, due)
        data = read(p)
        if data.get('claim', {}).get('token') != token:
            raise ValueError('claim token不匹配')
        data.setdefault('history', []).append({'released_claim': data.pop('claim'), 'proof': proof})
        data['result'] = {'period': period(automation_id, due), 'status': 'BLOCKED',
                          'summary': '旧执行器已停止并核对远端；以核对后的新输入恢复',
                          'postconditions': {}, 'evidence': proof['evidence'],
                          'blockers': [{'owner': 'Owner', 'next_action': '按远端核验摘要续跑', 'check_at': '本次恢复'}],
                          'retryable': False}
        data['finished_at'] = datetime.now(TZ).isoformat()
        write(p, data)
    return {'status': 'RELEASED', 'receipt': str(p)}


def status(automation_id, due):
    data = read(path_for(automation_id, due))
    if data.get('claim'):
        return {'status': 'RUNNING', 'period': period(automation_id, due), 'claim': data['claim']}
    result = data.get('result')
    if not result:
        return {'status': 'UNVERIFIED', 'period': period(automation_id, due)}
    validate_result(result, automation_id, period(automation_id, due))
    if data.get('skill_sha256') != skill_hash():
        return {'status': 'UNVERIFIED', 'reason': 'skill_version_changed', 'previous_status': result['status']}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['period', 'claim', 'check', 'finish', 'status', 'release'])
    parser.add_argument('--id', choices=IDS, required=True)
    parser.add_argument('--due', required=True)
    parser.add_argument('--executor', choices=['codex', 'cc'])
    parser.add_argument('--input')
    parser.add_argument('--token')
    parser.add_argument('--result')
    parser.add_argument('--proof')
    args = parser.parse_args()
    try:
        due = parse_due(args.due)
        if args.command == 'period':
            out = {'period': period(args.id, due), 'stage': IDS[args.id]}
        elif args.command == 'claim':
            if not args.executor or not args.input:
                raise ValueError('claim需要executor和input')
            out = claim(args.id, due, args.executor, args.input)
        elif args.command == 'check':
            if not args.token:
                raise ValueError('check需要token')
            out = {'status': 'VALID' if check(args.id, due, args.token) else 'INVALID'}
        elif args.command == 'release':
            if not args.token or not args.proof:
                raise ValueError('release需要token和proof')
            out = release(args.id, due, args.token, read(Path(args.proof)))
        elif args.command == 'finish':
            if not args.token or not args.result:
                raise ValueError('finish需要token和result')
            out = finish(args.id, due, args.token, read(Path(args.result)))
        else:
            out = status(args.id, due)
        print(json.dumps(out, ensure_ascii=False))
        return 0 if out['status' if 'status' in out else 'stage'] not in {'INVALID', 'LOCKED', 'BLOCKED'} else 2
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(json.dumps({'status': 'ERROR', 'message': str(exc)}, ensure_ascii=False))
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
