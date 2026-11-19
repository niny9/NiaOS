#!/usr/bin/env python3
"""Run Claude Code only when a NEXIS Codex automation failed or never started."""

from __future__ import annotations

import argparse
import ast
import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable, Optional
from zoneinfo import ZoneInfo


TIMEZONE = ZoneInfo("Asia/Shanghai")
PROFILE_ROOT = Path(os.environ.get("NEXIS_PROFILE_ROOT", str(Path.home() / ".lark-channel/profiles/nexis")))
CODEX_ROOT = Path(os.environ.get("NEXIS_CODEX_HOME", str(Path.home() / ".codex")))
AUTOMATIONS_ROOT = CODEX_ROOT / "automations"
SESSIONS_ROOT = CODEX_ROOT / "sessions"
SESSION_INDEX = CODEX_ROOT / "session_index.jsonl"
LARK_CLI = Path(os.environ.get("NEXIS_LARK_CLI", "lark-cli"))
LARK_WRAPPER = Path(os.environ.get("NEXIS_LARK_WRAPPER", str(PROFILE_ROOT / "bin/lark-cli")))
CLAUDE_BIN = Path(os.environ.get("NEXIS_CLAUDE_BIN", "claude"))
STATE_DIR = PROFILE_ROOT / "automations" / "codex-cc-fallback-state"
STATE_FILE = STATE_DIR / "state.json"
LOCK_FILE = STATE_DIR / "watch.lock"
LOG_DIR = PROFILE_ROOT / "logs" / "codex-cc-fallback"

EXPECTED_APP_ID = os.environ.get("NEXIS_EXPECTED_APP_ID", "")
NEXIS_CHAT_ID = os.environ.get("NEXIS_CHAT_ID", "")
AUTOMATION_IDS = ("nexis-17", "nexus", "nexus-2", "nexis-10", "nexis-12", "nexis-18")
SKILL_ROOT = Path(os.environ.get("NEXIS_SKILL_ROOT", str(Path(__file__).resolve().parents[1])))
sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import ops
WEEKDAY_CODES = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}

MISSING_RUN_GRACE = timedelta(minutes=30)
RUNNING_TIMEOUT = timedelta(hours=2)
WATCH_LOOKBACK = timedelta(hours=36)
RETRY_DELAY = timedelta(seconds=int(os.environ.get("NEXIS_CC_RETRY_DELAY_SECONDS", "1800")))
MAX_ATTEMPTS = 3
CLAUDE_TIMEOUT_SECONDS = int(os.environ.get("NEXIS_CC_TIMEOUT_SECONDS", "3600"))


@dataclass(frozen=True)
class Automation:
    automation_id: str
    name: str
    prompt: str
    rrule: str
    status: str
    cwd: Path
    memory_path: Path


@dataclass(frozen=True)
class CodexRun:
    session_id: str
    started_at: datetime
    completed_at: Optional[datetime]
    status: str
    error: Optional[str]
    path: Path


def now_local() -> datetime:
    return datetime.now(TIMEZONE)


def parse_iso(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(TIMEZONE)


def iso(value: datetime) -> str:
    return value.astimezone(TIMEZONE).isoformat(timespec="seconds")


def read_toml_scalar(path: Path, key: str, default: Any = None) -> Any:
    pattern = re.compile(rf"^{re.escape(key)}\s*=\s*(.+)$")
    for line in path.read_text(encoding="utf-8").splitlines():
        match = pattern.match(line)
        if match:
            return ast.literal_eval(match.group(1))
    return default


def load_automation(automation_id: str) -> Automation:
    if automation_id not in AUTOMATION_IDS:
        raise ValueError(f"unsupported automation: {automation_id}")
    toml_path = AUTOMATIONS_ROOT / automation_id / "automation.toml"
    if not toml_path.exists():
        raise FileNotFoundError(toml_path)
    cwds = read_toml_scalar(toml_path, "cwds", [])
    if not cwds:
        raise ValueError(f"automation {automation_id} has no cwd")
    return Automation(
        automation_id=automation_id,
        name=read_toml_scalar(toml_path, "name"),
        prompt=read_toml_scalar(toml_path, "prompt"),
        rrule=read_toml_scalar(toml_path, "rrule"),
        status=read_toml_scalar(toml_path, "status", "PAUSED"),
        cwd=Path(cwds[0]),
        memory_path=AUTOMATIONS_ROOT / automation_id / "memory.md",
    )


def parse_rrule(value: str) -> dict[str, str]:
    return dict(part.split("=", 1) for part in value.split(";") if "=" in part)


def is_last_day(day: date) -> bool:
    return (day + timedelta(days=1)).month != day.month


def schedule_for_day(automation: Automation, day: date) -> list[datetime]:
    rule = parse_rrule(automation.rrule)
    hour = int(rule.get("BYHOUR", "0"))
    minute = int(rule.get("BYMINUTE", "0"))
    scheduled = datetime.combine(day, time(hour, minute), TIMEZONE)
    if rule.get("FREQ") == "WEEKLY":
        weekdays = {WEEKDAY_CODES[item] for item in rule.get("BYDAY", "").split(",") if item}
        return [scheduled] if day.weekday() in weekdays else []
    if rule.get("FREQ") == "MONTHLY":
        month_days = {int(item) for item in rule.get("BYMONTHDAY", "").split(",") if item}
        due = day.day in {item for item in month_days if item > 0}
        due = due or (-1 in month_days and is_last_day(day))
        return [scheduled] if due else []
    raise ValueError(f"unsupported rrule: {automation.rrule}")


def period_key(automation: Automation, due: datetime) -> str:
    frequency = parse_rrule(automation.rrule).get("FREQ")
    if frequency == "WEEKLY":
        monday = ops.period(automation.automation_id, due).split("~")[0]
        return f"v2:{automation.automation_id}:week:{monday}"
    return f"v2:{automation.automation_id}:month:{due:%Y-%m}"


def due_groups(automation: Automation, start: date, end: date) -> dict[str, list[datetime]]:
    groups: dict[str, list[datetime]] = {}
    cursor = start
    while cursor <= end:
        for due in schedule_for_day(automation, cursor):
            groups.setdefault(period_key(automation, due), []).append(due)
        cursor += timedelta(days=1)
    return groups


def parse_session(path: Path) -> CodexRun:
    session_id = path.stem.rsplit("-", 5)[-5:]
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    task_complete: Optional[dict[str, Any]] = None
    actual_session_id = "-".join(session_id)
    with path.open(encoding="utf-8") as handle:
        for raw_line in handle:
            try:
                event = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "session_meta":
                payload = event.get("payload") or {}
                actual_session_id = payload.get("id") or payload.get("session_id") or actual_session_id
                timestamp = payload.get("timestamp") or event.get("timestamp")
                if timestamp:
                    started_at = parse_iso(timestamp)
            payload = event.get("payload") or {}
            if event.get("type") == "event_msg" and payload.get("type") == "task_complete":
                task_complete = payload
                if event.get("timestamp"):
                    completed_at = parse_iso(event["timestamp"])
    if started_at is None:
        started_at = datetime.fromtimestamp(path.stat().st_mtime, TIMEZONE)
    if task_complete is None:
        return CodexRun(actual_session_id, started_at, None, "running", None, path)
    error = task_complete.get("error")
    if error:
        if isinstance(error, dict):
            error_text = str(error.get("codex_error_info") or error.get("message") or error)
        else:
            error_text = str(error)
        return CodexRun(actual_session_id, started_at, completed_at, "failed", error_text, path)
    return CodexRun(actual_session_id, started_at, completed_at, "success", None, path)


def indexed_session_ids(name: str) -> list[str]:
    if not SESSION_INDEX.exists():
        return []
    ids: list[str] = []
    with SESSION_INDEX.open(encoding="utf-8") as handle:
        for raw_line in handle:
            try:
                item = json.loads(raw_line)
            except json.JSONDecodeError:
                continue
            if item.get("thread_name") == name and item.get("id"):
                ids.append(item["id"])
    return ids


def session_path(session_id: str) -> Optional[Path]:
    matches = list(SESSIONS_ROOT.rglob(f"*{session_id}.jsonl"))
    return max(matches, key=lambda item: item.stat().st_mtime) if matches else None


def latest_codex_run(automation: Automation, lower_bound: datetime, upper_bound: datetime) -> Optional[CodexRun]:
    candidates: list[CodexRun] = []
    for session_id in indexed_session_ids(automation.name):
        path = session_path(session_id)
        if path is None:
            continue
        run = parse_session(path)
        if lower_bound <= run.started_at <= upper_bound:
            candidates.append(run)
    return max(candidates, key=lambda run: run.started_at) if candidates else None


def lark_env() -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "PATH": os.environ.get("PATH", "/usr/local/bin:/usr/bin:/bin"),
            "LARK_CHANNEL": "1",
            "LARK_CHANNEL_HOME": str(PROFILE_ROOT.parent.parent),
            "LARK_CHANNEL_PROFILE": PROFILE_ROOT.name,
            "LARK_CHANNEL_CONFIG": str(PROFILE_ROOT / "lark-cli-source" / "config.json"),
            "LARKSUITE_CLI_CONFIG_DIR": str(PROFILE_ROOT / "lark-cli"),
        }
    )
    return env


def preflight_lark() -> dict[str, Any]:
    if not EXPECTED_APP_ID or not os.environ.get("NEXIS_LARK_WRAPPER"):
        raise RuntimeError("local identity configuration is required; refusing execution")
    proc = subprocess.run(
        [str(LARK_CLI), "auth", "status"],
        text=True,
        capture_output=True,
        env=lark_env(),
        timeout=30,
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "lark auth status failed")
    payload = json.loads(proc.stdout)
    bot = (payload.get("identities") or {}).get("bot") or {}
    user = (payload.get("identities") or {}).get("user") or {}
    if payload.get("appId") != EXPECTED_APP_ID:
        raise RuntimeError(f"wrong Feishu app: {payload.get('appId')}")
    if bot.get("status") != "ready" or not bot.get("available"):
        raise RuntimeError(f"99 bot is not ready: {bot.get('message')}")
    if user.get("available"):
        raise RuntimeError("nexus-codex unexpectedly has a user identity; refusing ambiguous execution")
    return {"app_id": payload.get("appId"), "identity": "bot", "profile": "nexus-codex"}


def load_state() -> dict[str, Any]:
    if not STATE_FILE.exists():
        return {"version": 1, "runs": {}}
    try:
        state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise RuntimeError("fallback state unreadable; refusing to reset idempotency history") from exc
    state.setdefault("version", 1)
    state.setdefault("runs", {})
    return state


def save_state(state: dict[str, Any]) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix="state.", suffix=".json", dir=str(STATE_DIR))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(state, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
        os.chmod(temp_name, 0o600)
        os.replace(temp_name, STATE_FILE)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def prompt_for_claude(automation: Automation, key: str, due_times: Iterable[datetime], trigger: str) -> str:
    due_text = ", ".join(iso(value) for value in due_times)
    return f"""你是 NEXIS 自动化的 Claude Code（CC）兜底执行器。Codex 没有完成这次任务，原因是：{trigger}。

本次运行键：{key}
原计划时间：{due_text}

必须先读 {SKILL_ROOT / "SKILL.md"}，按其中统一规则执行。原任务只是阶段入口，不覆盖统一规则。
先用统一ops.py的claim取得本阶段token；拿不到token则停止写入。每批外部写入前check，最后finish保存业务回执。
输入/结果摘要只能写工作区.nexis-ops目录；不得改代码、配置、凭证。使用原计划时间作为due，不按恢复当日改周期。

以下规则优先级高于原任务，必须全部遵守：
1. 所有飞书读取和写入只能调用 {LARK_WRAPPER}。不得直接调用 lark-cli，不得使用 --profile nexus，不得登录用户身份，不得以 Nia 或任何 user 身份发送。
2. 包装命令会强制使用飞书应用 99：app {EXPECTED_APP_ID}、profile nexus-codex、identity bot。若 99 缺少权限或不在群中，必须返回 FAILED；绝不能切换身份兜底。
3. 执行前读取 ${NEXIS_AGENT_SKILLS_ROOT}/lark-shared/SKILL.md，以及任务涉及的 ${NEXIS_AGENT_SKILLS_ROOT}/lark-base/SKILL.md、${NEXIS_AGENT_SKILLS_ROOT}/lark-im/SKILL.md；需要 Wiki/文档时再读取对应 skill。
4. 先检查飞书中的实际数据与原任务幂等键。若任务已经由其他执行器完成，返回 NOOP，不得重复写表、重复建记录或重复发群消息。
5. 在权限允许范围内完成原任务的读、判断、写回和发送全链路。所有写入继续遵守原任务的幂等规则。不要修改本机代码、配置、凭证或 Codex 自动化文件。
6. 不得把 token、secret、配置文件内容或个人敏感信息写入日志、群消息或最终结果。

原任务如下：
---
{automation.prompt}
---

最终按给定 JSON Schema 返回：status 只能是 SUCCESS、NOOP、FAILED；summary 用中文简述实际完成项；message_id 没发消息时为 null；errors 没有错误时为空数组。"""


def structured_result(payload: dict[str, Any]) -> Optional[dict[str, Any]]:
    value = payload.get("structured_output")
    if isinstance(value, dict):
        return value
    result = payload.get("result")
    if isinstance(result, str):
        try:
            decoded = json.loads(result)
        except json.JSONDecodeError:
            return None
        return decoded if isinstance(decoded, dict) else None
    return None


def redact(value: str) -> str:
    value = re.sub(r"(?i)(token|secret|api[_-]?key)(\s*[:=]\s*)\S+", r"\1\2<redacted>", value)
    return value[:4000]


def write_attempt_log(key: str, stdout: str, stderr: str) -> Path:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    safe_key = re.sub(r"[^A-Za-z0-9_.-]+", "-", key)
    stamp = now_local().strftime("%Y%m%d-%H%M%S")
    path = LOG_DIR / f"{safe_key}-{stamp}.json"
    payload = {"stdout": redact(stdout), "stderr": redact(stderr)}
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    path.chmod(0o600)
    return path


def append_memory(automation: Automation, outcome: dict[str, Any], trigger: str, log_path: Path) -> None:
    summary = redact(str(outcome.get("summary") or "无摘要"))
    errors = outcome.get("errors") or []
    error_text = redact("；".join(str(item) for item in errors)) if errors else "无"
    entry = (
        f"\n### CC fallback {iso(now_local())}\n"
        f"- 触发：{redact(trigger)}\n"
        f"- 身份：99 / nexus-codex / bot / {EXPECTED_APP_ID}\n"
        f"- 结果：{outcome.get('status', 'FAILED')}\n"
        f"- 摘要：{summary}\n"
        f"- 错误：{error_text}\n"
        f"- 日志：{log_path}\n"
    )
    automation.memory_path.parent.mkdir(parents=True, exist_ok=True)
    with automation.memory_path.open("a", encoding="utf-8") as handle:
        handle.write(entry)


def notify_final_failure(automation: Automation, key: str) -> dict[str, Any]:
    text = (
        "NEXIS 自动化兜底失败\n"
        f"• 任务：{automation.name}\n"
        "• Codex 与 CC 均未完成\n"
        "• 请 Nia 手动检查"
    )
    if not NEXIS_CHAT_ID:
        return {"sent": False, "error": "local chat configuration missing"}
    idempotency_key = "nexis-cc-failed-" + re.sub(r"[^A-Za-z0-9_.-]+", "-", key)
    proc = subprocess.run(
        [
            str(LARK_WRAPPER),
            "im",
            "+messages-send",
            "--chat-id",
            NEXIS_CHAT_ID,
            "--msg-type",
            "text",
            "--content",
            json.dumps({"text": text}, ensure_ascii=False),
            "--idempotency-key",
            idempotency_key,
            "--format",
            "json",
        ],
        text=True,
        capture_output=True,
        env=lark_env(),
        timeout=30,
    )
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        payload = {}
    if proc.returncode != 0 or not payload.get("ok"):
        return {
            "sent": False,
            "error": redact(proc.stderr.strip() or proc.stdout.strip() or f"exit {proc.returncode}"),
        }
    data = payload.get("data") or {}
    return {"sent": True, "message_id": data.get("message_id")}


def invoke_claude(automation: Automation, key: str, due_times: list[datetime], trigger: str) -> tuple[dict[str, Any], Path]:
    preflight_lark()
    schema = {
        "type": "object",
        "properties": {
            "status": {"type": "string", "enum": ["SUCCESS", "NOOP", "FAILED"]},
            "summary": {"type": "string"},
            "message_id": {"type": ["string", "null"]},
            "errors": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["status", "summary", "message_id", "errors"],
        "additionalProperties": False,
    }
    command = [
        "/bin/zsh",
        "-lic",
        f'exec {CLAUDE_BIN} "$@"',
        "claude",
        "-p",
        prompt_for_claude(automation, key, due_times, trigger),
        "--output-format",
        "json",
        "--model",
        os.environ.get("NEXIS_CC_MODEL", "sonnet"),
        "--fallback-model",
        os.environ.get("NEXIS_CC_FALLBACK_MODEL", "haiku"),
        "--json-schema",
        json.dumps(schema, ensure_ascii=False, separators=(",", ":")),
        "--permission-mode",
        "dontAsk",
        "--allowedTools",
        f"Bash({LARK_WRAPPER}:*)",
        f"Bash(python3 {SKILL_ROOT / 'scripts/ops.py'}:*)",
        "Write",
        "Read",
        "Grep",
        "Glob",
        "WebFetch",
        "WebSearch",
        "--no-session-persistence",
        "--max-budget-usd",
        os.environ.get("NEXIS_CC_MAX_BUDGET_USD", "5.00"),
    ]
    try:
        proc = subprocess.run(
            command,
            cwd=automation.cwd,
            env=lark_env(),
            text=True,
            capture_output=True,
            timeout=CLAUDE_TIMEOUT_SECONDS,
        )
        stdout, stderr = proc.stdout, proc.stderr
        log_path = write_attempt_log(key, stdout, stderr)
        try:
            payload = json.loads(stdout)
        except json.JSONDecodeError:
            payload = {"is_error": True, "errors": ["Claude Code returned invalid JSON"]}
        result = structured_result(payload)
        if proc.returncode != 0 or payload.get("is_error") or result is None:
            errors = payload.get("errors") or [stderr.strip() or stdout.strip() or f"exit {proc.returncode}"]
            outcome = {
                "status": "FAILED",
                "summary": "Claude Code 未完成兜底执行",
                "message_id": None,
                "errors": [redact(str(item)) for item in errors],
            }
        else:
            outcome = result
        return outcome, log_path
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode() if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr = exc.stderr.decode() if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        log_path = write_attempt_log(key, stdout, stderr + "\nClaude Code timed out")
        return {
            "status": "FAILED",
            "summary": "Claude Code 兜底执行超时",
            "message_id": None,
            "errors": [f"timeout after {CLAUDE_TIMEOUT_SECONDS}s"],
        }, log_path


def evaluate_trigger(automation: Automation, due_times: list[datetime], now: datetime) -> tuple[str, Optional[CodexRun]]:
    lower_bound = min(due_times) - timedelta(minutes=5)
    run = latest_codex_run(automation, lower_bound, now + timedelta(minutes=5))
    if run is None:
        if now >= min(due_times) + MISSING_RUN_GRACE:
            return "Codex 在计划时间后 30 分钟内未启动", None
        return "waiting", None
    if run.status == "success":
        return "codex_success", run
    if run.status == "failed":
        return f"Codex 失败：{run.error or 'unknown error'}", run
    if now - run.started_at > RUNNING_TIMEOUT:
        return "codex_running_unconfirmed", run
    return "codex_running", run


def run_group(
    automation: Automation,
    key: str,
    due_times: list[datetime],
    now: datetime,
    state: dict[str, Any],
    dry_run: bool,
) -> dict[str, Any]:
    trigger, codex_run = evaluate_trigger(automation, due_times, now)
    current = (state.get("runs") or {}).get(key) or {}
    receipt = ops.status(automation.automation_id, min(due_times))
    business_status = receipt.get("status")
    if business_status in {"SUCCESS", "NOOP"}:
        return {"key": key, "action": "skip", "reason": "business_verified", "business_status": business_status}
    if business_status in {"BLOCKED", "PARTIAL", "WAITING", "RUNNING"}:
        return {"key": key, "action": "blocked", "reason": business_status, "details": receipt}
    if business_status == "FAILED" and not receipt.get("retryable"):
        return {"key": key, "action": "blocked", "reason": "non_transient_failure"}
    if trigger == "codex_success":
        state["runs"][key] = {**current, "status": "execution_completed_unverified",
                              "automation_id": automation.automation_id,
                              "session_id": codex_run.session_id if codex_run else None,
                              "updated_at": iso(now)}
        return {"key": key, "action": "blocked", "reason": "business_receipt_missing"}
    if trigger in {"waiting", "codex_running", "codex_running_unconfirmed"}:
        return {"key": key, "action": "wait", "reason": trigger}
    if current.get("status") in {"cc_success", "cc_noop", "codex_success", "execution_completed_unverified"}:
        return {"key": key, "action": "blocked", "reason": "legacy_result_requires_business_verification"}
    attempts = int(current.get("attempts") or 0)
    last_attempt = parse_iso(current["last_attempt_at"]) if current.get("last_attempt_at") else None
    if attempts >= MAX_ATTEMPTS:
        return {"key": key, "action": "blocked", "reason": "max_attempts", "attempts": attempts}
    if last_attempt and now - last_attempt < RETRY_DELAY:
        return {"key": key, "action": "wait", "reason": "retry_delay", "attempts": attempts}
    if dry_run:
        return {
            "key": key,
            "action": "would_run_cc",
            "reason": trigger,
            "profile": "nexus-codex",
            "identity": "bot",
            "app_id": EXPECTED_APP_ID,
        }
    try:
        outcome, log_path = invoke_claude(automation, key, due_times, trigger)
    except Exception as exc:
        outcome = {"status": "FAILED", "summary": "兜底前置检查失败", "message_id": None, "errors": [redact(str(exc))]}
        log_path = write_attempt_log(key, "", redact(str(exc)))
    receipt = ops.status(automation.automation_id, min(due_times))
    if receipt.get("status") not in {"SUCCESS", "NOOP"}:
        outcome = {"status": "FAILED", "summary": "业务未验证完成：" + str(receipt.get("status")),
                   "message_id": outcome.get("message_id"), "errors": ["查看统一业务回执，禁止把会话完成当成功"]}

    attempts += 1
    status = str(outcome.get("status") or "FAILED")
    state["runs"][key] = {
        "status": {"SUCCESS": "cc_success", "NOOP": "cc_noop"}.get(status, "cc_failed"),
        "automation_id": automation.automation_id,
        "attempts": attempts,
        "last_attempt_at": iso(now_local()),
        "trigger": trigger,
        "summary": redact(str(outcome.get("summary") or "")),
        "message_id": outcome.get("message_id"),
        "errors": [redact(str(item)) for item in (outcome.get("errors") or [])],
        "log_path": str(log_path),
    }
    if status == "FAILED" and attempts >= MAX_ATTEMPTS:
        state["runs"][key]["final_failure_notice"] = {"sent": False, "reason": "local_business_blocker_recorded"}
    append_memory(automation, outcome, trigger, log_path)
    return {
        "key": key,
        "action": "cc_completed" if status in {"SUCCESS", "NOOP"} else "cc_failed",
        "result": outcome,
        "attempts": attempts,
        "log_path": str(log_path),
    }


def watch(now: datetime, state: dict[str, Any], dry_run: bool) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    start = (now - timedelta(days=8)).date()
    for automation_id in AUTOMATION_IDS:
        automation = load_automation(automation_id)
        if automation.status != "ACTIVE":
            continue
        for key, all_due_times in due_groups(automation, start, now.date()).items():
            due_times = [value for value in all_due_times if value <= now]
            current = (state.get("runs") or {}).get(key) or {}
            pending_retry = current.get("status") == "cc_failed" and int(current.get("attempts") or 0) < MAX_ATTEMPTS
            if not due_times or (now - max(due_times) > WATCH_LOOKBACK and not pending_retry):
                continue
            results.append(run_group(automation, key, due_times, now, state, dry_run))
    return results


def recover(automation_id: str, now: datetime, state: dict[str, Any], dry_run: bool) -> dict[str, Any]:
    automation = load_automation(automation_id)
    if parse_rrule(automation.rrule).get("FREQ") == "WEEKLY":
        start = now.date() - timedelta(days=now.weekday())
        end = start + timedelta(days=6)
    else:
        start = now.date().replace(day=1)
        next_month = (start.replace(day=28) + timedelta(days=4)).replace(day=1)
        end = next_month - timedelta(days=1)
    groups = due_groups(automation, start, end)
    due_groups_now = [(key, [item for item in values if item <= now]) for key, values in groups.items()]
    due_groups_now = [(key, values) for key, values in due_groups_now if values]
    if not due_groups_now:
        return {"automation_id": automation_id, "action": "not_due"}
    key, due_times = due_groups_now[-1]
    return run_group(automation, key, due_times, now, state, dry_run)


def acquire_lock() -> Any:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    handle = LOCK_FILE.open("a+")
    try:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        handle.close()
        return None
    return handle


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--watch", action="store_true", help="scan due automations")
    mode.add_argument("--recover", choices=AUTOMATION_IDS, help="recover the current period")
    mode.add_argument("--status", action="store_true", help="print saved fallback state")
    parser.add_argument("--dry-run", action="store_true", help="do not invoke Claude Code or write state")
    parser.add_argument("--now", help="override current time for validation")
    parser.add_argument("--due", help="original scheduled time, required for explicit recovery")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.status:
        print(json.dumps(load_state(), ensure_ascii=False, indent=2))
        return 0
    lock_handle = acquire_lock()
    if lock_handle is None:
        print(json.dumps({"ok": True, "action": "skip", "reason": "already_running"}, ensure_ascii=False))
        return 0
    try:
        current = parse_iso(args.now) if args.now else now_local()
        state = load_state()
        if args.watch:
            result: Any = watch(current, state, args.dry_run)
        else:
            if not args.due:
                raise ValueError("recovery requires --due with the original scheduled time")
            due = parse_iso(args.due)
            if due > current:
                raise ValueError("cannot recover a future run")
            automation = load_automation(args.recover)
            if automation.status != "ACTIVE":
                result = {"action": "blocked", "reason": "automation_paused"}
            else:
                result = run_group(automation, period_key(automation, due), [due], current, state, args.dry_run)
        if not args.dry_run:
            save_state(state)
        print(json.dumps({"ok": True, "now": iso(current), "result": result}, ensure_ascii=False, indent=2))
        failed = result.get("action") == "cc_failed" if isinstance(result, dict) else any(
            item.get("action") == "cc_failed" for item in result
        )
        return 1 if failed else 0
    finally:
        fcntl.flock(lock_handle.fileno(), fcntl.LOCK_UN)
        lock_handle.close()


if __name__ == "__main__":
    sys.exit(main())
