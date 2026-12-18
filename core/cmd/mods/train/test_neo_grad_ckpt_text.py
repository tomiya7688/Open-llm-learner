import unittest

from neo_grad_ckpt_text import neo_grad_ckpt_text


class NeoGradCkptTextTest(unittest.TestCase):
    # 正常系: 有効・無効の表示を確認する

    def test_shows_enabled_and_disabled(self):
        self.assertEqual(neo_grad_ckpt_text(True), "勾配チェックポイント 有効")
        self.assertEqual(neo_grad_ckpt_text(False), "勾配チェックポイント 無効")

    # 拒否系: bool 以外の型を確認する

    def test_rejects_non_bool(self):
        with self.assertRaises(TypeError):
            neo_grad_ckpt_text(1)
        with self.assertRaises(TypeError):
            neo_grad_ckpt_text(0)
        with self.assertRaises(TypeError):
            neo_grad_ckpt_text("True")
        with self.assertRaises(TypeError):
            neo_grad_ckpt_text(None)


if __name__ == "__main__":
    unittest.main()
