"""웹앱(Claude·ChatGPT Skills) 업로드용 ZIP 검사.

- 업로드 규칙: 최상위 스킬 폴더 하나, SKILL.md 하나, name = 폴더 이름,
  description 200자 이내(Claude 웹앱 한도), 파일 권한 644.
- 같은 소스면 같은 바이트(릴리스 자산이 빌드마다 흔들리지 않게).
- ZIP을 저장소 밖에 풀어도 스크립트 사슬이 돈다(references/ 폴백).
"""
from __future__ import annotations

import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
BUILDER = REPO / "scripts" / "build_webapp_skill.py"
sys.path.insert(0, str(REPO / "scripts"))
import build_webapp_skill as bws  # noqa: E402


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("zip") / "skill.zip"
    r = subprocess.run([sys.executable, str(BUILDER), "--out", str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return out


def test_layout(built: Path):
    with zipfile.ZipFile(built) as z:
        names = z.namelist()
        assert all(n.startswith("humanize-korean/") for n in names)
        assert [n for n in names if n.endswith("SKILL.md")] == ["humanize-korean/SKILL.md"]
        for must in ("references/quick-rules.md", "references/lexicon.json", "references/metrics_v2.py",
                     "scripts/prepare_monolith_input.py", "scripts/verify_gates.py", "LICENSE"):
            assert f"humanize-korean/{must}" in names, must
        for info in z.infolist():
            mode = (info.external_attr >> 16) & 0o777
            assert mode == (0o755 if info.is_dir() else 0o644), (info.filename, oct(mode))


def test_frontmatter_limits():
    md = bws.SKILL_SRC.read_text(encoding="utf-8")
    fm = bws.frontmatter(md)
    assert fm["name"] == "humanize-korean"
    assert 0 < len(fm["description"]) <= 200


def test_validate_catches_broken_bundle():
    files = bws.collect()
    assert bws.validate(files) == []
    broken = [(n, d) for n, d in files if not n.endswith("references/quick-rules.md")]
    assert any("quick-rules.md" in e for e in bws.validate(broken))
    long_desc = [(n, d.replace(b"description: ", b"description: " + "가".encode() * 200, 1))
                 if n.endswith("SKILL.md") else (n, d) for n, d in files]
    assert any("description" in e for e in bws.validate(long_desc))


def test_scripts_match_install_runtime_list(built: Path):
    with zipfile.ZipFile(built) as z:
        shipped = sorted(n.rsplit("/", 1)[1] for n in z.namelist() if "/scripts/" in n and not n.endswith("/"))
    assert shipped == sorted(bws.runtime_scripts())


def test_deterministic(tmp_path: Path):
    a, b = tmp_path / "a.zip", tmp_path / "b.zip"
    for p in (a, b):
        subprocess.run([sys.executable, str(BUILDER), "--out", str(p)], check=True, capture_output=True)
    assert a.read_bytes() == b.read_bytes()


def test_script_chain_runs_outside_repo(built: Path, tmp_path: Path):
    """ZIP을 저장소 밖에 풀고 shim → 서법 복원 → 어휘 복원 → 게이트를 돌린다."""
    with zipfile.ZipFile(built) as z:
        z.extractall(tmp_path / "x")
    skill = tmp_path / "x" / "humanize-korean"
    work = tmp_path / "run"
    work.mkdir()
    (work / "01_input.txt").write_text(
        "기술과 제도는 혁신을 굴리는 두 바퀴다. 우리는 이 변화에 대비해야 한다.\n", encoding="utf-8")

    def run(*args):
        return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=tmp_path)

    r = run(skill / "scripts/prepare_monolith_input.py", "--run-dir", work, "--genre", "essay")
    assert r.returncode == 0, r.stderr
    metrics = json.loads((work / "00_metrics.json").read_text(encoding="utf-8"))
    assert metrics.get("route_hint") in {"light", "standard", "heavy"}
    combined = (work / "01_input_with_metrics.txt").read_text(encoding="utf-8")
    assert "[어휘 점검]" in combined and "바퀴" in combined  # lexicon.json 을 번들에서 읽었다

    # 윤문이 당위 표지를 지웠다고 치고, 복원기가 되살리는지 본다.
    (work / "final.md").write_text(
        "혁신은 기술과 제도가 함께 갖춰질 때 일어난다. 우리는 이 변화에 대비한다.\n", encoding="utf-8")
    common = ["--before", work / "01_input.txt", "--after", work / "final.md", "--out", work / "final.md"]
    assert run(skill / "scripts/restore_modality.py", *common).returncode == 0
    assert run(skill / "scripts/strip_injected_commas.py", *common).returncode == 0
    assert run(skill / "scripts/lexical_layer.py", "restore", *common).returncode == 0
    assert "대비해야 한다" in (work / "final.md").read_text(encoding="utf-8")

    g = run(skill / "scripts/verify_gates.py", "--before", work / "01_input.txt",
            "--after", work / "final.md", "--genre", "essay")
    assert g.returncode in (0, 1), g.stdout + g.stderr
