# -*- coding: utf-8 -*-
"""strip_injected_commas — C-11 역주입 결정적 후처리 단위 테스트."""
from __future__ import annotations

import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "scripts"))
from strip_injected_commas import strip_injected  # noqa: E402


class StripInjectedCommasTests(unittest.TestCase):
    def test_new_sentence_comma_stripped(self) -> None:
        before = "기술이 빠르게 바뀐다. 기업은 느리다."
        after = "기술이 빠르게 변화하고, 기업의 대응은 더디다."
        out, rep = strip_injected(before, after)
        self.assertEqual(out, "기술이 빠르게 변화하고 기업의 대응은 더디다.")
        self.assertEqual(rep["commas_removed"], 1)

    def test_original_sentence_untouched(self) -> None:
        # 원문에 그대로 있던 문장 — 필자의 연결어미 쉼표는 불가침.
        keep = "그는 서울에 살지만, 마음은 늘 고향에 있었다."
        before = keep + " 다른 문장이다."
        after = keep + " 다른 문장이다."
        out, rep = strip_injected(before, after)
        self.assertEqual(out, after)
        self.assertEqual(rep["commas_removed"], 0)

    def test_lightly_edited_sentence_keeps_author_commas(self) -> None:
        # #237 — 다른 단어 하나만 고친 문장에서 원문 그대로인 필자의 쉼표를 지우던 버그.
        before = "접촉을 최소화하고, 대규모 검사를 시행해서 확진자를 찾아내며, 접촉자를 격리했다."
        after = "접촉을 최소화하고, 대규모 검사로 확진자를 찾아내며, 접촉자를 격리했다."
        out, rep = strip_injected(before, after)
        self.assertEqual(out, after)
        self.assertEqual(rep["commas_removed"], 0)

    def test_edited_sentence_strips_only_new_comma(self) -> None:
        # 필자 쉼표(살지만,)는 남기고, 윤문이 새로 붙인 쉼표(늘리고,)만 지운다.
        before = "그는 서울에 살지만, 마음은 고향에 있었다. 회사는 인력을 늘리고 예산을 줄였다."
        after = "그는 서울에 살지만, 마음은 늘 고향에 있었다. 회사는 인력을 늘리고, 예산은 줄였다."
        out, rep = strip_injected(before, after)
        self.assertEqual(out, "그는 서울에 살지만, 마음은 늘 고향에 있었다. 회사는 인력을 늘리고 예산은 줄였다.")
        self.assertEqual(rep["commas_removed"], 1)

    def test_author_comma_budget_not_exceeded(self) -> None:
        # 원문에 "늘리고,"가 한 번뿐인데 윤문이 두 번 쓰면 한 번만 남긴다.
        before = "회사는 인력을 늘리고, 예산을 줄였다. 다음 해에도 같았다."
        after = "회사는 인력을 늘리고, 예산은 줄였다. 다음 해에도 인력을 늘리고, 예산을 줄였다."
        out, rep = strip_injected(before, after)
        self.assertEqual(out, "회사는 인력을 늘리고, 예산은 줄였다. 다음 해에도 인력을 늘리고 예산을 줄였다.")
        self.assertEqual(rep["commas_removed"], 1)

    def test_enumeration_in_edited_sentence_kept(self) -> None:
        before = "통근버스가 있고, 주5일 고정 업무이고, 시급도 나쁘지 않아 얼른 지원했다."
        after = "통근버스가 있고, 주5일 고정 업무이고, 시급도 나쁘지 않아서 바로 지원했다."
        out, _ = strip_injected(before, after)
        self.assertEqual(out, after)

    def test_quoted_span_untouched(self) -> None:
        before = "원문이다."
        after = "그는 “밥을 먹고, 갔다”고 말하면서, 웃었다."
        out, rep = strip_injected(before, after)
        # 따옴표 안 "먹고," 보존 · 밖 "말하면서," 제거
        self.assertIn("먹고,", out)
        self.assertNotIn("말하면서,", out)
        self.assertEqual(rep["commas_removed"], 1)

    def test_multi_sentence_quote_untouched(self) -> None:
        # 인용 안에 '. '가 있으면 문장 조각 경계에서 따옴표 짝이 깨진다 —
        # 따옴표 구간은 조각이 아니라 본문 전체에서 계산해야 한다.
        before = "원문이다."
        for q_open, q_close in (('"', '"'), ("“", "”"), ("「", "」")):
            after = f"그가 {q_open}우리는 노력했고, 결과를 냈다. 그러나 부족했다{q_close}고 말하면서, 웃었다."
            with self.subTest(quote=q_open):
                out, rep = strip_injected(before, after)
                self.assertIn("노력했고,", out)
                self.assertNotIn("말하면서,", out)
                self.assertEqual(rep["commas_removed"], 1)

    def test_multiple_endings(self) -> None:
        before = "짧은 원문."
        after = "비용이 낮아지며, 장벽이 사라지는데, 속도는 빨라져서, 모두 놀랐다."
        out, rep = strip_injected(before, after)
        self.assertEqual(rep["commas_removed"], 3)
        self.assertNotIn("며,", out)
        self.assertNotIn("는데,", out)
        self.assertNotIn("져서,", out)

    def test_ja_exclamation_not_stripped(self) -> None:
        # '자,'는 감탄사와 충돌 — 패턴에서 제외돼야 한다.
        before = "원문."
        after = "자, 이제 시작하자."
        out, rep = strip_injected(before, after)
        self.assertEqual(out, after)
        self.assertEqual(rep["commas_removed"], 0)

    def test_all_mode_strips_kept_sentences(self) -> None:
        # --all: 진단이 C-11을 지목한 경로 전용 — 원문 그대로인 문장도 제거.
        keep = "데이터를 정제하고, 모델을 학습시킨다."
        out, rep = strip_injected(keep, keep, all_sentences=True)
        self.assertEqual(out, "데이터를 정제하고 모델을 학습시킨다.")
        self.assertEqual(rep["commas_removed"], 1)

    def test_all_mode_quote_still_protected(self) -> None:
        t = "그는 “먹고, 갔다”고 말하면서, 웃었다."
        out, rep = strip_injected(t, t, all_sentences=True)
        self.assertIn("먹고,", out)
        self.assertNotIn("말하면서,", out)

    def test_summary_block_untouched(self) -> None:
        # #215: 요약 블록은 탐지 근거로 인용한 원문 쉼표를 담는다 — 본문만 고치고 블록은 그대로 둔다.
        before = "기술이 빠르게 바뀐다."
        summary = "<!-- HUMANIZE-SUMMARY\n  C-11 연결어미 뒤 쉼표: 2 → 0   # 되며, / 정의하고,\n-->\n"
        after = "기술이 빠르게 변화하고, 기업은 느리다.\n\n" + summary
        out, rep = strip_injected(before, after)
        self.assertEqual(out, "기술이 빠르게 변화하고 기업은 느리다.\n\n" + summary)
        self.assertEqual(rep["commas_removed"], 1)

    def test_noop_identity(self) -> None:
        before = "그대로다. 바뀐 게 없다."
        out, rep = strip_injected(before, before)
        self.assertEqual(out, before)
        self.assertEqual(rep["commas_removed"], 0)


if __name__ == "__main__":
    unittest.main()
