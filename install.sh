#!/usr/bin/env bash
# Humanize KR — Claude Code + Codex CLI + Gemini CLI 전역 설치 스크립트
# 저장소를 클론한 뒤 `./install.sh` 한 번이면 설치된 CLI(claude/codex/gemini)를 자동 감지해
# humanize-korean 스킬(+ 에이전트)을 전역으로 연결한다. 기본은 심링크(저장소 수정 즉시 반영).
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_HOME="${CLAUDE_HOME:-$HOME/.claude}"
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
GEMINI_HOME="${GEMINI_HOME:-$HOME/.gemini}"     # Gemini CLI·Antigravity 공용 전역 폴더
COPILOT_HOME="${COPILOT_HOME:-$HOME/.copilot}"

MODE=symlink          # symlink | copy
DO_CLAUDE=auto        # auto | yes | no
DO_CODEX=auto
DO_GEMINI=auto
DO_COPILOT=auto       # --agent-rules 전용 대상(Copilot 은 스킬을 마켓플레이스로 설치한다)
FORCE=0
DRYRUN=0
ALL_AGENTS=0
EXTRAS=0
AGENT_RULES=0
TS="$(date +%Y%m%d-%H%M%S)"

# 스킬 런타임이 호출하는 3종 + 별도 명령으로만 트리거되는 유지보수 1종 = 루트 agents/ 전체.
# 릴리스 회차용 개발 도구 5종은 dev/agents/ 에 있고 --all-agents 일 때만 설치한다 —
# 서브에이전트는 description 매칭으로 자동 라우팅되므로, 윤문과 무관한 정의가
# 전역 풀에 상주하면 다른 작업에서 잘못 호출될 수 있다. 플러그인 로더도 루트
# agents/*.md 만 세션에 올리므로 dev/agents/ 는 설치 사용자 세션에 실리지 않는다.
INSTALLED_AGENTS="humanize-monolith humanize-diagnostician humanize-finalizer korean-ai-tell-taxonomist"

print_help() {
  cat <<'H'
Usage: ./install.sh [options]

  설치된 CLI를 자동 감지해 humanize-korean 스킬을 전역 설치한다.
  Claude: ~/.claude/skills/{humanize-korean,humanize,humanize-scan,humanize-redo} + ~/.claude/agents/*.md
          + ~/.claude/output-styles/natural-korean.md (복사본. 설치만 함 — 적용은 사용자가 선택)
  Codex : ~/.codex/skills/humanize-korean
  Gemini: gemini extensions link (gemini-extension.json + GEMINI.md + commands/)

Options:
  --copy          심링크 대신 복사(저장소를 지워도 유지, references 심링크는 실체화).
                  ※ 복사본은 uninstall.sh가 자동 삭제하지 않음(수동 삭제).
  --claude-only   Claude만 설치 시도(claude 명령 또는 ~/.claude 감지 시)
  --codex-only    Codex만 설치 시도(codex 명령 또는 ~/.codex 감지 시)
  --gemini-only   Gemini만 설치
  --no-gemini     Gemini 건너뜀 (claude/codex만)
  --all-agents    agents/ + dev/agents/ 전체를 전역 설치(개발용 1회성 정의 포함).
                  기본은 스킬이 실제로 쓰는 4종만 — 런타임 3(monolith·
                  diagnostician·finalizer) + 유지보수 1(taxonomist).
  --extras        opt-in 부속 스킬(extras/skills/) 설치.
                  기본 플러그인 범위 밖 — humanize-korean과 무관한 별도 기능이라
                  명시 요청 시에만 설치.
  --force         대상에 일반 파일/디렉토리가 있어도 {CLI_HOME}/backups/<ts>/에 백업 후 덮어씀
  --dry-run       실제 변경 없이 수행할 작업만 출력
  -h, --help      이 도움말

  --agent-rules   답변 문체 규칙(natural-korean)을 다른 코딩 에이전트의 전역 지시 파일에
                  표시 주석 블록으로 넣는다(opt-in). 블록 바깥 내용은 건드리지 않는다.
                    Codex  : ~/.codex/AGENTS.md (AGENTS.override.md 가 있으면 그 파일)
                    Gemini CLI·Antigravity: ~/.gemini/GEMINI.md
                    Copilot CLI: ~/.copilot/copilot-instructions.md
                  이 옵션 없이 실행하면 새로 넣지 않고, 이미 넣은 블록만 최신 내용으로 바꾼다.

Env overrides: CLAUDE_HOME(기본 ~/.claude), CODEX_HOME(기본 ~/.codex),
               GEMINI_HOME(기본 ~/.gemini), COPILOT_HOME(기본 ~/.copilot)
H
}

while [ $# -gt 0 ]; do
  case "$1" in
    --copy) MODE=copy ;;
    --claude-only) DO_CODEX=no; DO_GEMINI=no; DO_COPILOT=no ;;
    --codex-only) DO_CLAUDE=no; DO_GEMINI=no; DO_COPILOT=no ;;
    --gemini-only) DO_CLAUDE=no; DO_CODEX=no; DO_GEMINI=yes; DO_COPILOT=no ;;
    --no-gemini) DO_GEMINI=no ;;
    --all-agents) ALL_AGENTS=1 ;;
    --extras) EXTRAS=1 ;;
    --agent-rules) AGENT_RULES=1 ;;
    --force) FORCE=1 ;;
    --dry-run) DRYRUN=1 ;;
    -h|--help) print_help; exit 0 ;;
    *) echo "unknown arg: $1" >&2; print_help; exit 2 ;;
  esac
  shift
done

run() { echo "+ $*"; [ "$DRYRUN" = 1 ] || "$@"; }

# rc: 0=대상 비었음(설치 진행) / 1=이미 우리 심링크(스킵) / 2=충돌(거부)
# 성공 시 옮겨진 백업 경로를 PREPARED_BACKUP 에 남긴다 — 심링크 생성이 뒤에서
# 실패하면 install_one 이 이 경로로 기존 설치를 원위치 복원한다.
PREPARED_BACKUP=""
backup_target() {
  local dest="$1" backup_root rel backup
  case "$dest" in
    "$CLAUDE_HOME"/*) backup_root="$CLAUDE_HOME/backups/$TS"; rel="${dest#"$CLAUDE_HOME"/}" ;;
    "$CODEX_HOME"/*)  backup_root="$CODEX_HOME/backups/$TS"; rel="${dest#"$CODEX_HOME"/}" ;;
    *) echo "refuse: 백업 루트를 결정할 수 없는 경로: $dest" >&2; return 2 ;;
  esac
  backup="$backup_root/$rel"
  run mkdir -p "$(dirname "$backup")" || return 2
  run mv "$dest" "$backup" || return 2
  PREPARED_BACKUP="$backup"
  echo "backup: $backup"
}
prepare_target() {
  local dest="$1" src="$2"
  PREPARED_BACKUP=""
  if [ -L "$dest" ]; then
    if [ "$(readlink "$dest")" = "$src" ] && [ "$MODE" = symlink ]; then
      echo "ok (already linked): $dest"; return 1
    fi
    backup_target "$dest" || return 2
  elif [ -e "$dest" ]; then
    if [ "$FORCE" != 1 ]; then
      echo "refuse: $dest 가 이미 있음 (--force 로 백업 후 덮어쓰기 또는 --copy)"; return 2
    fi
    backup_target "$dest" || return 2
  fi
  return 0
}

# 구버전 설치가 남긴 전역 에이전트 링크를 정리한다 (#73).
#
# 두 부류를 지운다.
#   1) 이 저장소가 심었지만 지금 설치 범위 밖인 것 (개발용 5종 — #70 이전 설치본)
#   2) dangling — 대상이 사라진 은퇴 에이전트 링크
#      (ai-tell-detector·korean-style-rewriter·content-fidelity-auditor·
#       naturalness-reviewer·humanize-web-architect 등 v2.1 은퇴분)
#
# **소유권 판별은 심링크 대상으로만 한다.** 이 저장소의 agents/ 를 가리키는
# 심링크만 대상이며, 사용자가 직접 만든 파일이나 다른 도구가 심은 링크는
# 절대 건드리지 않는다. 복사(copy) 설치는 소유 판별이 불가능하므로 건너뛴다.
prune_stale_agents() {
  local dir="$CLAUDE_HOME/agents"
  [ -d "$dir" ] || return 0
  local keep=" $INSTALLED_AGENTS "
  local f base target pruned=0
  for f in "$dir"/*.md; do
    # glob 미매칭 시 리터럴이 들어오므로 심링크인 것만 통과
    [ -L "$f" ] || continue
    target="$(readlink "$f")"
    case "$target" in
      "$REPO/agents/"*|"$REPO/dev/agents/"*) ;;   # 이 저장소가 심은 것 → 대상
      *) continue ;;                              # 남의 것 → 손대지 않음
    esac
    base="$(basename "$f" .md)"
    if [ -e "$target" ]; then
      # 대상이 살아있음 → 설치 범위 밖일 때만 정리
      [ "$ALL_AGENTS" = 1 ] && continue
      case "$keep" in *" $base "*) continue ;; esac
    fi
    # 여기 도달 = 범위 밖이거나 dangling
    run rm -f "$f"
    echo "pruned: $f"
    pruned=$((pruned + 1))
  done
  [ "$pruned" -gt 0 ] && echo "note: 구버전·은퇴 에이전트 링크 ${pruned}건 정리됨"
  return 0
}

# output style 은 심링크 모드에서도 복사한다. Claude 데스크톱 앱은 설정 화면(Settings → Code)의
# 스타일 목록을 ~/.claude/output-styles 에서 직접 읽는데, readdir 결과를 Dirent.isFile() 로
# 걸러 심링크를 빼 버린다. 심링크로 두면 CLI 와 실행 중인 세션의 메뉴에는 보이지만 설정
# 화면에는 나타나지 않는다. 복사본이므로 저장소를 고친 뒤에는 install.sh·update.sh 를 다시
# 돌려야 반영된다.
# 소유 판별: 이 저장소 파일을 가리키는 심링크(구버전 설치)이거나, frontmatter description 에
# humanize-korean 이 들어간 일반 파일만 이 저장소가 놓은 것으로 보고 갱신·제거한다.
is_our_style() {  # <dest> <src>
  local dest="$1" src="$2"
  if [ -L "$dest" ]; then
    [ "$(readlink "$dest")" = "$src" ]
  else
    [ -f "$dest" ] && grep -q '^description:.*humanize-korean' "$dest"
  fi
}

install_style_copy() {  # <src> <dest>
  local src="$1" dest="$2"
  if [ -f "$dest" ] && [ ! -L "$dest" ] && cmp -s "$src" "$dest"; then
    echo "ok (already current): $dest"; return 0
  fi
  run mkdir -p "$(dirname "$dest")"
  if [ -L "$dest" ] || [ -e "$dest" ]; then
    if is_our_style "$dest" "$src"; then
      run rm -f "$dest"                       # 구버전 심링크 또는 이전 버전 복사본
    elif [ "$FORCE" = 1 ]; then
      backup_target "$dest" || return 1
    else
      echo "refuse: $dest 가 이미 있음 (이 저장소가 놓은 파일이 아님 — --force 로 백업 후 덮어쓰기)"
      return 1
    fi
  fi
  run cp "$src" "$dest"
  echo "installed: $dest (복사본 — 데스크톱 앱 설정 화면이 심링크를 목록에서 빼기 때문)"
}

install_one() {
  local src="$1" dest="$2"
  run mkdir -p "$(dirname "$dest")"
  local rc=0
  prepare_target "$dest" "$src" || rc=$?
  [ "$rc" = 1 ] && return 0
  [ "$rc" = 2 ] && return 1
  case "$MODE" in
    symlink) run ln -s "$src" "$dest" ;;
    copy)    run cp -RL "$src" "$dest" ;;   # -L: references 심링크를 실체로 복사
  esac
  # symlink 모드 사후 검증 — Windows Git Bash(MSYS)는 심링크 생성 권한이 없으면
  # ln -s 가 조용히 일반 복사로 전락해 exit 0 을 반환한다. dry-run 은 run() 이
  # 실제 명령을 실행하지 않으므로 검증 대상에서 제외한다(오탐 방지).
  if [ "$MODE" = symlink ] && [ "$DRYRUN" != 1 ] && [ ! -L "$dest" ]; then
    run rm -rf "$dest"
    if [ -n "$PREPARED_BACKUP" ] && [ -e "$PREPARED_BACKUP" ]; then
      run mv "$PREPARED_BACKUP" "$dest"
      echo "restored: $dest (기존 설치 복원됨)"
    fi
    echo "error: $dest 심링크 생성 실패 — 일반 파일/디렉토리로 조용히 복사됐습니다." >&2
    echo "  원인: Windows Git Bash(MSYS)는 관리자 권한/개발자 모드 없이 ln -s 를 실행하면" >&2
    echo "  심링크 대신 일반 복사를 만듭니다." >&2
    echo "  대안: ① WSL 에서 설치(권장, INSTALL.md 참고)  ② MSYS=winsymlinks:nativestrict 로 재실행" >&2
    echo "  ③ ./install.sh --copy (저장소와 분리된 복사 설치, 갱신은 재설치로)" >&2
    echo "  참고: 이 항목 이전에 성공한 설치는 그대로 유지됩니다(되돌리지 않음)." >&2
    return 1
  fi
  echo "installed: $dest"
}

# 런타임 스크립트 — 스킬이 ${SKILL_ROOT}/scripts/ 로 부르는 것과 그 import 대상.
# 복사 설치는 저장소를 지워도 동작해야 하므로 스킬 디렉터리 안 scripts/ 로 함께
# 복사한다. 스크립트는 scripts/ 옆 references/ 로 폴백해 룰북·지표를 찾는다.
RUNTIME_SCRIPTS=(
  prepare_monolith_input.py reassemble_chunks.py verify_change_rate.py
  verify_gates.py restore_modality.py strip_injected_commas.py sanitize_text.py
  checks.py console.py lexical_layer.py
)

copy_runtime_scripts() {
  local dest="$1" f
  mkdir -p "$dest/scripts"
  for f in "${RUNTIME_SCRIPTS[@]}"; do
    cp "$REPO/scripts/$f" "$dest/scripts/"
  done
}

install_codex_bundle() {
  local src="$REPO/codex/skills/humanize-korean"
  local dest="$CODEX_HOME/skills/humanize-korean"
  install_one "$src" "$dest" || return 1
  if [ "$MODE" = copy ] && [ "$DRYRUN" != 1 ]; then
    # Codex copy installs must work after the repository is moved or removed.
    mkdir -p "$dest/references"
    copy_runtime_scripts "$dest"
  fi
}

# CLI 명령 또는 홈 디렉터리(앱만 설치한 사용자)로 대상 감지
has_claude_target() { command -v claude >/dev/null 2>&1 || [ -d "$CLAUDE_HOME" ]; }
has_codex_target()  { command -v codex  >/dev/null 2>&1 || [ -d "$CODEX_HOME" ]; }

# ---- Claude ----
if [ "$DO_CLAUDE" != no ] && { [ "$DO_CLAUDE" = yes ] || has_claude_target; }; then
  echo "== Claude Code =="
  run mkdir -p "$CLAUDE_HOME/skills" "$CLAUDE_HOME/agents"
  for s in humanize-korean humanize humanize-scan humanize-redo; do
    install_one "$REPO/skills/$s" "$CLAUDE_HOME/skills/$s"
  done
  # --copy 는 스킬 디렉터리만 떼어 와 조상에 .claude-plugin/ 마커가 없다. 스크립트를
  # 스킬 안에 함께 두어야 SKILL.md 의 SKILL_ROOT 유도가 scripts/ 에 닿는다(#144).
  if [ "$MODE" = copy ] && [ "$DRYRUN" != 1 ] && [ -d "$CLAUDE_HOME/skills/humanize-korean" ]; then
    copy_runtime_scripts "$CLAUDE_HOME/skills/humanize-korean"
    echo "installed: $CLAUDE_HOME/skills/humanize-korean/scripts (런타임 스크립트 ${#RUNTIME_SCRIPTS[@]}종)"
  fi
  if [ "$EXTRAS" = 1 ]; then
    for s in "$REPO/extras/skills"/*/; do
      [ -d "$s" ] || continue
      n="$(basename "$s")"
      install_one "$REPO/extras/skills/$n" "$CLAUDE_HOME/skills/$n"
    done
  fi
  agents=()
  if [ "$ALL_AGENTS" = 1 ]; then
    for a in "$REPO/agents"/*.md "$REPO/dev/agents"/*.md; do
      if [ -e "$a" ]; then agents[${#agents[@]}]="$a"; fi
    done
  else
    for n in $INSTALLED_AGENTS; do
      if [ -f "$REPO/agents/$n.md" ]; then
        agents[${#agents[@]}]="$REPO/agents/$n.md"
      else
        echo "warn: agents/$n.md 를 찾지 못해 건너뜀" >&2
      fi
    done
  fi
  if [ "${#agents[@]}" -gt 0 ]; then
    for a in "${agents[@]}"; do
      install_one "$a" "$CLAUDE_HOME/agents/$(basename "$a")"
    done
  fi
  # output style — 답변을 쓰는 단계에서 AI 티를 막는 생성 규칙(natural-korean).
  # 플러그인 설치는 루트 output-styles/ 를 기본 스캔하므로 이 설치는 클론 설치 전용이다.
  # 파일을 놓기만 하고 outputStyle 설정은 건드리지 않는다 — 적용은 사용자가 고른다.
  # 심링크 모드에서도 복사한다(install_style_copy 주석 참고).
  for o in "$REPO/output-styles"/*.md; do
    [ -e "$o" ] || continue
    install_style_copy "$o" "$CLAUDE_HOME/output-styles/$(basename "$o")"
  done
  # 설치 후 정리 — 구버전 설치본이 남긴 범위 밖·은퇴 링크 제거 (#73).
  # 심링크 모드에서만 동작한다(복사 설치는 소유 판별 불가).
  if [ "$MODE" = symlink ]; then
    prune_stale_agents
  fi
  if [ "$ALL_AGENTS" != 1 ]; then
    echo "note: 릴리스 회차용 개발 에이전트(dev/agents/)는 설치하지 않음 (전체 설치는 --all-agents)"
  fi
  if [ "$EXTRAS" != 1 ]; then
    echo "note: opt-in 부속 스킬(commit-ko 등)은 설치하지 않음 (설치하려면 --extras)"
  fi
else
  echo "== Claude Code: 건너뜀 (claude 또는 $CLAUDE_HOME 미감지) =="
fi

# ---- Codex ----
if [ "$DO_CODEX" != no ] && { [ "$DO_CODEX" = yes ] || has_codex_target; }; then
  echo "== Codex =="
  run mkdir -p "$CODEX_HOME/skills"
  install_codex_bundle
else
  echo "== Codex: 건너뜀 (codex 또는 $CODEX_HOME 미감지) =="
fi

# ---- Gemini CLI ----
if [ "$DO_GEMINI" != no ] && { [ "$DO_GEMINI" = yes ] || command -v gemini >/dev/null 2>&1; }; then
  echo "== Gemini CLI =="
  if [ "$DRYRUN" = 1 ]; then
    echo "+ gemini extensions link $REPO (dry-run)"
  else
    echo "gemini extensions link \"$REPO\" 실행 (확장 등록)..."
    echo "Y" | gemini extensions link "$REPO" && echo "installed: Gemini extension (im-not-ai)" \
      || echo "  (이미 등록됨 또는 수동 등록 필요: gemini extensions link $REPO)"
  fi
else
  echo "== Gemini CLI: 건너뜀 (gemini 미감지 — 강제하려면 --gemini-only) =="
fi

# ---- 다른 코딩 에이전트의 전역 지시 파일 (natural-korean 공용 규칙) ----
# Codex·Gemini CLI·Antigravity·Copilot CLI 에는 output style 이 없어서, 세션마다 읽는 전역
# 지시 파일에 agent-rules/natural-korean.md 를 표시 주석 블록으로 넣는다. 사용자가 함께 쓰는
# 파일이라 심링크로 덮지 않고, 블록 바깥은 scripts/agent_rules_block.py 가 그대로 둔다.
# --agent-rules 가 없으면 새로 넣지 않고 이미 넣은 블록만 갱신한다(update.sh 가 이 경로를 탄다).
AGENT_RULES_SRC="$REPO/agent-rules/natural-korean.md"
AGENT_RULES_TOOL="$REPO/scripts/agent_rules_block.py"

# Codex 는 전역 폴더에서 AGENTS.override.md 가 비어 있지 않으면 그 파일만 읽는다.
codex_rules_target() {
  if [ -s "$CODEX_HOME/AGENTS.override.md" ]; then
    echo "$CODEX_HOME/AGENTS.override.md"
  else
    echo "$CODEX_HOME/AGENTS.md"
  fi
}

agent_rules_one() {  # <대상 파일> <백업 루트(도구 홈)>
  local target="$1" home="$2" action=refresh rc=0
  [ "$AGENT_RULES" = 1 ] && action=install
  local args=("$action" --target "$target" --source "$AGENT_RULES_SRC"
              --backup "$home/backups/$TS/$(basename "$target")")
  [ "$DRYRUN" = 1 ] && args+=(--dry-run)
  python3 "$AGENT_RULES_TOOL" "${args[@]}" || rc=$?
  [ "$rc" = 0 ] || echo "warn: $target 는 건너뜀 (위 메시지 참고)" >&2
  return 0
}

AGENT_RULES_TARGETS=()
if [ "$DO_CODEX" != no ] && { [ "$DO_CODEX" = yes ] || has_codex_target; }; then
  AGENT_RULES_TARGETS+=("$(codex_rules_target)|$CODEX_HOME")
fi
if [ "$DO_GEMINI" != no ] && { [ "$DO_GEMINI" = yes ] || command -v gemini >/dev/null 2>&1 \
     || command -v agy >/dev/null 2>&1 || [ -d "$GEMINI_HOME" ]; }; then
  AGENT_RULES_TARGETS+=("$GEMINI_HOME/GEMINI.md|$GEMINI_HOME")
fi
if [ "$DO_COPILOT" != no ] && { command -v copilot >/dev/null 2>&1 || [ -d "$COPILOT_HOME" ]; }; then
  AGENT_RULES_TARGETS+=("$COPILOT_HOME/copilot-instructions.md|$COPILOT_HOME")
fi

if ! command -v python3 >/dev/null 2>&1; then
  if [ "$AGENT_RULES" = 1 ]; then
    echo "error: --agent-rules 에는 python3 가 필요합니다 (다른 설치는 끝났습니다)" >&2
    exit 1
  fi
elif [ "$AGENT_RULES" = 1 ]; then
  echo "== 다른 코딩 에이전트 전역 지시 (natural-korean) =="
  if [ "${#AGENT_RULES_TARGETS[@]}" -eq 0 ]; then
    echo "note: Codex·Gemini CLI·Antigravity·Copilot CLI 를 찾지 못해 건너뜀"
  fi
  for t in ${AGENT_RULES_TARGETS[@]+"${AGENT_RULES_TARGETS[@]}"}; do
    agent_rules_one "${t%%|*}" "${t#*|}"
  done
  # Codex 는 전역·프로젝트 AGENTS.md 를 합쳐 project_doc_max_bytes(기본 32KiB)까지만 읽고,
  # 전역 파일을 먼저 읽는다. 블록이 차지한 만큼 프로젝트 AGENTS.md 몫이 줄어든다.
  CODEX_RULES="$(codex_rules_target)"
  if [ "$DRYRUN" != 1 ] && [ -f "$CODEX_RULES" ] \
     && python3 "$AGENT_RULES_TOOL" status --target "$CODEX_RULES"; then
    size="$(wc -c < "$CODEX_RULES" | tr -d ' ')"
    echo "note: Codex 는 전역·프로젝트 AGENTS.md 를 합쳐 32KiB(32768 bytes)까지 읽습니다."
    echo "      전역 파일이 ${size} bytes 라 프로젝트 AGENTS.md 에는 약 $((32768 - size)) bytes 가 남습니다."
    echo "      모자라면 ~/.codex/config.toml 의 project_doc_max_bytes 를 늘리세요."
  fi
else
  for t in ${AGENT_RULES_TARGETS[@]+"${AGENT_RULES_TARGETS[@]}"}; do
    agent_rules_one "${t%%|*}" "${t#*|}"
  done
fi

echo ""
echo "완료 (mode=$MODE)."
echo "  Claude: 새 세션에서 /humanize-korean (또는 /humanize)"
echo "          답변 문체(선택): /output-style natural-korean 또는 settings.json \"outputStyle\": \"natural-korean\""
echo "  Codex : \$humanize-korean"
echo "  Gemini: 새 세션에서 /humanize-korean (또는 /humanize)"
echo "  다른 에이전트 답변 문체(선택): ./install.sh --agent-rules (Codex·Gemini CLI·Antigravity·Copilot CLI)"
echo "  업데이트: ./update.sh (새 버전 자동 감지 + 적용) · 제거: ./uninstall.sh"
exit 0
