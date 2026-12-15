"""Tests for humanize-ko v2.0 metrics module.

Runs under pytest OR `python -m unittest`. Imports both the v1.6 metrics
(for regression checks) and the v2.0 metrics_v2 from this workspace.

Spec:
- Existing 13 v1.6 cases: re-run verbatim. Regression budget = 0.
- New v2.0 cases: each new metric has >= 2 cases (positive + negative).
  Total new tests >= 20.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(HERE, ".."))

# Deployed module location — metrics.py and metrics_v2.py ship together here.
REFERENCES_DIR = os.path.join(
    PROJECT_ROOT, "skills", "humanize-korean", "references"
)
sys.path.insert(0, REFERENCES_DIR)

import metrics  # noqa: E402  (v1.6)
import metrics_v2  # noqa: E402  (v2.0 superset)

# Bundled baselines shipped next to the modules — fresh-clone safe
# (_workspace/ is gitignored, so never depend on it in tests).
BASELINE_PATH = os.path.join(REFERENCES_DIR, "baseline.json")
BASELINE_V2_PATH = os.path.join(REFERENCES_DIR, "baseline_v2.json")


# ===========================================================================
# REGRESSION — v1.6 13 cases re-asserted on metrics_v2 re-exports
# ===========================================================================


class V16RegressionTests(unittest.TestCase):
    """v1.6 13 pytest cases — must all pass against metrics_v2 re-exports."""

    def test_empty_string_is_safe(self) -> None:
        self.assertEqual(metrics_v2.comma_inclusion_rate(""), 0.0)
        self.assertEqual(metrics_v2.comma_usage_rate(""), 0.0)
        self.assertEqual(metrics_v2.ending_comma_rate(""), 0.0)
        self.assertEqual(metrics_v2.comma_segment_length(""), 0.0)
        self.assertEqual(metrics_v2.conclusion_pivot_count(""), 0)
        self.assertEqual(metrics_v2.safe_balance_count(""), 0)
        self.assertEqual(metrics_v2.hanja_nominalizer_density(""), 0.0)
        self.assertEqual(metrics_v2.lexical_diversity(""), 0.0)

    def test_single_sentence(self) -> None:
        text = "오늘은 비가 온다."
        self.assertEqual(metrics_v2.comma_inclusion_rate(text), 0.0)
        self.assertEqual(metrics_v2.comma_usage_rate(text), 0.0)
        self.assertGreater(metrics_v2.lexical_diversity(text), 0.0)

    def test_ending_comma_pattern_detection(self) -> None:
        text = (
            "그는 일어나고, 세수했고, 옷을 입었으며, "
            "밥을 먹지만, 곧 잠들었다."
        )
        self.assertGreater(metrics_v2.ending_comma_rate(text), 0.5)

    def test_ending_no_comma(self) -> None:
        text = "그는 일어나고 세수했고 옷을 입었다."
        self.assertEqual(metrics_v2.ending_comma_rate(text), 0.0)

    def test_conclusion_pivot_lexicon(self) -> None:
        text = (
            "결론적으로 우리는 이겼다. 따라서 다음에도 이긴다. "
            "이를 통해 자신감을 얻었다."
        )
        self.assertEqual(metrics_v2.conclusion_pivot_count(text), 3)

    def test_safe_balance_lexicon(self) -> None:
        text = "양쪽 모두 일리가 있다. 장점도 있지만 단점도 있다. 신중하게 결정해야 한다."
        self.assertEqual(metrics_v2.safe_balance_count(text), 3)

    def test_hanja_suffix_counted(self) -> None:
        text = "기술적 측면에서 안정성과 효율성, 그리고 자동화는 중요하다."
        self.assertGreater(metrics_v2.hanja_nominalizer_density(text), 0.0)

    def test_hanja_zero_density(self) -> None:
        text = "오늘 비가 온다 우산이 필요하다 빨리 가자"
        self.assertEqual(metrics_v2.hanja_nominalizer_density(text), 0.0)

    def test_baseline_null_genre_falls_back(self) -> None:
        text = "오늘은 좋은 날이다."
        result = metrics.compute_all(text, genre="news", baseline_path=BASELINE_PATH)
        self.assertIn("warning", result)
        self.assertIn("news", result["warning"])

    def test_baseline_essay_no_warning(self) -> None:
        text = "오늘은 좋은 날이다."
        result = metrics.compute_all(text, genre="essay", baseline_path=BASELINE_PATH)
        self.assertNotIn("warning", result)

    def test_ai_style_text_is_high_risk(self) -> None:
        text = (
            "현대 사회에서 기술적 혁신은 중요하다. "
            "AI는 빠르게 발전하고, 산업은 변화하며, 사람들은 적응해야 한다. "
            "결론적으로, 우리는 양쪽 모두를 고려해야 한다. "
            "따라서, 자동화와 안정성, 효율성, 그리고 지속가능성을 신중하게 검토해야 한다. "
            "이를 통해 사회적 균형과 기술적 진보를 함께 달성할 수 있다. "
            "그러므로 두 가지 모두 신중하게 다루어야 한다."
        )
        result = metrics.compute_all(text, genre="essay", baseline_path=BASELINE_PATH)
        self.assertEqual(result["risk_band"], "high")
        self.assertGreaterEqual(result["metrics"]["conclusion_pivot_count"], 2)
        self.assertGreaterEqual(result["metrics"]["safe_balance_count"], 2)

    def test_human_style_text_is_low_risk(self) -> None:
        text = (
            "오늘 비가 왔다. 우산을 폈다. 길이 미끄럽다. "
            "버스에 탔다. 사람들이 많다. 빨리 가고 싶다."
        )
        result = metrics.compute_all(text, genre="essay", baseline_path=BASELINE_PATH)
        self.assertEqual(result["risk_band"], "low")

    def test_cli_writes_json_and_prints_band(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            in_path = os.path.join(td, "input.txt")
            out_path = os.path.join(td, "out.json")
            with open(in_path, "w", encoding="utf-8") as f:
                f.write("오늘 비가 왔다. 우산을 폈다.")
            rc = metrics._main(
                [
                    "--input", in_path,
                    "--genre", "essay",
                    "--output", out_path,
                    "--baseline", BASELINE_PATH,
                ]
            )
            self.assertEqual(rc, 0)
            with open(out_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(data["version"], "v1.6")
            self.assertIn(data["risk_band"], ("low", "medium", "high"))


# ===========================================================================
# v2.0 NEW METRIC TESTS (>= 20)
# ===========================================================================


class V20SimplificationTests(unittest.TestCase):
    """Group A: simplification axis."""

    def test_lexical_diversity_ttr_diverse(self) -> None:
        text = "산은 푸르다. 바다는 깊다. 하늘은 맑다. 별은 빛난다."
        self.assertGreater(metrics_v2.lexical_diversity_ttr(text), 0.7)

    def test_lexical_diversity_ttr_repetitive(self) -> None:
        text = "이것은 책이다. 이것은 책이다. 이것은 책이다. 이것은 책이다."
        self.assertLess(metrics_v2.lexical_diversity_ttr(text), 0.5)

    def test_lexical_density_high_with_content(self) -> None:
        text = "혁신성과 효율성, 안정성이 중요하다. 자동화는 필요하다."
        # tokens include 혁신성과 효율성 안정성이 중요하다 자동화는 필요하다 — many content
        self.assertGreater(metrics_v2.lexical_density(text), 0.3)

    def test_lexical_density_low_function_heavy(self) -> None:
        text = "그리고 그러나 또는 즉 예를 그러므로 따라서"
        self.assertLess(metrics_v2.lexical_density(text), 0.1)

    def test_ending_diversity_high(self) -> None:
        text = "비가 온다. 옷이 젖었어. 우산을 펼까? 빨리 가자!"
        self.assertGreaterEqual(metrics_v2.ending_diversity(text), 0.5)

    def test_ending_diversity_low(self) -> None:
        text = "결정한다. 분석한다. 평가한다. 검토한다. 판단한다."
        # all "한다" → ending key = '한다' for all → diversity = 1/5
        self.assertLess(metrics_v2.ending_diversity(text), 0.5)


class V20NormalisationTests(unittest.TestCase):
    """Group B: normalisation axis."""

    def test_normalisation_score_high(self) -> None:
        text = (
            "이것은 사실이다. 결과가 도출된다. 분석을 시행한다. "
            "성능이 향상된다. 효과가 기대된다."
        )
        # all sentences end with -이다 / -된다 / -한다
        self.assertGreaterEqual(metrics_v2.normalisation_score(text), 0.8)

    def test_normalisation_score_low(self) -> None:
        text = (
            "비가 와요. 우산 챙겼어? 길이 미끄러워요. 조심하세요. 늦지 마!"
        )
        # informal endings — none of -한다/-된다/-이다
        self.assertEqual(metrics_v2.normalisation_score(text), 0.0)

    def test_da_streak_rate_long_run(self) -> None:
        text = (
            "혁신은 중요하다. 변화는 빠르다. 시장은 성장한다. 기업은 적응한다. "
            "사회는 발전한다. 미래는 밝다."
        )
        # 6 consecutive '-다' sentences = 1 streak run
        self.assertGreaterEqual(metrics_v2.da_streak_rate(text), 1)

    def test_da_streak_rate_no_streak(self) -> None:
        text = "비가 와. 우산 챙겼어? 늦었네."
        self.assertEqual(metrics_v2.da_streak_rate(text), 0)


class V20InterferenceTests(unittest.TestCase):
    """Group C: T1~T8 detection signals."""

    # T1
    def test_inanimate_subject_rate_high(self) -> None:
        text = (
            "연구는 중요한 사실을 보여준다. "
            "데이터는 새로운 추세를 시사한다. "
            "분석은 흥미로운 결과를 드러낸다."
        )
        self.assertGreater(metrics_v2.inanimate_subject_rate(text), 0.5)

    def test_inanimate_subject_rate_low(self) -> None:
        text = "철수가 학교에 갔다. 영희가 책을 읽었다. 우리가 함께 놀았다."
        self.assertEqual(metrics_v2.inanimate_subject_rate(text), 0.0)

    # T2a
    def test_by_passive_high(self) -> None:
        text = (
            "이 문제는 위원회에 의해 처리되었다. "
            "결정은 정부에 의해 내려진다. "
            "보고서는 연구진에 의해 작성되었다."
        )
        self.assertGreaterEqual(metrics_v2.by_passive_count(text), 2)

    def test_by_passive_zero(self) -> None:
        text = "위원회가 이 문제를 처리했다. 정부가 결정을 내렸다."
        self.assertEqual(metrics_v2.by_passive_count(text), 0)

    def test_by_passive_combined_endings(self) -> None:
        # #131 — NFC 결합형 어미(된다·된·될·됨)와 어절 경계 너머의 피동도 잡는다.
        text = (
            "현장 데이터는 담당자에 의해 수기로 기록되고 있다. "
            "분석 결과가 실무진에 의해 활용될 수 있도록 한다. "
            "구성원들에 의해 받아들여지지 않는다면 정착은 어렵다. "
            "AI에 의해 생성된 문서. "
            "위원회에 의해 결정되었다. "
            "시스템에 의해 처리된다."
        )
        self.assertEqual(metrics_v2.by_passive_count(text), 6)

    def test_by_passive_conjugation_variants(self) -> None:
        text = (
            "규정에 의해 명시됩니다. "
            "절차는 위원회에 의해 정해진다. "
            "비용은 회사에 의해 부담됨. "
            "결과는 패널에 의해 평가될 예정이다."
        )
        self.assertEqual(metrics_v2.by_passive_count(text), 4)

    def test_by_passive_bare_uie_hae_still_zero(self) -> None:
        # 수동 동사 없는 단순 「에 의해」는 여전히 세지 않는다.
        text = "그의 말에 의해 분위기가 바뀌었다. 규정에 의해 정했다."
        self.assertEqual(metrics_v2.by_passive_count(text), 0)

    def test_by_passive_adverb_and_noun_not_counted(self) -> None:
        """어간만 열어 두면 부사·명사를 피동으로 센다 — 어미·경계 조건 회귀 방지.

        2026-09-22 실측. `되레`·`되도록`은 부사, `받침`은 명사인데 어간 `되`·`받`
        만으로 매칭돼 전부 1로 계산됐다. 어간에는 어미를 필수로 요구해 막는다.
        """
        for text in (
            "정부에 의해 되레 손해를 봤다",
            "규정에 의해 받침을 고쳤다",
            "그에 의해 되도록 빨리 처리했다",
        ):
            with self.subTest(text=text):
                self.assertEqual(metrics_v2.by_passive_count(text), 0, text)

    def test_by_passive_noun_final_syllables_not_counted(self) -> None:
        """명사 끝음절 `진·질·져`를 피동으로 세지 않는다.

        합성 관형·명사형에 어절 경계를 요구하지 않으면 '본진·추진·촉진·재질·지진'
        이 전부 걸린다. 특히 `_workspace` 의 지표 헤더 문구
        `by_passive_count (~에 의해 피동, 본진 A-9)` 가 계측을 오염시켰다.
        """
        for text in (
            "정부에 의해 추진 중인 사업",
            "시장에 의해 촉진 효과가 났다",
            "규정에 의해 본진 배치를 바꿨다",
            "위원회에 의해 재질 검사를 했다",
            "경찰에 의해 지진 대응이 늦었다",
            "by_passive_count (~에 의해 피동, 본진 A-9): 0",
        ):
            with self.subTest(text=text):
                self.assertEqual(metrics_v2.by_passive_count(text), 0, text)

    def test_by_passive_lexical_jida_verbs_not_counted(self) -> None:
        """어휘적 -지다 동사를 피동으로 세지 않는다 (2026-09-24 독립검증).

        맨몸 `진다|졌다` 를 합성 종결형에 넣으면 피동이 아닌 기본 동사가 걸린다 —
        가지다·던지다·무너지다·빠지다는 `-어지다` 파생이 아니다.
        """
        for text in (
            "계약에 의해 갑은 권리를 가진다",
            "그에 의해 질문을 던진다",
            "상대 전략에 의해 졌다",
            "폭우에 의해 건물이 무너진다",
            "그에 의해 함정에 빠진다",
        ):
            with self.subTest(text=text):
                self.assertEqual(metrics_v2.by_passive_count(text), 0, text)

    def test_by_passive_danghae_legal_term_not_counted(self) -> None:
        """법률 상용어 當該("당해 기관"·"당해 연도")를 피동으로 세지 않는다.

        `당해` 는 `당하+어` 축약과 표면형이 같다. 법률·정책 텍스트가 이 도구의
        주요 대상이므로 한자어 쪽을 우선한다.
        """
        for text in (
            "본 법에 의해 당해 기관은 보고 의무를 진다",
            "이 법에 의해 당해 연도 예산을 편성한다",
        ):
            with self.subTest(text=text):
                self.assertEqual(metrics_v2.by_passive_count(text), 0, text)

    def test_by_passive_endings_and_boundaries_are_wide_enough(self) -> None:
        """어미·경계 집합이 좁아 진짜 피동을 놓치지 않는지 (회귀 방지).

        어미 `기|까|던|자` 와 경계 `( ) 「」 ; :` 가 빠져 있어 아래가 전부
        미탐이었다(구 정규식은 잡던 것).
        """
        for text in (
            "조합에 의해 지정되기 전",
            "위원회에 의해 결정될까",
            "규정에 의해 부담됨으로써",
            "위원회에 의해 결정되던 사안",
            "위원회에 의해 결정되자 반발이 나왔다",
            "법에 의해 결정된(제3조) 사항",
            "법에 의해 「결정된」 사항",
            "법에 의해 결정된; 그 뒤",
            "기계에 의해 만들어진다",
            "제도에 의해 뒷받침된다",
        ):
            with self.subTest(text=text):
                self.assertGreaterEqual(
                    metrics_v2.by_passive_count(text), 1, text
                )

    def test_by_passive_keeps_real_passives_across_words(self) -> None:
        """오탐을 막으면서 어절이 끼는 진짜 피동은 계속 잡는다."""
        for text in (
            "시장에 의해 자원이 배분된다",
            "비용은 회사에 의해 부담됨",
            "규정에 의해 명시됩니다",
            "구성원들에 의해 받아들여지지 않는다면",
            "그 사실은 언론에 의해 잊혀진 지 오래다",
        ):
            with self.subTest(text=text):
                self.assertGreaterEqual(metrics_v2.by_passive_count(text), 1, text)

    def test_by_passive_fourth_eojeol(self) -> None:
        """#175 — 피동 동사가 「에 의해」 뒤 네 번째 어절에 와도 잡는다."""
        for text in (
            "AI에 의해 진단의 정확도가 크게 향상되었다.",
            "의료 분야에서도 AI에 의해 진단의 정확도가 크게 향상되어지고 있다",
        ):
            with self.subTest(text=text):
                self.assertEqual(metrics_v2.by_passive_count(text), 1, text)

    def test_by_passive_window_stays_inside_clause(self) -> None:
        """#175 — 창을 넓힌 대신 절(쉼표·문장부호·줄바꿈)을 넘지 않는다.

        넘게 두면 「에 의해」와 무관한 다음 절·문장·목록 항목의 피동을 센다.
        """
        for text in (
            "규정에 의해 정했다. 결과는 통보된다.",
            "규정에 의해 처리했고, 결과는 통보되었다.",
            "규정에 의해 정했다.\" 결과는 통보된다.",
            "- 규정에 의해 정함\n- 결과가 통보됨",
        ):
            with self.subTest(text=text):
                self.assertEqual(metrics_v2.by_passive_count(text), 0, text)

    def test_by_passive_window_upper_bound(self) -> None:
        """#175 — 중간 어절은 3개까지다. 문장부호 없이 이어진 다음 절의 피동은 세지 않는다."""
        text = "그의 말에 의해 분위기가 바뀌었고 결국 회의는 연기되었다."
        self.assertEqual(metrics_v2.by_passive_count(text), 0, text)

    # T2b
    def test_double_passive_detected(self) -> None:
        text = "이 문제는 분석되어진다. 그 사실은 잊혀진 지 오래다."
        self.assertGreaterEqual(metrics_v2.double_passive_count(text), 2)

    def test_double_passive_zero(self) -> None:
        text = "이 문제는 분석된다. 그 사실은 잊혀지지 않았다고 보지만, 잊혔다."
        # we deliberately avoid double-passive surface forms
        text = "이 문제는 분석된다. 그 사실은 잊혔다."
        self.assertEqual(metrics_v2.double_passive_count(text), 0)

    def test_double_passive_conjugations(self) -> None:
        """#175 — 종결·관형형 말고 연결·미래 관형 활용형도 센다."""
        for text in (
            "정확도가 향상되어지고 있다.",
            "정확도가 향상되어지며 늘었다.",
            "정확도가 향상되어질 것이다.",
            "그렇게 보여지고 있다.",
            "그 이름은 잊혀질 것이다.",
        ):
            with self.subTest(text=text):
                self.assertEqual(metrics_v2.double_passive_count(text), 1, text)

    def test_double_passive_counts_each_occurrence_once(self) -> None:
        """#175 — 겹치는 표층형(되어진다⊃되어진, 보여진다⊃여진다)을 한 번만 센다."""
        for text in (
            "정확도가 향상되어진다.",
            "그렇게 보여진다.",
            "그 사실은 잊혀진다.",
            "책상 위에 놓여진 책.",
            "제안이 받아들여진다.",
        ):
            with self.subTest(text=text):
                self.assertEqual(metrics_v2.double_passive_count(text), 1, text)

    def test_double_passive_ignores_yeoji_noun(self) -> None:
        """#175 — 명사 「여지(餘地)」는 이중 피동이 아니다."""
        for text in ("개선의 여지가 있다.", "개선의 여지는 남아 있다.", "재론의 여지도 없다."):
            with self.subTest(text=text):
                self.assertEqual(metrics_v2.double_passive_count(text), 0, text)

    # T3
    def test_pronoun_density_high(self) -> None:
        text = "메리는 그녀가 그녀를 그리워해서 그녀의 어머니에게 전화했다."
        self.assertGreater(metrics_v2.pronoun_density(text), 0.10)

    def test_pronoun_density_low(self) -> None:
        text = "메리는 어머니가 그리워서 전화를 걸었다."
        self.assertLess(metrics_v2.pronoun_density(text), 0.05)

    # T4
    def test_deul_overuse_abstract(self) -> None:
        text = "데이터들과 정보들과 결과들이 아이디어들을 보여준다."
        # 4 hits over a small token total — should clear 0.3
        self.assertGreater(metrics_v2.deul_overuse_rate(text), 0.3)

    def test_deul_overuse_zero(self) -> None:
        text = "데이터와 정보, 그리고 여러 결과가 새로운 생각을 보여준다."
        self.assertEqual(metrics_v2.deul_overuse_rate(text), 0.0)

    # T5
    def test_relative_clause_nesting_deep(self) -> None:
        text = (
            "그는 사고를 일으킨 화학물질을 생산한 회사에서 한때 일했던 한 남자를 만났다."
        )
        # adnominal endings: 일으킨 / 생산한 / 일했던 / 한 → >= 3
        self.assertGreaterEqual(metrics_v2.relative_clause_nesting(text), 1)

    def test_relative_clause_nesting_shallow(self) -> None:
        text = "그는 한 남자를 만났다. 그 남자는 회사원이었다."
        self.assertEqual(metrics_v2.relative_clause_nesting(text), 0)

    # T6
    def test_have_make_literal_high(self) -> None:
        text = (
            "그녀는 좋은 목소리를 가지고 있다. "
            "우리는 어제 회의를 가졌다. "
            "위원회는 결정을 내렸다."
        )
        self.assertGreaterEqual(metrics_v2.have_make_literal_count(text), 2)

    def test_have_make_literal_zero(self) -> None:
        text = "그녀는 목소리가 곱다. 우리는 어제 모였다."
        self.assertEqual(metrics_v2.have_make_literal_count(text), 0)

    # T7
    def test_double_particle_count_three(self) -> None:
        text = (
            "주점의 2층에서의 모임이 있었다. "
            "긴장으로부터의 해방이 필요하다. "
            "설문지에의 응답률이 낮았다."
        )
        self.assertGreaterEqual(metrics_v2.double_particle_count(text), 3)

    def test_double_particle_count_excludes_simple_eui(self) -> None:
        # Only bare ~의 — must be ZERO under caveat #5.
        text = "한국의 미래는 밝다. 우리의 시간은 짧다. 그의 의견은 다르다."
        self.assertEqual(metrics_v2.double_particle_count(text), 0)

    # T8b
    def test_progressive_aspect_high(self) -> None:
        text = (
            "나는 책을 읽고 있다. 그는 일을 하고 있다. 우리는 놀고 있었다."
        )
        self.assertGreater(metrics_v2.progressive_aspect_rate(text), 0.5)

    def test_progressive_aspect_zero(self) -> None:
        text = "나는 책을 읽는다. 그는 일을 한다. 우리는 놀았다."
        self.assertEqual(metrics_v2.progressive_aspect_rate(text), 0.0)

    # interference index composite
    def test_interference_index_components(self) -> None:
        text = "데이터들이 결과들을 보여준다. 그녀는 그녀의 책을 가지고 있다."
        idx = metrics_v2.interference_index(text)
        self.assertIn("components", idx)
        self.assertIn("weighted_total", idx)
        self.assertGreaterEqual(idx["weighted_total"], 0.0)


class V20IntegrationTests(unittest.TestCase):
    """compute_all_v2 end-to-end + baseline placeholder behavior."""

    def test_compute_all_v2_returns_v2_keys(self) -> None:
        text = "오늘은 비가 온다. 길이 미끄럽다."
        result = metrics_v2.compute_all_v2(
            text, genre="essay",
            baseline_path=BASELINE_PATH,
            baseline_v2_path=BASELINE_V2_PATH,
        )
        self.assertEqual(result["version"], "v2.0")
        self.assertIn("v2_metrics", result)
        self.assertIn("v2_interference_index", result)
        self.assertIn("v2_z_scores", result)
        # v1.6 keys preserved
        self.assertIn("metrics", result)
        self.assertIn("risk_band", result)

    def test_compute_all_v2_baseline_placeholder_warning(self) -> None:
        text = "오늘은 비가 온다. 길이 미끄럽다."
        result = metrics_v2.compute_all_v2(
            text, genre="essay",
            baseline_path=BASELINE_PATH,
            baseline_v2_path=BASELINE_V2_PATH,
        )
        # All v2 baseline cells are placeholders by design.
        self.assertGreater(len(result["v2_baseline_warnings"]), 0)


class BaselineV2WiringTests(unittest.TestCase):
    """Regression guard — the v2.0.0 bug class where the default path pointed
    at a non-shipped file (baseline_v2_diff.json) and silently loaded {}."""

    def test_default_baseline_v2_path_exists(self) -> None:
        path = metrics_v2._default_baseline_v2_path()
        self.assertTrue(os.path.exists(path), f"bundled baseline_v2 missing: {path}")
        self.assertEqual(os.path.basename(path), "baseline_v2.json")

    def test_default_baseline_v2_loads_nonempty(self) -> None:
        bv2 = metrics_v2._load_baseline_v2(None)
        self.assertTrue(bv2, "default baseline_v2 loaded empty — wiring broken")
        self.assertIn("genres", bv2)

    def test_compute_all_v2_default_paths_produce_z_scores(self) -> None:
        # No explicit baseline paths — must still resolve bundled files and
        # produce z-scores (placeholder-flagged, but not silently absent).
        text = "오늘은 비가 온다. 길이 미끄럽다."
        result = metrics_v2.compute_all_v2(text, genre="essay")
        non_null = [k for k, v in result["v2_z_scores"].items() if v is not None]
        self.assertGreater(len(non_null), 0)
        self.assertGreater(len(result["v2_baseline_warnings"]), 0)


class ChangeRateTests(unittest.TestCase):
    """change_rate() — 철칙 #4 게이트 SSOT."""

    def test_identical_is_zero(self) -> None:
        text = "오늘은 비가 온다. 길이 미끄럽다."
        self.assertEqual(metrics_v2.change_rate(text, text), 0.0)

    def test_both_empty_is_zero(self) -> None:
        self.assertEqual(metrics_v2.change_rate("", ""), 0.0)

    def test_full_replacement_is_near_one(self) -> None:
        self.assertGreater(
            metrics_v2.change_rate("가나다라마바사", "ABCDEFG"), 0.9
        )

    def test_small_edit_is_small(self) -> None:
        before = "오늘은 비가 온다. 길이 미끄럽다. 우산을 챙겨야 한다."
        after = "오늘은 비가 온다. 길이 미끄럽다. 우산을 챙겨야 했다."
        rate = metrics_v2.change_rate(before, after)
        self.assertGreater(rate, 0.0)
        self.assertLess(rate, 0.10)

    def test_range_bounds(self) -> None:
        rate = metrics_v2.change_rate("문장 하나.", "완전히 다른 문장 둘.")
        self.assertGreaterEqual(rate, 0.0)
        self.assertLessEqual(rate, 1.0)

    def test_gate_constants(self) -> None:
        self.assertEqual(metrics_v2.CHANGE_RATE_WARN, 0.30)
        self.assertEqual(metrics_v2.CHANGE_RATE_ABORT, 0.50)
        self.assertLess(
            metrics_v2.CHANGE_RATE_WARN, metrics_v2.CHANGE_RATE_ABORT
        )

    def test_ignore_markup_discounts_heading_removal(self) -> None:
        # Deleting headings/fences inflates the plain rate; ignore_markup
        # must report a strictly lower rate for the same body text.
        before = (
            "## 서론\n\n오늘은 비가 온다. 길이 미끄럽다.\n\n"
            "---\n\n## 본론\n\n우산을 챙겨야 한다. 버스가 늦게 온다.\n"
        )
        after = (
            "오늘은 비가 온다. 길이 미끄럽다.\n\n"
            "우산을 챙겨야 한다. 버스가 늦게 온다.\n"
        )
        plain = metrics_v2.change_rate(before, after)
        markup_aware = metrics_v2.change_rate(before, after, ignore_markup=True)
        self.assertLess(markup_aware, plain)
        self.assertLess(markup_aware, 0.10)


class AntithesisCountTests(unittest.TestCase):
    """C-8 대구 카운터 — 전멸 게이트 전용 (절대치 판정 금지)."""

    def test_counts_all_surface_forms(self) -> None:
        text = (
            "이것은 기술이 아니라 태도의 문제다. "
            "성공이기 이전에 생존이었다. "
            "제도가 되기 이전에 관행이었다. "
            "확신이기보다 희망에 가깝다."
        )
        self.assertEqual(metrics_v2.antithesis_count(text), 4)

    def test_ga_anira_variant(self) -> None:
        self.assertEqual(
            metrics_v2.antithesis_count("문제는 속도가 아니라 방향이다."), 1
        )

    def test_whitespace_tolerated(self) -> None:
        self.assertEqual(
            metrics_v2.antithesis_count("돈이  아니라 시간이다."), 1
        )

    def test_zero_on_plain_text(self) -> None:
        self.assertEqual(
            metrics_v2.antithesis_count("오늘은 비가 온다. 길이 미끄럽다."), 0
        )

    def test_empty_input(self) -> None:
        self.assertEqual(metrics_v2.antithesis_count(""), 0)
        self.assertEqual(metrics_v2.antithesis_count("   \n  "), 0)

    def test_exposed_in_compute_all_v2(self) -> None:
        result = metrics_v2.compute_all_v2(
            "속도가 아니라 방향이다. 기술이 아니라 태도다.",
            baseline_path=BASELINE_PATH,
            baseline_v2_path=BASELINE_V2_PATH,
        )
        self.assertEqual(result["v2_metrics"]["antithesis_count"], 2)


class DeclarativeHeadingCountTests(unittest.TestCase):
    """C-13 단언형 문장 헤딩. 소제목 줄만 세고 질문형과 명사형은 세지 않는다."""

    def test_counts_declarative_subheadings(self) -> None:
        text = (
            "# 글쓰기 교육\n\n"
            "## 글쓰기는 생각하는 훈련이다\n본문.\n\n"
            "## 2.1 원두 선택이 맛의 절반이다\n본문.\n\n"
            "### **처음이라면 이렇게 시작하세요**\n본문.\n"
        )
        self.assertEqual(metrics_v2.declarative_heading_count(text), 3)

    def test_any_predicate_ending_in_da_counted(self) -> None:
        # 끝 글자 목록에 없던 어간(하·선·긴·기)도 여러 어절 제목이면 센다
        text = (
            "## 검증하는 읽기 능력이 필요하다\n"
            "## 실천은 계산을 넘어선다\n"
            "## 환경이 의지를 이긴다\n"
            "## 웨이퍼 제조: 실리콘 위에 회로를 새기다\n"
            "## 나이는 숫자에 불과하다\n"
        )
        self.assertEqual(metrics_v2.declarative_heading_count(text), 5)

    def test_noun_headings_not_counted(self) -> None:
        text = "## 개요\n## 도입 효과\n## 바다\n## 캐나다\n## 결론 및 제언\n## 준비물 챙기기\n## 북태평양 바다\n"
        self.assertEqual(metrics_v2.declarative_heading_count(text), 0)

    def test_question_headings_not_counted(self) -> None:
        text = "## 불법행위법이란 무엇인가?\n## 왜 공급망이 중요할까\n## 합격률이 왜 낮은 건가요?\n"
        self.assertEqual(metrics_v2.declarative_heading_count(text), 0)

    def test_document_title_and_body_not_counted(self) -> None:
        text = "# 원가계산이 완료되었습니다\n\n본문에서 원가계산이 완료되었다.\n"
        self.assertEqual(metrics_v2.declarative_heading_count(text), 0)

    def test_exposed_in_compute_all_v2(self) -> None:
        result = metrics_v2.compute_all_v2(
            "## 교육의 방향이 달라져야 한다\n본문이다.\n",
            baseline_path=BASELINE_PATH,
            baseline_v2_path=BASELINE_V2_PATH,
        )
        self.assertEqual(result["v2_metrics"]["declarative_heading_count"], 1)


if __name__ == "__main__":
    unittest.main()


class ShortTextChangeRateThresholdTests(unittest.TestCase):
    """짧은 글 변경률 예외(2026-12-09): 세 문장짜리 글은 표현 몇 개만 고쳐도 30/50%를 넘는다."""

    def test_long_text_keeps_defaults(self) -> None:
        self.assertEqual(metrics_v2.change_rate_thresholds("가" * 500), (metrics_v2.CHANGE_RATE_WARN, metrics_v2.CHANGE_RATE_ABORT))

    def test_short_text_raises_thresholds(self) -> None:
        self.assertEqual(metrics_v2.change_rate_thresholds("공식 문서가 좋은 다음 걸음입니다."), (metrics_v2.SHORT_WARN, metrics_v2.SHORT_ABORT))

    def test_mid_length_interpolates(self) -> None:
        w, a = metrics_v2.change_rate_thresholds("가" * 275)
        self.assertTrue(metrics_v2.CHANGE_RATE_WARN < w < metrics_v2.SHORT_WARN)
        self.assertTrue(metrics_v2.CHANGE_RATE_ABORT < a < metrics_v2.SHORT_ABORT)
