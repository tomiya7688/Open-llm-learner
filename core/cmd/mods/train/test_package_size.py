# package_describe の size_bytes の境界の試験（U496）。空の成果物・入れ子の大きなフォルダ・読めない項目を除く合計を確かめる。
# {"責務":{"PackageSizeTest":"dir_size_bytes と /ops/package_describe の size_bytes の境界を確かめる"},
#  "処理":["空のフォルダは 0","入れ子の下のファイルも合計する","読めない項目（壊れたリンク・途中で消えたファイル）は数えない"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く"}}
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import serve_main  # noqa: E402


class PackageSizeTest(unittest.TestCase):
    # {"責務":{"test_empty_and_missing":"空のフォルダ・存在しない・文字列でない入力は 0 になる"}}
    def test_empty_and_missing(self):
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(serve_main.dir_size_bytes(root), 0)
            os.makedirs(os.path.join(root, "a", "b"))
            self.assertEqual(serve_main.dir_size_bytes(root), 0)  # 空のファイルも空の入れ子も 0
            Path(root, "empty.bin").write_bytes(b"")
            self.assertEqual(serve_main.dir_size_bytes(root), 0)
            self.assertEqual(serve_main.dir_size_bytes(os.path.join(root, "none")), 0)
            self.assertEqual(serve_main.dir_size_bytes(os.path.join(root, "empty.bin")), 0)  # ファイルはフォルダでない
            self.assertEqual(serve_main.dir_size_bytes(None), 0)
            self.assertEqual(serve_main.dir_size_bytes(""), 0)

    # {"責務":{"test_nested_large":"深い入れ子と大きなファイル（数 MiB）を正確に合計する"}}
    def test_nested_large(self):
        with tempfile.TemporaryDirectory() as root:
            deep = os.path.join(root, *"abcdefgh")
            os.makedirs(deep)
            Path(root, "top.bin").write_bytes(b"x" * 10)
            Path(deep, "big.bin").write_bytes(b"y" * (3 * 1024 * 1024 + 7))
            Path(root, "a", "mid.bin").write_bytes(b"z" * 5)
            self.assertEqual(serve_main.dir_size_bytes(root), 10 + 5 + 3 * 1024 * 1024 + 7)

    # {"責務":{"test_unreadable_items_excluded":"壊れたリンクと、大きさを取れなかったファイルを合計から除く"}}
    def test_unreadable_items_excluded(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root, "ok.bin").write_bytes(b"a" * 100)
            Path(root, "bad.bin").write_bytes(b"b" * 50)
            os.symlink(os.path.join(root, "nowhere"), os.path.join(root, "broken"))  # 行き先の無いリンク
            self.assertEqual(serve_main.dir_size_bytes(root), 100 + 50)
            real = os.path.getsize

            def flaky(p):
                if p.endswith("bad.bin"):
                    raise PermissionError("読めない")
                return real(p)

            with mock.patch.object(os.path, "getsize", side_effect=flaky):
                self.assertEqual(serve_main.dir_size_bytes(root), 100)

    # {"責務":{"test_symlinked_dir_not_followed":"フォルダへのリンクの先へは下りず、二重に数えない"}}
    def test_symlinked_dir_not_followed(self):
        with tempfile.TemporaryDirectory() as root, tempfile.TemporaryDirectory() as other:
            Path(other, "big.bin").write_bytes(b"q" * 1000)
            Path(root, "f.bin").write_bytes(b"1" * 3)
            os.symlink(other, os.path.join(root, "link"))
            self.assertEqual(serve_main.dir_size_bytes(root), 3)


if __name__ == "__main__":
    unittest.main()
