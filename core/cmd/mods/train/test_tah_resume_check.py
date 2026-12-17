# tah_resume_check の試験。標準ライブラリの unittest だけを使う。
# {"責務":{"module":"設定の一致・不一致の理由、欠けたキー、型違いを試験する"}}
import unittest

from tah_resume_check import check_resume


def _config(**overrides):
    # {"責務":{"_config":"試験用の TAH 設定の辞書を作る（上書きできる）"}}
    base = {"pattern": "MMMW MMMW MMMG", "heads": 8, "head_dim": 64, "n_layers": 9}
    base.update(overrides)
    return base


class TahResumeCheckTest(unittest.TestCase):
    # {"責務":{"TahResumeCheckTest":"check_resume の一致・不一致・欠けたキー・型違いを試験する"}}

    # 正常な例: 全部同じなら ok=True で理由は空
    def test_identical_configs_are_ok(self):
        out = check_resume(_config(), _config())
        self.assertEqual(out, {"ok": True, "reason": ""})

    # 境界の例: 一項目だけ違うと ok=False で、その項目名と両方の値が理由に入る
    def test_single_difference_is_reported(self):
        out = check_resume(_config(heads=8), _config(heads=4))
        self.assertFalse(out["ok"])
        self.assertIn("heads", out["reason"])
        self.assertIn("8", out["reason"])
        self.assertIn("4", out["reason"])
        self.assertNotIn("pattern", out["reason"])

    # 境界の例: 複数の項目が違えば、全部を並べる
    def test_multiple_differences_are_all_reported(self):
        out = check_resume(_config(), _config(pattern="MMMW", n_layers=3))
        self.assertFalse(out["ok"])
        self.assertIn("pattern", out["reason"])
        self.assertIn("n_layers", out["reason"])

    # 不正な例: キーが欠けていれば例外ではなく ok=False と理由
    def test_missing_key_returns_not_ok(self):
        saved = _config()
        del saved["head_dim"]
        out = check_resume(saved, _config())
        self.assertFalse(out["ok"])
        self.assertIn("head_dim", out["reason"])

    # 不正な例: 辞書でない引数は TypeError
    def test_non_dict_raises_type_error(self):
        with self.assertRaises(TypeError):
            check_resume(None, _config())
        with self.assertRaises(TypeError):
            check_resume(_config(), ["x"])


if __name__ == "__main__":
    unittest.main()
