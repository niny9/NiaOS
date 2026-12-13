"""A bounded stdio client for the desktop Concat MCP server (no shell)."""

import json
import os
from pathlib import Path
import queue
import shutil
import subprocess
import threading
import time


def executable(binary=None):
    candidate = binary or os.environ.get("NIA_CONCAT_BIN") or shutil.which("concat")
    if not candidate:
        for name in ("concat", "Concat"):
            path = Path("/Applications/Concat.app/Contents/MacOS") / name
            if path.is_file():
                candidate = str(path)
                break
    if not candidate or not Path(candidate).is_file():
        raise ValueError("Concat is not installed; supply --binary or NIA_CONCAT_BIN")
    return str(Path(candidate).resolve())


class Client:
    def __init__(self, binary, roots, log_dir, timeout=45):
        self.timeout, self.sequence = timeout, 0
        self.messages = queue.Queue()
        self.errors = (log_dir / "concat-stderr.log").open("wb")
        self.log = (log_dir / "concat-rpc.jsonl").open("w", encoding="utf8")
        self.process = None
        try:
            self.process = subprocess.Popen(
                [executable(binary), "--mcp", "headless"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=self.errors,
                text=True,
                encoding="utf8",
                env=dict(os.environ, CONCAT_MCP_ROOTS=os.pathsep.join(map(str, roots))),
            )
            threading.Thread(target=self._read, daemon=True).start()
            initialized = self.request(
                "initialize",
                dict(
                    protocolVersion="2025-06-18",
                    capabilities={},
                    clientInfo=dict(name="nia-content-os", version="0.1"),
                ),
            )
            if initialized.get("protocolVersion") != "2025-06-18":
                raise ValueError("Unsupported Concat MCP protocol version")
            self._send(dict(jsonrpc="2.0", method="notifications/initialized"))
        except BaseException:
            self.close()
            raise

    def _read(self):
        try:
            for line in self.process.stdout:
                try:
                    self.messages.put(json.loads(line))
                except ValueError:
                    self.messages.put(ValueError("Invalid JSON from Concat stdout"))
        finally:
            self.messages.put(EOFError("Concat exited; see concat-stderr.log"))

    def _record(self, direction, message):
        self.log.write(
            json.dumps(dict(direction=direction, message=message), ensure_ascii=False)
            + "\n"
        )
        self.log.flush()

    def _send(self, message):
        self._record("request", message)
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()

    def request(self, method, params, timeout=None):
        self.sequence += 1
        request_id = self.sequence
        self._send(dict(jsonrpc="2.0", id=request_id, method=method, params=params))
        deadline = time.monotonic() + (self.timeout if timeout is None else timeout)
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ValueError(
                    "Concat timed out during " + method + "; no automatic retry"
                )
            try:
                reply = self.messages.get(timeout=remaining)
            except queue.Empty:
                raise ValueError(
                    "Concat timed out during " + method + "; no automatic retry"
                )
            if isinstance(reply, Exception):
                raise ValueError(str(reply))
            if not isinstance(reply, dict):
                raise ValueError("Invalid Concat RPC envelope")
            self._record("response", reply)
            # Notifications may precede a response, but cannot extend the deadline.
            if "id" not in reply:
                continue
            if reply.get("id") != request_id:
                raise ValueError("Unexpected Concat response id")
            if "error" in reply:
                raise ValueError("Concat RPC error: " + json.dumps(reply["error"]))
            return reply["result"]

    def call(self, name, arguments):
        reply = self.request("tools/call", dict(name=name, arguments=arguments))
        if reply.get("isError"):
            raise ValueError(
                "Concat refused " + name + ": " + json.dumps(reply.get("content"))
            )
        result = reply.get("structuredContent")
        if result is None:
            texts = [
                x["text"] for x in reply.get("content", []) if x.get("type") == "text"
            ]
            try:
                result = json.loads("\n".join(texts))
            except ValueError:
                raise ValueError("Non-JSON Concat tool result: " + name)
        if not isinstance(result, dict):
            raise ValueError("Unexpected Concat result: " + name)
        return result

    def close(self):
        if self.process:
            if self.process.stdin:
                try:
                    self.process.stdin.close()
                except OSError:
                    pass
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.terminate()
                try:
                    self.process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait(timeout=3)
            self.process.stdout.close()
        self.errors.close()
        self.log.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
