#!/usr/bin/env bash
# Humanize KR — 전역 설치 제거 스크립트
# install.sh가 만든 "이 저장소를 가리키는 심링크"만 제거한다. 사용자가 직접 둔 파일이나
# 다른 곳을 가리키는 링크, {CLI_HOME}/backups/ 백업은 건드리지 않는다. (--copy 설치본은 자동 삭제 대상 아님)
# 예외 두 가지: 복사본으로 놓는 natural-korean output style, --agent-rules 가 넣은 블록.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_HOME="${CLAUDE_HOME:-$HOME/.claude}"
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
GEMINI_HOME="${GEMINI_HOME:-$HOME/.gemini}"
COPILOT_HOME="${COPILOT_HOME:-$HOME/.copilot}"
DRYRUN=0

case "${1:-}" in
  --dry-run) DRYRUN=1 ;;
  -h|--help) echo "Usage: ./uninstall.sh [--dry-run]"; exit 0 ;;
  "") ;;
  *) echo "unknown arg: $1" >&2; exit 2 ;;
esac

remove_if_ours() {
  local dest="$1" src="$2"
  if [ -L "$dest" ] && [ "$(readlink "$dest")" = "$src" ]; then
    echo "+ rm $dest"; [ "$DRYRUN" = 1 ] || rm "$dest"
  elif [ -e "$dest" ]; then
    echo "skip (우리 것 아님): $dest"
  fi
}

for s in humanize-korean humanize humanize-scan humanize-redo; do
  remove_if_ours "$CLAUDE_HOME/skills/$s" "$REPO/skills/$s"
done
for s in "$REPO/extras/skills"/*/; do
  [ -d "$s" ] || continue
  n="$(basename "$s")"
  remove_if_ours "$CLAUDE_HOME/skills/$n" "$REPO/extras/skills/$n"
done
remove_if_ours "$CODEX_HOME/skills/humanize-korean" "$REPO/codex/skills/humanize-korean"
for a in "$REPO/agents"/*.md "$REPO/dev/agents"/*.md; do
  [ -e "$a" ] || continue
  remove_if_ours "$CLAUDE_HOME/agents/$(basename "$a")" "$a"
done
# output style 은 install.sh 가 복사본으로 놓는다(데스크톱 앱 설정 화면이 심링크를 목록에서
# 빼기 때문). 이 저장소를 가리키는 심링크(구버전 설치)이거나 description 에 humanize-korean 이
# 든 일반 파일만 지우고, 사용자가 직접 둔 같은 이름의 파일은 남긴다.
for o in "$REPO/output-styles"/*.md; do
  [ -e "$o" ] || continue
  dest="$CLAUDE_HOME/output-styles/$(basename "$o")"
  if [ -L "$dest" ]; then
    remove_if_ours "$dest" "$o"
  elif [ -f "$dest" ]; then
    if grep -q '^description:.*humanize-korean' "$dest"; then
      echo "+ rm $dest"; [ "$DRYRUN" = 1 ] || rm "$dest"
    else
      echo "skip (우리 것 아님): $dest"
    fi
  fi
done

# install.sh --agent-rules 가 전역 지시 파일에 넣은 natural-korean 블록만 지운다.
# 블록 바깥의 사용자 내용과 파일 자체는 남긴다.
if command -v python3 >/dev/null 2>&1; then
  for f in "$CODEX_HOME/AGENTS.md" "$CODEX_HOME/AGENTS.override.md" \
           "$GEMINI_HOME/GEMINI.md" "$COPILOT_HOME/copilot-instructions.md"; do
    [ -f "$f" ] || continue
    if [ "$DRYRUN" = 1 ]; then
      python3 "$REPO/scripts/agent_rules_block.py" remove --target "$f" --dry-run || true
    else
      python3 "$REPO/scripts/agent_rules_block.py" remove --target "$f" || true
    fi
  done
fi

# ---- Gemini CLI ----
if command -v gemini >/dev/null 2>&1; then
  echo "Gemini extension 제거 시도..."
  if [ "$DRYRUN" = 1 ]; then
    echo "+ gemini extensions uninstall im-not-ai (dry-run)"
  else
    gemini extensions uninstall im-not-ai 2>/dev/null && echo "removed: Gemini extension (im-not-ai)" \
      || echo "  (Gemini extension 미설치 또는 이미 제거됨)"
  fi
fi

echo "제거 완료. ({CLI_HOME}/backups/ 백업·--copy 설치본은 보존)"
