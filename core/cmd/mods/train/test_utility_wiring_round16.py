"""第十六陣（W16〜W19）の補助機能の op の試験。

確かめること:
(a) 七つの op が正常系で部品と同じ結果を返す（退避計画は summary を含む）、
(b) 不正な入力（項目の欠け・型の誤り・範囲外）は trainer.InputError（ValueError の派生）になる、
(c) 七つの名前が許可リスト（LEARN_OPS）と登録（OPS）の両方にある。

実行: cd core/cmd/mods/train && python3 -m unittest test_utility_wiring_round16 -q
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assist_ops9  # noqa: E402
import serve_main  # noqa: E402
import trainer  # noqa: E402

# 第十六陣の op の名前（許可リストと登録の両方に入ること）
NAMES = (
    "utility_evacuation_plan",
    "utility_rule_table_check",
    "utility_bad_text",
    "utility_length_histogram",
    "utility_checkpoint_keep",
    "utility_proofread_priority",
    "utility_image_size",
)

# 退避計画の世代の例（step が小さいほど古い）
GENS = [
    {"name": "g1", "step": 1, "bytes": 1000},
    {"name": "g2", "step": 2, "bytes": 2000},
    {"name": "g3", "step": 3, "bytes": 1024},
]

# 規則表の正しい一行
GOOD_ROW = {"rule_kind": "語", "target": "猫", "content": "cat"}


# RoundSixteenOpTest
# {"責務":"七つの op の正常系・不正入力・許可リストと登録の一致を検査する","処理":"各テストが要求を組み、戻り値または例外を確かめる","副作用":"なし","補足":"一時フォルダも使わない"}
class RoundSixteenOpTest(unittest.TestCase):

    # 退避計画: 古い順に移す対象と合計、そして summary の一行を返すことを確かめる。
    def test_evacuation_plan_returns_items_total_and_summary(self):
        result = assist_ops9.utility_evacuation_plan_wrap_op(
            {"generations": GENS, "free_bytes": 0, "need_bytes": 2500}
        )
        self.assertEqual(
            result,
            {
                "items": [{"name": "g1", "bytes": 1000}, {"name": "g2", "bytes": 2000}],
                "total_bytes": 3000,
                "summary": "退避対象は 2 件、合計 3000 バイトです。",
            },
        )

    # 退避計画: 既に足りる時は対象が空で、summary は 0 件の一行になることを確かめる。
    def test_evacuation_plan_empty_when_enough(self):
        result = assist_ops9.utility_evacuation_plan_wrap_op(
            {"generations": GENS, "free_bytes": 5000, "need_bytes": 100}
        )
        self.assertEqual(result["items"], [])
        self.assertEqual(result["summary"], "退避対象は 0 件、合計 0 バイトです。")

    # 規則表: 揃った行は ok、空の内容は行番号つきの問題として返ることを確かめる。
    def test_rule_table_check(self):
        ok = assist_ops9.utility_rule_table_check_op({"rows": [GOOD_ROW]})
        self.assertEqual(ok, {"ok": True, "problems": []})
        bad = assist_ops9.utility_rule_table_check_op(
            {"rows": [GOOD_ROW, {"rule_kind": "語", "target": "", "content": "dog"}]}
        )
        self.assertFalse(bad["ok"])
        self.assertEqual(bad["problems"], ["2行目: 対象が空です"])

    # 不正な文字: 制御文字と置換文字を含む行だけを、行番号つきで返すことを確かめる。
    def test_bad_text(self):
        result = assist_ops9.utility_bad_text_op({"lines": ["正常な行\tです", "壊れ\x01た行", "文字化け\ufffd"]})
        self.assertFalse(result["ok"])
        self.assertEqual([p["line"] for p in result["problems"]], [2, 3])
        clean = assist_ops9.utility_bad_text_op({"lines": ["一行目", "二行目"]})
        self.assertEqual(clean, {"ok": True, "problems": []})

    # 文字数の分布: 区間の下限ごとの件数を昇順の行にすることを確かめる。
    def test_length_histogram(self):
        result = assist_ops9.utility_length_histogram_op({"texts": ["ab", "abcd", "abc"], "bin_size": 2})
        self.assertEqual(
            result,
            {"bins": [{"from": 2, "count": 2}, {"from": 4, "count": 1}]},
        )
        self.assertEqual(assist_ops9.utility_length_histogram_op({"texts": [], "bin_size": 2}), {"bins": []})

    # チェックポイントの残す計画: 件数の上限で新しいものだけを残し、残りは消す対象にすることを確かめる。
    def test_checkpoint_keep(self):
        result = assist_ops9.utility_checkpoint_keep_op(
            {"sizes": {"ckpt-1": 10, "ckpt-2": 10, "ckpt-3": 10}, "max_count": 2, "max_bytes": 100}
        )
        self.assertEqual(result["keep"], ["ckpt-3", "ckpt-2"])
        self.assertEqual(result["delete"], ["ckpt-1"])

    # 校正の優先度: 重なる候補は優先度の高い方だけを残すことを確かめる。
    def test_proofread_priority(self):
        matches = [
            {"start": 0, "end": 3, "priority": 1, "rule": "a"},
            {"start": 1, "end": 2, "priority": 5, "rule": "b"},
        ]
        result = assist_ops9.utility_proofread_priority_op({"matches": matches})
        self.assertEqual(result, {"matches": [{"start": 1, "end": 2, "priority": 5, "rule": "b"}]})

    # 画像の寸法: 規則に合う寸法は ok、上限超えと倍数違いは問題として返ることを確かめる。
    def test_image_size(self):
        self.assertEqual(assist_ops9.utility_image_size_op({"width": 64, "height": 64}), {"ok": True, "problems": []})
        bad = assist_ops9.utility_image_size_op({"width": 100, "height": 2050})
        self.assertFalse(bad["ok"])
        self.assertEqual(len(bad["problems"]), 3)
        # 倍数の基準を省くと 8、書けばその値を使う
        self.assertEqual(assist_ops9.utility_image_size_op({"width": 100, "height": 100, "multiple_of": 4})["problems"], [])

    # 不正な入力は全部 trainer.InputError（400 の error になる）ことを確かめる。
    def test_bad_inputs_raise_input_error(self):
        bad_requests = [
            (assist_ops9.utility_evacuation_plan_wrap_op, {"generations": GENS, "free_bytes": 0}),
            (assist_ops9.utility_evacuation_plan_wrap_op, {"generations": "x", "free_bytes": 0, "need_bytes": 1}),
            (assist_ops9.utility_rule_table_check_op, {"rows": "x"}),
            (assist_ops9.utility_rule_table_check_op, {"rows": ["x"]}),
            (assist_ops9.utility_bad_text_op, {"lines": [1]}),
            (assist_ops9.utility_bad_text_op, {}),
            (assist_ops9.utility_length_histogram_op, {"texts": ["a"], "bin_size": 0}),
            (assist_ops9.utility_length_histogram_op, {"texts": ["a"], "bin_size": True}),
            (assist_ops9.utility_checkpoint_keep_op, {"sizes": {"a": 1}, "max_count": -1, "max_bytes": 1}),
            (assist_ops9.utility_checkpoint_keep_op, {"sizes": [], "max_count": 1, "max_bytes": 1}),
            (assist_ops9.utility_proofread_priority_op, {"matches": [{"start": 2, "end": 1, "priority": 1, "rule": "a"}]}),
            (assist_ops9.utility_image_size_op, {"width": "64", "height": 64}),
            (assist_ops9.utility_image_size_op, {"width": True, "height": 64}),
            (assist_ops9.utility_image_size_op, {"width": 64, "height": 64, "multiple_of": 0}),
        ]
        for func, req in bad_requests:
            with self.subTest(op=func.__name__, req=req):
                with self.assertRaises(trainer.InputError):
                    func(req)

    # 七つの名前が許可リスト（LEARN_OPS）と登録（OPS）の両方にあり、serve_main の登録の形で呼べることを確かめる。
    def test_names_are_allowed_and_registered(self):
        for name in NAMES:
            with self.subTest(name=name):
                self.assertIn(name, serve_main.LEARN_OPS)
                self.assertIn(name, assist_ops9.OPS)
                # serve_main と同じ登録の形（setdefault）で trainer.OPS に入れ、そこから呼べることを確かめる
                trainer.OPS.setdefault(name, assist_ops9.OPS[name])
                self.assertIs(trainer.OPS[name], assist_ops9.OPS[name])


if __name__ == "__main__":
    unittest.main()
