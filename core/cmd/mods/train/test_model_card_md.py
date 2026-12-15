# モデルカードの Markdown（model_card_md.py・U3716）の試験。
import unittest

import model_card_md as mcm


# {"責務":{"ModelCardMdTest":"見出しの形、項目の欠落・空の拒否、前後の空白の除去を確かめる"}}
class ModelCardMdTest(unittest.TestCase):
    # {"責務":{"_info":"試験用の全項目を持つ dict を作る"},"処理":["5 項目を入れた dict を返す"],"引数":{},"戻り値":{"info":"項目の dict"}}
    def _info(self):
        return {
            "name": "試作モデル",
            "base_model": "small-ja",
            "purpose": "文章の要約",
            "data_summary": "社内の文章 100 件",
            "limits": "長い文章は苦手",
        }

    # {"責務":{"test_full_card":"全項目を与えた時の Markdown の全体を確かめる"},
    #  "処理":["期待の Markdown と完全に一致するか比べる"],"引数":{},"戻り値":[]}
    def test_full_card(self):
        expected = (
            "# 試作モデル\n"
            "\n"
            "## ベースのモデル\n"
            "\n"
            "small-ja\n"
            "\n"
            "## 用途\n"
            "\n"
            "文章の要約\n"
            "\n"
            "## データの概要\n"
            "\n"
            "社内の文章 100 件\n"
            "\n"
            "## 制限\n"
            "\n"
            "長い文章は苦手\n"
        )
        self.assertEqual(mcm.model_card_md(self._info()), expected)

    # {"責務":{"test_missing_key_rejected":"必須の項目が欠けると拒否されることを確かめる"},
    #  "処理":["limits を取り除いて ValueError になるか確かめる"],"引数":{},"戻り値":[]}
    def test_missing_key_rejected(self):
        info = self._info()
        del info["limits"]
        with self.assertRaises(ValueError):
            mcm.model_card_md(info)

    # {"責務":{"test_empty_value_rejected":"空・空白だけ・str でない値が拒否されることを確かめる"},
    #  "処理":["空文字・空白だけ・数値を与える"],"引数":{},"戻り値":[]}
    def test_empty_value_rejected(self):
        for bad in ("", "   ", 5, None):
            info = self._info()
            info["purpose"] = bad
            with self.assertRaises(ValueError):
                mcm.model_card_md(info)

    # {"責務":{"test_whitespace_stripped":"項目の前後の空白が除かれることを確かめる"},
    #  "処理":["前後に空白を付けた name を与え、見出しに出ないか確かめる"],"引数":{},"戻り値":[]}
    def test_whitespace_stripped(self):
        info = self._info()
        info["name"] = "  試作  "
        self.assertTrue(mcm.model_card_md(info).startswith("# 試作\n"))

    # {"責務":{"test_non_dict_rejected":"dict でない入力が拒否されることを確かめる"},
    #  "処理":["list を与えて ValueError になるか確かめる"],"引数":{},"戻り値":[]}
    def test_non_dict_rejected(self):
        with self.assertRaises(ValueError):
            mcm.model_card_md(["name"])


if __name__ == "__main__":
    unittest.main()
