"""boundary_positions の試験。英文・日本語・連続区切り・空文字・型エラーを確かめる。"""

import unittest

from boundary_positions import boundary_positions


# 試験クラスの役割を JSON 風に記した宣言コメント。
# {
#   "責務": { "BoundaryPositionsTest": "boundary_positions の戻り値と例外を検証する" },
#   "処理": ["英文・日本語・連続区切り・空文字・型エラーの各場面を個別に検査する"],
#   "引数": {},
#   "戻り値": [],
#   "副作用": {},
#   "エラー": {},
#   "補足": ["unittest で実行する"]
# }
class BoundaryPositionsTest(unittest.TestCase):

    # 英文で空白と句読点の直後が区切りになることを確かめる。
    # {
    #   "責務": { "test_english": "英文の区切り位置を検証する" },
    #   "処理": ["空白と句読点の直後の位置が返ることを比べる"],
    #   "引数": {},
    #   "戻り値": [],
    #   "副作用": {},
    #   "エラー": {},
    #   "補足": []
    # }
    def test_english(self):
        # "Hello, world. Bye!" の区切りは ", " の後 (7)、". " の後 (14)、末尾の "!" の後 (18 = len) は含めない。
        self.assertEqual(boundary_positions("Hello, world. Bye!"), [7, 14])

    # 日本語の読点・句点・感嘆符・疑問符の直後が区切りになることを確かめる。
    # {
    #   "責務": { "test_japanese": "日本語の区切り位置を検証する" },
    #   "処理": ["、。！？の直後の位置が返ることを比べる"],
    #   "引数": {},
    #   "戻り値": [],
    #   "副作用": {},
    #   "エラー": {},
    #   "補足": []
    # }
    def test_japanese(self):
        # "今日は、晴れ。明日は？雨！" は「、」の直後 (4)、「。」の直後 (7)、「？」の直後 (11) が区切りになる。
        # 末尾の「！」の直後 (13 = len) は含めない。
        text = "今日は、晴れ。明日は？雨！"
        self.assertEqual(boundary_positions(text), [4, 7, 11])

    # 連続する空白や句読点が1つの区切りにまとまることを確かめる。
    # {
    #   "責務": { "test_consecutive_separators_merge": "連続する区切りが1つにまとまることを検証する" },
    #   "処理": ["連続空白・全角空白・句読点と空白の混在を検査する"],
    #   "引数": {},
    #   "戻り値": [],
    #   "副作用": {},
    #   "エラー": {},
    #   "補足": []
    # }
    def test_consecutive_separators_merge(self):
        # "a   b" は3つの空白が1つの区切りになり、並びの直後 (4) だけが返る。
        self.assertEqual(boundary_positions("a   b"), [4])
        # 全角空白（Zs）も同じく1つにまとまる。
        self.assertEqual(boundary_positions("あ\u3000\u3000い"), [3])
        # 句読点と空白の混在も1つの区切りになる。
        self.assertEqual(boundary_positions("a。 b"), [3])

    # 空文字列では区切りが無いことを確かめる。
    # {
    #   "責務": { "test_empty_string": "空文字列の戻り値を検証する" },
    #   "処理": ["空文字列の結果が空リストであることを比べる"],
    #   "引数": {},
    #   "戻り値": [],
    #   "副作用": {},
    #   "エラー": {},
    #   "補足": []
    # }
    def test_empty_string(self):
        self.assertEqual(boundary_positions(""), [])

    # 区切りを含まない文字列や末尾だけの区切りが結果に含まれないことを確かめる。
    # {
    #   "責務": { "test_no_inner_boundary": "先頭0と末尾lenが含まれないことを検証する" },
    #   "処理": ["区切りが無い文字列と末尾だけに区切りがある文字列を比べる"],
    #   "引数": {},
    #   "戻り値": [],
    #   "副作用": {},
    #   "エラー": {},
    #   "補足": []
    # }
    def test_no_inner_boundary(self):
        self.assertEqual(boundary_positions("abc"), [])
        self.assertEqual(boundary_positions("abc."), [])
        self.assertEqual(boundary_positions("\t\n"), [])

    # str 以外の入力で ValueError が送出されることを確かめる。
    # {
    #   "責務": { "test_type_error": "非 str 入力の例外を検証する" },
    #   "処理": ["None、整数、バイト列で ValueError が出ることを比べる"],
    #   "引数": {},
    #   "戻り値": [],
    #   "副作用": {},
    #   "エラー": {},
    #   "補足": []
    # }
    def test_type_error(self):
        for bad in (None, 123, b"abc"):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    boundary_positions(bad)


if __name__ == "__main__":
    unittest.main()
