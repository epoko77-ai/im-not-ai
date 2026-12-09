#!/usr/bin/env python3
"""Claude·ChatGPT 웹앱 Skills 메뉴에 올리는 스킬 ZIP을 만든다.

웹앱은 하위 에이전트를 부를 수 없으므로 단일 호출판 SKILL.md
(`webapp/skills/humanize-korean/SKILL.md`)를 쓴다. 룰북·사전은 본체
`skills/humanize-korean/references/`에서, 런타임 스크립트는 `scripts/`에서
가져온다. 스크립트 목록은 install.sh 의 RUNTIME_SCRIPTS 를 읽어 복사 설치와
같은 묶음을 쓴다(목록이 두 곳으로 갈라지지 않게).

ZIP 구조 (업로드 규칙: 최상위에 스킬 폴더 하나, SKILL.md 는 하나만):

    humanize-korean/
      SKILL.md
      LICENSE
      references/  quick-rules.md · lexicon.json · rewriting-playbook.md ·
                   ai-tell-taxonomy.md · metrics.py · metrics_v2.py ·
                   baseline.json · baseline_v2.json
      scripts/     install.sh RUNTIME_SCRIPTS

같은 소스면 바이트까지 같은 ZIP이 나온다(항목 정렬·시각 고정). 파일 권한은
644, 폴더는 755 — ChatGPT 에서 600 권한 ZIP 이 런타임에 안 잡혔다는 제보가 있다.

    python3 scripts/build_webapp_skill.py                 # dist/humanize-korean-skill.zip
    python3 scripts/build_webapp_skill.py --out x.zip
    python3 scripts/build_webapp_skill.py --check         # 검증만, 파일은 안 쓴다
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NAME = "humanize-korean"
SKILL_SRC = REPO / "webapp" / "skills" / NAME / "SKILL.md"
REFS_SRC = REPO / "skills" / NAME / "references"
SCRIPTS_SRC = REPO / "scripts"
DEFAULT_OUT = REPO / "dist" / f"{NAME}-skill.zip"

# 스크립트가 런타임에 읽는 것 + SKILL.md 가 읽으라고 하는 것.
REF_FILES = (
    "quick-rules.md",
    "lexicon.json",
    "rewriting-playbook.md",
    "ai-tell-taxonomy.md",
    "metrics.py",
    "metrics_v2.py",
    "baseline.json",
    "baseline_v2.json",
)

DESC_MAX = 200  # Claude 웹앱 한도(Agent Skills 규격은 1024)
FIXED_TIME = (2026, 1, 1, 0, 0, 0)


def runtime_scripts() -> list[str]:
    text = (REPO / "install.sh").read_text(encoding="utf-8")
    m = re.search(r"RUNTIME_SCRIPTS=\((.*?)\)", text, re.S)
    if not m:
        raise SystemExit("install.sh 에서 RUNTIME_SCRIPTS 를 찾지 못했습니다")
    return m.group(1).split()


def frontmatter(md: str) -> dict[str, str]:
    m = re.match(r"---\n(.*?)\n---\n", md, re.S)
    if not m:
        raise SystemExit("SKILL.md frontmatter 가 없습니다")
    out = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        out[k.strip()] = v.strip()
    return out


def collect() -> list[tuple[str, bytes]]:
    """(ZIP 안 경로, 내용) 목록. 순서는 경로순."""
    files: list[tuple[str, bytes]] = [
        (f"{NAME}/SKILL.md", SKILL_SRC.read_bytes()),
        (f"{NAME}/LICENSE", (REPO / "LICENSE").read_bytes()),
    ]
    for f in REF_FILES:
        files.append((f"{NAME}/references/{f}", (REFS_SRC / f).read_bytes()))
    for f in runtime_scripts():
        files.append((f"{NAME}/scripts/{f}", (SCRIPTS_SRC / f).read_bytes()))
    return sorted(files)


def validate(files: list[tuple[str, bytes]]) -> list[str]:
    errors: list[str] = []
    names = [n for n, _ in files]
    skill_md = [n for n in names if n.endswith("SKILL.md")]
    if skill_md != [f"{NAME}/SKILL.md"]:
        errors.append(f"SKILL.md 는 {NAME}/SKILL.md 하나여야 합니다: {skill_md}")
    if any(not n.startswith(f"{NAME}/") for n in names):
        errors.append("최상위에는 스킬 폴더 하나만 있어야 합니다")
    md = dict(files)[f"{NAME}/SKILL.md"].decode("utf-8")
    fm = frontmatter(md)
    if fm.get("name") != NAME:
        errors.append(f"frontmatter name 이 폴더 이름({NAME})과 다릅니다: {fm.get('name')!r}")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", fm.get("name", "")):
        errors.append("name 은 소문자·숫자·하이픈 64자 이내여야 합니다")
    desc = fm.get("description", "")
    if not desc:
        errors.append("description 이 비었습니다")
    elif len(desc) > DESC_MAX:
        errors.append(f"description 이 {len(desc)}자입니다(한도 {DESC_MAX}자)")
    # 본문이 가리키는 references/·scripts/ 파일이 실제로 들어 있는지.
    for ref in sorted(set(re.findall(r"\b((?:references|scripts)/[\w.\-]+\.(?:md|json|py))", md))):
        if f"{NAME}/{ref}" not in names:
            errors.append(f"SKILL.md 가 가리키는 {ref} 가 ZIP 에 없습니다")
    return errors


def build(files: list[tuple[str, bytes]]) -> bytes:
    buf = io.BytesIO()
    dirs = sorted({n.rsplit("/", 1)[0] + "/" for n, _ in files} | {f"{NAME}/"})
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for d in dirs:
            info = zipfile.ZipInfo(d, FIXED_TIME)
            info.external_attr = (0o40755 << 16) | 0x10
            z.writestr(info, b"")
        for name, data in files:
            info = zipfile.ZipInfo(name, FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    return buf.getvalue()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--check", action="store_true", help="검증만 하고 ZIP 은 쓰지 않는다")
    args = ap.parse_args()

    files = collect()
    errors = validate(files)
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        return 1
    data = build(files)
    if args.check:
        print(f"ok: {len(files)} files, {len(data):,} bytes (not written)")
        return 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(data)
    print(f"wrote {args.out} — {len(files)} files, {len(data):,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
