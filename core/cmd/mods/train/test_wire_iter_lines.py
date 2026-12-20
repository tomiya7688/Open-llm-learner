# wire_iter_lines モジュールの run を検査する unittest。
# {"責務":{"test":"一時ファイルの読み取り結果と、引数の不正時の例外を確かめる"},
#  "処理":["3 行のファイルを作って lines が 3 件か確かめる","path が無い時 ValueError になるか確かめる","params が dict でない時 TypeError になるか確かめる"],
#  "引数":{"なし":"unittest から呼ばれる"},"戻り値":{"型":"なし","内容":"unittest の結果"},
#  "副作用":{"ファイル":"tempfile の一時ファイルを作り、終了時に削除する","通信":"なし"},
#  "エラー":{"AssertionError":"期待と違う時"}}
import os
import tempfile
import unittest

import wire_iter_lines


class TestWireIterLines(unittest.TestCase):
    # 一時ファイルを作り、テストごとに後始末する
    def setUp(self):
        # 一時ファイルを作る（終了時に削除するため、パスを保持する）
        fd, self.path = tempfile.mkstemp(suffix=".txt")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write("一行目\n二行目\n三行目\n")

    # 一時ファイルを削除して後始末する
    def tearDown(self):
        os.remove(self.path)

    # 3 行のファイルを読んで lines が 3 件返ることを確かめる
    def test_reads_three_lines(self):
        result = wire_iter_lines.run({"path": self.path})
        self.assertEqual(len(result["lines"]), 3)
        self.assertEqual(result["lines"], ["一行目", "二行目", "三行目"])

    # path が無い時 ValueError になることを確かめる
    def test_missing_path_raises_value_error(self):
        with self.assertRaises(ValueError):
            wire_iter_lines.run({})

    # params が dict でない時 TypeError になることを確かめる
    def test_non_dict_params_raises_type_error(self):
        with self.assertRaises(TypeError):
            wire_iter_lines.run(["path"])


if __name__ == "__main__":
    unittest.main()
