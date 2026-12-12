#!/usr/bin/env python3
"""agent-rules/natural-korean.md 를 output-styles/natural-korean.md 에서 생성한다.

Claude Code 의 output style 은 frontmatter(name·description·keep-coding-instructions)가
붙은 Markdown 이다. Codex CLI·Gemini CLI·Antigravity·Copilot CLI 에는 output style 이
없고, 세션마다 읽는 지시 파일(AGENTS.md·GEMINI.md·copilot-instructions.md)만 있다.
그래서 같은 본문에서 frontmatter 만 뗀 공용 버전을 만든다.

규칙 본문은 output-styles/natural-korean.md 하나만 손으로 고친다. 공용 버전까지 손으로
고치면 두 파일이 어긋나므로 생성물로 둔다(quick-rules.md 와 같은 방식).

본문은 모든 도구에서 그대로 읽히도록 도구 중립으로 쓴다. Claude Code 에서만 뜻이 통하는
표현(아래 _TOOL_SPECIFIC)이 본문에 들어가면 생성을 거부한다.

CLI:
    python3 scripts/build_agent_rules.py            # 생성
    python3 scripts/build_agent_rules.py --check    # 생성물이 원본과 일치하는지만 검사(쓰지 않음)
"""

from __future__ import annotations

import argparse
import os
import re
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.abspath(os.path.join(_HERE, ".."))
SOURCE = os.path.join(_REPO, "output-styles", "natural-korean.md")
OUT = os.path.join(_REPO, "agent-rules", "natural-korean.md")

HEADER = (
    "<!-- 생성물: scripts/build_agent_rules.py 가 output-styles/natural-korean.md 에서 "
    "frontmatter 를 떼어 만든다. 이 파일은 직접 고치지 말 것. -->\n"
)

# 다른 도구의 지시 파일에 들어가면 뜻이 통하지 않는 Claude Code 전용 표현.
_TOOL_SPECIFIC = (
    "이 스타일",
    "output style",
    "/output-style",
    "keep-coding-instructions",
    "Claude Code 답변",
)

_FRONTMATTER_RE = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)


class BuildError(Exception):
    pass


def strip_frontmatter(text: str) -> str:
    m = _FRONTMATTER_RE.match(text)
    if not m:
        raise BuildError(f"{os.path.relpath(SOURCE, _REPO)} 에 frontmatter(--- … ---)가 없다")
    return text[m.end():].lstrip("\n")


def render(source_text: str) -> str:
    body = strip_frontmatter(source_text)
    found = [p for p in _TOOL_SPECIFIC if p in body]
    if found:
        raise BuildError(
            "본문에 Claude Code 전용 표현이 있다: "
            + ", ".join(repr(p) for p in found)
            + " — 다른 도구의 지시 파일에서도 뜻이 통하도록 도구 중립 표현으로 고쳐라."
        )
    return HEADER + "\n" + body.rstrip("\n") + "\n"


def build() -> str:
    with open(SOURCE, encoding="utf-8") as f:
        return render(f.read())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="agent-rules/natural-korean.md 생성기")
    ap.add_argument(
        "--check",
        action="store_true",
        help="생성물이 원본과 일치하는지만 검사(파일을 쓰지 않음). CI용.",
    )
    args = ap.parse_args(argv)

    try:
        rendered = build()
    except BuildError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    rel_out = os.path.relpath(OUT, _REPO)
    if args.check:
        existing = ""
        if os.path.exists(OUT):
            with open(OUT, encoding="utf-8") as f:
                existing = f.read()
        if existing != rendered:
            print(
                f"error: {rel_out} 가 output-styles/natural-korean.md 와 어긋난다. "
                "`python3 scripts/build_agent_rules.py` 로 재생성하라.",
                file=sys.stderr,
            )
            return 1
        print(f"{rel_out} 최신 ({len(rendered.encode('utf-8'))} bytes)")
        return 0

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(rendered)
    print(f"{rel_out} 생성 — {len(rendered)}자 / {len(rendered.encode('utf-8'))} bytes")
    return 0


# ── 콘솔 하드닝 (#84) ───────────────────────────────────────────────
# Windows(cp949)에서 한글 출력이 UnicodeEncodeError 로 죽는 것을 막는다.
sys.path.insert(0, _HERE)
import console as _console  # noqa: E402

if __name__ == "__main__":
    _console.force_utf8_console()
    sys.exit(main())
