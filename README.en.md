# im-not-ai (Humanize KR) — a de-AI-ifier for Korean text

> 한국어 문서: [`README.md`](README.md)

LLMs write Korean that *reads* like translated English. Native speakers spot it instantly, and no amount of prompting ("write naturally in Korean") fixes it — the tells are structural, not stylistic.

**im-not-ai** rewrites AI-written Korean into natural Korean **without changing a single fact** — style, rhythm and phrasing only. MIT licensed, runs as an agent skill inside Claude Code, GitHub Copilot CLI, OpenAI Codex CLI and Gemini CLI — and, as an uploadable ZIP, in the Claude and ChatGPT web apps.

```
"AI 기술을 통해 효율을 높일 수 있다"      →  "AI로 효율을 높일 수 있다"
"이에 있어서 중요한 점은"                 →  "여기서 중요한 건"
"~에 의해 생성된"                         →  "~가 만든"
"결론적으로, 이는 시사하는 바가 크다"      →  (deleted)
```

> **⭐ 7,000 stars — thank you.** What started as a small experiment in making AI-written Korean read naturally got here because people used it, pushed back on it and fixed it ([`CONTRIBUTORS.md`](CONTRIBUTORS.md)). v2.5.0 marks the milestone.

<p align="center">
  <img src="assets/v2.5.0-demo.gif" alt="v2.5.0 — before/after examples" width="720"><br>
  <a href="assets/v2.5.0-demo.mp4">Video (MP4)</a>
</p>

> **New in v2.5.0 — 68 awkward words collected from the web.** Four researchers swept 118 Korean sources (communities, social/creative platforms, hiring and editorial practitioners, expert notes and rulebooks) for expressions people call out as "AI-sounding". The 147 new candidates (none overlapping v2.4) were rated by the maintainer with example sentences and 2–3 alternatives each; the 68 rated awkward ship as `WEB-` entries, growing the lexicon from 115 to 183. What was rated awkward: Claude-style swaps to native words (까닭 for 이유, 센다 for 집계한다, ~로 읽힌다 for ~로 보인다), stray metaphors (*wheels*, *moats*, "closes on"), GPT-style coaching phrases ("방어 가능하다" — *defensible*), and flattery ("핵심을 찔렀어"). What was **not**: the most-cited web clichés ("결론적으로" in 12 sources, "혁신적" in 10), all hype words and all fiction clichés were rated fine — web citation counts, like corpus frequency, do not predict reader awkwardness. Four words (다양한, 즉, 이러한, 중요한 것은) are matched only when repeated within a sentence, since the maintainer kept a single use in their own rewrites. On 857K characters of human text the new patterns hit 65 times (7.6 per 100K chars; 53 of 68 never fire). Rewrite-level A/B for the new words is not yet measured.

> **New in v2.4 — the lexical layer.** Fixing structure is not enough: some *words* trip native readers — "이 시장을 세 가지 **렌즈**로 보면" (*lens*), "변화는 세 개의 **축**으로 정리된다" (*axis*), "대안을 **쥔**" (*hold*). 148 candidates were blind-rated by a native reader; the 111 rated awkward (197 as of v2.5.2) ship in `references/lexicon.json` with per-word *change when / keep when / how*. Only words found in the input are passed to the rewriter as an `[어휘 점검]` hint block — context decides, no blanket replacement. A deterministic step reverts sentences where the rewriter itself *introduced* such a word. On 24 real AI-written paragraphs × 2 runs, the share of flagged words surviving rewrite dropped **94% → 34%** (rated "clearly awkward": 96% → 22%) with no increase in edit volume. Details: [v2.4 release notes (Korean)](README.md#v24--어휘-레이어-읽다가-걸리는-낱말-111개-2026-11).

## Documentation

| | |
|---|---|
| [`docs/en/quick-rules.en.md`](docs/en/quick-rules.en.md) | **The working artifact** — the rulebook a single-call implementation loads as its system prompt |
| [`docs/en/taxonomy.md`](docs/en/taxonomy.md) | English taxonomy snapshot (v2.0.1): severity, trigger, prescription, genre guards, detector schema |
| [`docs/en/evidence.md`](docs/en/evidence.md) | The corpus study — what was confirmed, what was **rejected**, and the limits of the design |
| [`docs/en/integration.md`](docs/en/integration.md) | Building this into a model or product, and the failure modes we hit in production |

Engineers integrating this should start with `integration.md`.

## Why a Korean-specific tool

English humanizers (QuillBot, Undetectable AI, Hix) are weak on Korean because the giveaway isn't word choice — it's **translationese**: English syntax wearing Korean morphology. Double passives, `~를 통해` for every English "through/via", left-branching relative clauses imported from English, compulsive third-person pronouns (Korean normally drops them), mechanical "first / second / third" scaffolding, and a closing paragraph that always "carries significant implications."

We catalogued these as **10 categories × 86 sub-patterns**, each with a severity (S1 decisive / S2 strong / S3 weak) and a prescription, grounded in Korean translation-studies literature (KatFish, post-editese metrics, Wendler et al. ACL'24, Lost in Literalism ACL'25). The Gemini CLI extension is a separate distribution with its own embedded 47-pattern rulebook ([`GEMINI.md`](GEMINI.md)), so it does not use the full taxonomy, `route_hint` routing or the deterministic gates.

| ID | Category | Example tells |
|----|----------|---------------|
| A | Translationese | `~를 통해`, `~에 있어서`, double passive `~되어진다`, forced `그/그녀`, left-branching relative clauses |
| B | English over-quoting | Excessive parenthetical glosses, untranslated loanwords |
| C | Structural AI patterns | Mechanical 첫째/둘째/셋째, bullet & emoji overload, comma after connective endings |
| D | AI stock phrases | "결론적으로", "시사하는 바가 크다", "주목할 만하다", "혁신적인" |
| E | Rhythm uniformity | Low sentence-length variance, repeated sentence endings, honorific drift |
| F | Modifier redundancy | "매우/정말", synonym doubling, `~적/~성/~화` inflation |
| G | Hedging pile-up | "~할 수 있을 것으로 보인다" stacked hedges |
| H | Connective spam | Sentence-initial 또한/따라서/즉 in sequence |
| I | Dummy nouns | "것이다", "점", "수", "바", "~할 필요가 있다" |
| J | Visual decoration | Bold, quote marks and em-dash overuse |

English taxonomy snapshot (v2.0.1): [`docs/en/taxonomy.md`](docs/en/taxonomy.md). Korean SSOT with worked examples: [`ai-tell-taxonomy.md`](skills/humanize-korean/references/ai-tell-taxonomy.md) · playbook: [`rewriting-playbook.md`](skills/humanize-korean/references/rewriting-playbook.md) · sources: [`scholarship.md`](skills/humanize-korean/references/scholarship.md)

## Four hard rules

1. **Meaning is immutable** — facts, claims, numbers, proper nouns and direct quotes survive verbatim.
2. **Evidence-based edits** — only detected spans are touched; undetected text is left alone.
3. **Genre preserved** — a column doesn't become an essay, a report doesn't become prose poetry.
4. **No over-editing** — a deterministic gate warns above a 30% change rate and hard-stops above 50%.

Explicitly out of scope: numbers, units, dates, proper nouns, quoted speech, statutory text, academic terms of art.

## Architecture — the text decides the cost

A deterministic pre-scoring shim grades the input and emits a `route_hint`. The condition of the text picks the route; the route picks the number of LLM calls. Savings come from **fewer calls**, not from a cheaper model (model choice stays with the user).

| Route | LLM calls | When | Pipeline |
|---|---|---|---|
| **light** | **1** | Already well-written | Single conservative pass; exits early with "this is already fine" |
| **standard** | **2** | Ordinary AI draft | Diagnose → targeted rewrite (10k chars still fits one call) |
| **heavy** | **3+** | Dense AI slop, >15,000 chars, or audit trail required | Diagnose → rewrite (chunked only if needed) → finalize against the source |

```
input
  ↓ prepare_monolith_input.py     quantitative pre-score + route_hint
  ├─ light    → monolith ×1                                → final.md
  ├─ standard → diagnostician → targeted monolith          → final.md
  └─ heavy    → diagnostician → monolith → finalizer       → final.md
  ↓ verify_change_rate.py         deterministic gate (exit code), all routes
```

Measured: running a 10,000-character piece as 7 chunked calls cost 610K tokens; the same piece in a single call cost 134K at equal quality — reloading the rulebook per chunk eats the savings. Hence single-call-first.

## Install

**No install — Claude / ChatGPT web apps**: download [**humanize-korean-skill.zip**](https://github.com/epoko77-ai/im-not-ai/releases/latest/download/humanize-korean-skill.zip) and upload it as-is (do not unzip) from the Skills menu — Claude: turn on *Code execution and file creation*, then *Customize → Skills → + → Upload a skill* (older UI: *Settings → Capabilities → Skills*; Pro/Max/Team/Enterprise); ChatGPT: *Skills → Create → Upload from your computer*. The web-app build is the single-call path: the rules and lexicon work as-is, and with code execution on it also runs the scoring, modality-restore, lexical-restore and change-rate gate scripts; the multi-call diagnose/finalize paths need Claude Code or Codex. Or just paste text at [imnotai.kr](https://imnotai.kr) (separate free web service, no login).

**Claude Code** (plugin marketplace, no clone):

```
/plugin marketplace add epoko77-ai/im-not-ai
/plugin install humanize-korean@im-not-ai
```

**GitHub Copilot CLI**:

```bash
copilot plugin marketplace add epoko77-ai/im-not-ai
copilot plugin install humanize-korean@im-not-ai
```

**Claude Code / Codex CLI** (clone + script):

```bash
git clone https://github.com/epoko77-ai/im-not-ai.git
cd im-not-ai && ./install.sh
```

Then paste Korean text and ask for it in plain language ("이 글 AI 티 없애줘"), or call `/humanize-korean`. Copilot and Codex run the single-call path only; the multi-call diagnose/finalize paths are Claude Code-specific. Full guide: [`INSTALL.md`](INSTALL.md).

**Optional output style (Claude Code)**: the plugin also ships `humanize-korean:natural-korean`, which applies the same rulebook while Claude Code *writes* its Korean answers, so they need no fixing afterwards. Select it with `/output-style humanize-korean:natural-korean` or `"outputStyle": "humanize-korean:natural-korean"` in settings (`natural-korean` for the clone + script install). It keeps Claude Code's coding instructions and leaves code, commit messages and quotes alone.

**Other coding agents**: Codex CLI, Gemini CLI, Antigravity and Copilot CLI have no output styles, so `./install.sh --agent-rules` puts the same rules into their global instruction files (`~/.codex/AGENTS.md`, `~/.gemini/GEMINI.md`, `~/.copilot/copilot-instructions.md`) as a marked block. Text outside the block is left untouched, and `./uninstall.sh` removes only the block. See [`INSTALL.md`](INSTALL.md#답변-문체를-다른-코딩-에이전트에도-적용-선택).

## Ethics

This is a **Korean writing-quality tool**, not an "AI detector bypass." It is not a guarantee of academic or journalistic integrity, and it will not launder a text's provenance — it only removes the syntactic residue of English-shaped generation. The taxonomy is free to reuse for research, teaching and tool integration under MIT.

## License & contributing

MIT — see [`LICENSE`](LICENSE). Integration into other products, forks and commercial use are all permitted; ship the copyright notice and license copy.

Found a tell we don't catch? Open an [Issue](https://github.com/epoko77-ai/im-not-ai/issues) with two or more real examples (ideally from different models, genres or authors) and the taxonomist agent reviews it for promotion. See [`CONTRIBUTORS.md`](CONTRIBUTORS.md).
