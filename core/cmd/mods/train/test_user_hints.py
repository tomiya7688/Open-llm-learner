# 失敗の符号 → 日本語の対処文の表（user_hints.py・U711）の試験。
import unittest

import learn_hints
import user_hints as uh


# {"責務":{"UserHintsTest":"符号の分類・対処文の形・learn_hints との整合を確かめる"}}
class UserHintsTest(unittest.TestCase):
    # {"責務":{"test_classify_cases":"代表的な失敗の文字列が、期待の符号になる"}}
    def test_classify_cases(self):
        cases = [
            ("RuntimeError: CUDA out of memory. Tried to allocate 2 GiB", False, uh.OUT_OF_VRAM),
            ("MemoryError", False, learn_hints.OUT_OF_MEMORY),
            ("OSError: [Errno 28] No space left on device", False, learn_hints.DISK_FULL),
            ("RuntimeError: No CUDA GPUs are available", False, uh.GPU_UNAVAILABLE),
            ("AssertionError: Torch not compiled with CUDA enabled", False, uh.GPU_UNAVAILABLE),
            ("PermissionError: [Errno 13] Permission denied: 'out'", False, uh.PERMISSION_DENIED),
            ("ModuleNotFoundError: No module named 'torch'", False, learn_hints.PYTHON_UNAVAILABLE),
            ("lr は正の数です", True, learn_hints.INVALID_INPUT),
            ("謎の失敗", False, learn_hints.TRAIN_FAILED),
            (None, False, learn_hints.TRAIN_FAILED),
        ]
        for msg, is_input, want in cases:
            with self.subTest(msg=msg):
                self.assertEqual(uh.classify(msg, is_input), want)

    # {"責務":{"test_every_code_has_what_and_todo":"全ての符号に、何が起きたかと何をすればよいかが日本語で入っている"}}
    def test_every_code_has_what_and_todo(self):
        for code, (what, todo) in uh.TABLE.items():
            with self.subTest(code=code):
                self.assertTrue(what.endswith("。") and todo.endswith("。"))
                self.assertRegex(what + todo, r"[぀-ヿ]")
                self.assertEqual(uh.describe(code)["hint"], what + todo)

    # {"責務":{"test_learn_hints_codes_covered":"learn_hints の全ての符号が表にあり、文の核が同じ（既存の画面の文言が変わらない）"}}
    def test_learn_hints_codes_covered(self):
        for code, hint in learn_hints.HINTS.items():
            with self.subTest(code=code):
                self.assertIn(code, uh.TABLE)
        self.assertEqual(uh.describe(learn_hints.DISK_FULL)["hint"], learn_hints.HINTS[learn_hints.DISK_FULL])

    # {"責務":{"test_unknown_code_falls_back":"未知の符号は『学習が途中で失敗』の文になる"}}
    def test_unknown_code_falls_back(self):
        self.assertEqual(uh.describe("???")["what"], uh.TABLE[learn_hints.TRAIN_FAILED][0])

    # {"責務":{"test_error_fields_shape":"error_fields は code と hint だけを持ち、hint は文字列"}}
    def test_error_fields_shape(self):
        f = uh.error_fields("CUDA out of memory")
        self.assertEqual(set(f), {"code", "hint"})
        self.assertEqual(f["code"], uh.OUT_OF_VRAM)
        self.assertIn("VRAM", f["hint"])

    # {"責務":{"test_gpu_checked_before_ram":"GPU の記憶の不足は RAM の不足より先に分ける"}}
    def test_gpu_checked_before_ram(self):
        self.assertEqual(uh.classify("CUDA out of memory (out of memory)"), uh.OUT_OF_VRAM)


if __name__ == "__main__":
    unittest.main()
