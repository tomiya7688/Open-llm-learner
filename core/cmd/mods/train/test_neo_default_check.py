# neo_default_check の試験。正常・不正・空の入力を確かめる。標準ライブラリ unittest のみ。ネットワークは使わない。

import unittest
from unittest import mock

from neo_default_check import check_defaults


# {"責務":{"DefaultCheckTest":"check_defaults の現在の既定表の結果、問題の文言の形、既定値を差し替えた時の ok と空の層配置を確かめる"},
#  "処理":["現在の既定表の結果（問題が無いこと）を確かめる","問題の文言が「階層名: 問題」の形になることを確かめる","既定値を差し替えて、通る時の ok と、空・未知の文字の時の問題を確かめる"]}
class DefaultCheckTest(unittest.TestCase):
    # 正常: 現在の既定表は、全ての階層で最後の層が G か A なので、問題は無い（cpu_only の既定は MMMG に直した）
    def test_current_defaults_are_all_valid(self):
        result = check_defaults()
        self.assertTrue(result["ok"])
        self.assertEqual(result["problems"], [])

    # 正常: 問題の文言は「階層名: 」で始まる
    def test_problem_text_starts_with_tier_name(self):
        result = check_defaults()
        for problem in result["problems"]:
            self.assertTrue(problem.startswith("cpu_only: "))

    # 正常: 全ての階層が通る層配置なら ok が True で問題は空
    def test_all_pass_gives_ok(self):
        with mock.patch("neo_default_check.tier_defaults", return_value={"layers": "MMMW G", "mode": "idle"}):
            result = check_defaults()
        self.assertEqual(result, {"ok": True, "problems": []})

    # 空: 層配置が空文字なら、階層ごとに「層構成が空です」の問題になる
    def test_empty_layers_reported_per_tier(self):
        with mock.patch("neo_default_check.tier_defaults", return_value={"layers": "", "mode": "idle"}):
            result = check_defaults()
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 4)
        self.assertEqual(result["problems"][0], "cpu_only: 層構成が空です")

    # 不正: 未知の層の文字は、その階層の問題として報告される
    def test_unknown_char_reported_with_tier(self):
        def fake_defaults(tier):
            # gpu_mid だけ未知の文字 X を含む層配置にする
            layers = "M X G" if tier == "gpu_mid" else "G"
            return {"layers": layers, "mode": "idle"}

        with mock.patch("neo_default_check.tier_defaults", side_effect=fake_defaults):
            result = check_defaults()
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)
        self.assertTrue(result["problems"][0].startswith("gpu_mid: "))
        self.assertIn("X", result["problems"][0])


if __name__ == "__main__":
    unittest.main()
