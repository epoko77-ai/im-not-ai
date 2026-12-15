"""output-styles/natural-korean.md 의 배포 계약과 taxonomy ID 정합을 검증한다.

natural-korean 은 quick-rules.md 처럼 taxonomy 에서 자동 생성되지 않는다. 윤문 처방을
"쓰는 단계에서 피하기" 규칙으로 손수 옮긴 문서라, commit-lexicon.md 와 같은 종류의
ID 드리프트가 생길 수 있다. 생성기 대신 이 검사로 묶어 둔다.

배포 계약:
    - 플러그인은 루트 output-styles/ 를 기본 스캔한다. plugin.json 에 outputStyles 를
      넣으면 기본 스캔이 대체되므로(skills 필드와 같은 함정) 두지 않는다.
    - 선택하면 Claude Code 의 코딩 지침이 빠지지 않도록 keep-coding-instructions: true.
    - force-for-plugin 은 두지 않는다. 플러그인을 켠 사용자의 outputStyle 을 덮어쓴다.

pytest / unittest 양쪽에서 실행된다.
"""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STYLE = ROOT / "output-styles" / "natural-korean.md"
REFS = ROOT / "skills" / "humanize-korean" / "references"
TAXONOMY = REFS / "ai-tell-taxonomy.md"

# check_commit_lexicon_ids.py 와 같은 경계 규칙 — 한글 조사가 붙어도 매치되게 ASCII 만 본다.
_ID_RE = re.compile(r"(?<![A-Za-z0-9])([A-J]-\d+)(?!\d)")
_TAXONOMY_HEADING_RE = re.compile(r"^### ([A-J]-\d+)\.", re.MULTILINE)


def _split_frontmatter(text: str) -> tuple[dict[str, str], str]:
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        raise AssertionError("frontmatter(--- … ---)가 없다")
    fields: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise AssertionError(f"frontmatter 줄 형식 오류: {line!r}")
        fields[key.strip()] = value.strip()
    return fields, text[m.end():]


class NaturalKoreanStyleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.text = STYLE.read_text(encoding="utf-8")
        self.fields, self.body = _split_frontmatter(self.text)

    def test_style_lives_in_default_plugin_scan_dir(self) -> None:
        self.assertTrue(STYLE.is_file(), "output style 은 루트 output-styles/ 에 있어야 한다")

    def test_manifest_does_not_override_default_scan(self) -> None:
        manifest = json.loads(
            (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        self.assertNotIn(
            "outputStyles", manifest,
            "plugin.json 에 outputStyles 를 두면 output-styles/ 기본 스캔이 대체된다",
        )

    def test_frontmatter_contract(self) -> None:
        self.assertEqual(self.fields.get("name"), STYLE.stem)
        self.assertTrue(self.fields.get("description"), "description 이 비었다")
        self.assertEqual(
            self.fields.get("keep-coding-instructions"), "true",
            "코딩 지침이 빠지면 Claude Code 작업 품질이 떨어진다",
        )
        self.assertNotIn(
            "force-for-plugin", self.fields,
            "force-for-plugin 은 플러그인을 켠 모든 사용자의 outputStyle 을 덮어쓴다",
        )

    def test_description_carries_install_ownership_marker(self) -> None:
        # install.sh·uninstall.sh 는 ~/.claude/output-styles 의 복사본이 이 저장소가 놓은
        # 것인지 description 의 'humanize-korean' 으로 판별한다(is_our_style). 이 낱말이
        # 빠지면 재설치가 이전 복사본을 사용자 파일로 보고 거부한다.
        self.assertIn("humanize-korean", self.fields.get("description", ""))

    def test_cited_ids_exist_in_taxonomy(self) -> None:
        taxonomy_ids = set(_TAXONOMY_HEADING_RE.findall(TAXONOMY.read_text(encoding="utf-8")))
        cited = set(_ID_RE.findall(self.body))
        self.assertTrue(cited, "본문이 taxonomy ID 를 하나도 인용하지 않는다")
        unknown = cited - taxonomy_ids
        self.assertFalse(
            unknown,
            f"taxonomy 에 없는 ID 인용: {', '.join(sorted(unknown))} (재번호 또는 오타)",
        )

    def test_does_not_cite_held_pattern(self) -> None:
        # A-17 은 검증 대기(hold) 패턴이라 생성 규칙으로 내보내지 않는다.
        self.assertNotIn("A-17", set(_ID_RE.findall(self.body)))

    def test_referenced_paths_exist(self) -> None:
        for rel in re.findall(r"`(skills/[^`]+)`", self.body):
            self.assertTrue((ROOT / rel).exists(), f"본문이 가리키는 경로가 없다: {rel}")


if __name__ == "__main__":
    unittest.main()
