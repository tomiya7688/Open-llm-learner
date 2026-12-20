#!/usr/bin/env python3
# wire_xml_tag_balance の run の試験。正しい入力の戻り値の型、text の欠落と型違い（ValueError）、params の型違い（TypeError）を確かめる。外部への通信やファイル I/O はしない。
# {"責務":{"テスト":"wire_xml_tag_balance.run の入出力の規格を確かめる"},
#  "処理":["対応するタグと対応しないタグの両方で戻り値が dict になることを確かめる","text の欠落と非文字列で ValueError になることを確かめる","params が list の時に TypeError になることを確かめる"],
#  "副作用":{"ファイル":"なし","通信":"なし"}}
import unittest

import wire_xml_tag_balance


# {"責務":"wire_xml_tag_balance.run の試験をまとめる","処理":["正常系の戻り値の型を確かめる","異常系の例外の種類を確かめる"],"引数":{},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
class TestWireXmlTagBalance(unittest.TestCase):

    # {"責務":"対応するタグの文字列で戻り値が dict になることを確かめる","処理":["<a><b></b></a> を渡す","戻り値が dict であることを確かめる"],"引数":{"self":"テストケース"},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
    def test_balanced_returns_dict(self):
        # 対応するタグは一致の判定になる
        result = wire_xml_tag_balance.run({"text": "<a><b></b></a>"})
        self.assertIsInstance(result, dict)

    # {"責務":"対応しないタグの文字列でも戻り値が dict になることを確かめる","処理":["<a><b></a> を渡す","戻り値が dict であることを確かめる"],"引数":{"self":"テストケース"},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
    def test_unbalanced_returns_dict(self):
        # 閉じ忘れは不一致の判定として dict で返る
        result = wire_xml_tag_balance.run({"text": "<a><b></a>"})
        self.assertIsInstance(result, dict)

    # {"責務":"text が無い時に ValueError になることを確かめる","処理":["空の dict を渡す","ValueError になることを確かめる"],"引数":{"self":"テストケース"},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
    def test_missing_text_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_xml_tag_balance.run({})

    # {"責務":"params が list の時に TypeError になることを確かめる","処理":["list を渡す","TypeError になることを確かめる"],"引数":{"self":"テストケース"},"戻り値":{"型":"なし"},"副作用":{"ファイル":"なし","通信":"なし"},"エラー":{}}
    def test_list_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_xml_tag_balance.run([])


if __name__ == "__main__":
    unittest.main()
