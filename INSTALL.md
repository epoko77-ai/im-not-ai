# 설치 가이드 (Install)

Humanize KR은 **Claude Code**, **GitHub Copilot CLI**, **OpenAI Codex CLI**, **Gemini CLI(Antigravity)** 에서 전역으로 쓸 수 있고, **Claude·ChatGPT 웹앱**에는 ZIP으로 올려 쓸 수 있습니다.

| 도구 | 경로 | 설치 방법 |
|---|---|---|
| Claude Code | 3경로 전체 — light 1콜 · standard 2콜 · heavy 3+콜 | ① 플러그인 마켓플레이스(권장) / ② 클론 + `install.sh` |
| GitHub Copilot CLI | 단일 호출 경로만 | 플러그인 마켓플레이스(권장) / 저장소 직접 설치(호환성 전용) |
| Codex CLI | light·standard·heavy 전체 경로 | 클론 + `install.sh` |
| Gemini CLI | 단일 콜 경로만 | ① `gemini extensions install`(권장) / ② 클론 + `install.sh` |
| Claude·ChatGPT 웹앱 | 단일 호출 경로만 | 릴리스 ZIP을 Skills 메뉴에 업로드 ([아래](#claudechatgpt-웹앱-zip-업로드)) |

> Codex는 협업 에이전트가 있으면 진단·윤문·finalize를 독립 컨텍스트로 실행하고, 없는 실행 환경에서는 같은 역할 계약을 주 에이전트가 순차 실행합니다. GitHub Copilot CLI와 Gemini는 단일 호출 경로입니다.

---

## Claude·ChatGPT 웹앱 (ZIP 업로드)

터미널 없이 쓰는 방법입니다.

1. [**humanize-korean-skill.zip**](https://github.com/epoko77-ai/im-not-ai/releases/latest/download/humanize-korean-skill.zip)을 내려받습니다. 압축은 풀지 않습니다.
2. 올립니다.
   - **Claude**: 설정에서 코드 실행(Code execution and file creation)을 켭니다. Skills 메뉴(「사용자 지정 → Skills → + → 스킬 업로드」 또는 「설정 → 기능 → Skills」)에서 ZIP을 올립니다. Pro·Max·Team·Enterprise 요금제.
   - **ChatGPT**: Skills 메뉴에서 「Create → Upload from your computer」. Skills 메뉴가 보이는 계정·워크스페이스에서만 됩니다.
3. 대화창에 글을 붙이고 "이 글 AI 티 없애줘"라고 합니다.

- 웹앱판은 단일 호출 경로입니다. 코드 실행이 켜져 있으면 점수 측정·서법 복원·어휘 복원·변경률 게이트 스크립트가 돌고, 꺼져 있으면 규칙만으로 고칩니다. 진단 → 겨냥 윤문 → 마무리 검증 3단계는 Claude Code·Codex에서만 됩니다.
- ZIP 구성: `webapp/skills/humanize-korean/SKILL.md`(웹앱판) + 룰북·사전 + `install.sh`의 런타임 스크립트. 직접 만들려면 `python3 scripts/build_webapp_skill.py`(→ `dist/humanize-korean-skill.zip`).
- 업데이트는 새 ZIP을 받아 같은 방법으로 다시 올립니다.

---

## Claude Code

### 방법 ① 플러그인 마켓플레이스 — 클론 불필요 (권장)

Claude Code 세션에서:

```
/plugin marketplace add epoko77-ai/im-not-ai
/plugin install humanize-korean@im-not-ai
```

- 설치 후 새 세션에서 `/humanize-korean`(또는 `/humanize`, `/humanize-scan`, `/humanize-redo`), 혹은 자연어 트리거("이 글 AI 티 없애줘"·"이 글 AI 같아?")로 발동.
- 업데이트: `/plugin marketplace update im-not-ai` 후 `/plugin update humanize-korean`.
- 제거: `/plugin uninstall humanize-korean`.
- 구성요소: 스킬 4개(humanize-korean·humanize·humanize-scan·humanize-redo) + 서브에이전트 9개가 함께 설치됩니다.
- 답변 문체용 output style `humanize-korean:natural-korean`도 함께 설치됩니다. 고르기 전에는 적용되지 않습니다([아래](#답변-문체--natural-korean-output-style-선택)).

### 방법 ② 클론 + 스크립트

```bash
git clone https://github.com/epoko77-ai/im-not-ai.git
cd im-not-ai
./install.sh --claude-only
```

`~/.claude/skills/`에 스킬 4개(humanize-korean·humanize·humanize-redo·humanize-scan), `~/.claude/agents/`에 **스킬이 실제로 쓰는 에이전트 4개**(런타임 3 — monolith·diagnostician·finalizer, 유지보수 1 — taxonomist)를 **심링크**합니다(저장소를 수정하면 즉시 반영). 새 세션에서 `/humanize-korean`.

릴리스 회차용 개발 도구 5개는 `dev/agents/`에 있어 기본 설치와 플러그인 로더 범위 밖입니다 — 서브에이전트는 description 매칭으로 자동 라우팅되므로, 윤문과 무관한 정의가 전역 풀에 상주하면 다른 작업에서 잘못 호출될 수 있습니다. 레포 기여자처럼 전부 필요하면 `./install.sh --all-agents`.

output style 파일(`output-styles/natural-korean.md`)은 심링크 대신 `~/.claude/output-styles/`에 **복사**합니다. Claude 데스크톱 앱의 설정 화면(Settings → Code)은 이 폴더의 심링크를 스타일 목록에서 빼기 때문입니다. 복사본이라서 저장소에서 스타일이 바뀌면 `./update.sh`나 `./install.sh`를 다시 실행해야 반영됩니다. 이 경로로 설치하면 스타일 이름이 `natural-korean`입니다.

### 답변 문체 — natural-korean output style (선택)

humanize-korean 스킬은 이미 쓴 글을 고칩니다. `natural-korean`은 같은 룰북(AI 티 패턴과 어휘 사전)을 Claude Code가 **답변을 쓰는 단계**에 적용하는 output style입니다. 대구 반복, 연결어미 뒤 쉼표, 결산 관용구, 빗댄 낱말 같은 표현을 처음부터 쓰지 않게 하고, 실측에서 사람이 더 많이 쓴 표현(`~를 통해`, `~것이다`)은 피하지 않게 합니다. 코드, 커밋 메시지, 인용에는 적용하지 않으며 Claude Code의 코딩 지침(`keep-coding-instructions: true`)은 그대로 유지합니다.

설치 방법에 따라 스타일 이름이 다릅니다.

| 설치 방법 | 스타일 이름 |
|---|---|
| 플러그인 마켓플레이스 | `humanize-korean:natural-korean` |
| 클론 + `install.sh` | `natural-korean` |

고르는 방법은 다음과 같습니다.

- **CLI**: `/output-style humanize-korean:natural-korean`(클론 설치는 `/output-style natural-korean`). 인자 없이 `/output-style`을 실행하면 고를 수 있는 목록이 나옵니다.
- **설정 파일**: `~/.claude/settings.json`(모든 프로젝트) 또는 `.claude/settings.local.json`(이 프로젝트)에 다음을 넣습니다. 데스크톱 앱은 이 방법을 씁니다.

  ```json
  { "outputStyle": "humanize-korean:natural-korean" }
  ```

output style은 한 번에 하나만 고를 수 있습니다. 다른 스타일을 쓰고 있었다면 그 스타일 대신 적용됩니다. 스타일 파일은 시작할 때 읽히므로 설치하거나 업데이트한 뒤에는 세션을 새로 시작합니다.

이 스타일은 지시문이라서 결과를 보장하지는 않습니다. 붙여넣은 글을 윤문할 때는 변경률·서법 게이트가 있는 `/humanize-korean`을 그대로 쓰세요.

---

## GitHub Copilot CLI

`copilot plugin` 명령을 지원하는 GitHub Copilot CLI가 필요합니다(1.0.79-5에서 검증).

### 방법 ① 플러그인 마켓플레이스 — 클론 불필요 (권장)

```bash
copilot plugin marketplace add epoko77-ai/im-not-ai
copilot plugin install humanize-korean@im-not-ai
copilot plugin list
copilot skill list
```

설치 후 새 Copilot 세션에서 `humanize-korean 스킬로 이 글의 AI 티를 없애줘:`처럼 요청하거나 자연어 트리거("이 글 AI 티 없애줘", "번역투 고쳐")를 사용합니다. 대화형 세션의 `/skills list`에서도 로드 여부를 확인할 수 있습니다.

- 업데이트: `copilot plugin update humanize-korean@im-not-ai`
- 제거: `copilot plugin uninstall humanize-korean@im-not-ai`

Copilot은 마켓플레이스의 `source: "./"`를 저장소 루트 `plugin.json`으로 해석해 `copilot/skills/humanize-korean`의 단일 호출 스킬을 로드합니다. 룰북은 Codex 패키지와 같은 SSOT를 참조하지만 `route_hint` 3경로 오케스트레이션, diagnostician, finalizer는 포함하지 않습니다.

### 방법 ② 저장소에서 직접 설치 — 호환성 전용

```bash
copilot plugin install epoko77-ai/im-not-ai
```

1.0.79-5에서는 정상 동작하지만 CLI가 저장소 직접 설치의 사용 중단 예정 경고를 표시합니다. 신규 설치에는 방법 ①을 사용하세요. Copilot용 수동 설치 모드는 따로 추가하지 않습니다.

---

## Codex CLI

Codex 0.121.0 이상(1급 Skills 지원)이 필요합니다.

```bash
git clone https://github.com/epoko77-ai/im-not-ai.git
cd im-not-ai
./install.sh --codex-only
```

`~/.codex/skills/humanize-korean`에 전체 스킬을 심링크합니다. Codex에서 `$humanize-korean`으로 발동하거나, `/skills` 메뉴에서 선택하세요. `--strict` 또는 “정밀 모드”로 heavy 경로를 강제할 수 있습니다.

---

## 한 번에 양쪽 모두 (Claude + Codex + Gemini)

```bash
git clone https://github.com/epoko77-ai/im-not-ai.git
cd im-not-ai
./install.sh            # 설치된 claude/codex/gemini를 자동 감지해 각각 연결
```

### `install.sh` 옵션

| 옵션 | 설명 |
|---|---|
| (없음) | `claude`·`codex`·`gemini` 자동 감지 후 각각 설치 (심링크) |
| `--copy` | 심링크 대신 복사. 저장소를 지워도 유지(references 심링크는 실체화, 런타임 스크립트는 스킬 안 `scripts/`로 함께 복사). ⚠ 복사본은 `uninstall.sh`가 자동 삭제하지 않음 |
| `--claude-only` / `--codex-only` / `--gemini-only` | 한쪽만 |
| `--no-gemini` | Gemini 건너뜀 (Claude/Codex만) |
| `--extras` | opt-in 부속 스킬(`extras/skills/`, 현재 commit-ko만)도 함께 설치 |
| `--agent-rules` | 답변 문체 규칙(natural-korean)을 Codex·Gemini CLI·Antigravity·Copilot CLI의 전역 지시 파일에 블록으로 넣음 ([아래](#답변-문체를-다른-코딩-에이전트에도-적용-선택)) |
| `--force` | 대상에 일반 파일/디렉토리가 있어도 `~/.claude/backups/<ts>/` 또는 `~/.codex/backups/<ts>/`에 원래 상대경로로 백업 후 덮어씀 |
| `--dry-run` | 실제 변경 없이 수행할 작업만 출력 |
| `-h`, `--help` | 도움말 |

환경변수 `CLAUDE_HOME`(기본 `~/.claude`), `CODEX_HOME`(기본 `~/.codex`)로 설치 위치를 바꿀 수 있습니다. `--agent-rules`가 쓰는 위치는 `GEMINI_HOME`(기본 `~/.gemini`), `COPILOT_HOME`(기본 `~/.copilot`)으로 바꿉니다.

## 답변 문체를 다른 코딩 에이전트에도 적용 (선택)

Codex CLI, Gemini CLI, Antigravity, Copilot CLI에는 Claude Code의 output style 기능이 없습니다. 대신 세션마다 읽는 전역 지시 파일이 있어서, `natural-korean` 규칙을 그 파일에 넣으면 같은 규칙으로 답하게 할 수 있습니다.

```bash
./install.sh --agent-rules
```

설치된 도구를 감지해서 아래 파일 끝에 표시 주석으로 감싼 블록을 넣습니다. 파일이 없으면 새로 만듭니다.

| 도구 | 블록을 넣는 파일 |
|---|---|
| Codex CLI | `~/.codex/AGENTS.md` (`AGENTS.override.md`가 비어 있지 않으면 그 파일) |
| Gemini CLI, Antigravity | `~/.gemini/GEMINI.md` (두 도구가 같은 파일을 씁니다) |
| Copilot CLI | `~/.copilot/copilot-instructions.md` |

- **블록 바깥은 그대로 둡니다.** 사용자가 이 파일에 직접 쓴 내용은 바뀌지 않고, 고치기 전 원본은 각 도구 폴더의 `backups/<ts>/`에 복사해 둡니다.
- **다시 설치하거나 업데이트하면 블록만 바뀝니다.** `./update.sh`는 `--agent-rules` 없이 `install.sh`를 다시 실행하는데, 이때 이미 넣은 블록만 최신 규칙으로 바꾸고 새로 넣지는 않습니다.
- **제거**: `./uninstall.sh`가 블록만 지웁니다. 파일과 블록 바깥 내용은 남습니다.
- **한 도구만**: `--codex-only`, `--gemini-only` 같은 옵션과 함께 쓰면 그 도구에만 넣습니다.

블록 내용은 [`agent-rules/natural-korean.md`](agent-rules/natural-korean.md)입니다. 이 파일은 `scripts/build_agent_rules.py`가 Claude Code 스타일 파일에서 frontmatter를 떼어 만든 생성물이라 직접 고치지 않습니다. 스크립트를 쓰지 않는 환경에서는 이 파일 내용을 각 도구의 지시 파일에 붙여 넣어도 됩니다. Antigravity는 앱의 Customizations › Rules에서 전역 규칙으로 추가할 수도 있습니다.

Claude Code의 output style과 다른 점이 있습니다.

- **지시의 우선순위가 낮습니다.** output style은 시스템 프롬프트의 일부를 대신하지만, 다른 도구의 지시 파일은 다른 지시들과 함께 컨텍스트에 붙습니다. 그래서 프로젝트의 지시와 충돌하면 덜 지켜질 수 있습니다.
- **Codex는 크기 제한이 있습니다.** Codex는 전역과 프로젝트의 `AGENTS.md`를 합쳐 기본 32KiB(`project_doc_max_bytes`)까지만 읽습니다. 블록이 약 15KB를 차지하므로, 프로젝트 `AGENTS.md`가 크면 `~/.codex/config.toml`에서 이 값을 늘립니다.

---

## 업데이트

- **자동 감지 + 적용 (스크립트 설치, 권장)** — `./update.sh`
  - upstream(git)에 새 버전이 있으면 자동으로 `git pull` + `install.sh` 재적용(신규 스킬/에이전트/구조 변경까지 연결).
  - `./update.sh --check` — 감지만(적용 안 함). 최신이면 종료코드 `0`, 업데이트 있으면 `10`.
  - `--copy`로 설치했다면 `./update.sh --copy --force`.
- **수동** — `git pull`만 해도 심링크라 내용은 반영됩니다(신규 파일 연결은 `./install.sh` 한 번 더).
- **Claude 마켓플레이스 설치** — Claude Code가 갱신을 관리합니다: `/plugin marketplace update im-not-ai` → `/plugin update humanize-korean`.
- **GitHub Copilot 마켓플레이스 플러그인** — `copilot plugin update humanize-korean@im-not-ai`.
- **주기적 무인 업데이트 (opt-in)** — 완전 자동 갱신을 원하면 cron/launchd로 `update.sh`를 거세요. 예(매주 월 09:00, 감지 시 적용):
  ```cron
  0 9 * * 1  cd /path/to/im-not-ai && ./update.sh >> ~/.humanize-update.log 2>&1
  ```
  알림만 원하면 `./update.sh --check`를 사용하세요. ⚠️ 자동 적용은 upstream 코드를 자동으로 받아 연결하므로 **신뢰하는 저장소에만** 거세요.

## commit-ko (opt-in 부속 스킬)

AI가 제안한 한글 커밋 메시지의 사무적·번역투 어휘를 다듬는 별도 스킬입니다. humanize-korean과 무관한 독립 기능이라 기본 설치·마켓플레이스 플러그인 범위(`skills/`) 밖 — `extras/skills/`에 따로 두고 명시 요청 시에만 설치합니다.

```bash
git clone https://github.com/epoko77-ai/im-not-ai.git
cd im-not-ai
./install.sh --claude-only --extras
```

`~/.claude/skills/commit-ko`에 심링크됩니다. 이미 스크립트로 설치했다면 옵션만 더해 재실행해도 됩니다(`./install.sh --extras`). 수동 설치를 원하면 직접 심링크하세요: `ln -s "$(pwd)/extras/skills/commit-ko" ~/.claude/skills/commit-ko`.

새 세션에서 커밋 메시지 초안에 "커밋 메시지 자연스럽게" 요청하면 발동합니다.

## 제거

- **스크립트 설치** — `./uninstall.sh`: 이 저장소를 가리키는 심링크만 제거(직접 둔 파일·각 CLI 홈의 `backups/`·`--copy` 설치본은 보존). `--extras`로 설치한 commit-ko와 `natural-korean` output style 복사본도 함께 정리됩니다(같은 이름이라도 직접 만든 스타일 파일은 남깁니다). `--agent-rules`로 넣은 블록은 블록만 지우고 파일은 남깁니다. settings의 `outputStyle` 값은 직접 지우세요.
- **Claude 마켓플레이스** — `/plugin uninstall humanize-korean`.
- **GitHub Copilot 마켓플레이스 플러그인** — `copilot plugin uninstall humanize-korean@im-not-ai`.

---

## 트러블슈팅

- **"refuse: … 가 이미 있음"** — 해당 경로에 이미 다른 파일/링크가 있습니다. `--force`(백업 후 덮어쓰기) 또는 직접 정리 후 재실행하세요.
- **스킬이 안 보임** — Claude는 **새 세션**에서 로드됩니다. `claude plugin list`(마켓플레이스 설치) 또는 `ls -l ~/.claude/skills`(스크립트 설치)로 확인하세요. Copilot은 `copilot plugin list`와 `copilot skill list`, Codex는 `/skills` 메뉴로 확인합니다.
- **저장소 위치 이동/삭제** — 심링크 설치는 클론한 저장소 경로에 의존합니다. 저장소를 옮기면 `./uninstall.sh`(옛 경로) 후 새 경로에서 `./install.sh`를 다시 실행하거나, 위치 비의존이 필요하면 `--copy`로 설치하세요.
- **레포 기여 개발** — 이 저장소는 에이전트를 플러그인 컨벤션(`agents/`)에, 스킬을 `skills/`에 둡니다. 저장소 안에서 직접 테스트하려면 `./install.sh`로 한 번 전역 연결한 뒤(에이전트가 `~/.claude/agents`에서 탐색됨) 사용하세요.

## 요구 사항

- Claude Code: 마켓플레이스/플러그인 지원 버전(`claude plugin` 명령 사용 가능).
- GitHub Copilot CLI: `copilot plugin` 명령 지원 버전(1.0.79-5에서 검증).
- Codex CLI: 0.121.0 이상(`~/.codex/skills` Skills 지원).
- Gemini CLI: 0.14.0 이상(`gemini extensions` 명령 사용 가능).
- Claude 웹앱: Skills 메뉴와 코드 실행이 켜진 요금제(Pro·Max·Team·Enterprise). ChatGPT 웹앱: Skills 메뉴가 보이는 계정.
- macOS·Linux의 `bash`. (Windows는 WSL 권장 — 심링크 때문에.)

---

## Gemini CLI (Antigravity)

Gemini CLI 0.14.0 이상이 필요합니다.

### 방법 ① 원격 설치 — 클론 불필요 (권장)

```bash
gemini extensions install https://github.com/epoko77-ai/im-not-ai.git
```

- 설치 후 새 세션에서 `/humanize-korean`(또는 `/humanize`), 혹은 자연어 트리거("이 글 AI 티 없애줘"·"이 글 AI 같아?")로 발동.
- 업데이트: `gemini extensions update im-not-ai`.
- 제거: `gemini extensions uninstall im-not-ai`.

### 방법 ② 클론 + 스크립트

```bash
git clone https://github.com/epoko77-ai/im-not-ai.git
cd im-not-ai
./install.sh --gemini-only
```

`gemini extensions link`로 저장소를 직접 링크합니다(저장소 수정 시 즉시 반영). 새 세션에서 `/humanize-korean`.

> Gemini는 **단일 콜 경로만** 제공합니다. 다콜 경로(standard 2콜 · heavy 3+콜, 진단·finalize 포함)는 Claude Code 전용.
