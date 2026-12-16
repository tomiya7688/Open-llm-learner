# チャットの画像添付の境界試験（V4120）。上限ちょうど・上限超過・空のデータ・対応しない形式で、image_attach.check_image の判定を確かめる。
# {"責務":{"test_image_attach_boundary":"画像添付の検査が境界の値で正しく通し、正しく拒否することを確かめる"},
#  "処理":["上限ちょうどと上限＋1 を通す","サイズ 0・負の値・空のファイル名を拒否する","対応しない形式（大文字・別の MIME 型）を拒否する"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"なし（ファイルを読まない純粋な関数の試験）"}
import unittest

import image_attach


class ImageAttachBoundaryTest(unittest.TestCase):
    # {"責務":{"ImageAttachBoundaryTest":"画像添付の検査の境界の値を確かめる試験"},"処理":["境界の値を渡して結果または例外を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_exactly_the_limit_is_accepted(self):
        # {"責務":{"test_exactly_the_limit_is_accepted":"サイズが上限ちょうどの画像は通ることを確かめる"}}
        # 上限と同じバイト数は「以下」に当たるので通る
        self.assertEqual(
            image_attach.check_image("a.png", 5_000_000, "image/png"),
            {"ok": True, "kind": "image/png"},
        )

    def test_one_byte_over_the_limit_is_refused(self):
        # {"責務":{"test_one_byte_over_the_limit_is_refused":"上限を 1 バイトだけ超えたら拒否されることを確かめる"}}
        # 上限＋1 は超過なので拒否される
        with self.assertRaises(ValueError):
            image_attach.check_image("a.png", 5_000_001, "image/png")

    def test_custom_limit_boundary(self):
        # {"責務":{"test_custom_limit_boundary":"上限を指定した場合にも、ちょうどは通り、一つ超えると拒否されることを確かめる"}}
        # 上限を 1 にした時の最小の境界
        self.assertEqual(image_attach.check_image("a.jpg", 1, "image/jpeg", max_bytes=1)["ok"], True)
        with self.assertRaises(ValueError):
            image_attach.check_image("a.jpg", 2, "image/jpeg", max_bytes=1)

    def test_one_byte_is_the_smallest_accepted_size(self):
        # {"責務":{"test_one_byte_is_the_smallest_accepted_size":"サイズ 1 バイトは通り、0 は拒否されることを確かめる"}}
        # 0 より大きい最小の値は通る
        self.assertTrue(image_attach.check_image("a.gif", 1, "image/gif")["ok"])

    def test_empty_data_is_refused(self):
        # {"責務":{"test_empty_data_is_refused":"サイズ 0 の空の画像が拒否されることを確かめる"}}
        # 空のデータは添付として意味がないので拒否される
        with self.assertRaises(ValueError):
            image_attach.check_image("a.png", 0, "image/png")

    def test_negative_size_is_refused(self):
        # {"責務":{"test_negative_size_is_refused":"負のサイズが拒否されることを確かめる"}}
        # 負のサイズはあり得ないので拒否される
        with self.assertRaises(ValueError):
            image_attach.check_image("a.png", -1, "image/png")

    def test_blank_filename_is_refused(self):
        # {"責務":{"test_blank_filename_is_refused":"空白だけのファイル名が拒否されることを確かめる"}}
        # 空白だけの名前は空とみなして拒否される
        with self.assertRaises(ValueError):
            image_attach.check_image("   ", 10, "image/png")

    def test_unsupported_formats_are_refused(self):
        # {"責務":{"test_unsupported_formats_are_refused":"許さない形式（別の画像形式・PDF・大文字の MIME）が拒否されることを確かめる"}}
        # 許す一覧に無い形式はすべて拒否される（大文字・小文字の違いも別扱い）
        for mime in ("image/svg+xml", "image/bmp", "application/pdf", "IMAGE/PNG", "", None):
            with self.subTest(mime=mime):
                with self.assertRaises(ValueError):
                    image_attach.check_image("a.bin", 10, mime)

    def test_allowed_formats_at_the_limit_are_accepted(self):
        # {"責務":{"test_allowed_formats_at_the_limit_are_accepted":"許す四つの形式が上限ちょうどで全て通ることを確かめる"}}
        # 四つの形式の全てが、上限ちょうどで通る
        for mime in ("image/png", "image/jpeg", "image/webp", "image/gif"):
            with self.subTest(mime=mime):
                self.assertEqual(image_attach.check_image("x", 5_000_000, mime)["kind"], mime)


if __name__ == "__main__":
    unittest.main()
