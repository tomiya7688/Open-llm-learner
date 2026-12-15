# 学習済みモデルの説明文（model_card.py・U3203）の試験。
import unittest

import model_card as mc


# {"責務":{"ModelCardTest":"説明文の形・項目の省略・値の表示・拒否の条件を確かめる"}}
class ModelCardTest(unittest.TestCase):
    # {"責務":{"test_full_card":"全ての項目がある時の説明文の全体の形を確かめる"},
    #  "処理":["全項目を与えて説明文を作る","期待の Markdown と完全に一致するか比べる"],"引数":{},"戻り値":[]}
    def test_full_card(self):
        config = {"name": "試作モデル", "base": "small-ja", "method": "LoRA", "data_note": "社内の文章 100 件"}
        metrics = {"loss": 0.5, "acc": 0.91}
        expected = (
            "# 試作モデル\n"
            "\n"
            "## 概要\n"
            "\n"
            "- ベース: small-ja\n"
            "- 学習の方法: LoRA\n"
            "\n"
            "## 評価\n"
            "\n"
            "- acc: 0.9100\n"
            "- loss: 0.5000\n"
            "\n"
            "## データ\n"
            "\n"
            "社内の文章 100 件\n"
            "\n"
            "## 注意\n"
            "\n"
            "この説明文は学習の設定と評価から自動で作られています。利用の前に確かめてください。\n"
        )
        self.assertEqual(mc.build_model_card(config, metrics), expected)

    # {"責務":{"test_omitted_items_have_no_lines":"base・method・data_note が無い時は、その行や本文を出さない"},
    #  "処理":["name だけの設定で説明文を作る","概要とデータに項目の行が無いことを確かめる"],"引数":{},"戻り値":[]}
    def test_omitted_items_have_no_lines(self):
        text = mc.build_model_card({"name": "M"}, {})
        self.assertIn("# M\n", text)
        self.assertNotIn("ベース", text)
        self.assertNotIn("学習の方法", text)
        self.assertIn("## 評価", text)
        self.assertIn("## データ", text)
        self.assertNotIn("\n\n\n", text)

    # {"責務":{"test_blank_optional_text_is_omitted":"空白だけの任意項目は出さず、前後の空白は除く"},
    #  "処理":["空白だけの base と前後に空白のある method を与える","base が出ないこと、method が除かれていることを確かめる"],"引数":{},"戻り値":[]}
    def test_blank_optional_text_is_omitted(self):
        text = mc.build_model_card({"name": " M ", "base": "   ", "method": " LoRA "}, {})
        self.assertIn("# M\n", text)
        self.assertNotIn("ベース", text)
        self.assertIn("- 学習の方法: LoRA\n", text)

    # {"責務":{"test_metric_keys_are_sorted":"評価の行はキーの昇順に並ぶ"},
    #  "処理":["逆順のキーで評価を与える","評価の行の順序を確かめる"],"引数":{},"戻り値":[]}
    def test_metric_keys_are_sorted(self):
        text = mc.build_model_card({"name": "M"}, {"z": 1, "a": 2, "m": 3})
        self.assertLess(text.index("- a: 2"), text.index("- m: 3"))
        self.assertLess(text.index("- m: 3"), text.index("- z: 1"))

    # {"責務":{"test_float_and_int_format":"float は小数第四位まで、int はそのまま表示する"},
    #  "処理":["小数第五位で丸まる値と整数を与える","表示の文字列を確かめる"],"引数":{},"戻り値":[]}
    def test_float_and_int_format(self):
        text = mc.build_model_card({"name": "M"}, {"x": 0.123456, "n": 7})
        self.assertIn("- n: 7\n", text)
        self.assertIn("- x: 0.1235\n", text)

    # {"責務":{"test_extra_keys_are_ignored":"説明文に使わないキー（個人情報になりうる値を含む）は出力に含めない"},
    #  "処理":["余分なキーを含む設定で作る","余分な値が出力に現れないことを確かめる"],"引数":{},"戻り値":[]}
    def test_extra_keys_are_ignored(self):
        config = {"name": "M", "email": "person@example.com", "path": "/secret/dir"}
        text = mc.build_model_card(config, {"loss": 1})
        self.assertNotIn("person@example.com", text)
        self.assertNotIn("/secret/dir", text)

    # {"責務":{"test_config_rejections":"config が dict でない、name が空・str でない時は ValueError になる"},
    #  "処理":["不正な config を順に与える","すべて ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_config_rejections(self):
        for bad in ["M", None, ["M"], {}, {"name": ""}, {"name": "   "}, {"name": 3}]:
            with self.subTest(config=bad):
                with self.assertRaises(ValueError):
                    mc.build_model_card(bad, {})

    # {"責務":{"test_metrics_rejections":"metrics が dict でない、値が数でない（bool を含む）、NaN・無限大の時は ValueError になる"},
    #  "処理":["不正な metrics を順に与える","すべて ValueError になることを確かめる"],"引数":{},"戻り値":[]}
    def test_metrics_rejections(self):
        bad_values = [
            [("loss", 1)],
            None,
            {"loss": "0.1"},
            {"loss": True},
            {"loss": None},
            {"loss": float("nan")},
            {"loss": float("inf")},
            {"loss": float("-inf")},
        ]
        for bad in bad_values:
            with self.subTest(metrics=bad):
                with self.assertRaises(ValueError):
                    mc.build_model_card({"name": "M"}, bad)

    # {"責務":{"test_returns_str_ending_with_newline":"戻り値は str で、末尾が改行 1 つである"},
    #  "処理":["説明文を作る","型と末尾の改行を確かめる"],"引数":{},"戻り値":[]}
    def test_returns_str_ending_with_newline(self):
        text = mc.build_model_card({"name": "M"}, {"loss": 1})
        self.assertIsInstance(text, str)
        self.assertTrue(text.endswith("\n"))
        self.assertFalse(text.endswith("\n\n"))


if __name__ == "__main__":
    unittest.main()
