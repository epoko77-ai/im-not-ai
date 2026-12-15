#!/usr/bin/env python3
"""전역 지시 파일에 natural-korean 블록을 넣고, 갱신하고, 뺀다.

Codex(~/.codex/AGENTS.md)·Gemini CLI·Antigravity(~/.gemini/GEMINI.md)·Copilot CLI
(~/.copilot/copilot-instructions.md)의 전역 지시 파일은 사용자가 직접 쓰는 내용과 함께
쓰는 파일 하나다. 그래서 심링크로 덮지 않고, 표시 주석으로 감싼 블록만 관리한다.
블록 바깥의 내용은 한 글자도 바꾸지 않는다.

    <!-- im-not-ai:natural-korean BEGIN (install.sh가 관리합니다. ...) -->
    (agent-rules/natural-korean.md 내용)
    <!-- im-not-ai:natural-korean END -->

동작:
    install  블록이 없으면 파일 끝에 붙이고(파일이 없으면 만든다), 있으면 내용을 바꾼다.
    refresh  블록이 이미 있을 때만 내용을 바꾼다. 없으면 아무것도 하지 않는다.
             (install.sh 를 --agent-rules 없이 다시 실행할 때 — update.sh 경로)
    remove   블록과, install 이 붙이며 넣은 앞쪽 빈 줄 하나를 지운다. 파일은 남긴다.

안전장치:
    - BEGIN·END 표지가 짝이 맞지 않으면(두 번 이상, 순서 역전, 한쪽만) 손대지 않고 exit 2.
    - 대상이 심링크면 링크를 끊지 않고 링크가 가리키는 실제 파일을 고친다.
    - 내용이 바뀔 때만 쓰고, --backup 경로가 있으면 쓰기 전에 원본을 복사해 둔다.
    - 원래 줄바꿈(\\n 또는 \\r\\n)을 유지한다.

CLI:
    python3 scripts/agent_rules_block.py install --target FILE --source FILE [--backup FILE] [--dry-run]
    python3 scripts/agent_rules_block.py refresh --target FILE --source FILE [--backup FILE] [--dry-run]
    python3 scripts/agent_rules_block.py remove  --target FILE [--backup FILE] [--dry-run]
    python3 scripts/agent_rules_block.py status  --target FILE      # 블록 있음 0 / 없음 1

바뀐 것이 있을 때만 한 줄을 출력한다(installed/updated/removed). 바뀐 것이 없으면 조용하다.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
import tempfile

MARK = "im-not-ai:natural-korean"
BEGIN_LINE = (
    f"<!-- {MARK} BEGIN (install.sh가 관리합니다. 직접 고치면 다음 설치·업데이트 때 덮어씁니다) -->"
)
END_LINE = f"<!-- {MARK} END -->"

_BEGIN_RE = re.compile(r"^<!-- " + re.escape(MARK) + r" BEGIN\b.*-->\s*$")
_END_RE = re.compile(r"^<!-- " + re.escape(MARK) + r" END -->\s*$")


class BlockError(Exception):
    pass


def _newline(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def _find(lines: list[str]) -> tuple[int, int] | None:
    begins = [i for i, line in enumerate(lines) if _BEGIN_RE.match(line)]
    ends = [i for i, line in enumerate(lines) if _END_RE.match(line)]
    if not begins and not ends:
        return None
    if len(begins) != 1 or len(ends) != 1 or ends[0] < begins[0]:
        raise BlockError(
            f"표지가 짝이 맞지 않는다(BEGIN {len(begins)}개, END {len(ends)}개) — "
            "손으로 정리한 뒤 다시 실행하라"
        )
    return begins[0], ends[0]


def _block_lines(content: str) -> list[str]:
    body = content.replace("\r\n", "\n").rstrip("\n").split("\n")
    return [BEGIN_LINE, *body, END_LINE]


def has_block(text: str) -> bool:
    nl = _newline(text)
    return _find(text.split(nl)) is not None


def apply_install(text: str, content: str) -> str:
    """블록이 없으면 끝에 붙이고, 있으면 그 자리에서 내용만 바꾼다."""
    nl = _newline(text) if text else "\n"
    lines = text.split(nl) if text else []
    span = _find(lines)
    block = _block_lines(content)
    if span is not None:
        b, e = span
        return nl.join(lines[:b] + block + lines[e + 1:])
    if not text.strip():
        return nl.join(block) + nl
    head = text if text.endswith(nl) else text + nl
    return head + nl + nl.join(block) + nl


def apply_refresh(text: str, content: str) -> str:
    """블록이 있을 때만 내용을 바꾼다."""
    if not text or not has_block(text):
        return text
    return apply_install(text, content)


def apply_remove(text: str) -> str:
    """블록과, install 이 붙이며 넣은 바로 앞 빈 줄 하나를 지운다."""
    if not text:
        return text
    nl = _newline(text)
    lines = text.split(nl)
    span = _find(lines)
    if span is None:
        return text
    b, e = span
    start = b - 1 if b > 0 and lines[b - 1] == "" else b
    rest = lines[:start] + lines[e + 1:]
    result = nl.join(rest)
    if not result.strip():
        return ""
    if b > 0 and not result.endswith(nl):
        result += nl
    return result


def _read(path: str) -> str:
    if not os.path.exists(path):
        return ""
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def _write_atomic(path: str, text: str) -> None:
    directory = os.path.dirname(path) or "."
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".natural-korean.", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        if os.path.exists(path):
            shutil.copymode(path, tmp)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def run(action: str, target: str, source: str | None, backup: str | None, dry_run: bool) -> int:
    real = os.path.realpath(target)  # 심링크면 링크가 아니라 실제 파일을 고친다
    try:
        before = _read(real)
    except UnicodeDecodeError:
        print(f"error: {target} 가 UTF-8 이 아니다 — 손대지 않음", file=sys.stderr)
        return 2

    try:
        if action == "status":
            return 0 if before and has_block(before) else 1
        if action == "remove":
            after = apply_remove(before)
        else:
            if not source:
                print("error: --source 가 필요하다", file=sys.stderr)
                return 2
            with open(source, encoding="utf-8") as f:
                content = f.read()
            after = (apply_install if action == "install" else apply_refresh)(before, content)
    except BlockError as e:
        print(f"refuse: {target} — {e}", file=sys.stderr)
        return 2

    if after == before:
        return 0

    verb = {
        "install": "installed" if not (before and has_block(before)) else "updated",
        "refresh": "updated",
        "remove": "removed",
    }[action]
    if dry_run:
        print(f"+ ({verb}) natural-korean 블록: {target} (dry-run)")
        return 0
    if backup and before:
        os.makedirs(os.path.dirname(backup), exist_ok=True)
        shutil.copy2(real, backup)
    _write_atomic(real, after)
    print(f"{verb}: {target} (natural-korean 블록)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="전역 지시 파일의 natural-korean 블록 관리")
    ap.add_argument("action", choices=("install", "refresh", "remove", "status"))
    ap.add_argument("--target", required=True, help="전역 지시 파일 경로")
    ap.add_argument("--source", help="블록에 넣을 내용(agent-rules/natural-korean.md)")
    ap.add_argument("--backup", help="바뀌기 전 원본을 복사해 둘 경로")
    ap.add_argument("--dry-run", action="store_true", help="쓰지 않고 할 일만 출력")
    args = ap.parse_args(argv)
    return run(args.action, args.target, args.source, args.backup, args.dry_run)


# ── 콘솔 하드닝 (#84) ───────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import console as _console  # noqa: E402

if __name__ == "__main__":
    _console.force_utf8_console()
    sys.exit(main())
