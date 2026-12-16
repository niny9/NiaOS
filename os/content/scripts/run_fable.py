#!/usr/bin/env python3
import argparse
import hashlib
import json
import subprocess
import sys
import math
import time
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Fable 5.2 task dispatcher")
    parser.add_argument("--input", required=True, help="Input file path or - for stdin")
    parser.add_argument("--output", required=True, help="Output file path")
    parser.add_argument("--receipt", required=True, help="Receipt file path")
    parser.add_argument("--timeout", type=int, default=400, help="Timeout in seconds")
    parser.add_argument("--cli", default="claude", help="CLI executable name")
    args = parser.parse_args()

    if args.timeout <= 0:
        sys.stderr.write("Error: timeout must be positive\n")
        sys.exit(2)

    try:
        if args.input == "-":
            task_content = sys.stdin.read()
        else:
            with open(args.input, "r", encoding="utf-8") as f:
                task_content = f.read()
    except Exception as e:
        sys.stderr.write(f"Error reading input: {e}\n")
        sys.exit(2)

    output_path = Path(args.output).resolve()
    receipt_path = Path(args.receipt).resolve()
    input_path = None if args.input == "-" else Path(args.input).resolve()

    if input_path and (output_path == input_path or receipt_path == input_path):
        sys.stderr.write("Error: input cannot be same as output or receipt\n")
        sys.exit(2)
    if output_path == receipt_path:
        sys.stderr.write("Error: output and receipt cannot be same path\n")
        sys.exit(2)
    if output_path.exists():
        sys.stderr.write("Error: output file already exists\n")
        sys.exit(2)
    if receipt_path.exists():
        sys.stderr.write("Error: receipt file already exists\n")
        sys.exit(2)

    for path in [output_path, receipt_path]:
        if not path.parent.exists():
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                sys.stderr.write(f"Error creating directory {path.parent}: {e}\n")
                sys.exit(2)

    prompt_hash = hashlib.sha256(task_content.encode("utf-8")).hexdigest()
    if not task_content.strip():
        parser.error("empty task input")
    start_time = datetime.now(timezone.utc)
    started = time.monotonic()
    model_requested = "claude-fable-5-2"

    cmd = [
        args.cli,
        "--bare",
        "-p",
        "--model",
        "claude-fable-5-2",
        "--tools",
        "",
        "--permission-mode",
        "dontAsk",
        "--strict-mcp-config",
        "--mcp-config",
        '{"mcpServers":{}}',
        "--setting-sources",
        "",
        "--settings",
        '{"disableAllHooks":true}',
        "--disable-slash-commands",
        "--no-session-persistence",
        "--output-format",
        "json",
    ]

    try:
        result = subprocess.run(
            cmd,
            input=task_content,
            capture_output=True,
            timeout=args.timeout,
            text=True,
        )
    except subprocess.TimeoutExpired:
        sys.stderr.write("Error: subprocess timeout\n")
        sys.exit(2)
    except Exception as e:
        sys.stderr.write(f"Error running subprocess: {e}\n")
        sys.exit(2)

    elapsed = time.monotonic() - started

    if result.returncode != 0:
        sys.stderr.write("Error: CLI returned non-zero exit code\n")
        sys.exit(2)

    try:
        response = json.loads(result.stdout)
    except json.JSONDecodeError:
        sys.stderr.write("Error: CLI output is not valid JSON\n")
        sys.exit(2)

    if not isinstance(response, dict):
        sys.stderr.write("Error: CLI output is not a dict\n")
        sys.exit(2)
    if response.get("is_error") is not False:
        sys.stderr.write("Error: CLI returned is_error true\n")
        sys.exit(2)

    model_usage = response.get("modelUsage", {})
    if not isinstance(model_usage, dict) or list(model_usage.keys()) != ["claude-fable-5-2"]:
        sys.stderr.write("Error: modelUsage must have exactly one key claude-fable-5-2\n")
        sys.exit(2)

    result_text = response.get("result", "")
    if not isinstance(result_text, str) or not result_text.strip():
        sys.stderr.write("Error: result must be nonempty text\n")
        sys.exit(2)

    cost = response.get("total_cost_usd")
    if type(cost) not in (int, float) or not math.isfinite(cost) or cost < 0:
        cost = None

    receipt = {
        "model_requested": model_requested,
        "model_reported": "claude-fable-5-2",
        "timestamp": start_time.isoformat(),
        "prompt_sha256": prompt_hash,
        "status": "success",
        "elapsed_seconds": elapsed,
    }
    usage = model_usage[model_requested]
    for key, field in [("inputTokens", "input_tokens"), ("outputTokens", "output_tokens"),
                       ("cacheReadInputTokens", "cache_read_tokens"), ("cacheCreationInputTokens", "cache_write_tokens")]:
        value = usage.get(key) if isinstance(usage, dict) else None
        receipt[field] = value if type(value) is int and value >= 0 else None
    if cost is not None:
        receipt["cost_usd"] = cost

    created_output = False
    created_receipt = False
    try:
        with output_path.open("x", encoding="utf-8") as output:
            created_output = True
            with receipt_path.open("x", encoding="utf-8") as file:
                created_receipt = True
                output.write(result_text)
                output.flush()
                json.dump(receipt, file, indent=2)
                file.write("\n")
    except OSError as error:
        if created_receipt:
            receipt_path.unlink(missing_ok=True)
        if created_output:
            output_path.unlink(missing_ok=True)
        sys.stderr.write(f"Error saving result and receipt: {error.strerror}\n")
        sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
