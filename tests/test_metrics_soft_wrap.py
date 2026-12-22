"""하드랩 문서의 문장 지표: 줄 폭만 바꾼 같은 글은 같은 값을 내야 한다."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "humanize-korean" / "references"))
import metrics  # noqa: E402
import metrics_v2  # noqa: E402

ONE_LINE = (
    "지난주에 동네 도서관을 다시 찾았는데, 열람실 한쪽에 새로 생긴 서가가 눈에 들어와서 한참을 그 앞에 서 있었다. "
    "사서에게 물어보니 주민들이 기증한 책만 따로 모아 둔 곳이라고, 매달 첫 주에 목록을 새로 바꾼다고 알려 주었다. "
    "집으로 돌아오는 길에는 책장 맨 아래에 오래 꽂아 두기만 한 소설 몇 권을 떠올렸다."
)


def wrap(text: str, cols: int) -> str:
    lines, cur = [], ""
    for word in text.split():
        if cur and metrics._cols(cur) + 1 + metrics._cols(word) > cols:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return "\n".join(lines + [cur])


class SoftWrapTests(unittest.TestCase):
    def test_wrapping_does_not_change_metrics(self) -> None:
        for cols in (64, 72, 80, 100):
            wrapped = wrap(ONE_LINE, cols)
            with self.subTest(cols=cols):
                self.assertIn("\n", wrapped)
                self.assertEqual(len(metrics._metric_sentences(wrapped)), 3)
                self.assertEqual(metrics.compute_all(wrapped, genre="essay"), metrics.compute_all(ONE_LINE, genre="essay"))
                self.assertEqual(
                    metrics_v2.compute_all_v2(wrapped, genre="essay")["v2_metrics"],
                    metrics_v2.compute_all_v2(ONE_LINE, genre="essay")["v2_metrics"],
                )

    def test_real_line_breaks_are_kept(self) -> None:
        body = "본문은 제목 바로 아래 줄에서 시작하고 한 줄이 화면 폭을 넘길 만큼 길게 이어지는 문장이다."
        long_item = "- 목록 항목은 마침표 없이 끝나는 일이 많아서 폭이 길어도 다음 항목과 이어 붙이면 안 되는 줄"
        cases = {
            "짧은 제목": "도서관의 새 서가\n" + body,
            "마크다운 제목": "## 주민이 기증한 책만 모아 둔 동네 도서관의 새 서가를 둘러보고 돌아온 날의 짧은 기록\n" + body,
            "목록": long_item + "\n" + long_item,
            "구두점 없는 종결형": "어제는 비가 하루 종일 내려서 창가에 앉아 밀린 편지를 한 통씩 천천히 읽었다\n" + body,
            "짧은 시행": "바람이 분다\n강물이 흐른다",
            "코드 블록": "```\n" + "가나다라 " * 14 + "\n" + "마바사아 " * 14 + "\n```",
        }
        for name, text in cases.items():
            with self.subTest(name=name):
                self.assertEqual(metrics._join_soft_wraps(text), text)

    def test_wrapped_list_item_is_one_sentence(self) -> None:
        item = "- 목록 항목 하나가 줄 폭을 넘겨서 다음 줄로 이어지는 경우에는 들여쓰기가\n  있더라도 같은 문장으로 센다."
        self.assertEqual(len(metrics._metric_sentences(item)), 1)

    def test_splitter_used_for_alignment_is_unchanged(self) -> None:
        wrapped = wrap(ONE_LINE, 72)
        self.assertTrue(all(s in wrapped for s in metrics._split_sentences(wrapped)))


if __name__ == "__main__":
    unittest.main()
