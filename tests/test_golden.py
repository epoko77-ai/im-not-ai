"""Golden-fixture regression tests for humanize-korean.

Runs under pytest OR `python -m unittest` (same convention as
test_metrics_v2.py). No LLM calls: CI cannot run the pipeline, so this
suite validates the deterministic scorer itself, both directions:

  - identity:   run_checks(input, input) is always empty (no false positives)
  - good side:  a legitimate rewrite (good_output.txt) passes
  - bad side:   a known-bad rewrite (bad_output.txt) triggers at least the
                failure codes declared in expected_failures.json

To gate a real pipeline run, feed the actual rewrite of input.txt through
scripts/checks.py (see tests/golden/README.md).
"""

from __future__ import annotations

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
GOLDEN_DIR = os.path.join(HERE, "golden")
FIXTURES_DIR = os.path.join(GOLDEN_DIR, "fixtures")
sys.path.insert(0, GOLDEN_DIR)
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))  # checks 는 프로덕션 위치(#59)

import checks  # noqa: E402


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def _fixtures() -> list[str]:
    return sorted(
        d for d in os.listdir(FIXTURES_DIR)
        if os.path.isfile(os.path.join(FIXTURES_DIR, d, "input.txt"))
    )


# ===========================================================================
# Fixture round-trips
# ===========================================================================


class GoldenFixtureTests(unittest.TestCase):
    def test_fixtures_exist_and_are_complete(self) -> None:
        names = _fixtures()
        self.assertGreaterEqual(len(names), 2)
        for name in names:
            d = os.path.join(FIXTURES_DIR, name)
            for fn in ("input.txt", "bad_output.txt", "good_output.txt",
                       "expected_failures.json"):
                self.assertTrue(
                    os.path.isfile(os.path.join(d, fn)),
                    f"{name}/{fn} 누락",
                )

    def test_identity_never_fails(self) -> None:
        """무변경 출력은 어떤 픽스처에서도 FAIL이 없어야 한다 (오탐 가드)."""
        for name in _fixtures():
            with self.subTest(fixture=name):
                text = _read(os.path.join(FIXTURES_DIR, name, "input.txt"))
                self.assertEqual(checks.run_checks(text, text), [])

    def test_good_output_passes(self) -> None:
        for name in _fixtures():
            with self.subTest(fixture=name):
                d = os.path.join(FIXTURES_DIR, name)
                failures = checks.run_checks(
                    _read(os.path.join(d, "input.txt")),
                    _read(os.path.join(d, "good_output.txt")),
                )
                self.assertEqual(
                    failures, [],
                    "정상 윤문이 FAIL: " + "; ".join(map(str, failures)),
                )

    def test_bad_output_fails_with_expected_codes(self) -> None:
        for name in _fixtures():
            with self.subTest(fixture=name):
                d = os.path.join(FIXTURES_DIR, name)
                expected = set(json.loads(
                    _read(os.path.join(d, "expected_failures.json"))
                )["bad_must_fail"])
                failures = checks.run_checks(
                    _read(os.path.join(d, "input.txt")),
                    _read(os.path.join(d, "bad_output.txt")),
                )
                got = {x.code for x in failures}
                self.assertTrue(
                    expected <= got,
                    f"기대 실패 코드 미검출: {sorted(expected - got)} "
                    f"(검출된 코드: {sorted(got)})",
                )


# ===========================================================================
# Scorer unit tests — each gate, positive and negative
# ===========================================================================


class RegisterCheckTests(unittest.TestCase):
    def test_hayeot_injection_detected(self) -> None:
        fails = checks.run_checks("팀이 계획을 발표했다.", "팀이 계획을 발표하였다.")
        self.assertIn("hayeot_injection", {x.code for x in fails})

    def test_hayeot_preexisting_is_not_injection(self) -> None:
        """학술 원문의 기존 '하였'은 유지·감소 모두 허용 (증가만 FAIL)."""
        orig = "위원회는 안건을 의결하였다. 결과는 공개하였다."
        kept = "위원회는 안건을 의결하였다. 결과도 공개하였다."
        reduced = "위원회는 안건을 의결했다. 결과도 공개했다."
        self.assertEqual(checks.check_register(orig, kept), [])
        self.assertEqual(checks.check_register(orig, reduced), [])

    def test_hayeot_split_in_pure_hayeot_text_is_not_injection(self) -> None:
        """순수 '하였'체 원문의 등위절 분절은 상향이 아니다.

        "확인하고, 명시하였다" 를 둘로 자르면 앞 문장도 과거 표지가 필요해
        '하였' 이 1 → 2 가 된다. 원문에 '했' 이 없으므로 새 표지가 물려받을
        문체는 '하였' 뿐이다 — register 보존이다. C-11 처방(3절 이상 문장
        분절)이 학술 원고에서 매번 이 오탐을 냈다(38,621자 논문 실측 +16건).
        """
        orig = "대법원은 처리자의 결합 수단을 확인하고, 그 판단 기준을 명시하였다."
        split = "대법원은 처리자의 결합 수단을 확인하였다. 그 판단 기준도 명시하였다."
        self.assertEqual(checks.check_register(orig, split), [])

    def test_hayeot_tense_change_in_pure_hayeot_text_is_injection(self) -> None:
        """순수 '하였'체라도 문장이 늘지 않았는데 '하였' 이 늘면 시제 변경이다.

        분절 허용이 이 경우까지 열면 현재형 → 과거형 변경이 모든 게이트를
        통과한다(P0~P5 전부 OK 실측). 분절은 문장 수를 늘리고 시제 변경은
        늘리지 않는다 — 허용량을 새로 생긴 문장 수로 묶는 이유.
        """
        orig = "위원회는 안건을 의결하였다. 결과를 공개한다."
        out = "위원회는 안건을 의결하였다. 결과를 공개하였다."
        codes = {x.code for x in checks.check_register(orig, out)}
        self.assertIn("hayeot_injection", codes)

    def test_hayeot_split_at_hayeot_connective_does_not_fund_tense_change(self) -> None:
        """이미 '하였'을 단 연결어미("실시하였고,")를 자른 분절은 새 표지를 요구하지 않는다.

        회귀 방지: 허용량을 늘어난 문장 수로만 셌더니, 이 분절이 만든 몫이
        "제시한다" → "제시하였다" 시제 변경에 쓰여 FAIL이어야 할 출력이 통과했다.
        """
        orig = "본 연구는 설문을 실시하였고, 결과를 분석하였다. 마지막으로 향후 과제를 제시한다."
        out = "본 연구는 설문을 실시하였다. 결과를 분석하였다. 마지막으로 향후 과제를 제시하였다."
        codes = {x.code for x in checks.check_register(orig, out)}
        self.assertIn("hayeot_injection", codes)

    def test_hayeot_split_at_hayeot_connective_alone_passes(self) -> None:
        """같은 분절만 하고 시제를 바꾸지 않으면 '하였' 이 늘지 않으므로 통과한다."""
        orig = "본 연구는 설문을 실시하였고, 결과를 분석하였다. 마지막으로 향후 과제를 제시한다."
        out = "본 연구는 설문을 실시하였다. 결과를 분석하였다. 마지막으로 향후 과제를 제시한다."
        self.assertEqual(checks.check_register(orig, out), [])

    def test_hayeot_split_in_haess_text_is_injection(self) -> None:
        """'했'체 원문에서 분절이 '하였' 을 쓰면 격식 혼입이다 — 계속 잡는다.

        '했' 개수가 줄지 않으므로 '했↓ 그리고 하였↑' 짝 판정으로는 놓치는
        경우다. 문체 조건부 판정이 짝 판정보다 엄격한 지점.
        """
        orig = "대법원은 결합 수단을 확인하고 판단 기준을 명시했다."
        split = "대법원은 결합 수단을 확인하였다. 판단 기준을 명시했다."
        codes = {x.code for x in checks.check_register(orig, split)}
        self.assertIn("hayeot_injection", codes)

    def test_hayeot_into_tenseless_text_is_injection(self) -> None:
        """과거 표지가 아예 없던 원문에 '하였' 이 생기면 물려받을 문체가 없다."""
        orig = "위원회는 안건을 의결한다."
        out = "위원회는 안건을 의결하였다."
        codes = {x.code for x in checks.check_register(orig, out)}
        self.assertIn("hayeot_injection", codes)

    def test_hayeot_mixed_register_stays_strict(self) -> None:
        """'했'·'하였' 혼용 원문은 기존대로 증가 자체를 FAIL 로 본다.

        혼용 글에서는 분절이 어느 문체를 물려받아야 하는지 원문만으로 정할 수
        없다. 보수적으로 경고(→ finalize 승급)를 유지한다. 완화하려면 이
        테스트를 의도적으로 바꿔야 한다.
        """
        orig = "위원회는 안건을 검토했다. 결과는 확인하고 공개하였다."
        out = "위원회는 안건을 검토했다. 결과는 확인하였다. 이후 공개하였다."
        codes = {x.code for x in checks.check_register(orig, out)}
        self.assertIn("hayeot_injection", codes)

    def test_cliche_injection_detected(self) -> None:
        fails = checks.run_checks(
            "매출이 크게 늘었다.", "매출이 늘어 기록적인 성과를 거두었다."
        )
        self.assertIn("cliche_injection", {x.code for x in fails})

    def test_cliche_preexisting_is_not_injection(self) -> None:
        orig = "이 제품은 주목받았다."
        out = "이 제품은 주목받았다. 판매도 늘었다."
        self.assertEqual(
            [x for x in checks.check_register(orig, out)
             if x.code == "cliche_injection"],
            [],
        )

    def test_colloquial_erased_detected(self) -> None:
        orig = "좋았는데요. 싸거든요. 편해요. 추천해요."
        out = "좋았다. 저렴하다. 편리하다. 추천할 만하다."
        fails = checks.check_register(orig, out)
        self.assertIn("colloquial_erased", {x.code for x in fails})

    def test_colloquial_gate_skipped_for_formal_original(self) -> None:
        """원문에 구어 종결이 적으면(< 3회) 게이트 자체를 건너뛴다."""
        orig = "보고서를 제출했다. 결과는 다음과 같아요."
        out = "보고서를 제출했다. 결과는 다음과 같다."
        self.assertEqual(checks.check_register(orig, out), [])

    def test_partial_retention_passes(self) -> None:
        """문장 병합 등으로 일부 줄어도 절반 이상 남으면 통과."""
        orig = "좋아요. 싸요. 편해요. 빨라요."
        out = "좋아요. 싸고 편해요. 빨라요."
        self.assertEqual(checks.check_register(orig, out), [])


class StructureCheckTests(unittest.TestCase):
    def test_heading_lost_vs_absorbed(self) -> None:
        orig = "Ⅱ. 연구 방법\n\n설문을 실시했다.\n\n(1) 표본 설계\n\n표본은 500명이다."
        out_absorbed = "연구 방법으로 설문을 실시했다. 표본 설계에서 표본은 500명이다."
        codes = {x.code for x in checks.check_headings(orig, out_absorbed)}
        self.assertIn("heading_absorbed", codes)
        out_lost = "설문을 실시했다. 표본은 500명이다."
        codes = {x.code for x in checks.check_headings(orig, out_lost)}
        self.assertIn("heading_lost", codes)

    def test_heading_kept_passes(self) -> None:
        orig = "## 배경\n\n본문이다."
        out = "## 배경\n\n본문을 다듬었다."
        self.assertEqual(checks.check_headings(orig, out), [])

    def test_heading_emoji_removed_passes(self) -> None:
        # #216: C-5 처방대로 제목 앞 이모지만 지운 윤문은 제목을 잃은 것이 아니다.
        orig = "# 🚀 숏폼 콘텐츠, 왜 지금 주목해야 하는가?\n\n본문이다."
        out = "# 숏폼 콘텐츠, 왜 지금 주목해야 하는가?\n\n본문을 다듬었다."
        self.assertEqual(checks.check_headings(orig, out), [])

    def test_heading_cliche_tail_removed_passes(self) -> None:
        # #216 재현 1: 제목 끝 장르 상투구('~에 대한 고찰')만 덜어 낸 윤문은 통과.
        orig = "# 영상 편집 워크플로우 최적화에 대한 고찰\n\n본문이다."
        out = "# 영상 편집 워크플로우 최적화\n\n본문을 다듬었다."
        self.assertEqual(checks.check_headings(orig, out), [])

    def test_heading_cliche_rule_keeps_level_and_content(self) -> None:
        # 수준이 바뀌거나 내용 낱말이 빠지면 여전히 FAIL — 상투구 꼬리만 면제한다.
        orig = "## 영상 편집 워크플로우 최적화에 대한 고찰\n\n본문이다."
        self.assertIn("heading_lost", {x.code for x in checks.check_headings(orig, "### 영상 편집 워크플로우 최적화\n\n본문이다.")})
        self.assertIn("heading_lost", {x.code for x in checks.check_headings(orig, "## 영상 편집 최적화\n\n본문이다.")})
        orig2 = "## 2024년 매출 분석\n\n본문이다."
        self.assertIn("heading_lost", {x.code for x in checks.check_headings(orig2, "## 2024년 매출\n\n본문이다.")})

    def test_heading_decoration_does_not_hide_lost_words(self) -> None:
        # 장식만 빼고 비교한다 — 제목에서 수치·낱말이 빠지면 여전히 FAIL 이다.
        orig = "## ✅ 2024년 매출 분석\n\n본문이다."
        out = "## 매출 분석\n\n본문이다."
        codes = {x.code for x in checks.check_headings(orig, out)}
        self.assertIn("heading_lost", codes)

    def test_numbered_prose_sentence_is_not_a_heading(self) -> None:
        orig = "1. 표본은 전국에서 모집했다.\n2. 응답률은 62%였다."
        self.assertEqual(checks.extract_headings(orig), [])

    def test_paren_heading_not_counted_as_footnote_marker(self) -> None:
        self.assertEqual(checks.extract_inline_markers("(3) 결과 분석"), [])

    def test_year_paren_not_counted_as_footnote_marker(self) -> None:
        self.assertEqual(checks.extract_inline_markers("보고서(2024)에 따르면"), [])

    # --- 괄호 안 소수는 각주 표시가 아니다 (#177) ---------------------------
    # 「0.2)」의 「2)」를 각주 표시로 읽어 footnote_anchor 오탐이 났다.
    # 문장 끝 마침표 뒤 표시(「…다.1)」)는 계속 각주 표시로 잡아야 한다.

    def test_decimal_in_paren_not_counted_as_footnote_marker(self) -> None:
        for text in ("| 5fps 최대 (겹침 0.2) |",
                     "카메라 (4.9MP)",
                     "오차 범위 (±1.25)",
                     "성장률 (전년 대비 12.345)"):
            with self.subTest(text=text):
                self.assertEqual(checks.extract_inline_markers(text), [])

    def test_marker_after_sentence_period_still_counted(self) -> None:
        text = "매출이 증가했다.1) 비용은 3.5% 줄었다.2)"
        self.assertEqual([n for n, _ in checks.extract_inline_markers(text)],
                         ["1", "2"])

    # --- 괄호 속 날짜·링크 주소 끝 숫자는 각주 표시가 아니다 (#239) ---------
    # 출처 목록 「기관 (2026-01-16).」의 「16)」, 링크 주소가 숫자로 끝나는
    # 「[법령](https://…/제95조의2)」의 「2)」를 각주 표시로 읽어, 각주 없는
    # 글에서도 footnote_anchor 가 FAIL 했다.

    def test_date_in_paren_not_counted_as_footnote_marker(self) -> None:
        for text in ("통계청 (2026-01-16).",
                     "기관 발표 (2026/01/16)",
                     "기간 (1-12)"):
            with self.subTest(text=text):
                self.assertEqual(checks.extract_inline_markers(text), [])

    def test_link_target_digit_not_counted_as_footnote_marker(self) -> None:
        for text in ("[법령](https://www.law.go.kr/법령/X법/제95조의2)",
                     "[문서](docs/part2)",
                     "원문 (https://example.com/post/12)"):
            with self.subTest(text=text):
                self.assertEqual(checks.extract_inline_markers(text), [])

    def test_marker_after_link_still_counted(self) -> None:
        text = "자료는 [통계](https://kosis.kr/a2)에서 받았다.1)"
        self.assertEqual([n for n, _ in checks.extract_inline_markers(text)],
                         ["1"])

    def test_dated_sources_without_footnotes_pass(self) -> None:
        # 각주 없는 글. 출처 두 줄의 날 「23)」이 같고 윤문이 순서를 바꾸면
        # main 에서는 「인접 수치 앵커 '11' → '07'」 FAIL 이 났다.
        orig = ("매출은 11% 늘었다.\n\n"
                "출처: 통계청 (2026-11-23). 국세청 (2026-07-23).\n"
                "[법령](https://www.law.go.kr/법령/X법/제95조의2)\n")
        out = ("매출이 11% 늘었다.\n\n"
               "출처: 국세청 (2026-07-23). 통계청 (2026-11-23).\n"
               "[법령](https://www.law.go.kr/법령/X법/제95조의2)\n")
        self.assertEqual(checks.check_footnotes(orig, out), [])

    def test_footnote_count_decrease_detected(self) -> None:
        orig = "성장률은 3.1%였다.1) 물가는 2.4% 올랐다.2)"
        out = "성장률은 3.1%였다.1) 물가는 2.4% 올랐다."
        codes = {x.code for x in checks.check_footnotes(orig, out)}
        self.assertIn("footnote_count", codes)
        self.assertIn("footnote_numbers", codes)

    def test_footnote_moved_to_other_sentence_detected(self) -> None:
        orig = "성장률은 3.1%였다.1) 물가는 2.4% 올랐다."
        out = "성장률은 3.1%였다. 물가는 2.4% 올랐다.1)"
        codes = {x.code for x in checks.check_footnotes(orig, out)}
        self.assertIn("footnote_anchor", codes)

    # --- 같은 번호 표시가 여러 번 나오는 글 --------------------------------
    # 위치 검사는 같은 번호의 k번째 표시끼리 비교한다. 윤문본의 첫 표시와만
    # 비교하면 원문을 그대로 넣어도 footnote_anchor 가 났다.

    def test_repeated_marker_identity_passes(self) -> None:
        text = "목록은 「1)」 꼴이다. 2024년 매출은 10억 원이다.1)\n"
        self.assertEqual(checks.run_checks(text, text), [])

    def test_repeated_marker_rewrite_in_place_passes(self) -> None:
        orig = "목록은 「1)」 꼴이다. 2024년 매출은 10억 원이다.1) 이익은 2억 원이다."
        out = "목록은 「1)」 꼴이다. 2024년 매출이 10억 원이었다.1) 이익은 2억 원이다."
        self.assertEqual(checks.check_footnotes(orig, out), [])

    def test_repeated_marker_moved_still_fails(self) -> None:
        orig = "목록은 「1)」 꼴이다. 2024년 매출은 10억 원이다.1) 이익은 2억 원이다."
        out = "목록은 「1)」 꼴이다. 2024년 매출은 10억 원이다. 이익은 2억 원이다.1)"
        codes = {x.code for x in checks.check_footnotes(orig, out)}
        self.assertIn("footnote_anchor", codes)

    def test_footnote_definition_alteration_detected(self) -> None:
        orig = "본문이다.1)\n1) 김철수, 「연구」, 2024, 10쪽."
        out = "본문이다.1)\n1) 김철수, 「연구」, 2023, 10쪽."
        codes = {x.code for x in checks.check_footnotes(orig, out)}
        self.assertIn("footnote_def", codes)

    def test_footnotes_kept_passes(self) -> None:
        orig = "성장률은 3.1%였다.1)\n1) 한국은행, 2024."
        out = "성장률은 3.1%를 기록했다.1)\n1) 한국은행, 2024."
        self.assertEqual(checks.check_footnotes(orig, out), [])

    # --- 「1) 2) 3)」 번호 목록은 각주 정의가 아니다 -------------------------
    # 본문에 같은 번호의 각주 표지가 없는 「N) 」 줄은 목록 항목이다.
    # 목록 안 쉼표 하나를 지운 정상 윤문이 footnote_def 로 FAIL 나던 오탐.

    def test_numbered_list_edit_is_not_footnote_def(self) -> None:
        orig = ("이런 걸 해 봅니다\n1) 작은 vault 만들기\n2) 규칙 쓰기\n"
                "3) 내 자료 기준으로 질문하고, 답의 근거를 직접 확인하기\n")
        out = ("이런 걸 해 봅니다\n1) 작은 vault 만들기\n2) 규칙 쓰기\n"
               "3) 내 자료 기준으로 질문하고 답의 근거를 직접 확인하기\n")
        self.assertEqual(checks.run_checks(orig, out), [])

    def test_list_and_real_footnotes_list_edit_passes(self) -> None:
        """목록과 진짜 각주가 같은 번호를 써도 목록 쪽 수정은 통과."""
        orig = ("성장률은 3.1%였다.1) 물가는 2.4% 올랐다.2)\n"
                "할 일은 이렇다.\n1) 자료 모으기\n2) 표 만들기\n3) 검토하고, 보내기\n\n"
                "1) 한국은행, 2024.\n2) 통계청, 2024.\n")
        out = orig.replace("검토하고, 보내기", "검토하고 보내기")
        self.assertEqual(checks.check_footnotes(orig, out), [])

    def test_list_and_real_footnotes_def_edit_still_fails(self) -> None:
        orig = ("성장률은 3.1%였다.1) 물가는 2.4% 올랐다.2)\n"
                "할 일은 이렇다.\n1) 자료 모으기\n2) 표 만들기\n3) 검토하고, 보내기\n\n"
                "1) 한국은행, 2024.\n2) 통계청, 2024.\n")
        out = orig.replace("2) 통계청, 2024.", "2) 통계청, 2023.")
        codes = {x.code for x in checks.check_footnotes(orig, out)}
        self.assertIn("footnote_def", codes)

    def test_marked_footnote_def_dropped_still_fails(self) -> None:
        orig = "본문이다.1) 다음 문장이다.2)\n1) 김철수, 2024.\n2) 이영희, 2023."
        out = "본문이다.1) 다음 문장이다.2)\n1) 김철수, 2024."
        codes = {x.code for x in checks.check_footnotes(orig, out)}
        self.assertIn("footnote_def", codes)

    def test_superscript_marker_def_edit_still_fails(self) -> None:
        """³⁾ 꼴 표지에 딸린 「3) 」 정의는 계속 보호한다."""
        orig = "본문이다.³⁾\n3) 김철수, 「연구」, 2024, 10쪽."
        out = "본문이다.³⁾\n3) 김철수, 「연구」, 2023, 10쪽."
        codes = {x.code for x in checks.check_footnotes(orig, out)}
        self.assertIn("footnote_def", codes)

    def test_unit_superscript_is_not_footnote_marker(self) -> None:
        """「30m²」의 ² 는 단위라 목록 2) 를 각주 정의로 만들지 않는다."""
        orig = "넓이는 30m²다.\n1) 바닥 재기\n2) 벽 재고, 적기\n"
        out = "넓이는 30m²다.\n1) 바닥 재기\n2) 벽 재고 적기\n"
        self.assertEqual(checks.check_footnotes(orig, out), [])

    def test_bracket_marker_def_edit_still_fails(self) -> None:
        """[3] 꼴 표지에 딸린 「3) 」 정의는 계속 보호한다."""
        orig = "본문이다[3].\n3) 김철수, 「연구」, 2024, 10쪽."
        out = "본문이다[3].\n3) 김철수, 「연구」, 2023, 10쪽."
        codes = {x.code for x in checks.check_footnotes(orig, out)}
        self.assertIn("footnote_def", codes)

    def test_quote_altered_detected(self) -> None:
        orig = '그는 "결과를 신중히 해석해야 한다"고 말했다.'
        out = '그는 "결과를 조심스럽게 해석해야 한다"고 말했다.'
        codes = {x.code for x in checks.check_quotes(orig, out)}
        self.assertIn("quote_altered", codes)

    def test_quote_kept_passes(self) -> None:
        orig = '그는 "결과를 신중히 해석해야 한다"고 말했다.'
        out = '"결과를 신중히 해석해야 한다"는 것이 그의 말이다.'
        self.assertEqual(checks.check_quotes(orig, out), [])

    def test_rhetorical_self_question_editable(self) -> None:
        """필자의 수사적 자문 인용(발화 표지 없음)은 윤문 대상이다 (v2.6.2 정책).

        저자 정답지가 자문 인용 안("무엇을 쥐고 → 가지고")을 직접 고쳤다 —
        이 구분이 없으면 어떤 실행자도 정답 수준에 도달할 수 없다.
        """
        orig = '물어야 할 질문은 "AI가 일자리를 없애는가"다.'
        out = '물어야 할 질문은 "AI가 생애 첫 일자리를 없애는가"다.'
        self.assertEqual(checks.check_quotes(orig, out), [])

    def test_attributed_quote_still_inviolable(self) -> None:
        """발화 표지가 붙은 인용은 여전히 불변 — 자문 정책이 발화 보호를 약화하면 안 된다."""
        orig = '보고서에 따르면 "성장세가 꺾일 수 있다"고 한다.'
        out = '보고서에 따르면 "성장세가 둔화할 수 있다"고 한다.'
        codes = {x.code for x in checks.check_quotes(orig, out)}
        self.assertIn("quote_altered", codes)

    def test_neighbor_speech_verb_does_not_protect(self) -> None:
        """이웃 문장의 발화 동사가 자문 인용을 오보호하면 안 된다 (창은 문장 경계에서 절단)."""
        orig = '질문은 "무엇을 가질 것인가"다. 김 교수는 "판단이 이르다"고 말했다.'
        out = '질문은 "무엇을 지킬 것인가"다. 김 교수는 "판단이 이르다"고 말했다.'
        self.assertEqual(checks.check_quotes(orig, out), [])

    def test_attribution_after_curly_and_corner_quotes(self) -> None:
        """닫는 따옴표가 ”·」여도 귀속 구문("…"라고 보고하였다)은 보호된다.

        구 정규식의 문자 클래스 [""\\"]는 세 글자 모두 ASCII 0x22라, 둥근 따옴표·홑낫표
        뒤에서는 구조 신호가 한 번도 매칭되지 않았다.
        """
        cases = [
            ("연구진은 “이 현상은 구조적 요인에서 비롯된다”라고 보고하였다.",
             "연구진은 “이 현상은 구조적 원인에서 비롯된다”라고 보고하였다."),
            ("법은 「학교폭력은 학생을 대상으로 발생한 상해·폭행이다」라고 정의한다.",
             "법은 「학교폭력은 학생에게 발생한 상해·폭행이다」라고 정의한다."),
        ]
        for orig, out in cases:
            with self.subTest(orig=orig):
                codes = {x.code for x in checks.check_quotes(orig, out)}
                self.assertIn("quote_altered", codes)

    def test_bare_hada_attribution_protected(self) -> None:
        """'"…"고 했다', '"…"라고 한다'처럼 용언이 맨 '하다' 활용이어도 귀속 구문이다."""
        cases = [
            ('그는 "다음 주까지 모든 자료를 제출하겠다"고 했다.',
             '그는 "다음 주까지 자료를 모두 제출하겠다"고 했다.'),
            ('관계자는 "예산 집행률이 목표에 크게 못 미친다"라고 한다.',
             '관계자는 "예산 집행률이 목표에 한참 못 미친다"라고 한다.'),
        ]
        for orig, out in cases:
            with self.subTest(orig=orig):
                codes = {x.code for x in checks.check_quotes(orig, out)}
                self.assertIn("quote_altered", codes)


class NumberCheckTests(unittest.TestCase):
    """수치 주입/삭제 방향성 게이트 — check_numbers."""

    def test_number_injected_detected(self) -> None:
        orig = "매출이 크게 늘었다."
        out = "매출이 14개월 만에 75배 늘었다."
        codes = {x.code for x in checks.check_numbers(orig, out)}
        self.assertIn("number_injected", codes)

    def test_numbers_preserved_passes(self) -> None:
        orig = "성장률은 3.1%였다. 비용은 0.00001달러다. 14개월 걸렸다."
        out = "성장률은 3.1%를 기록했다. 14개월이 걸렸고 비용은 0.00001달러다."
        self.assertEqual(checks.check_numbers(orig, out), [])

    def test_number_dropped_is_not_a_gate(self) -> None:
        """수치 소실은 문장 병합의 정상 부산물일 수 있다 — run_checks에는
        안 나오고 dropped_numbers(advisory)로만 잡힌다."""
        orig = "성장률은 3.1%였다. 물가는 2.4% 올랐다."
        out = "성장률은 3.1%였다."
        self.assertEqual(checks.check_numbers(orig, out), [])
        self.assertEqual(checks.run_checks(orig, out), [])
        self.assertEqual(checks.dropped_numbers(orig, out), ["2.4"])

    def test_dropped_numbers_empty_when_preserved(self) -> None:
        orig = "성장률은 3.1%였다."
        out = "성장률은 3.1%를 기록했다."
        self.assertEqual(checks.dropped_numbers(orig, out), [])

    def test_korean_unit_man_equivalence(self) -> None:
        """"1만" == "10,000" — 수사 단위 표기 변경은 주입/소실이 아니다."""
        orig = "이용자는 1만 명이다."
        out = "이용자는 10,000 명이다."
        self.assertEqual(checks.check_numbers(orig, out), [])
        self.assertEqual(checks.dropped_numbers(orig, out), [])
        # 반대 방향도 대칭
        self.assertEqual(checks.check_numbers(out, orig), [])
        self.assertEqual(checks.dropped_numbers(out, orig), [])

    def test_korean_unit_eok_equivalence(self) -> None:
        """"1억" == "100,000,000" 동등."""
        orig = "예산은 1억 원이다."
        out = "예산은 100,000,000 원이다."
        self.assertEqual(checks.check_numbers(orig, out), [])
        self.assertEqual(checks.dropped_numbers(orig, out), [])

    def test_korean_unit_only_when_attached(self) -> None:
        """단위는 숫자 직후에 바로 붙은 경우만 환산 — "5 만"은 환산 안 함."""
        vals = checks._number_values("5 만 명")
        self.assertIn("5", vals)
        self.assertNotIn("50000", vals)

    def test_comma_thousands_normalized(self) -> None:
        """"10,000" ↔ "10000" 표기 변경은 수치 변조가 아니다."""
        orig = "예산은 10,000억 원이다."
        out = "예산은 10000억 원이다."
        self.assertEqual(checks.check_numbers(orig, out), [])

    def test_repetition_change_not_flagged(self) -> None:
        """값 set 비교 — 같은 값의 등장 횟수 변화(헤딩 재번호 등)는 무시."""
        orig = "1. 서론\n1) 각주가 아니라 목록.\n결과는 1건이다."
        out = "결과는 1건이다."
        codes = {x.code for x in checks.check_numbers(orig, out)}
        self.assertNotIn("number_injected", codes)
        self.assertNotIn("number_dropped", codes)

    def test_run_checks_includes_numbers(self) -> None:
        fails = checks.run_checks("보고서다.", "보고서는 2024년에 나왔다.")
        self.assertIn("number_injected", {x.code for x in fails})


class EdgeCaseTests(unittest.TestCase):
    def test_plain_text_no_failures(self) -> None:
        orig = "오늘은 날씨가 맑다. 산책을 다녀왔다."
        out = "오늘 날씨가 맑아 산책을 다녀왔다."
        self.assertEqual(checks.run_checks(orig, out), [])

    def test_empty_output_fails(self) -> None:
        fails = checks.run_checks("본문이다.", "   ")
        self.assertEqual([x.code for x in fails], ["empty_output"])

    def test_empty_original_is_safe(self) -> None:
        self.assertEqual(checks.run_checks("", "출력."), [])


if __name__ == "__main__":
    unittest.main()
