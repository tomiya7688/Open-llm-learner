# photo_tools の試験（U2205）。名前付け・一覧・色の変換と補正・色の名前・商品カタログを確かめ、顔のぼかしは Pillow があるときに確かめる。
# {"責務":{"test_photo_tools":"photo_tools の振る舞い（名前付けの計画と改名、一覧、CMYK、補正、色の名前、カタログ、ぼかし）を unittest で確かめる"},
#  "処理":["名前付けは計画の内容と、改名の衝突の拒否を確かめる","色の変換は既知の値と境界値を確かめる","ぼかしは Pillow があるときだけ確かめる（無い環境では未確認として報告する）"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"改名の試験だけ、このフォルダの中に一時フォルダを作って後で消す"}}
import os
import shutil
import sys
import tempfile
import unittest

import photo_tools

# 試験用の一時フォルダを作る場所（このファイルと同じフォルダ。/tmp は使わない）
HERE = os.path.dirname(os.path.abspath(__file__))

# Pillow が入っているか。無い時はぼかしの試験を失敗にせず、未確認として報告する
try:
    import PIL  # noqa: F401
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False


# {"責務":{"_report_unconfirmed":"Pillow が無いためぼかしの試験を未確認にしたことを標準エラーに出す"},"引数":{"name":"未確認の試験名"},
#  "戻り値":"なし","エラー":"なし","副作用":{"ファイル":"標準エラーへの出力だけ"}}
def _report_unconfirmed(name):
    print("未確認: {} は Pillow が無いため実行していません（pip install -r requirements-image.txt）".format(name), file=sys.stderr)


class PlanPhotoNamesTest(unittest.TestCase):
    # {"責務":{"test_natural_order":"数字を数として自然順に並べ、連番と拡張子を振ることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_natural_order_and_extension(self):
        pairs = photo_tools.plan_photo_names(["IMG10.jpg", "IMG2.JPG", "a.png"], "trip")
        self.assertEqual(
            pairs,
            [("a.png", "trip_001.png"), ("IMG2.JPG", "trip_002.JPG"), ("IMG10.jpg", "trip_003.jpg")],
        )

    # {"責務":{"test_order_and_width":"自然順を無効にした並びと、開始値・桁数の指定を確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_keep_order_start_and_width(self):
        pairs = photo_tools.plan_photo_names(["b.jpg", "a.jpg"], "p", start=7, width=2, sort_names=False)
        self.assertEqual(pairs, [("b.jpg", "p_07.jpg"), ("a.jpg", "p_08.jpg")])

    # {"責務":{"test_reject_bad_input":"重複・区切り記号・空の接頭語・不正な引数を ValueError にすることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_reject_bad_input(self):
        with self.assertRaises(ValueError):
            photo_tools.plan_photo_names(["a.jpg", "a.jpg"], "p")
        with self.assertRaises(ValueError):
            photo_tools.plan_photo_names(["dir/a.jpg"], "p")
        with self.assertRaises(ValueError):
            photo_tools.plan_photo_names(["a.jpg"], "  ")
        with self.assertRaises(ValueError):
            photo_tools.plan_photo_names(["a.jpg"], "p", width=0)
        with self.assertRaises(ValueError):
            photo_tools.plan_photo_names(["a.jpg"], "p", start=True)


class ApplyPhotoRenamesTest(unittest.TestCase):
    # {"責務":{"setUp":"試験用の一時フォルダを作る（このフォルダの中だけを使う）"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"一時フォルダを作る"}}
    def setUp(self):
        self.dir = tempfile.mkdtemp(dir=HERE)

    # {"責務":{"tearDown":"試験用の一時フォルダを消す"},"引数":{},"戻り値":"なし","エラー":"なし",
    #  "副作用":{"ファイル":"一時フォルダを消す"}}
    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    # {"責務":{"test_rename_and_swap":"新旧の名前が入れ替わる改名でも、全部が正しく改名されることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"一時フォルダの中のファイル名を変える"}}
    def test_rename_and_swap(self):
        for name in ("x.txt", "y.txt"):
            with open(os.path.join(self.dir, name), "w", encoding="utf-8") as fh:
                fh.write(name)
        photo_tools.apply_photo_renames(self.dir, [("x.txt", "y.txt"), ("y.txt", "x.txt")])
        with open(os.path.join(self.dir, "y.txt"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "x.txt")
        with open(os.path.join(self.dir, "x.txt"), encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "y.txt")

    # {"責務":{"test_conflict_does_nothing":"改名の対象外の既存ファイルと衝突する時は、何も改名せず ValueError にすることを確かめる"},
    #  "引数":{},"戻り値":"なし","エラー":"なし","副作用":{"ファイル":"一時フォルダの中のファイルを作る"}}
    def test_conflict_does_nothing(self):
        for name in ("a.jpg", "keep.jpg"):
            open(os.path.join(self.dir, name), "w", encoding="utf-8").close()
        with self.assertRaises(ValueError):
            photo_tools.apply_photo_renames(self.dir, [("a.jpg", "keep.jpg")])
        self.assertTrue(os.path.isfile(os.path.join(self.dir, "a.jpg")))


class HexAndCmykTest(unittest.TestCase):
    # {"責務":{"test_hex":"16 進数の色の往復と 3 桁の書式を確かめる"},"引数":{},"戻り値":"なし","エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_hex(self):
        self.assertEqual(photo_tools.hex_to_rgb("#F80"), (255, 136, 0))
        self.assertEqual(photo_tools.hex_to_rgb("#ff8800"), (255, 136, 0))
        self.assertEqual(photo_tools.rgb_to_hex((255, 136, 0)), "#FF8800")
        with self.assertRaises(ValueError):
            photo_tools.hex_to_rgb("#GGGGGG")
        with self.assertRaises(ValueError):
            photo_tools.hex_to_rgb("#FF8800\n")

    # {"責務":{"test_cmyk_known_values":"既知の色（赤・黒・白・灰色）の CMYK の値を確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_cmyk_known_values(self):
        self.assertEqual(photo_tools.rgb_to_cmyk((255, 0, 0)), (0.0, 100.0, 100.0, 0.0))
        self.assertEqual(photo_tools.rgb_to_cmyk((0, 0, 0)), (0.0, 0.0, 0.0, 100.0))
        self.assertEqual(photo_tools.rgb_to_cmyk((255, 255, 255)), (0.0, 0.0, 0.0, 0.0))
        self.assertEqual(photo_tools.rgb_to_cmyk((128, 128, 128)), (0.0, 0.0, 0.0, 49.8))

    # {"責務":{"test_cmyk_range":"CMYK の各値が 0 から 100 の範囲に収まり、範囲外の RGB を拒否することを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_cmyk_range_and_reject(self):
        for rgb in ((1, 2, 3), (200, 10, 90), (255, 255, 0)):
            for value in photo_tools.rgb_to_cmyk(rgb):
                self.assertTrue(0.0 <= value <= 100.0)
        with self.assertRaises(ValueError):
            photo_tools.rgb_to_cmyk((256, 0, 0))
        with self.assertRaises(ValueError):
            photo_tools.rgb_to_cmyk((True, 0, 0))


class CorrectColorTest(unittest.TestCase):
    # {"責務":{"test_identity_and_clamp":"係数 1.0 では変わらず、範囲外には 0 と 255 に収まることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_identity_and_clamp(self):
        self.assertEqual(photo_tools.correct_color((10, 128, 250)), (10, 128, 250))
        self.assertEqual(photo_tools.correct_color((200, 100, 10), brightness=3.0), (255, 255, 30))
        self.assertEqual(photo_tools.correct_color((0, 0, 0), brightness=0.0), (0, 0, 0))

    # {"責務":{"test_contrast":"コントラストを上げると中央値から離れ、0 にすると灰色になることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_contrast(self):
        self.assertEqual(photo_tools.correct_color((192, 64, 128), contrast=2.0), (255, 0, 128))
        self.assertEqual(photo_tools.correct_color((10, 200, 30), contrast=0.0), (128, 128, 128))
        with self.assertRaises(ValueError):
            photo_tools.correct_color((1, 2, 3), brightness=-1)


class NearestColorNameTest(unittest.TestCase):
    # {"責務":{"test_default_palette":"既定の一覧で近い色の名前が返ることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_default_palette(self):
        self.assertEqual(photo_tools.nearest_color_name((250, 5, 5))[0], "赤")
        self.assertEqual(photo_tools.nearest_color_name((0, 0, 0)), ("黒", 0.0))
        self.assertEqual(photo_tools.nearest_color_name((255, 255, 255))[0], "白")

    # {"責務":{"test_custom_palette":"利用者が渡した一覧を使い、空の一覧や不正な色を拒否することを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_custom_palette(self):
        palette = {"淡い緑": "#90EE90", "濃い緑": "#006400"}
        self.assertEqual(photo_tools.nearest_color_name((100, 200, 100), palette)[0], "淡い緑")
        with self.assertRaises(ValueError):
            photo_tools.nearest_color_name((1, 2, 3), {})
        with self.assertRaises(ValueError):
            photo_tools.nearest_color_name((1, 2, 3), {"x": "red"})


class PhotoListTest(unittest.TestCase):
    # {"責務":{"test_table":"番号・ファイル名・幅×高さ・撮影日の表と合計の行を作り、| をエスケープすることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_table(self):
        text = photo_tools.make_photo_list(
            [{"name": "a|b.jpg", "width": 640, "height": 480, "taken": "2026-01-02"}, {"name": "c.png", "width": 10, "height": 20}]
        )
        self.assertIn("| 1 | a\\|b.jpg | 640×480 | 2026-01-02 |", text)
        self.assertIn("| 2 | c.png | 10×20 |  |", text)
        self.assertTrue(text.endswith("合計 2 枚"))

    # {"責務":{"test_reject_bad_photo":"幅や高さが不正な項目を ValueError にすることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_reject_bad_photo(self):
        with self.assertRaises(ValueError):
            photo_tools.make_photo_list([{"name": "a.jpg", "width": 0, "height": 1}])
        with self.assertRaises(ValueError):
            photo_tools.make_photo_list([{"name": "", "width": 1, "height": 1}])


class CatalogTest(unittest.TestCase):
    # {"責務":{"test_catalog_escape":"商品の値を HTML にエスケープし、相対パスの写真を並べることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_catalog_escape(self):
        text = photo_tools.build_catalog_html(
            "夏の品", [{"name": "<帽子>", "price": "1,000円", "image": "img/hat.jpg", "description": "a & b"}]
        )
        self.assertIn('<img src="img/hat.jpg" alt="&lt;帽子&gt;">', text)
        self.assertIn("<h2>&lt;帽子&gt;</h2>", text)
        self.assertIn("a &amp; b", text)
        self.assertIn('<meta charset="utf-8">', text)

    # {"責務":{"test_catalog_reject_external_image":"外部の場所・絶対パス・親フォルダへの参照を拒否することを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_catalog_reject_external_image(self):
        for image in ("https://example.com/a.jpg", "/abs/a.jpg", "../a.jpg"):
            with self.assertRaises(ValueError):
                photo_tools.build_catalog_html("t", [{"name": "n", "image": image}])


class BlurRegionsTest(unittest.TestCase):
    # Pillow が無い時は失敗にせず未確認として報告する。以下の試験は Pillow があるときだけ中身を確かめる。

    # {"責務":{"_checker":"白と黒の市松模様の画像を作る（ぼかしの効果を見るための素材）"},"引数":{"size":"画像の一辺の大きさ"},
    #  "戻り値":"PIL の Image","エラー":"Pillow が無い時は ImportError","副作用":{"ファイル":"なし"}}
    def _checker(self, size):
        from PIL import Image

        img = Image.new("RGB", (size, size), (255, 255, 255))
        for y in range(size):
            for x in range(size):
                if (x // 2 + y // 2) % 2:
                    img.putpixel((x, y), (0, 0, 0))
        return img

    # {"責務":{"test_blur_only_region":"指定した領域だけが変わり、領域の外と入力の画像は変わらないことを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_blur_only_region(self):
        if not PILLOW_AVAILABLE:
            _report_unconfirmed("ぼかしの試験")
            return
        src = self._checker(40)
        before = src.tobytes()
        out = photo_tools.blur_regions(src, [(10, 10, 20, 20)], radius=3)
        self.assertEqual(src.tobytes(), before)
        # 領域の外は同じ画素のまま
        for y in range(40):
            for x in range(40):
                if not (10 <= x < 30 and 10 <= y < 30):
                    self.assertEqual(out.getpixel((x, y)), src.getpixel((x, y)))
        # 領域の中は市松が消えて、灰色に近づく
        centre = out.getpixel((20, 20))
        self.assertNotIn(centre, ((0, 0, 0), (255, 255, 255)))

    # {"責務":{"test_blur_file_roundtrip":"画像ファイルを読んでぼかし、別の PNG ファイルに保存できることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"このフォルダの中に一時フォルダを作り、後で消す"}}
    def test_blur_file_roundtrip(self):
        if not PILLOW_AVAILABLE:
            _report_unconfirmed("ぼかしのファイル試験")
            return
        from PIL import Image

        folder = tempfile.mkdtemp(dir=HERE)
        try:
            src = os.path.join(folder, "in.png")
            dst = os.path.join(folder, "out.png")
            self._checker(30).save(src, format="PNG")
            self.assertEqual(photo_tools.blur_regions_in_file(src, dst, [(0, 0, 30, 30)], radius=2), dst)
            with Image.open(dst) as saved:
                self.assertEqual(saved.size, (30, 30))
        finally:
            shutil.rmtree(folder, ignore_errors=True)

    # {"責務":{"test_reject_bad_region":"画像の外にはみ出す領域や形式の違う領域を ValueError にすることを確かめる"},"引数":{},"戻り値":"なし",
    #  "エラー":"なし","副作用":{"ファイル":"なし"}}
    def test_reject_bad_region(self):
        if not PILLOW_AVAILABLE:
            _report_unconfirmed("ぼかしの領域の試験")
            return
        src = self._checker(10)
        with self.assertRaises(ValueError):
            photo_tools.blur_regions(src, [(5, 5, 10, 10)])
        with self.assertRaises(ValueError):
            photo_tools.blur_regions(src, [(0, 0, 0, 5)])
        with self.assertRaises(ValueError):
            photo_tools.blur_regions(src, [(0, 0, 5)])
        with self.assertRaises(ValueError):
            photo_tools.blur_regions(src, [(0, 0, 5, 5)], radius=0)


if __name__ == "__main__":
    unittest.main()
