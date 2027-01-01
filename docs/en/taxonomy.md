# Korean AI-Tell Taxonomy (English edition) — all 86 patterns

> English reference for `skills/humanize-korean/references/ai-tell-taxonomy.md` on `main` as of 2027-01-02 (release v2.5.4 plus the C-11 change in #238). **The Korean file is the SSOT**; where the two disagree, it wins. It also holds the worked examples and the longer evidence notes that are condensed here.
>
> Korean pattern strings are the asset and appear verbatim — translating them would destroy them. Triggers, prescriptions, genre guards and evidence notes are in English. Every ID here maps 1:1 to the Korean SSOT. The single-call rulebook ([`quick-rules.en.md`](quick-rules.en.md)) carries the 54 of these flagged `quick`.
>
> Tags such as "v2.4" or "v2.9" inside the notes are the taxonomy's own revision marks, not release numbers.

## Modality preservation — read this first

Obligations and demands (`~해야 한다`) are never turned into statements of fact (`~한다`), and conjectures and reservations (`~일 수 있다`) are never turned into assertions. Earlier editions prescribed "assert" for A-10 and G-1 and "concrete verb assertions" for I-4. **Those prescriptions were withdrawn in v2.4**, because changing the strength of a claim is a change of meaning, not of style. What these rules now target is *repetition of the same form*. `scripts/verify_gates.py` (gate P5) compares hedge and obligation markers before and after the rewrite.

**Medical, legal and policy text:** for A-10 and G-2 the hedge *is* the meaning. Do not vary it and do not collapse it; keep the source and prefer the heavy path.

## Severity

- **S1 critical** — one occurrence is nearly enough to conclude "this is AI". Remove unconditionally, unless the pattern sets its own threshold (A-1, C-8, C-11, D-1) or context test (A-16).
- **S2 high** — 1–2 occurrences can be natural; 3+ in a document reads as AI. Density-based removal.
- **S3 low** — not a problem alone; reinforces the AI impression when stacked with others. Rhythm-level adjustment.

## `quick` flag

`quick: true` marks patterns detectable from **surface signals alone** — those compile into the single-call rulebook (54 at present, held to roughly 50 to protect the token budget). `quick: false` marks patterns that need **document-level judgement** (rhythm, structure, distribution, POS analysis) or are on hold. New patterns default to `false`.

Since 2026-09-22 a quick pattern must also meet two conditions: in the task-matched calibration AI uses it more densely than humans do, and documents that actually cross its threshold exist. Patterns with no measurement keep their status; only those measured negative are demoted. A-2, A-4, A-16, D-4, G-3, H-1, H-3 and I-1 left the quick rulebook this way. They remain in the taxonomy and still apply on the standard and heavy paths when the diagnosis call names them.

---

## A. Translationese (A-1 ~ A-24)

Traces of English or Japanese syntax forced through Korean word order and particles. The most decisive AI signature.

| ID | Sev | Trigger | Prescription | quick |
|---|---|---|---|---|
| **A-1** | S1 | `~에 대하여/대해서` clustered 3+ per paragraph | **Preserve by default** — humans use it 3× more than AI (4.39 vs 1.46 per 1000 eojeol). In a cluster only, attach the object particle directly to some: `X에 대해 논의` → `X를 논의` | ✅ |
| **A-2** | S2 | `~를 통하여/통해` 3+ per paragraph | Redistribute some as `~로`, `~해서`, `~함으로써`; keep 1–2. **Not a ban** — see the rejection note below | ❌ |
| **A-3** | S1 | `~에 있어(서)` | `~에서` or `~을 볼 때` | ✅ |
| **A-4** | S2 | `~라는 점에서` 3+ | `~서`, `~라는 이유로`. Not observed at all in our contrastive corpora | ❌ |
| **A-5** | S2 | `~와 관련하여` / `~와 관련된` | `~에`, `~의` | ✅ |
| **A-6** | S2 | `~에 기반하여` / `~을 바탕으로` overused | `~로`, `~을 보고` | ✅ |
| **A-7** | S1 | `가지고 있다`; light-verb constructions (have/make/take/give + noun) translated literally | Reduce to adjective or verb, or double-subject: `강한 경쟁력을 가지고 있다` → `경쟁력이 강하다` | ✅ |
| **A-8** | S1 | Double passive `~되어진다` / `~지게 된다` | Active if possible, else single passive: `판단되어진다` → `판단된다` | ✅ |
| **A-9** | S2 | `~에 의해` passive | Promote the agent: `AI에 의해 생성` → `AI가 만든` | ✅ |
| **A-10** | S2 | The same `~할 수 있다` 4+ times, dominating the rhythm | **Never assert.** Preserve by default; vary only some with other hedged forms (`~할 여지가 있다`, `~할 수도 있다`, `~인 듯하다`). Hedge-marker count must be identical before and after. Does not fire in medical, legal or policy text | ✅ |
| **A-11** | S2 | `~을 위해` purpose clauses clustered in one paragraph | **Preserve by default** (human 1.29 vs AI 0.85). In the cluster only: `~려고`, `~도록`, `~위한` | ✅ |
| **A-12** | S2 | Automated passives `만들어지다` / `이루어지다` | `합의가 이루어졌다` → `합의했다` / `합의에 이르렀다` | ❌ |
| **A-13** | S2 | English-style noun stacking with particles dropped | Restore particles: `AI 기술 발전 속도 가속화` → `AI 기술의 발전 속도가 빨라지고 있다`. When unfolding noun-form endings into verbs, do not turn them all into `~해야 한다` (see I-5) | ❌ |
| **A-14** | S2 | `그리고` joining clauses like English *and* | Compress with connective endings `-고`, `-며`, `-면서`: `그는 보고했다. 그리고 자리에 앉았다.` → `그는 보고하고 자리에 앉았다.` | ❌ |
| **A-15** | S2 | Abstract subject + all-purpose verb (`보여준다/제공한다/가져온다`); literal causative, cognition and speech verbs | Restore a concrete subject; causatives → adverbial `X 때문에/덕분에/로 인해`; suggest/show/indicate → `~에 따르면 ~이다` | ✅ |
| **A-16** | S1 | A pronoun (`그/그녀/그것/그들/이것/이는`) in a slot the context does not license — **judged by antecedent candidates in the preceding 2 sentences, no frequency threshold** | 0 candidates → restore the noun phrase (if it cannot be determined, leave it and flag it) · 1 → zero pronoun · 2+ → restate the noun phrase, never swap in another pronoun. **No deletion quota; when unsure, keep** | ❌ |
| **A-17** | — | *(held)* Mechanical `-들` plural marking on inanimate and abstract nouns | **On hold since v2.0** — strong scholarly anchors, but zero positives in our corpora. ID reserved so pattern IDs stay stable; the `deul_overuse_rate` metric keeps measuring it | ❌ |
| **A-18** | S2 | Left-branching pre-nominal modifier / relative clause, 3+ eojeol | Split the sentence, or postpose as apposition: `X를 만났는데, 그 X는 ~` | ✅ |
| **A-19** | S2 | Stacked particles `~에서의·~에로의·~으로의·~에의·~으로부터의` | Unfold into a clause or phrase. **Plain `~의` is explicitly excluded** (no scholarly consensus — caveat C5) | ✅ |
| **A-20** | S2 | Passive progressive `~되고 있다/~지고 있다`, 3+ per paragraph | Turn some into a statement of the trend: `심화되고 있다` → `심해졌다`. Keep isolated uses — humans write them too | ✅ |
| **A-21** | S2 | `단순한 X를 넘어 Y` — literal *beyond mere X*, scope escalation mid-sentence | Delete the `넘어` phrase and describe Y directly. Do not unfold into `X만이 아니라 Y다`; that creates a C-8 antithesis | ✅ |
| **A-22** | S2 | Evaluative predicate `~은 명확하다/분명하다` — literal *it is clear that* | State the proposition itself: `정책이 실패했다는 것은 명확하다` → `정책은 실패했다`. If the source is genuinely emphatic keep that with an adverb (`분명히 ~다`). Keep it where it concludes an argument made above | ✅ |
| **A-23** | S2 | `발판·토대를 마련하다`, `지평을 열다` — literal *pave the way / lay the groundwork / open new horizons* | Say what the measure actually makes possible. If the source does not say, lower only the metaphor (`발판을 마련한다` → `여건이 갖춰진다`); never invent a path. Statements of past fact (`딥러닝의 토대를 놓은 요슈아 벤지오`), quotations and single non-final uses are exempt | ❌ |
| **A-24** | S2 | `더 이상 ~ 않다/아니다` — literal *no longer* — 2+ per document, or in a redefinition sentence near the end | `이제`, or a verb of change (`~로 옮겨 갔다`). Do not turn the negative into a positive claim: that injects an X the source never stated. Keep it where the earlier state is given in the preceding sentence, and in quotations | ✅ |

**A-16 was re-aimed in v2.7.** Earlier editions counted pronouns, aimed to delete 50–70% of them, and applied only to translated text. Counting was the wrong test: humans use *more* pronouns overall, but AI far more often uses one with nothing to refer to.

| Preliminary measurement, 2026-09-06 | AI, written directly | Human translation (NTREX) | User texts in the wild |
|---|---|---|---|
| Pronouns per 100 sentences | 3.10 | **7.87** | 5.28 |
| … with **0** antecedent candidates | **13.6%** | 2.2% | 5.7% |
| … with 1 candidate (zero pronoun is natural) | **10.2%** | 2.8% | 1.1% |
| … with 2+ candidates | 76.3% | 94.9% | 93.2% |

The rule therefore applies to natively written Korean as well, but it fires on context only. Thresholds and the two-sentence window are estimates (regex-based, no human check). It is the one S1 pattern deliberately kept out of the quick rulebook: a single call has the least basis for the "when unsure, keep" judgement.

**A-2 rejection note.** "Always redistribute `~를 통해`" was **rejected** on evidence: native non-translated Korean uses it at 84.4 vs 42.1 in translated Korean (최희경 2016) — twice as often — and it barely appeared in our AI corpus. Only in-document repetition is suppressed. See [`evidence.md`](evidence.md).

**A-20 evidence.** Human 1.38 vs AI 3.44 (task-matched 2.87) per 1000 eojeol, above human level in all three models. The active progressive `~하고 있다` shows no such gap (×1.28), so the signal is specific to the passive form.

**A-21 evidence.** 0 in 60 human texts vs 12 in 12 AI texts. It differs from D-7: this is a mid-sentence escalation, not a closing slogan, and the D-7 pattern misses 10 of the 12.

**A-22 to A-24 detection.** Excluded: the adverb `분명히`; verb phrases such as `명확히 하다` and `입장을 분명히 하다`; `한계도 분명하다` (that is D-12); literal openings (`문을 열다`); `기반을 마련` with a concrete noun; `더 이상의 N`; and words like `이상 기후`.

```text
A-22  (은|는|이|가)\s*(명확|분명)(하다|합니다|하며|하고|해졌|하지만|해 보인다)
A-23  (발판|토대|초석|주춧돌|교두보)(을|를)\s?(마련|놓|다지)
      (지평|활로)(을|를)\s?(열|연다|열었|열어)
A-24  더\s?이상[^.!?]{0,25}(않|아니|없|못하|불가)
```

> **Reverse insertion applies here too.** When rewriters polished closing and redefinition sentences we observed them *creating* `더 이상 A가 아니라 B` where the source had none. Watch A-24 together with C-8.

## B. English over-quoting and terminology (B-1 ~ B-4)

| ID | Sev | Trigger | Prescription | quick |
|---|---|---|---|---|
| **B-1** | S2 | Parenthetical English gloss repeated on every occurrence (`~(Sovereign AI)`) | Gloss on first mention only; Korean alone thereafter | ✅ |
| **B-2** | S2 | Unexplained marketing buzzwords (seamless, robust, leverage) | Render marketing words in Korean; **keep** standard technical terms in the original (API, prompt, token) in development and AI writing. No mechanical literal translation. This depends on the reader: for a general audience `baseline` → `기준선`, `metric` → `지표` may read better | ✅ |
| **B-3** | S2 | Whole English sentences embedded as quotations with a translation alongside | Unless the original wording genuinely matters, paraphrase in Korean and cite the source | ❌ |
| **B-4** | S3 | `~라고 알려진`, `~로 일컬어지는` — literal *known as / so-called* | `'AGI'라고 알려진 범용 인공지능` → `범용 인공지능(AGI)` | ❌ |

## C. Structural patterns — formatting and layout (C-1 ~ C-13)

| ID | Sev | Trigger | Prescription | quick |
|---|---|---|---|---|
| **C-1** | S2 | `첫째, ~. 둘째, ~. 셋째, ~.` dominating a paragraph | **Default is to preserve.** Enumeration is legitimate Korean rhetoric; dissolving it wholesale damages the text. Only when 4+ items make a paragraph read like a metronome, prose-ify 1–2 or vary lexically (`우선 / 다음으로 / 마지막으로`). When keeping the list, deliberately vary item length and structure | ❌ |
| **C-2** | S2 | 3+ consecutive bullet blocks in a column or report | Merge into prose; keep lists only where enumeration carries meaning | ✅ |
| **C-3** | S2 | Schematic headings `## 도입 ## 본론 ## 결론` | In prose genres remove the headings; in reports make them specific (`AI 규제의 세 가지 균열점`). **Exception:** genuine numbered section titles in academic and report writing (`Ⅱ.`, `(3)`, chapter titles) are structure — never remove or absorb them | ❌ |
| **C-4** | S2 | Every paragraph opening with its own topic sentence (English composition-textbook shape) | Let some paragraphs open with a case, a scene or a quotation | ❌ |
| **C-5** | S1 | Emoji overload (list heads, headings, emphasis) | Delete all in column and report genres | ✅ |
| **C-6** | S2 | A one-line summary box under every heading (`이 섹션에서는 ~를 다룬다`) | Delete. Korean prose starts with the substance | ❌ |
| **C-7** | S2 | Paragraph-initial `먼저–반면–결국` three-beat formula | Cut to 1–2 connectives or dissolve into the prose | ✅ |
| **C-8** | S1 | Antithesis `A인가, B인가`, **2+ per document**, including the negative variants `A가 아니라 B`, `A라기보다 B다`, `~것이 아니라`, `~것은 아니다` | Keep one; make the rest asymmetric — mix a question with a declarative, or make one side long and the other short. `A가 아니라 B` → `B가 핵심이다`, preserving meaning. **Never wipe them all out**, and never create a new one elsewhere | ✅ |
| **C-9** | S2 | Parenthesized number indexing `1) 2) 3)` | Dissolve into prose, or vary with `우선~`, `다음으로~` | ✅ |
| **C-10** | S2 | Repeated colon-subtitle headings `X: Y` or `X: A에서 B로` | Compress to a single noun phrase — but preserve genuine academic and report section titles. Do not replace the colon with a dash (that creates J-3) | ✅ |
| **C-11** | S1 | Commas directly after a connective ending (`-고/-며/-지만/-면서/-아서/-어서`), **4+ per 1,000 characters** | Take out **about half**: delete the comma or split with a period. Below the threshold, preserve. Preserve commas in enumerations. The rewrite must never contain more of them than the source | ✅ |
| **C-12** | S2 | Document-level: more than 50% of sentences contain at least one comma | Convert some to (a) split short sentences, (b) absorption into connective endings, (c) plain deletion. Human baseline 26–33%; score above z>1.0 | ❌ |
| **C-13** | S2 | Headings written as full declarative sentences (`## 글쓰기는 생각하는 훈련이다`), 2+ per document | Shorten to a noun phrase (`글쓰기와 사고`) and move the claim into the first sentence below the heading, adding nothing. Exempt: question headings, noun-ending report headlines, genuine academic section titles, the document title | ❌ |

**C-8 is the strongest measured signal in the entire taxonomy.** Negative antithesis density ran 5.8 per 1000 in AI vs 0.6 in humans — **9.2×**, G²=41.7, p<0.0001, and 18× against personal blogs — consistent across Fable, GPT and Haiku, so it is not one vendor's habit. If you implement one rule, implement this one.

- **Threshold.** Lowered from 3+ to 2+ in v2.4. In 24 topic-matched pairs the old threshold fired on 1 AI document, the new one on 8, with no human document flagged.
- **Do not lower it to 1.** In a larger set of 532 clean human texts the figure appears 104 times in 31 documents, 9 of them (1.7%) with 2 or more. Some writers simply like it. What gives AI away is the unbroken chain, with adjacent sentences all running on the same frame.
- **Do not inject.** Across 17 rewrites the total fell from 66 to 55, yet the number of documents containing the figure *rose* from 12 to 14.

**C-11 and C-12 are different measurements.** C-11 is positional (comma after a connective ending); C-12 is distributional (share of sentences with any comma). C-11 carries 4.84× separability in KatFish (ACL 2025) — the strongest single indicator found in the external literature.

**C-11 stopped being "delete them all" on 2026-12-15.** That prescription removed 34 of 37 connective-ending commas (92%) that human authors had written in 30 texts. With the density threshold and the "about half" prescription, 24 of 37 stayed, while in AI texts above the threshold only 16 of 43 remained. In our samples 12% of human prose crosses the threshold, against 33–60% of AI text depending on the model and task. Rewriting can also add these commas by itself (2 of 28 texts), so count before and after.

**C-13 evidence.** 9.1% of headings in 60 AI texts (30/328) vs 0.4% in 109 human texts (6/1,358). The human side is Wikipedia, Wikinews and Wikibooks revisions from before 2022-06, so genre differs.

**C-1 severity history.** Demoted S1 → S2 in v2.0.1. Combined with the S1 definition ("remove unconditionally"), it was dissolving even three-item enumerations — over-editing that generated real user complaints in the production web service. Human writers use enumeration constantly; density-based judgement is correct.

## D. AI signature phrases (D-1 ~ D-14) — S1 (D-1 ~ D-4), S2 (D-5 ~ D-14)

Stock expressions Korean human writers rarely produce and LLMs emit repeatedly. Replace on sight, subject to the threshold in each row.

> **Reverse insertion is forbidden.** This category is a **removal target, never a generation target.** Introducing D-class stock phrases that were not in the source (`기록적인 성과를 거두었다`, `괄목할 만한`, `~로 평가된다`, `주목받았다`, `의미가 크다`) during rewriting is self-contradictory and banned. Replacing a source's living voice (`얼마나 대단했냐면 —`, `확정지은 겁니다`) with these is not polishing; it is driving in reverse. Rewriters have also been caught creating `결국` (D-9) and `~하는 이유다` (D-10) while tidying an ending.

| ID | Trigger | Prescription | quick |
|---|---|---|---|
| **D-1** | Summation lexicon `결론적으로/따라서/이를 통해/그러므로/요약하면/정리하자면`, more than 3 combined | Keep 1–2, delete or replace the rest. Scores additively with A-2 and H-1 | ✅ |
| **D-2** | Significance inflation `시사하는 바가 크다/주목할 만하다/매우 중요하다` | Delete, or state the concrete conclusion | ✅ |
| **D-3** | Enumeration preamble `크게 세 가지로 나눌 수 있다/다음과 같은` | Delete the preamble; start the substance | ✅ |
| **D-4** | Hype vocabulary `혁신적/획기적/압도적/파격적/폭발적/전례 없는`, 3+ | Reduce to concrete figures and facts. **Weak evidence** — human 0.26 vs AI 0.34, and 0.00 in task-matched AI text. Useful as an edit, not as a sign of AI | ❌ |
| **D-5** | Personified abstract subjects (`기술이 묻는다`, `시대가 부른다`) | Human or institutional subject; or weaken the verb | ✅ |
| **D-6** | Closing formula `~할 때입니다/~시점입니다/~할 순간입니다` | A concrete verb statement; ≤1 per document | ✅ |
| **D-7** | Transformation formula `X에서 Y로` / `X을 넘어 Y로`, repeated | Direct statement; ≤1 per document | ✅ |
| **D-8** | Cleft `필요한/중요한 것은 X이다` (*what matters is…*) and its noun variants `문제는/핵심은/관건은/답은 ~다·~는 점이다·~데 있다` | Join subject and predicate: `필요한 것은 방향이다` → `방향이 필요하다`. Combined with an antithesis (`필요한 것은 A가 아니라 B`), apply C-8 as well | ✅ |
| **D-9** | Causal wrap-up `결국 ~로 이어진다`, `~에 직결된다`; `결국` as a logical wrap-up 2+ per document | Write the actual causal path, or cut to a short plain statement. Narrative `결국` (`결국 회사를 나갔다`) is normal human usage | ✅ |
| **D-10** | Sentence-final inversion `~하는 이유다` (*this is why…*) | Forward order: `그래서 ~다`; ≤1 per document. The adverbial `~라는 이유로` is not a target | ✅ |
| **D-11** | `향후/앞으로/중장기적으로` opening a sentence in the last 30% of the text | Delete the time word, or use an actual date or condition from the source. Never invent one | ✅ |
| **D-12** | Empty counterpoint as a stand-alone sentence: `과제도 남아 있다/한계도 분명하다/아쉬운 점도 있다` | Delete the signpost and state the actual problem first. `안전 기준 정비도 과제로 남아 있다` has content and is exempt | ✅ |
| **D-13** | Reflective adverbs closing an essay: `어쩌면 ~일 것이다/비로소/천천히 ~이 됐다` | Drop the adverb and describe concretely. **Essay genre only**; leave literary essays alone | ✅ |
| **D-14** | Generated conceptual metaphors, judged as a family (details below) | Make literal, keeping the proposition. Never add a metaphor or idiom the source did not have | ✅ |

| Evidence (per 1000 eojeol or count) | Human (60 texts) | AI (99 texts) |
|---|---|---|
| D-8 `필요한/중요한 것은` | 0.09 | 0.92 (task-matched 0.52) |
| D-8 noun variants | 0.17 | 1.49 (task-matched 1.17) |
| D-9 `~로 이어진다` wrap-up | 0.00 | 0.34 (task-matched 0.26) |
| D-9 `결국` | 0.34, none as a logical wrap-up | 1.72 (task-matched 1.83) |
| D-10 | 1 | 6 in 6 texts |
| D-11, sentence-initial and in the last 30% | 0 | 12 in 12 texts |
| D-12, stand-alone sentence | 0 | 8 in 8 texts |
| D-13, essays only | 0 | 9 |
| D-14, family total | 0.34 | 1.46 (task-matched 1.83) |

**D-14 in detail.** The signal is metaphors the model makes up, not fixed idioms: 25 set idioms such as `양날의 검` scored 0 on both sides.

- **Sensory-predicate verdicts** (`진단은 서늘하다`, `경고는 아프다`) — fires at 1. If a sentence in the source states the grounds, use them (`진단은 정확해서 읽기 불편하다`). If none does, keep the source and record it in `residual_findings`: deleting loses the author's judgement, and making up grounds adds a claim.
- **Dictionary metaphors never found in 532 human texts** (`잠식·청사진·적신호·경고등·신호탄·움켜쥐다·뿌리내리다·짓누르다`) — fires at 1. Make literal: `시장을 잠식한다` → `시장 점유율을 뺏는다`.
- **Metaphors human writers do use** (`청구서·과실·주춧돌`…) — fires at 3+ per document.
- **Running metaphor** — the same root 3+ times across the text. Keep the single most effective instance and make the rest literal, even when it is the central metaphor.
- **Limits.** Make literal, do not delete. If the proposition cannot be identified, preserve. `사라진다` for `잠식한다` is wrong because it raises the strength of the claim. Do not use `정곡을 찌른다` as a replacement: an earlier edition gave it as a model answer, and it then turned up in rewrites whose source never had it.



## E. Rhythm and sentence-length uniformity (E-1 ~ E-7)

| ID | Sev | Trigger | Prescription | quick |
|---|---|---|---|---|
| **E-1** | S2 | Uniform sentence length; **no sentence over 100 characters** | Per paragraph: 1–2 short sentences plus one long sentence built by joining adjacent ones. **Adding content is forbidden** | ✅ |
| **E-2** | S2 | Same sentence ending 4+ consecutively; automatic progressive `~고 있다` | Vary endings. Reduce some `~고 있다` to simple tense (`읽고 있다` → `읽는다`) only when it occurs 3+ times in one paragraph (the A-20 condition); keep isolated uses | ✅ |
| **E-3** | — | Every paragraph 3–4 sentences long | Deliberately mix a one-sentence paragraph and a six-sentence one | ❌ |
| **E-4** | S2 | Nothing but simple sentences — almost no compound or complex structure. Common when the model was told to "be concise" | Bind 2–3 adjacent simple sentences with connective endings (`-며·-고·-는데·-면서·-자`), adnominal clauses or quotative clauses. Target ~60% simple, 30%+ complex; save simple sentences for emphasis and turns | ❌ |
| **E-5** | S2 | Average clause length between commas grows long — English-style long sentences with stacked subordinate clauses (KatFish: human 4.35 eojeol vs AI 8.56, 1.97×) | Score above 7 eojeol average; split 8+ eojeol clauses at a period. Do not compress them into a Korean adnominal clause — that creates the long left-branching modifier A-18 targets. Weighted when co-occurring with E-4 | ❌ |
| **E-6** | S2 | POS diversity around commas explodes — commas inserted indiscriminately at every kind of boundary (KatFish: human 24.38 vs AI 59.39, 2.44×) | Restrict commas to (a) main-clause boundaries and (b) clear appositives. **Genre guard: essays, news, blogs, QA and reports only** — in poetry and fiction the signal disappears (1.03×) | ❌ |
| **E-7** | S2 *(estimated)* | Addressee honorific levels (해라/하게/하오/해요/합쇼) mixed within one document or dialogue | Fix one grade at the outset and hold it. Render *Will you help me?* as one appropriate level (`좀 도와주시겠어요?` / `도와줄래?`), not both. Don't flatten modality to `~수 있다` — vary with `~을지 모른다·~을 가능성도 있다·~을 수도 있겠다` | ✅ |

**E-4 and E-5 are opposite poles of the same axis** — all-simple-sentences on one end, English-style long sentences on the other. Both are AI signatures. E-1 measures length variance; E-4 measures structural monotony.

**E-7 carries an `estimated` flag (caveat C1)**: the quantitative figures in 김혜영 (2019) were inferred from the KCI English abstract, not the full PDF. Threshold stays `estimated` until the source is obtained. **Genre guard**: dialogue and speech only (fiction dialogue, interview transcripts, quoted speech). Uniformly formal genres such as reports and policy documents are exempt.

## F. Excess modification and redundancy (F-1 ~ F-7)

| ID | Sev | Trigger | Prescription | quick |
|---|---|---|---|---|
| **F-1** | — | Degree-adverb addiction: `매우`, `정말`, `진짜로`, `대단히`, `극히` | Mostly delete; use concrete figures for emphasis. **Exception:** when the source is colloquial and the adverb is part of the writer's voice (`정말 그랬다니까`), preserve it — this applies only to adverbs the AI bolted on | ❌ |
| **F-2** | — | Synonym doubling: `중요하고 핵심적인 역할`, `새롭고 혁신적인 접근`, `지속적이고 꾸준한 노력` | Keep one of the two modifiers | ❌ |
| **F-3** | — | Function+role compounds: `~로서의 역할과 기능`, `~의 의미와 가치` | Keep one | ❌ |
| **F-4** | S2 | Sino-Korean nominalizers `-성/-적/-화` plus literal English `-tion/-ment/-ness/-ity`, 12+ per document | Restore verb and adjective roots: "the implementation of the policy" → `정책 시행` | ✅ |
| **F-5** | S2 | `~적 N` abstraction chains (`전략적 함의`, `실천적 기반`), 3+ | Unfold: `실천적 기반` → `실천의 기반`. Dropping `-적` is fine only for an established two-word compound (`학술 연구`); never leave three or more nouns chained without particles (conflicts with A-13) | ✅ |
| **F-7** | S2 | Convergence on generic policy verbs (`확대·강화·개선·확보·마련·집중·유지·구축·지원`), plus `설계/재설계` with an abstract object and the nouns `구조`, `기준` used the same way | Break down into the concrete action: `지원을 확대해야` → `지원 대상을 넓히거나 예산을 늘려야`; `관계를 설계` → `관계를 맺다`. Literal and technical uses are exempt. Do not multiply `~해야 한다` while doing so | ✅ |

**F-7 evidence.** The nine verbs together: human 9.3 vs AI 31.3 per 10,000 characters (3.4×, all three models). `설계` with an abstract object: human 0 vs AI 18 in 15 texts. Difficult bureaucratic vocabulary (`제고·도모·박차`) shows no gap at all. The tell is convergence on *plain* generic words. F-6 is unassigned.

## G. Hedging (G-1 ~ G-3) — S2

| ID | Trigger | Prescription | quick |
|---|---|---|---|
| **G-1** | The same speculative ending `~로 보인다/~로 판단된다/~라고 여겨진다/~인 듯하다` repeated | **Never assert.** Preserve by default; when the repetition is monotonous vary the form at the same strength (`~인 듯하다`, `~로 해석된다`, `아직 단정하기는 이르다`). Hedge-marker count must be identical before and after | ✅ |
| **G-2** | Double and triple hedges `~할 가능성이 있을 수 있다`, `~로 보여질 수 있다` | Keep exactly one, with the same polarity and certainty. Do not collapse stacks containing a negation, nor any in negotiation or contract correspondence or in medical, legal and policy text | ✅ |
| **G-3** | *(held)* Safe-balance lexicon `양쪽 모두/두 가지 모두/장점도 있지만/신중하게/균형`, 4+ | **Do not rewrite on this pattern alone.** Only in a sentence already being fixed for another reason: take one side, compare concrete cases, or make it conditional. Policy and report writing only | ❌ |

**Why G-1 and G-2 changed.** The old "assert wherever assertion is warranted" left the decision to the rewriter, and reservations the author had made kept turning into claims. In 531 sentence pairs from 38 rewrites of real correspondence, hedges collapsed 4 times and polarity reversed once. In one incident a worry came out reading as a hope, in a draft meant for a business counterparty. In a set of 55 ophthalmology blog posts, 40 had to be rolled back because `~할 수 있다` had been strengthened.

**Why G-3 is on hold.** It was imported from an external report and has no support in Korean prose yet: 1 occurrence in 60 human texts, 4 in 60 AI texts, and no document reached the threshold.

## H. Connective spam (H-1 ~ H-4) — S2

| ID | Trigger | Prescription | quick |
|---|---|---|---|
| **H-1** | Sentence-initial `또한/따라서/즉/나아가/아울러/게다가/더욱이`, 3+ **in one paragraph** | Take out about half in that paragraph. No document-wide removal. Keep restating `즉` and trim other connectives first | ❌ |
| **H-2** | `하지만` and `그러나` in every paragraph | Delete more than half — an obvious contrast needs no connective | ❌ |
| **H-3** | Meta lead-ins `이는 ~/이 점에서/이 관점에서/이 말은`, 3+ **in one paragraph** | **Preserve by default.** In such a paragraph, let some of them go straight to the statement. Three in a whole document is normal | ❌ |
| **H-4** | `즉` in a non-restating slot; 3+ in one paragraph is a review signal | Fix only non-restating `즉` (`그래서` only for a real cause→result, else no connective or merge); in a 3+ paragraph remove only what can go without changing meaning; keep restating `즉` (no per-document cap, v2.9.1) | ✅ |

**H-1 and H-3 rest on one model.** Density per 1000 eojeol — H-1: human 0.43, Fable 0.26, GPT 0.83, Haiku 6.85. H-3: human 0.86, Fable 0.00, GPT 0.00, Haiku 2.02. With tasks matched, AI uses both *less* than humans do.

**H-4 changed from a cap to a usage test.** The former limit of two `즉` per document caught human writing more often: 2.12 per 10,000 characters in human tech posts vs 0.74–1.17 in Claude 5.5 models. Restating `즉` is standard usage in the National Institute of Korean Language's punctuation guide. Do not substitute `말하자면` or `다시 말해`, which are far rarer in human text.

## I. Dummy and bound nouns (I-1 ~ I-7) — S2

| ID | Trigger | Prescription | quick |
|---|---|---|---|
| **I-1** | `~한 것이다/~일 것이다` **3+ consecutive** | Convert some to plain `~다`. **Default is preserve** — see the rejection note | ❌ |
| **I-2** | Dummy-noun emphasis `주목할 점은`, `X은 ~라는 점에 있다` | Direct `X는 ~다` | ✅ |
| **I-3** | `~다는 것이다/~다는 뜻이다` endings | End with `~다`; ≤2 combined. Repeated `~인 셈이다` (2+) belongs here as a weak signal | ✅ |
| **I-4** | **2+ paragraphs that end on an obligation** (`~해야 한다/~할 필요가 있다/요구된다`), not counting the first | **Move only:** shift the obligation sentence to the beginning or middle of its paragraph so that another sentence closes it. If no other sentence can close it, leave it. No merging, deleting, changing modality, nominalizing or absorbing into a subordinate clause. Obligation-marker count must be identical before and after | ✅ |
| **I-5** | `~이/가 필요하다` (`혁신이 필요하다`, `변화가 필요하다`) | Specify who must do what, as subject and verb — **without turning every sentence into `~해야 한다`** (at most one per paragraph). If the noun forms are the skeleton of an enumeration, keep them | ❌ |
| **I-6** | `N 능력` 3+ per document — literal *ability to X / X capability* | Unfold into verbs: `사고 능력은 뛰어나다` → `잘 사고한다`; `워크플로우 수행 능력` → `워크플로우를 얼마나 잘 처리하는지`. Cap at 2 per document | ❌ |
| **I-7** | Judgement with no judge: `~다는 분석이다/평가다/관측이다` | If a source is named nearby, keep it (normal Korean news grammar). If none exists, state it directly. Never invent a source | ✅ |

**I-4 was re-aimed in v2.4.** The signal is strong: obligation density 13.51 vs 1.87 per 1000 eojeol (7.2×). But the old trigger of 5+ per document could not be reached in texts of ordinary column length, and the old prescription (convert to assertions or conditionals) rewrote demands as facts. What actually marks AI text is position: 20% of its paragraphs *end* on an obligation. In the A/B test the old rule handled 0 of 25 targets, and the move-only rule succeeded 3 out of 3 with every obligation marker intact.

**I-5 can backfire.** Unfolding eight noun-form recommendations raised the obligation markers from 3 to 8, which is exactly what I-4 is meant to reduce.

**I-7 is genre-bound.** 0 in human texts vs 5 in 5 AI texts, all from reporting tasks.

**I-1 rejection note.** "Always flatten `것이다` endings" was **rejected**: precise measurement of `~것이다` gives AI 20.4 vs human 43.0 (G²=6.2) — humans use it twice as often. Flatten only at 3+ consecutive occurrences. See [`evidence.md`](evidence.md), including the measurement error we corrected.

## J. Visual decoration (J-1 ~ J-4) — S2~S3

| ID | Trigger | Prescription | quick |
|---|---|---|---|
| **J-1** | A bolded key word in every sentence | In column and report genres remove nearly all body bold | ✅ |
| **J-2** | Scare quotes, 5+ per document | Keep real quotations only; plain text otherwise, or quote a concept once at first mention. With tasks matched, AI uses 2.4× as many quotation marks as humans | ✅ |
| **J-3** | Em-dash asides in every sentence | Break into commas, parentheses or separate sentences — **but preserve dashes that were already in the source** | ✅ |
| **J-4** | Parenthetical elaboration overload (`(이는 ~을 의미한다)`) | Move most into the body or delete | ❌ |

---

## Observation-only signals — detect, never prescribe

At discourse level most AI signals are *absences*. Prescribing them would mean inventing circumstances, people or feelings, so they only inform diagnosis and protect human text.

| Signal | Human | AI | Use |
|---|---|---|---|
| **DS-1** First sentence anchored in time (date, scene, quotation) | 33% | 10% | The only one that can be partly fixed: *move* a dated fact already in the text to the opening. Never invent one |
| **DS-2** Anonymous sources with no circumstances (`한 전문가는`) | 0.2 | 3.67 (task-matched) | Warn the user to check the source |
| **DS-3** A concrete person or case running through the piece | 6/60 | 0/99 | Observe |
| **DS-4** The writer stepping in (`솔직히 말하면`, `내가 보기에`) | 13 in 11 texts | 0/99 | Counts *towards human*. The opposite of English, where "Honestly?" is listed as an AI tell |
| **DS-5** Aphoristic closing sentence | 7% | 28–51% | Surface forms are handled by D-8 to D-10; at most one per document |
| **DS-6** Bursts of mockery or exclamation | 13 | 0 | Counts towards human |

Words found only or mostly in human text also count towards human: `당시`, `힘들다`, the benefactive `~해 주다`, sentence-initial `또,`. Never inject them.

## Avoiding false positives

1. **No single metric is evidence.** An essay written by a human in 2020 got the highest-risk verdict 6 times out of 6 on C-11 alone, because its author habitually uses commas.
2. **Report the possibility of personal style** with every verdict. Where pre-LLM writing by the same author exists, use that as the baseline.
3. **Flawlessness is a signal too.** The *level* of formality says nothing about AI, but perfect consistency does. Small deviations in human text are to be kept, not corrected.
4. **Naturalness is not judged by one reader.** Agreement between raters measured ICC .231–.405. Use at least three blind raters and report the ICC.

## Detector output schema

The detector and the rewriter share this contract:

```json
{
  "meta": {
    "input_length": 1820,
    "detected_count": 37,
    "ai_tell_density": 0.203,
    "severity_weighted_score": 71.5
  },
  "findings": [
    {
      "id": "f001",
      "category": "A-2",
      "category_label": "번역투: ~를 통해 남발",
      "severity": "S1",
      "text_span": "데이터 분석을 통해",
      "start": 142,
      "end": 153,
      "reason": "'통해'가 본문에서 6회 반복되어 경로 서술이 기계적",
      "suggested_fix": "데이터를 분석해서"
    }
  ],
  "category_summary": { "A": 12, "B": 3, "C": 2, "D": 8, "E": 1, "F": 4, "G": 2, "H": 3, "I": 1, "J": 1 }
}
```

- `severity_weighted_score` — weighted sum with S1=5, S2=2, S3=0.5, normalized to 0–100.
- `ai_tell_density` — total characters in detected spans / total characters.

## The post-editese track (metric-only, deliberately unnumbered)

Toral's (2019) three post-editese axes — simplification, normalisation, interference — are run as **metrics without pattern IDs**. The reason is caveat C3: Toral covered en→de, de→en, es→de, en→fr and zh→en; **Korean was not among them.** Extending the conclusion to Korean is a reasonable inference but is quantitatively unverified, so pattern IDs carry only token- and syntax-matchable signals, and the composite axes stay separate.

`references/metrics_v2.py` implements 14 functions across the three axes (all flagged `speculative: true`):

- **Simplification** — `lexical_diversity_ttr`, `lexical_density`, `ending_diversity` (Baker 1993; Toral 2019)
- **Normalisation** — `normalisation_score`, `da_streak_rate` (Baker 1993)
- **Interference** — eight detection signals plus `interference_index` (Toury 1995): `inanimate_subject_rate` (↔A-15, D-5), `by_passive_count` / `double_passive_count` (↔A-8, A-9, A-12), `pronoun_density` (↔A-16), `deul_overuse_rate` (↔A-17, held), `relative_clause_nesting` (↔A-18), `have_make_literal_count` (↔A-7, F-4), `double_particle_count` (↔A-19), `progressive_aspect_rate` (↔E-2, E-7)

The linkage runs both ways: pattern counts over threshold drive the diagnosis and rewrite calls, while metric composites deviating from baseline trigger extra verification in the finalize call.

## Scholarly grounding

Full citations live in `skills/humanize-korean/references/scholarship.md`: the Korean translation-studies lineage (이영옥 2001, 김정우 2007, 김도훈 2009, 김순영 2012, 박옥수 2018, 김혜영 2019), international theory (Baker, Toury, Laviosa, Chesterman, Toral), and six verbatim caveats constraining what may be claimed. Patterns carry `source_anchor` and `see_scholarship` metadata pointing into it.

Our own contrastive measurement — including **which rules it killed** — is in [`evidence.md`](evidence.md).

**Expansion rule:** a sub-pattern is added only when it reproduces 2+ times in real inputs *and* human writers almost never produce it.
