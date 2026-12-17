# neo_cmd_methods の試験。表のヘッダ・行・空の一覧と、名前・採用の不正な値の拒否を確かめる。標準ライブラリ unittest のみ。ネットワークとファイル I/O は使わない。

import unittest

from neo_cmd_methods import methods_table


# {"責務":{"MethodsTableTest":"methods_table の表の内容、空の一覧、不正な登録の拒否を確かめる"},
#  "処理":["採用の有無が「はい」「いいえ」の行になり、ヘッダと区切り行が付くことを確かめる","空の一覧でヘッダだけの表になることを確かめる","空名・型違い・必須キーの欠けが例外になることを確かめる"]}
class MethodsTableTest(unittest.TestCase):
    # 正常: ヘッダ・区切り行・採用の行が順に並ぶ
    def test_table_with_rows(self):
        table = methods_table([
            {"name": "offload", "adopted": True},
            {"name": "prefetch", "adopted": False},
        ])
        self.assertEqual(
            table,
            "| 手法 | 採用 |\n"
            "| --- | --- |\n"
            "| offload | はい |\n"
            "| prefetch | いいえ |",
        )

    # 正常: 名前の中の「|」はエスケープされ、表が崩れない
    def test_pipe_in_name_is_escaped(self):
        table = methods_table([{"name": "a|b", "adopted": True}])
        self.assertIn("| a\\|b | はい |", table)

    # 正常: 空の一覧はヘッダと区切り行だけの表になる
    def test_empty_registry_gives_header_only(self):
        self.assertEqual(methods_table([]), "| 手法 | 採用 |\n| --- | --- |")

    # 拒否: 空名（空白だけを含む）は ValueError になる
    def test_blank_name_is_rejected(self):
        with self.assertRaises(ValueError):
            methods_table([{"name": "  ", "adopted": True}])

    # 拒否: name や adopted が無いと ValueError になる
    def test_missing_keys_are_rejected(self):
        with self.assertRaises(ValueError):
            methods_table([{"adopted": True}])
        with self.assertRaises(ValueError):
            methods_table([{"name": "x"}])

    # 拒否: 一覧が list でない、name が str でない、adopted が bool でない時は TypeError になる
    def test_wrong_types_are_rejected(self):
        with self.assertRaises(TypeError):
            methods_table({"name": "x", "adopted": True})
        with self.assertRaises(TypeError):
            methods_table([{"name": 1, "adopted": True}])
        with self.assertRaises(TypeError):
            methods_table([{"name": "x", "adopted": "yes"}])


if __name__ == "__main__":
    unittest.main()
