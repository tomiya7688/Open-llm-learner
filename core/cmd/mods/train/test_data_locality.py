#!/usr/bin/env python3
# 機密の文章の扱いの表示（U1311）の判定の試験。
# {"責務":{"module":"外部へ送る設定がある時に警告が出ること、無い時は空であること、誤った型を拒否することを確かめる"},
#  "処理":["既定の一覧（現行は空）で判定すると空文字になることを確かめる","設定の名前を渡すと警告の文言になることを確かめる","空の一覧は空文字、文字列でない要素は TypeError になることを確かめる"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"なし","通信":"なし"}}
import unittest

import data_locality


# {"責務":{"DataLocalityTest":"外部へ送る設定の有無による警告の出し分けを確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"なし"}}
class DataLocalityTest(unittest.TestCase):

    # {"責務":{"test_no_external_setting_returns_empty":"既定の一覧（現行は空）で、警告が出ないことを確かめる"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"なし"}}
    def test_no_external_setting_returns_empty(self):
        # 現行の既定では外部へ送る設定は無いので、空文字になる
        self.assertEqual(data_locality.external_send_warning(), "")

    # {"責務":{"test_empty_list_returns_empty":"明示的に空の一覧を渡した時も、警告が出ないことを確かめる"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"なし"}}
    def test_empty_list_returns_empty(self):
        # 空の一覧は「外部へ送る設定は無い」と同じ
        self.assertEqual(data_locality.external_send_warning([]), "")

    # {"責務":{"test_external_setting_returns_warning":"外部へ送る設定が一つでもある時に、警告の文言が返ることを確かめる"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"なし"}}
    def test_external_setting_returns_warning(self):
        # 設定の名前を渡すと、警告の文言が返る
        self.assertEqual(
            data_locality.external_send_warning(["remote_upload"]),
            data_locality.LOCALITY_WARNING,
        )
        # 複数あっても、警告は一つの文言で返る
        self.assertEqual(
            data_locality.external_send_warning(["a", "b"]),
            data_locality.LOCALITY_WARNING,
        )

    # {"責務":{"test_warning_text_is_not_empty":"警告の文言が空でないことを確かめる"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"なし"}}
    def test_warning_text_is_not_empty(self):
        # 警告の文言は空ではない（画面に出せる文になっている）
        self.assertTrue(data_locality.LOCALITY_WARNING)

    # {"責務":{"test_non_string_setting_raises":"設定の名前が文字列でない時に TypeError になることを確かめる"},"引数":{},"戻り値":"なし","副作用":{"ファイル":"なし"}}
    def test_non_string_setting_raises(self):
        # 文字列以外の要素は拒否する
        with self.assertRaises(TypeError):
            data_locality.external_send_warning([123])


if __name__ == "__main__":
    unittest.main()
