# チャット画面の画像の添付の検査（image_attach.py・U3717）の試験。
import unittest

import image_attach as ia


# {"責務":{"ImageAttachTest":"許す形式の受理、サイズの拒否、形式と型の拒否を確かめる"}}
class ImageAttachTest(unittest.TestCase):
    # {"責務":{"test_allowed_mimes_accepted":"4 種の画像形式が受け付けられることを確かめる"},
    #  "処理":["png・jpeg・webp・gif を与えて結果の kind を比べる"],"引数":{},"戻り値":[]}
    def test_allowed_mimes_accepted(self):
        for mime in ("image/png", "image/jpeg", "image/webp", "image/gif"):
            self.assertEqual(ia.check_image("a.img", 100, mime), {"ok": True, "kind": mime})

    # {"責務":{"test_size_limits":"0 バイトと上限超過が拒否され、上限ちょうどは受け付けられることを確かめる"},
    #  "処理":["サイズ 0・上限超え・上限ちょうどを与える"],"引数":{},"戻り値":[]}
    def test_size_limits(self):
        with self.assertRaises(ValueError):
            ia.check_image("a.png", 0, "image/png")
        with self.assertRaises(ValueError):
            ia.check_image("a.png", 5_000_001, "image/png")
        self.assertTrue(ia.check_image("a.png", 5_000_000, "image/png")["ok"])
        self.assertTrue(ia.check_image("a.png", 10, "image/png", max_bytes=10)["ok"])

    # {"責務":{"test_unsupported_mime_rejected":"許さない形式と大文字の形式が拒否されることを確かめる"},
    #  "処理":["svg・pdf・大文字の PNG を与える"],"引数":{},"戻り値":[]}
    def test_unsupported_mime_rejected(self):
        for mime in ("image/svg+xml", "application/pdf", "IMAGE/PNG", "", None):
            with self.assertRaises(ValueError):
                ia.check_image("a.bin", 10, mime)

    # {"責務":{"test_bad_inputs_rejected":"名前・サイズ・上限の型や値が不正な時に拒否されることを確かめる"},
    #  "処理":["空の名前・bool のサイズ・0 以下の上限を与える"],"引数":{},"戻り値":[]}
    def test_bad_inputs_rejected(self):
        with self.assertRaises(ValueError):
            ia.check_image("  ", 10, "image/png")
        with self.assertRaises(ValueError):
            ia.check_image("a.png", True, "image/png")
        with self.assertRaises(ValueError):
            ia.check_image("a.png", 10, "image/png", max_bytes=0)


if __name__ == "__main__":
    unittest.main()
