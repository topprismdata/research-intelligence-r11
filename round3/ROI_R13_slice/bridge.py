#!/usr/bin/env python3
"""ROI R13 vertical slice bridge.

browser -> this bridge -> real `omp --mode rpc` child (hosted model, read-only tools)
         -> raw RPC frames streamed back to the browser over SSE.

Scope of this slice (deliberately narrow):
  * one read-only OMP session per opportunity click;
  * the child process may only use the `read` tool;
  * the child's working directory contains nothing but the opportunity record;
  * no proposal, no authorization, no execution, no business persistence.

The bridge never invents, rewrites or summarises OMP output: what the page shows
is the raw frame stream plus the child's own answer text.
"""
from __future__ import annotations

import json
import os
import queue
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
REGISTRY = ROOT.parent / "ROI_R12_package" / "ROI_R12_Opportunity_Registry.json"
# The console candidate (A16) served next to the standalone slice page. The
# page mounts its machine console only when this token is present, so the
# offline file:// copy stays a pure offline prototype.
CONSOLE = Path(os.environ.get(
    "ROI_SLICE_CONSOLE",
    str(ROOT.parent.parent / "design_a16_review" / "A16.html"),
))
HOST = "127.0.0.1"
PORT = int(os.environ.get("ROI_SLICE_PORT", "8731"))
MODEL = os.environ.get("ROI_SLICE_MODEL", "zhipu-coding-plan/glm-5.3-flash")
# Isolated OMP profile: its own agentDir (auth + agent.db + sessions), so the
# child's writes never touch the default profile's stores.
PROFILE = os.environ.get("ROI_SLICE_PROFILE", "roi-slice")
MAX_SESSIONS = 3
# Hard ceiling on what one browser click may spend on the hosted model.
MAX_COST_USD = os.environ.get("ROI_SLICE_MAX_COST_USD", "0.50")
# A session that never reaches a terminal receipt is torn down instead of idling.
MAX_SESSION_SECONDS = int(os.environ.get("ROI_SLICE_MAX_SECONDS", "180"))
# Per-serve token: the page gets it injected, every /api call must present it.
TOKEN = secrets.token_urlsafe(24)
# Raw receipts live outside the per-session temp dir so they survive cleanup.
LOG_DIR = Path(tempfile.gettempdir()) / "roi-slice-logs"

RECORD_FIELDS = [
    "opportunity_id", "name", "domain", "platform", "priority_proposed",
    "deadline_candidate", "deadline_type", "source_url", "evidence_level",
    "limitations", "checked_on", "eligibility",
]

SYSTEM_PROMPT = (
    "You are a read-only research assistant for the TopPrism ROI workbench. "
    "You may use ONLY the read tool, and ONLY on files inside the current working "
    "directory (the session workspace). Do not write, edit, execute, browse, or "
    "call any other tool. Do not state anything you did not actually read. "
    "When reporting fields, copy them verbatim from the file and always name the "
    "exact path you read."
)

USER_PROMPT = (
    "Use the read tool to open opportunity.json in the current working directory. "
    "Then report verbatim these fields: " + ", ".join(RECORD_FIELDS) + ". "
    "State the exact path you read. If a field is absent, say so."
)

_sessions: dict[str, "OmpSession"] = {}
_sessions_lock = threading.Lock()


class OmpSession:
    """One real `omp --mode rpc` child process, read-only, driven over stdio JSONL."""

    def __init__(self, opportunity: dict):
        self.id = str(uuid.uuid4())
        self.opportunity = opportunity
        self.tmp = Path(tempfile.mkdtemp(prefix=f"roi-slice-{self.id[:8]}-"))
        self.ws = self.tmp / "ws"
        self.session_dir = self.tmp / "sessions"
        self.ws.mkdir()
        self.session_dir.mkdir()
        record = {k: opportunity.get(k) for k in RECORD_FIELDS}
        (self.ws / "opportunity.json").write_text(
            json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        self.frames: queue.Queue = queue.Queue()
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        self.log_path = LOG_DIR / f"{self.id}.jsonl"
        self.prompt_id = "slice-prompt-1"
        self.state = {
            "session_id": self.id,
            "status": "starting",
            "model": MODEL,
            "cwd": str(self.ws),
            "opportunity_id": opportunity.get("opportunity_id"),
            "started_at": time.time(),
            "frames": 0,
            "read_paths": [],
            "answer": "",
            "terminal": False,
            "child_alive": True,
        }
        self.proc: subprocess.Popen | None = None
        self._terminated = False

    # -- rpc plumbing ---------------------------------------------------
    def _send(self, kind: str, rid: str, **payload) -> None:
        assert self.proc and self.proc.stdin
        self.proc.stdin.write(json.dumps({"type": kind, "id": rid, **payload}) + "\n")
        self.proc.stdin.flush()

    def _start(self) -> None:
        cmd = [
            shutil.which("omp") or "omp",
            "--mode", "rpc",
            "--no-ui",
            "--no-tools", "--tools=read",
            "--no-extensions", "--no-skills", "--no-rules", "--no-context-files",
            "--thinking=low",
            "--model=" + MODEL,
            "--profile=" + PROFILE,
            "--max-cost=" + MAX_COST_USD,
            "--cwd=" + str(self.ws),
            "--session-dir=" + str(self.session_dir),
            "--session-id=" + self.id,
            "--system-prompt=" + SYSTEM_PROMPT,
        ]
        self.state["command"] = " ".join(cmd)
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            cwd=str(self.ws),
        )
        threading.Thread(target=self._stderr_pump, daemon=True).start()
        threading.Thread(target=self._reader, daemon=True).start()
        threading.Thread(target=self._lifetime_watchdog, daemon=True).start()

    def _stderr_pump(self) -> None:
        assert self.proc and self.proc.stderr
        for line in self.proc.stderr:
            self.frames.put({"type": "stderr", "line": line.rstrip("\n")})

    def _reader(self) -> None:
        assert self.proc and self.proc.stdout
        for line in self.proc.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                frame = json.loads(line)
            except ValueError:
                frame = {"type": "unparsed", "raw": line}
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(frame, ensure_ascii=False) + "\n")
            self.state["frames"] += 1
            t = frame.get("type")

            if t == "tool_execution_start" and frame.get("toolName") == "read":
                args = frame.get("args") or {}
                if isinstance(args, dict) and args.get("path"):
                    self.state["read_paths"].append(args["path"])
            if t == "message_end":
                msg = frame.get("message") or {}
                if msg.get("role") == "assistant" and msg.get("stopReason") == "error":
                    self.state["status"] = "provider_error"
                    self.state["error"] = msg.get("errorMessage") or "unknown provider error"
                elif msg.get("role") == "assistant":
                    text = "".join(
                        c.get("text", "") for c in msg.get("content", []) if c.get("type") == "text"
                    ).strip()
                    if text:
                        self.state["answer"] = text
            if t == "prompt_result" and frame.get("id") == self.prompt_id:
                self.state["status"] = frame.get("status", "unknown")
                self.state["settled"] = frame.get("sessionSettled")
                self.state["terminal"] = True
                threading.Thread(target=self._retire, daemon=True).start()
            if t == "agent_end":
                self.state["agent_end"] = True

            self.frames.put(frame)

            if t == "ready":
                self._send("negotiate_protocol", "neg-1", protocolVersion=2)
            elif t == "response" and frame.get("id") == "neg-1":
                self._send("prompt", self.prompt_id, message=USER_PROMPT)
        self.state["exited"] = True

    # -- control --------------------------------------------------------
    def abort(self) -> dict:
        if self.proc and self.proc.poll() is None:
            try:
                self._send("abort", "abort-1")
                threading.Thread(target=self._abort_watchdog, daemon=True).start()
                return {"accepted": True}
            except (BrokenPipeError, ValueError):
                return {"accepted": False, "reason": "child stdin closed"}
        return {"accepted": False, "reason": "child not running"}

    def _abort_watchdog(self) -> None:
        """If no prompt_result follows the abort (e.g. it landed before dispatch),
        stop the child anyway: an aborted session must not hold a slot forever."""
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            if self.state.get("terminal"):
                return
            time.sleep(0.25)
        self.state["terminal"] = True
        self.state["status"] = "aborted"
        self.close()

    def _lifetime_watchdog(self) -> None:
        """Any path that never yields a terminal receipt (rejected prompt, failed
        handshake, hung model) must not keep a child and a slot alive forever."""
        deadline = time.monotonic() + MAX_SESSION_SECONDS
        while time.monotonic() < deadline:
            if self.state.get("terminal"):
                return
            time.sleep(0.5)
        self.state["terminal"] = True
        self.state["status"] = "timeout"
        self.close()

    def _retire(self) -> None:
        """A terminal prompt_result arrived: stop the child and drop its temp workspace.

        The raw receipt stays readable at self.log_path (kept outside the temp dir),
        and the session stops counting against MAX_SESSIONS.
        """
        time.sleep(1.5)
        self.close()

    def close(self) -> None:
        if self._terminated:
            return
        self._terminated = True
        if self.proc and self.proc.poll() is None:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        shutil.rmtree(self.tmp, ignore_errors=True)


def _registry() -> dict:
    return json.loads(REGISTRY.read_text(encoding="utf-8"))


def _parse_qs(raw: str) -> dict:
    out = {}
    for part in raw.split("&"):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k] = unquote(v)
    return out


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):  # keep the console readable
        sys.stderr.write("[bridge] " + fmt % args + "\n")

    # -- helpers --------------------------------------------------------
    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").strip()
        return host in {f"{HOST}:{PORT}", f"localhost:{PORT}"}

    def _origin_ok(self) -> bool:
        origin = (self.headers.get("Origin") or "").strip()
        if not origin:
            return True
        return origin in {f"http://{HOST}:{PORT}", f"http://localhost:{PORT}"}

    def _token_ok(self, query_token: str | None = None) -> bool:
        given = self.headers.get("X-Bridge-Token") or query_token or ""
        return secrets.compare_digest(given, TOKEN)

    def _guard(self, query: dict | None = None, require_token: bool = True) -> bool:
        if not self._host_ok():
            self._json(403, {"error": "forbidden host"})
            return False
        if not self._origin_ok():
            self._json(403, {"error": "forbidden origin"})
            return False
        if require_token and not self._token_ok((query or {}).get("token")):
            self._json(403, {"error": "missing or invalid bridge token"})
            return False
        return True

    def _json(self, code: int, payload) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except ValueError:
            return {}

    # -- routes ---------------------------------------------------------
    def do_GET(self):
        raw = self.path.split("?", 1)
        path, query = raw[0], _parse_qs(raw[1] if len(raw) > 1 else "")
        if path in ("/", "/index.html"):
            if not self._guard(require_token=False):
                return
            body = (ROOT / "index.html").read_text(encoding="utf-8").replace(
                "__BRIDGE_TOKEN__", TOKEN
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/console":
            # The console candidate: the same bytes as the delivered file,
            # with the per-serve token substituted so the machine console can
            # reach this bridge. Guarded exactly like the slice page.
            if not self._guard(require_token=False):
                return
            if not CONSOLE.exists():
                self._json(404, {"error": "console candidate not found",
                                 "expected_at": str(CONSOLE)})
                return
            body = CONSOLE.read_text(encoding="utf-8").replace(
                "__BRIDGE_TOKEN__", TOKEN
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/registry":
            if not self._guard(query):
                return
            self._json(200, _registry())
            return
        if path.startswith("/api/session/") and path.endswith("/events"):
            sid = path.split("/")[3]
            if not self._guard(query):
                return
            self._sse(sid)
            return
        if path.startswith("/api/session/") and path.endswith("/log"):
            sid = path.split("/")[3]
            if not self._guard(query):
                return
            sess = _sessions.get(sid)
            if not sess or not sess.log_path.exists():
                self._json(404, {"error": "unknown session"})
                return
            body = sess.log_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self._json(404, {"error": "not found"})

    def do_POST(self):
        raw = self.path.split("?", 1)
        path, query = raw[0], _parse_qs(raw[1] if len(raw) > 1 else "")
        if not self._guard(query):
            return
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip()
        if ctype != "application/json":
            self._json(415, {"error": "expected application/json"})
            return
        if path == "/api/session":
            self._create()
            return
        if path.startswith("/api/session/") and path.endswith("/abort"):
            sid = path.split("/")[3]
            sess = _sessions.get(sid)
            if not sess:
                self._json(404, {"error": "unknown session"})
                return
            self._json(200, sess.abort())
            return
        self._json(404, {"error": "not found"})

    def _create(self) -> None:
        body = self._body()
        oid = body.get("opportunity_id")
        reg = _registry()
        match = next((o for o in reg["opportunities"] if o["opportunity_id"] == oid), None)
        if not match:
            self._json(404, {"error": f"unknown opportunity_id {oid!r}"})
            return
        with _sessions_lock:
            live = [s for s in _sessions.values()
                     if s.proc and s.proc.poll() is None and not s.state.get("terminal")]
            if len(live) >= MAX_SESSIONS:
                self._json(429, {"error": "too many live sessions", "live": len(live)})
                return
            sess = OmpSession(match)
            _sessions[sess.id] = sess
        sess._start()
        self._json(201, {"session_id": sess.id, "state": sess.state, "command": sess.state["command"]})

    def _sse(self, sid: str) -> None:
        sess = _sessions.get(sid)
        if not sess:
            self._json(404, {"error": "unknown session"})
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.end_headers()
        last_beat = time.monotonic()
        try:
            while True:
                try:
                    frame = sess.frames.get(timeout=1.0)
                except queue.Empty:
                    if sess.state.get("exited") or sess.state.get("agent_end"):
                        break
                    if time.monotonic() - last_beat > 15:
                        last_beat = time.monotonic()
                        self.wfile.write(b": keepalive\n\n")
                        self.wfile.flush()
                    continue
                sess.state["child_alive"] = bool(sess.proc and sess.proc.poll() is None)
                payload = json.dumps({"frame": frame, "state": sess.state}, ensure_ascii=False)
                self.wfile.write(b"data: " + payload.encode("utf-8") + b"\n\n")
                self.wfile.flush()
                last_beat = time.monotonic()
                if frame.get("type") == "prompt_result" and frame.get("id") == sess.prompt_id:
                    break
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            try:
                self.wfile.write(b"event: end\ndata: {}\n\n")
                self.wfile.flush()
            except OSError:
                pass
            self.close_connection = True


def _shutdown(*_):
    for sess in list(_sessions.values()):
        sess.close()
    sys.exit(0)


def main() -> None:
    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    server.daemon_threads = True
    print(f"[bridge] model={MODEL}")
    print(f"[bridge] registry={REGISTRY}")
    print(f"[bridge] open http://{HOST}:{PORT}/")
    server.serve_forever()


if __name__ == "__main__":
    main()
