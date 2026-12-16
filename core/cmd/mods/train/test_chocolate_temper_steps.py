# chocolate_temper_steps（U4807）の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"チョコレートの温度段階の内容、順、拒否する種類を試験する"}}
import unittest

from chocolate_temper_steps import chocolate_temper_steps


class ChocolateTemperStepsTest(unittest.TestCase):
    # {"責務":{"ChocolateTemperStepsTest":"chocolate_temper_steps の返す段階と拒否する種類を試験する"}}

    # 試験名: 種類ごとに三段階の温度を返す
    def test_each_kind_returns_three_steps(self):
        for kind in ("dark", "milk", "white"):
            with self.subTest(kind=kind):
                self.assertEqual(len(chocolate_temper_steps(kind)), 3)

    # 試験名: 段階の順は溶かす・冷ます・温めるの順
    def test_step_order_is_melt_cool_warm(self):
        steps = [s["段階"] for s in chocolate_temper_steps("dark")]
        self.assertEqual(steps, ["溶かす", "冷ます", "温める"])

    # 試験名: 日本語の種類名も英字と同じ結果になる
    def test_japanese_names_match_english(self):
        self.assertEqual(chocolate_temper_steps("ミルク"), chocolate_temper_steps("milk"))
        self.assertEqual(chocolate_temper_steps("ホワイト"), chocolate_temper_steps("white"))

    # 試験名: 段階の温度範囲は下限が上限以下
    def test_ranges_are_ordered(self):
        for kind in ("dark", "milk", "white"):
            for step in chocolate_temper_steps(kind):
                with self.subTest(kind=kind, step=step["段階"]):
                    self.assertLessEqual(step["下限"], step["上限"])

    # 試験名: 未知の種類や文字列でない種類は拒否する
    def test_rejects_unknown_kind(self):
        with self.assertRaises(ValueError):
            chocolate_temper_steps("ストロベリー")
        with self.assertRaises(ValueError):
            chocolate_temper_steps("Dark")
        with self.assertRaises(ValueError):
            chocolate_temper_steps(None)
