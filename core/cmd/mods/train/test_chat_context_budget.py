# trim_context の試験。標準ライブラリの unittest だけを使い、外部には何も接続しない。
# {"責務":{"module":"trim_context の予算内選択・古い順の落下・最新 1 件の保護・空の入力・不正な入力を試験する"},
#  "処理":["全部収まる場合を確かめる","古い順に落ちることを確かめる","最新 1 件が予算を超えても残ることを確かめる","空の入力を確かめる","不正な入力が ValueError になることを確かめる"]}
import unittest

from chat_context_budget import trim_context


def _msg(role, text, tokens):
    # 試験用の発言を作る小さな補助関数
    return {"role": role, "text": text, "tokens": tokens}


# {"責務":{"TrimContextTest":"trim_context の振る舞いと入力検査を試験する"},
#  "補足":"各試験は独立した入力を作り、他の試験の結果に依存しない。"}
class TrimContextTest(unittest.TestCase):

    # 全部が予算内に収まる時は、すべてを古い順で残し、落とす件数は 0 になることを確かめる
    def test_all_fit_keeps_everything_in_order(self):
        messages = [_msg("user", "a", 3), _msg("assistant", "b", 4), _msg("user", "c", 5)]
        result = trim_context(messages, 100)
        self.assertEqual(result, {"kept": [0, 1, 2], "dropped": 0, "total_tokens": 12})

    # 予算を超える時は、古い発言から順に落ち、新しい発言が残ることを確かめる
    def test_oldest_are_dropped_first(self):
        messages = [_msg("user", "old", 4), _msg("assistant", "mid", 4), _msg("user", "new", 4)]
        result = trim_context(messages, 8)
        # 新しい 2 件（4 + 4 = 8）が収まり、最も古い 1 件が落ちる
        self.assertEqual(result, {"kept": [1, 2], "dropped": 1, "total_tokens": 8})

    # 途中の発言が大きくて入らない時は、それより古い発言もすべて落ち、飛び飛びには残さないことを確かめる
    def test_stops_at_first_non_fitting_message(self):
        messages = [_msg("user", "a", 1), _msg("user", "big", 50), _msg("user", "c", 2)]
        result = trim_context(messages, 10)
        self.assertEqual(result, {"kept": [2], "dropped": 2, "total_tokens": 2})

    # 最新 1 件が予算を超えても、会話が空にならないように必ず残すことを確かめる
    def test_latest_is_kept_even_when_over_budget(self):
        messages = [_msg("user", "old", 2), _msg("user", "huge", 500)]
        result = trim_context(messages, 10)
        self.assertEqual(result, {"kept": [1], "dropped": 1, "total_tokens": 500})

    # 発言が 0 件の時は、空の結果を返すことを確かめる
    def test_empty_messages_returns_empty_result(self):
        result = trim_context([], 10)
        self.assertEqual(result, {"kept": [], "dropped": 0, "total_tokens": 0})

    # 発言のトークンが 0 の時も、予算内として扱われることを確かめる
    def test_zero_token_messages_are_kept(self):
        messages = [_msg("user", "", 0), _msg("assistant", "", 0)]
        result = trim_context(messages, 1)
        self.assertEqual(result, {"kept": [0, 1], "dropped": 0, "total_tokens": 0})

    # 入力が list でない、または要素の型や値が不正な時に ValueError になることを確かめる
    def test_invalid_messages_raise_value_error(self):
        bad_inputs = [
            None,
            ("user", "x", 1),
            ["not a dict"],
            [{"role": "user", "text": "x"}],
            [{"role": 1, "text": "x", "tokens": 1}],
            [{"role": "user", "text": None, "tokens": 1}],
            [{"role": "user", "text": "x", "tokens": -1}],
            [{"role": "user", "text": "x", "tokens": 1.5}],
            [{"role": "user", "text": "x", "tokens": True}],
        ]
        for messages in bad_inputs:
            with self.subTest(messages=messages):
                with self.assertRaises(ValueError):
                    trim_context(messages, 10)

    # 予算が int でない、bool、または 1 未満の時に ValueError になることを確かめる
    def test_invalid_budget_raises_value_error(self):
        messages = [_msg("user", "x", 1)]
        for budget in [0, -5, 1.0, "10", None, True, False]:
            with self.subTest(budget=budget):
                with self.assertRaises(ValueError):
                    trim_context(messages, budget)


if __name__ == "__main__":
    unittest.main()
