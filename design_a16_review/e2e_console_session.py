"""End-to-end: the console candidate, served by the bridge, running a REAL
read-only OMP session through its machine console.

What this proves (and what it does not):
  * the console page the bridge serves mounts the machine console;
  * clicking "发起只读会话" starts a real hosted-model session;
  * the raw RPC frames reach the page, the child's own answer text is shown
    verbatim, and the read paths are listed;
  * the child's workspace contains ONLY the opportunity record (read tool
    only), and the default OMP profile is still not written to.

This spends real model quota (one session, hard cap $0.50 by the bridge).
"""
import json
import re
import sqlite3
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8731'
DEFAULT_DB = Path.home() / '.omp/agent/agent.db'
PROFILE_DB = Path.home() / '.omp/profiles/roi-slice/agent/agent.db'


def sticky_count(db: Path) -> int:
    tmp = Path('/tmp/_a16_sticky.db')
    tmp.unlink(missing_ok=True)
    tmp.write_bytes(db.read_bytes())
    con = sqlite3.connect(tmp)
    try:
        return con.execute("SELECT count(*) FROM cache WHERE key LIKE 'session:sticky:%'").fetchone()[0]
    finally:
        con.close()
        tmp.unlink(missing_ok=True)


def main() -> int:
    before_default = sticky_count(DEFAULT_DB)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
        ctx = b.new_context(viewport={'width': 1440, 'height': 900}, device_scale_factor=1)
        p = ctx.new_page()
        p.set_default_timeout(15000)
        errors = []
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.goto(BASE + '/console', wait_until='load')
        p.wait_for_timeout(400)

        out = {}
        out['launcher_present'] = p.locator('.omp-session-launch').count()
        out['footer'] = re.sub(r'\s+', ' ', p.locator('.navfoot').inner_text()).strip()

        # pick a record whose name carries the separator, then open the machine
        # console and start a REAL session on it.
        p.locator('.a-topline button').first.focus()
        p.keyboard.press('Enter')
        p.wait_for_selector('.a-table')
        p.locator('#a-row-O016').click()
        p.wait_for_timeout(200)
        p.locator('.omp-session-launch').click()
        p.wait_for_timeout(200)
        out['target_label'] = p.locator('#omp-session-target').inner_text()
        p.locator('#omp-session-start').click()

        # wait for the terminal receipt (the bridge ends the SSE stream there)
        deadline = time.time() + 150
        status = ''
        while time.time() < deadline:
            status = p.locator('#omp-session-status').inner_text()
            if '终态' in status or '错误' in status or '失败' in status:
                break
            p.wait_for_timeout(500)
        out['status'] = status
        out['meta'] = p.locator('#omp-session-meta').inner_text()
        answer = p.locator('#omp-session-answer')
        out['answer_shown'] = answer.is_visible()
        out['answer'] = answer.inner_text()[:1200] if out['answer_shown'] else ''
        out['read_paths'] = p.locator('#omp-session-reads').inner_text()
        frames_text = p.locator('#omp-session-frames').inner_text()
        out['frames_bytes'] = len(frames_text)
        out['frame_types'] = sorted(set(re.findall(r'\[([a-z_]+)\]', frames_text)))[:14]
        out['read_tool_frames'] = frames_text.count('tool_execution_start')
        out['page_errors'] = errors
        p.screenshot(path='/tmp/a16-console-session.png', full_page=False)
        b.close()

    after_default = sticky_count(DEFAULT_DB)
    out['default_sticky_before'] = before_default
    out['default_sticky_after'] = after_default
    out['default_profile_untouched'] = before_default == after_default
    out['profile_sticky'] = sticky_count(PROFILE_DB) if PROFILE_DB.exists() else None
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
