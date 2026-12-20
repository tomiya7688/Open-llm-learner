# 言語処理の構造の一覧の試験。件数・年・実装の有無・探索を確かめる。
# 判断: 一覧の行は 13 件とし、表の並びを変えない

import unittest

from arch_catalog import ARCHS, find_arch


# {"責務":{"ArchCatalogTest":"一覧の件数・探索・不正な入力を試験する"},
#  "処理":["件数と発表年の範囲を確かめる","実装済みは Transformer・S4・Hyena・RWKV・RetNet・Mamba・xLSTM・Mamba-2・TTT","探索は大文字と小文字を区別しない","型違いは TypeError"],
#  "引数":{},"戻り値":"なし（試験）","副作用":"なし","エラー":"なし",
#  "補足":["一覧を増やす時は件数の期待値も直す"]}
class ArchCatalogTest(unittest.TestCase):
    # 件数が 28（構造 22・知識 6 ではなく、構造 13 + 新規 9 + 知識 6）と、構造の発表年が 2017〜2026 に入ることを確かめる
    def test_count_and_years(self):
        self.assertEqual(len(ARCHS), 28)
        years = [r["year"] for r in ARCHS if r.get("category", "architecture") == "architecture"]
        self.assertTrue(all(2017 <= y <= 2026 for y in years))

    # 実装済みは Transformer・S4・Hyena・RWKV・RetNet・Mamba・xLSTM・Mamba-2・TTT であることを確かめる
    def test_implemented_set(self):
        impl = [r["name"] for r in ARCHS if r["implemented"]]
        self.assertEqual(impl, ["Transformer", "S4", "Hyena", "RWKV", "RetNet", "Mamba", "xLSTM", "Mamba-2", "TTT", "Gated DeltaNet", "Titans", "RWKV-7", "H-Net"])

    # 探索は大文字と小文字を区別しないことを確かめる
    def test_find_case_insensitive(self):
        self.assertEqual(find_arch("mamba-2")["year"], 2024)
        self.assertIsNone(find_arch("Unknown"))

    # 型違いの入力は TypeError になることを確かめる
    def test_find_rejects_non_string(self):
        with self.assertRaises(TypeError):
            find_arch(3)


if __name__ == "__main__":
    unittest.main()
