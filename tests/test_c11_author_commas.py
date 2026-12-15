# -*- coding: utf-8 -*-
"""#237 — C-11이 필자의 연결어미 쉼표를 지우지 않게 하는 shim 신호 테스트."""
from __future__ import annotations

import os
import sys
import unittest

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_HERE, "..", "scripts"))
import prepare_monolith_input as P  # noqa: E402


class C11DensityTests(unittest.TestCase):
    def test_density_counts_connective_commas(self) -> None:
        text = "통근버스가 있고, 주5일 고정 업무이고, 시급도 나쁘지 않아 지원했다. " * 4
        d = P.c11_comma_density(text)
        self.assertEqual(d["count"], 8)
        self.assertEqual(d["chars"], len(text))
        self.assertAlmostEqual(d["per_1k"], round(8 / len(text) * 1000, 2))

    def test_density_ignores_plain_commas(self) -> None:
        d = P.c11_comma_density("서울, 부산, 대구에서 행사가 열렸다.")
        self.assertEqual(d["count"], 0)

    def test_block_shows_density_and_threshold(self) -> None:
        obj = {"metrics": {}, "z_scores": {}, "evidence": {}, "genre": "essay",
               "c11_comma": {"count": 3, "chars": 900, "per_1k": 3.33}}
        block = P._render_block(obj)
        self.assertIn("c11_comma_per_1k: 3.3", block)
        self.assertIn("4.0 이상일 때만 C-11 발동", block)
        self.assertNotIn("C-11(연결어미 뒤 쉼표) 우선 손질", block)


class MarkerTests(unittest.TestCase):
    def test_comma_segment_length_has_no_marker(self) -> None:
        # 사람 55% vs Claude 0~5%로 켜지던 마커 — #170 해결 전까지 뗀다.
        self.assertEqual(P._z_marker(3.0, "comma_segment_length"), "")

    def test_other_comma_metrics_keep_marker(self) -> None:
        self.assertIn("★", P._z_marker(2.0, "ending_comma_rate"))

    def test_human_dominant_v2_counts_marked_observe_only(self) -> None:
        obj = {"v2_metrics": {"pronoun_density": 0.01, "double_particle_count": 1,
                              "relative_clause_nesting": 2, "by_passive_count": 1}}
        lines = "\n".join(P._render_v2_counts(obj))
        for key in ("pronoun_density", "double_particle_count", "relative_clause_nesting"):
            line = next(l for l in lines.splitlines() if l.startswith(f"- {key}"))
            self.assertIn("관측", line, key)
        by = next(l for l in lines.splitlines() if l.startswith("- by_passive_count"))
        self.assertNotIn("관측", by)


if __name__ == "__main__":
    unittest.main()
