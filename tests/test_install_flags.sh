#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP_HOME="$(mktemp -d)"
trap 'rm -rf "$TMP_HOME"' EXIT

MINIMAL_PATH="/usr/bin:/bin:/usr/sbin:/sbin"

run_installer() {
  env -i HOME="$TMP_HOME" PATH="$MINIMAL_PATH" bash "$ROOT/install.sh" "$@" --dry-run
}

assert_contains() {
  local output="$1" expected="$2"
  if [[ "$output" != *"$expected"* ]]; then
    printf 'expected output to contain: %s\n' "$expected" >&2
    printf 'actual output:\n%s\n' "$output" >&2
    exit 1
  fi
}

assert_not_contains() {
  local output="$1" unexpected="$2"
  if [[ "$output" == *"$unexpected"* ]]; then
    printf 'expected output not to contain: %s\n' "$unexpected" >&2
    printf 'actual output:\n%s\n' "$output" >&2
    exit 1
  fi
}

codex_without_target_output="$(run_installer --codex-only)"
assert_contains "$codex_without_target_output" "== Codex: 건너뜀"
assert_not_contains "$codex_without_target_output" "+ ln -s $ROOT/codex/skills/humanize-korean"

mkdir -p "$TMP_HOME/.codex"
codex_output="$(run_installer --codex-only)"
assert_contains "$codex_output" "== Codex =="
assert_contains "$codex_output" "+ ln -s $ROOT/codex/skills/humanize-korean $TMP_HOME/.codex/skills/humanize-korean"
assert_not_contains "$codex_output" "Codex: "
rm -rf "$TMP_HOME/.codex"

claude_without_target_output="$(run_installer --claude-only)"
assert_contains "$claude_without_target_output" "== Claude Code: 건너뜀"
assert_not_contains "$claude_without_target_output" "+ ln -s $ROOT/skills/humanize-korean"

mkdir -p "$TMP_HOME/.claude"
claude_output="$(run_installer --claude-only)"
assert_contains "$claude_output" "== Claude Code =="
assert_contains "$claude_output" "+ ln -s $ROOT/skills/humanize-korean $TMP_HOME/.claude/skills/humanize-korean"
assert_not_contains "$claude_output" "Claude Code: "
# output style 은 심링크 모드에서도 복사한다(데스크톱 앱 설정 화면이 심링크를 목록에서 뺀다).
assert_contains "$claude_output" "+ cp $ROOT/output-styles/natural-korean.md $TMP_HOME/.claude/output-styles/natural-korean.md"
assert_not_contains "$claude_output" "+ ln -s $ROOT/output-styles/"
rm -rf "$TMP_HOME/.claude"

mkdir -p "$TMP_HOME/.codex"
codex_desktop_output="$(run_installer)"
assert_contains "$codex_desktop_output" "== Codex =="
assert_contains "$codex_desktop_output" "+ ln -s $ROOT/codex/skills/humanize-korean $TMP_HOME/.codex/skills/humanize-korean"
assert_not_contains "$codex_desktop_output" "Codex: "
rm -rf "$TMP_HOME/.codex"

mkdir -p "$TMP_HOME/.claude"
claude_desktop_output="$(run_installer)"
assert_contains "$claude_desktop_output" "== Claude Code =="
assert_contains "$claude_desktop_output" "+ ln -s $ROOT/skills/humanize-korean $TMP_HOME/.claude/skills/humanize-korean"
assert_not_contains "$claude_desktop_output" "Claude Code: "
rm -rf "$TMP_HOME/.claude"

# 에이전트 선별 설치 — 기본은 스킬이 실제로 쓰는 4종만(루트 agents/ 전체).
# 릴리스 회차용 개발 도구 5종은 dev/agents/ 에 있어 플러그인 로더 범위 밖이며,
# 스크립트 설치도 --all-agents 일 때만 전역 풀에 넣는다.
RUNTIME_AGENTS="humanize-monolith humanize-diagnostician humanize-finalizer korean-ai-tell-taxonomist"
DEV_ONLY_AGENTS="translationese-research-distiller korean-translation-scholar taxonomy-gap-analyzer post-editese-metric-engineer quick-rules-integrator"

mkdir -p "$TMP_HOME/.claude"
default_agents_output="$(run_installer --claude-only)"
for a in $RUNTIME_AGENTS; do
  assert_contains "$default_agents_output" "+ ln -s $ROOT/agents/$a.md $TMP_HOME/.claude/agents/$a.md"
done
for a in $DEV_ONLY_AGENTS; do
  assert_not_contains "$default_agents_output" "/$a.md"
done

all_agents_output="$(run_installer --claude-only --all-agents)"
for a in "$ROOT"/agents/*.md; do
  assert_contains "$all_agents_output" "+ ln -s $a $TMP_HOME/.claude/agents/$(basename "$a")"
done
for a in $DEV_ONLY_AGENTS; do
  assert_contains "$all_agents_output" "+ ln -s $ROOT/dev/agents/$a.md $TMP_HOME/.claude/agents/$a.md"
done
rm -rf "$TMP_HOME/.claude"

# ── 구버전 링크 정리 (#73) ─────────────────────────────────────────────
# 이 저장소가 심은 링크만 지운다. 사용자 소유 파일·남의 링크는 절대 건드리지 않는다.
mkdir -p "$TMP_HOME/.claude/agents"
ln -s "$ROOT/dev/agents/quick-rules-integrator.md" "$TMP_HOME/.claude/agents/quick-rules-integrator.md"   # 범위 밖(개발용)
ln -s "$ROOT/agents/naturalness-reviewer.md"  "$TMP_HOME/.claude/agents/naturalness-reviewer.md"      # 은퇴 = dangling
ln -s "/tmp/some-other-tool.md"               "$TMP_HOME/.claude/agents/other-tool.md"                # 남의 링크
printf 'user owned\n' > "$TMP_HOME/.claude/agents/my-own-agent.md"                                    # 사용자 파일

prune_output="$(run_installer --claude-only)"
assert_contains "$prune_output" "pruned: $TMP_HOME/.claude/agents/quick-rules-integrator.md"
assert_contains "$prune_output" "pruned: $TMP_HOME/.claude/agents/naturalness-reviewer.md"
# 남의 것은 손대지 않는다 — 이 두 단언이 이 기능의 안전장치다
assert_not_contains "$prune_output" "pruned: $TMP_HOME/.claude/agents/other-tool.md"
assert_not_contains "$prune_output" "pruned: $TMP_HOME/.claude/agents/my-own-agent.md"

# --all-agents 면 개발용도 정식 설치 대상이므로 지우지 않는다(dangling 만 정리)
rm -rf "$TMP_HOME/.claude"
mkdir -p "$TMP_HOME/.claude/agents"
ln -s "$ROOT/dev/agents/quick-rules-integrator.md" "$TMP_HOME/.claude/agents/quick-rules-integrator.md"
ln -s "$ROOT/agents/naturalness-reviewer.md"  "$TMP_HOME/.claude/agents/naturalness-reviewer.md"
all_prune_output="$(run_installer --claude-only --all-agents)"
assert_not_contains "$all_prune_output" "pruned: $TMP_HOME/.claude/agents/quick-rules-integrator.md"
assert_contains "$all_prune_output" "pruned: $TMP_HOME/.claude/agents/naturalness-reviewer.md"
rm -rf "$TMP_HOME/.claude"

# ── 실설치 절 — 심링크 사후 검증 (M20) ────────────────────────────────
# 위 케이스는 전부 --dry-run 이라 run() 이 실제로 실행되지 않아 설치 결과물이
# 없다(dry-run 은 출력 문자열만 단정 가능). 이 절만 --dry-run 없이 실제로
# 설치해 [ -L ] 로 심링크 여부를 단정한다.
#
# 선행 능력 탐침: 이 환경이 심링크를 만들 수 있는지 먼저 확인한다. 만들 수
# 없는 환경(예: Windows Git Bash 기본 상태)에서는 install.sh 가 명시 실패로
# 반응하는 게 정상 동작이지 조용한 심링크 성공이 아니므로, 여기서 성공을
# 단정하면 그 환경의 기여자 테스트가 통째로 빨개진다 — skip 처리한다.
SYMLINK_PROBE_DIR="$(mktemp -d)"
symlink_capable=1
if ! ln -s "$SYMLINK_PROBE_DIR" "$SYMLINK_PROBE_DIR.link" 2>/dev/null || [ ! -L "$SYMLINK_PROBE_DIR.link" ]; then
  symlink_capable=0
fi
rm -rf "$SYMLINK_PROBE_DIR" "$SYMLINK_PROBE_DIR.link"

if [ "$symlink_capable" = 1 ]; then
  REAL_TMP_HOME="$(mktemp -d)"
  mkdir -p "$REAL_TMP_HOME/.claude"
  env -i HOME="$REAL_TMP_HOME" PATH="$MINIMAL_PATH" bash "$ROOT/install.sh" --claude-only --no-gemini >/dev/null
  if [ ! -L "$REAL_TMP_HOME/.claude/skills/humanize-korean" ]; then
    printf 'expected real install to produce a symlink: %s\n' "$REAL_TMP_HOME/.claude/skills/humanize-korean" >&2
    exit 1
  fi
  rm -rf "$REAL_TMP_HOME"
  echo "real install symlink check passed"
else
  echo "skip: 이 환경은 심링크 생성 권한이 없어 실설치 절을 건너뜀 (fail-closed 동작은 install.sh 사후 검증이 담당)"
fi

# --agent-rules (dry-run) — 도구 폴더가 있으면 블록을 넣겠다고만 알리고 파일은 쓰지 않는다.
# 옵션이 없으면 새 블록을 넣지 않는다(이미 넣은 블록만 갱신하는 경로).
if env -i PATH="$MINIMAL_PATH" bash -c 'command -v python3' >/dev/null 2>&1; then
  mkdir -p "$TMP_HOME/.codex" "$TMP_HOME/.gemini" "$TMP_HOME/.copilot"
  rules_output="$(run_installer --agent-rules)"
  assert_contains "$rules_output" "== 다른 코딩 에이전트 전역 지시 (natural-korean) =="
  assert_contains "$rules_output" "+ (installed) natural-korean 블록: $TMP_HOME/.codex/AGENTS.md (dry-run)"
  assert_contains "$rules_output" "+ (installed) natural-korean 블록: $TMP_HOME/.gemini/GEMINI.md (dry-run)"
  assert_contains "$rules_output" "+ (installed) natural-korean 블록: $TMP_HOME/.copilot/copilot-instructions.md (dry-run)"
  for f in .codex/AGENTS.md .gemini/GEMINI.md .copilot/copilot-instructions.md; do
    if [ -e "$TMP_HOME/$f" ]; then
      printf 'dry-run 이 파일을 만들었다: %s\n' "$TMP_HOME/$f" >&2
      exit 1
    fi
  done
  no_rules_output="$(run_installer)"
  assert_not_contains "$no_rules_output" "natural-korean 블록"
  rm -rf "$TMP_HOME/.codex" "$TMP_HOME/.gemini" "$TMP_HOME/.copilot"
  echo "agent-rules dry-run check passed"
else
  echo "skip: 최소 PATH 에 python3 가 없어 --agent-rules 절을 건너뜀"
fi

echo "install flag tests passed"
