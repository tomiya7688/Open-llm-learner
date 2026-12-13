# 失敗の対処文を画面に出す規則の試験（U950）。符号ごとの対処文・未知の符号の一般的な案内・メモリ不足と容量不足の文言を確かめる。
# {"責務":{"module":"user_hints の表示用の関数 display_hint と、符号の分類の結果を確かめる"},
#  "処理":["表の全符号の対処文が空でないこと","表に無い符号は GENERIC_HINT になること","メモリ不足は「学習の規模を下げる」を含むこと","MemoryError・No space left の文字列が正しい符号になること"],
#  "副作用":{"ファイル":"なし","通信":"なし"}}
import unittest

import learn_hints
import user_hints as uh


class DisplayHintTest(unittest.TestCase):
    # {"責務":{"test_every_code_has_text":"表の全符号で、画面に出す対処文が空でないことを確かめる"},"引数":{},"戻り値":"なし","エラー":"空なら失敗"}
    def test_every_code_has_text(self):
        for code in uh.TABLE:
            with self.subTest(code=code):
                text = uh.display_hint(code)
                self.assertIsInstance(text, str)
                self.assertTrue(text.strip())

    # {"責務":{"test_unknown_code_gets_generic_hint":"表に無い符号は一般的な案内になることを確かめる"},"引数":{},"戻り値":"なし","エラー":"違えば失敗"}
    def test_unknown_code_gets_generic_hint(self):
        self.assertEqual(uh.display_hint("NO_SUCH_CODE"), uh.GENERIC_HINT)
        self.assertIn("もう一度試してください", uh.GENERIC_HINT)

    # {"責務":{"test_out_of_memory_suggests_smaller_scale":"メモリ不足の対処文が学習の規模を下げる案内を含むことを確かめる"},"引数":{},"戻り値":"なし","エラー":"含まなければ失敗"}
    def test_out_of_memory_suggests_smaller_scale(self):
        self.assertIn("学習の規模を下げる", uh.display_hint(learn_hints.OUT_OF_MEMORY))
        self.assertIn("学習の規模を下げる", uh.display_hint(uh.classify("MemoryError: ")))

    # {"責務":{"test_disk_full_suggests_space":"容量不足の対処文が保存先の空きを案内することを確かめる"},"引数":{},"戻り値":"なし","エラー":"違えば失敗"}
    def test_disk_full_suggests_space(self):
        code = uh.classify("OSError: [Errno 28] No space left on device")
        self.assertEqual(code, learn_hints.DISK_FULL)
        self.assertIn("空き容量", uh.display_hint(code))

    # {"責務":{"test_known_codes_are_not_generic":"表の符号は一般的な案内と違う文を持つことを確かめる"},"引数":{},"戻り値":"なし","エラー":"同じなら失敗"}
    def test_known_codes_are_not_generic(self):
        for code in uh.TABLE:
            with self.subTest(code=code):
                self.assertNotEqual(uh.display_hint(code), uh.GENERIC_HINT)


if __name__ == "__main__":
    unittest.main()
