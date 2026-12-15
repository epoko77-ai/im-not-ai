"""natural-korean 공용 버전(agent-rules/)의 생성 정합과 전역 지시 파일 블록 관리를 검증한다.

두 가지를 묶는다.
    1. agent-rules/natural-korean.md 는 output-styles/natural-korean.md 에서 frontmatter 만
       뗀 생성물이다. 원본만 고치고 재생성을 잊으면 여기서 막힌다.
    2. scripts/agent_rules_block.py 는 사용자가 직접 쓰는 전역 지시 파일(~/.codex/AGENTS.md
       등)에 표시 주석 블록만 넣고 뺀다. 블록 바깥 내용이 바뀌면 사용자의 지시가 사라지므로
       넣고 빼는 왕복이 원본을 그대로 돌려주는지 본다.

pytest / unittest 양쪽에서 실행된다.
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
SCRIPTS = os.path.join(ROOT, "scripts")


def _load(name: str):
    path = os.path.join(SCRIPTS, f"{name}.py")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


build = _load("build_agent_rules")
block = _load("agent_rules_block")

RULES = "# 규칙\n\n- 연결어미 뒤에 쉼표를 찍지 않는다.\n"
RULES_V2 = "# 규칙\n\n- 연결어미 뒤에 쉼표를 찍지 않는다.\n- 대구는 한 번까지만 쓴다.\n"


class BuildAgentRulesTests(unittest.TestCase):
    def test_committed_output_is_current(self) -> None:
        with open(build.OUT, encoding="utf-8") as f:
            committed = f.read()
        self.assertEqual(
            committed, build.build(),
            "agent-rules/natural-korean.md 가 원본과 어긋난다 — "
            "python3 scripts/build_agent_rules.py 로 재생성하라",
        )

    def test_output_has_no_frontmatter_and_same_body(self) -> None:
        rendered = build.build()
        self.assertFalse(rendered.startswith("---"))
        with open(build.SOURCE, encoding="utf-8") as f:
            body = build.strip_frontmatter(f.read())
        self.assertTrue(rendered.startswith(build.HEADER))
        self.assertEqual(rendered[len(build.HEADER):].strip(), body.strip())

    def test_rejects_claude_only_wording(self) -> None:
        src = "---\nname: x\n---\n\n이 스타일은 Claude Code 답변에만 쓴다.\n"
        with self.assertRaises(build.BuildError):
            build.render(src)

    def test_rejects_missing_frontmatter(self) -> None:
        with self.assertRaises(build.BuildError):
            build.render("# 제목\n")

    def test_check_mode_passes(self) -> None:
        r = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "build_agent_rules.py"), "--check"],
            capture_output=True, text=True,
        )
        self.assertEqual(r.returncode, 0, r.stderr)


class BlockTextTests(unittest.TestCase):
    def test_install_into_empty(self) -> None:
        out = block.apply_install("", RULES)
        self.assertTrue(out.startswith(block.BEGIN_LINE + "\n"))
        self.assertTrue(out.endswith(block.END_LINE + "\n"))
        self.assertIn("연결어미", out)

    def test_install_appends_after_user_content(self) -> None:
        user = "# 내 규칙\n- 답은 짧게.\n"
        out = block.apply_install(user, RULES)
        self.assertTrue(out.startswith(user + "\n" + block.BEGIN_LINE))

    def test_reinstall_is_idempotent(self) -> None:
        once = block.apply_install("# 내 규칙\n", RULES)
        self.assertEqual(block.apply_install(once, RULES), once)

    def test_install_replaces_in_place(self) -> None:
        user_before, user_after = "# 앞\n", "# 뒤 (블록 다음에 사용자가 쓴 내용)\n"
        first = block.apply_install(user_before, RULES) + user_after
        updated = block.apply_install(first, RULES_V2)
        self.assertEqual(updated.count(block.BEGIN_LINE), 1)
        self.assertIn("대구는 한 번까지만", updated)
        self.assertTrue(updated.startswith(user_before))
        self.assertTrue(updated.endswith(user_after))

    def test_refresh_does_not_add_missing_block(self) -> None:
        user = "# 내 규칙\n"
        self.assertEqual(block.apply_refresh(user, RULES), user)
        self.assertEqual(block.apply_refresh("", RULES), "")

    def test_refresh_updates_existing_block(self) -> None:
        installed = block.apply_install("# 내 규칙\n", RULES)
        self.assertIn("대구는", block.apply_refresh(installed, RULES_V2))

    def test_remove_round_trip(self) -> None:
        for user in ("", "# 내 규칙\n- 답은 짧게.\n"):
            with self.subTest(user=user):
                self.assertEqual(block.apply_remove(block.apply_install(user, RULES)), user)

    def test_remove_keeps_content_after_block(self) -> None:
        text = block.apply_install("# 앞\n", RULES) + "# 뒤\n"
        self.assertEqual(block.apply_remove(text), "# 앞\n# 뒤\n")

    def test_crlf_is_preserved(self) -> None:
        user = "# 내 규칙\r\n"
        out = block.apply_install(user, RULES)
        self.assertNotIn("\n", out.replace("\r\n", ""))
        self.assertEqual(block.apply_remove(out), user)

    def test_mismatched_markers_are_refused(self) -> None:
        broken = block.BEGIN_LINE + "\n내용\n"
        with self.assertRaises(block.BlockError):
            block.apply_install(broken, RULES)
        doubled = block.apply_install("", RULES) * 2
        with self.assertRaises(block.BlockError):
            block.apply_remove(doubled)


class BlockCliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        self.source = os.path.join(self.dir, "rules.md")
        with open(self.source, "w", encoding="utf-8") as f:
            f.write(RULES)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, os.path.join(SCRIPTS, "agent_rules_block.py"), *args],
            capture_output=True, text=True,
        )

    def _read(self, path: str) -> str:
        with open(path, encoding="utf-8") as f:
            return f.read()

    def test_install_creates_missing_file_and_status(self) -> None:
        target = os.path.join(self.dir, "home", "AGENTS.md")
        self.assertEqual(self._run("status", "--target", target).returncode, 1)
        r = self._run("install", "--target", target, "--source", self.source)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("installed:", r.stdout)
        self.assertEqual(self._run("status", "--target", target).returncode, 0)

    def test_dry_run_does_not_write(self) -> None:
        target = os.path.join(self.dir, "AGENTS.md")
        r = self._run("install", "--target", target, "--source", self.source, "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("dry-run", r.stdout)
        self.assertFalse(os.path.exists(target))

    def test_backup_keeps_original(self) -> None:
        target = os.path.join(self.dir, "GEMINI.md")
        with open(target, "w", encoding="utf-8") as f:
            f.write("# 내 규칙\n")
        backup = os.path.join(self.dir, "backups", "ts", "GEMINI.md")
        r = self._run("install", "--target", target, "--source", self.source, "--backup", backup)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self._read(backup), "# 내 규칙\n")

    def test_unchanged_run_is_quiet(self) -> None:
        target = os.path.join(self.dir, "AGENTS.md")
        self._run("install", "--target", target, "--source", self.source)
        r = self._run("install", "--target", target, "--source", self.source)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    @unittest.skipIf(os.name == "nt", "심링크 권한이 필요하다")
    def test_symlink_target_is_written_through(self) -> None:
        real = os.path.join(self.dir, "dotfiles", "AGENTS.md")
        os.makedirs(os.path.dirname(real))
        with open(real, "w", encoding="utf-8") as f:
            f.write("# dotfiles\n")
        link = os.path.join(self.dir, "AGENTS.md")
        os.symlink(real, link)
        r = self._run("install", "--target", link, "--source", self.source)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(os.path.islink(link), "심링크가 일반 파일로 바뀌었다")
        self.assertIn(block.BEGIN_LINE, self._read(real))

    def test_mismatched_markers_exit_2_without_writing(self) -> None:
        target = os.path.join(self.dir, "AGENTS.md")
        broken = block.BEGIN_LINE + "\n내용\n"
        with open(target, "w", encoding="utf-8") as f:
            f.write(broken)
        r = self._run("install", "--target", target, "--source", self.source)
        self.assertEqual(r.returncode, 2)
        self.assertIn("refuse:", r.stderr)
        self.assertEqual(self._read(target), broken)


if __name__ == "__main__":
    unittest.main()
