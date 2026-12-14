# survey_tools の試験（U2206）。件数と割合、意見の集計、クロス集計、IQR の外れ値、折れ線 SVG、学習時間、有効数字を確かめる。
# {"責務":{"test_survey_tools":"データ分析の部品の計算結果と入力の拒否を確かめる"},
#  "処理":["件数と割合の丸めを確かめる","複数回答の集計を確かめる","クロス集計と IQR の外れ値を確かめる","折れ線 SVG と学習時間の記録を確かめる","有効数字の整形と入力の拒否を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":{"ファイル":"なし"}}
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import survey_tools  # noqa: E402


class CountAnswersTest(unittest.TestCase):
    # {"責務":{"CountAnswersTest":"一つ選ぶ回答の件数と割合の集計を確かめる"},"処理":["件数と割合を確かめる","選択肢の指定と拒否を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_counts_and_share(self):
        # 件数と割合（小数第一位で四捨五入）。出現順で並ぶ
        result = survey_tools.count_answers(["はい", "いいえ", "はい", "はい", "わからない", "いいえ"])
        self.assertEqual(result["件数合計"], 6)
        rows = {row["項目"]: row for row in result["内訳"]}
        self.assertEqual(rows["はい"]["件数"], 3)
        self.assertEqual(rows["はい"]["表示"], "50.0%")
        self.assertEqual(rows["わからない"]["表示"], "16.7%")
        self.assertEqual([row["項目"] for row in result["内訳"]], ["はい", "いいえ", "わからない"])

    def test_choices_order_and_zero_count(self):
        # 選択肢を渡すと、その順で並び、回答が無い項目は 0 件として出す
        result = survey_tools.count_answers(["b", "b"], choices=["a", "b"])
        self.assertEqual([row["項目"] for row in result["内訳"]], ["a", "b"])
        self.assertEqual(result["内訳"][0]["件数"], 0)
        self.assertEqual(result["内訳"][1]["表示"], "100.0%")

    def test_rejections(self):
        # 空、文字列そのもの、選択肢にない回答、選択肢の重複は ValueError
        with self.assertRaises(ValueError):
            survey_tools.count_answers([])
        with self.assertRaises(ValueError):
            survey_tools.count_answers("abc")
        with self.assertRaises(ValueError):
            survey_tools.count_answers(["a", 1])
        with self.assertRaises(ValueError):
            survey_tools.count_answers(["x"], choices=["a", "b"])
        with self.assertRaises(ValueError):
            survey_tools.count_answers(["a"], choices=["a", "a"])


class TallyOpinionsTest(unittest.TestCase):
    # {"責務":{"TallyOpinionsTest":"複数回答の意見の集計を確かめる"},"処理":["回答者単位で数えることを確かめる","不正な入力を拒否する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_counts_each_person_once(self):
        # 同じ人が同じ項目を二度選んでも一回として数え、割合は回答者数で割る
        result = survey_tools.tally_opinions([["a", "a", "b"], ["b"], []])
        self.assertEqual(result["回答者数"], 3)
        rows = {row["項目"]: row for row in result["内訳"]}
        self.assertEqual(rows["a"]["件数"], 1)
        self.assertEqual(rows["b"]["件数"], 2)
        self.assertEqual(rows["b"]["表示"], "66.7%")

    def test_rejections(self):
        # 回答者が空、文字列の回答、選択肢にない項目は ValueError
        with self.assertRaises(ValueError):
            survey_tools.tally_opinions([])
        with self.assertRaises(ValueError):
            survey_tools.tally_opinions(["ab"])
        with self.assertRaises(ValueError):
            survey_tools.tally_opinions([["z"]], choices=["a"])


class CrossTabTest(unittest.TestCase):
    # {"責務":{"CrossTabTest":"クロス集計の表と合計を確かめる"},"処理":["セルと合計を確かめる","不正な組を拒否する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_table_and_totals(self):
        # 行と列の出現順、セルの件数、行合計・列合計・総数
        result = survey_tools.cross_tab([("男", "賛成"), ("女", "反対"), ("男", "反対"), ("男", "賛成")])
        self.assertEqual(result["行"], ["男", "女"])
        self.assertEqual(result["列"], ["賛成", "反対"])
        self.assertEqual(result["表"], [[2, 1], [0, 1]])
        self.assertEqual(result["行合計"], [3, 1])
        self.assertEqual(result["列合計"], [2, 2])
        self.assertEqual(result["総数"], 4)

    def test_rejections(self):
        # 空、組の長さ違い、文字列の組は ValueError
        with self.assertRaises(ValueError):
            survey_tools.cross_tab([])
        with self.assertRaises(ValueError):
            survey_tools.cross_tab([("a",)])
        with self.assertRaises(ValueError):
            survey_tools.cross_tab(["ab"])


class IqrOutliersTest(unittest.TestCase):
    # {"責務":{"IqrOutliersTest":"四分位の範囲による外れ値の検出を確かめる"},"処理":["四分位と外れ値の位置を確かめる","件数・係数の拒否を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_detects_outlier_with_position(self):
        # 1 から 10 の並びに 100 を加えると、100 だけが外れ値になり、元の位置を返す
        values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 100]
        result = survey_tools.iqr_outliers(values)
        self.assertAlmostEqual(result["第1四分位"], 3.25)
        self.assertAlmostEqual(result["第3四分位"], 7.75)
        self.assertAlmostEqual(result["四分位範囲"], 4.5)
        self.assertAlmostEqual(result["上限"], 14.5)
        self.assertEqual(result["外れ値の位置"], [9])
        self.assertEqual(result["外れ値"], [100])

    def test_no_outlier_and_custom_k(self):
        # 外れ値が無い並び。係数 k を小さくすると、同じ並びでも外れ値が出る
        values = [10, 11, 12, 13, 14]
        self.assertEqual(survey_tools.iqr_outliers(values)["外れ値"], [])
        # 係数 0 では範囲が Q1（2）と Q3（4）の間だけになり、1 と 20 が外れ値（位置は 0 と 4）
        zero_k = survey_tools.iqr_outliers([1, 2, 3, 4, 20], k=0)
        self.assertEqual(zero_k["外れ値"], [1, 20])
        self.assertEqual(zero_k["外れ値の位置"], [0, 4])

    def test_rejections(self):
        # 4 件未満、NaN、負の係数、bool は ValueError
        with self.assertRaises(ValueError):
            survey_tools.iqr_outliers([1, 2, 3])
        with self.assertRaises(ValueError):
            survey_tools.iqr_outliers([1, 2, 3, float("nan")])
        with self.assertRaises(ValueError):
            survey_tools.iqr_outliers([1, 2, 3, 4], k=-1)
        with self.assertRaises(ValueError):
            survey_tools.iqr_outliers([1, 2, 3, True])


class LineChartSvgTest(unittest.TestCase):
    # {"責務":{"LineChartSvgTest":"折れ線 SVG の描画と入力の拒否を確かめる"},"処理":["点と線の要素数を確かめる","エスケープと入力の拒否を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_points_and_polyline(self):
        # 点（circle）の数は値の件数と同じ。線は一本（polyline）
        svg = survey_tools.line_chart_svg(["1月", "2月", "3月"], [3, -1, 2.5], "推移")
        self.assertTrue(svg.startswith("<svg"))
        self.assertTrue(svg.endswith("</svg>"))
        self.assertEqual(svg.count("<circle"), 3)
        self.assertEqual(svg.count("<polyline"), 1)
        self.assertIn("推移", svg)

    def test_title_and_label_escaped(self):
        # 文字の XML エスケープ
        svg = survey_tools.line_chart_svg(["<a>"], [1], "A<B & C")
        self.assertIn("A&lt;B &amp; C", svg)
        self.assertIn("&lt;a&gt;", svg)
        self.assertNotIn("<a>", svg)

    def test_same_values_do_not_divide_by_zero(self):
        # 全部同じ値でも描ける（縦の幅を 0 にしない）
        svg = survey_tools.line_chart_svg(["a", "b"], [0, 0], "表")
        self.assertEqual(svg.count("<circle"), 2)

    def test_rejections(self):
        # 長さ違い、空、NaN は ValueError
        with self.assertRaises(ValueError):
            survey_tools.line_chart_svg(["a", "b"], [1], "表")
        with self.assertRaises(ValueError):
            survey_tools.line_chart_svg([], [], "表")
        with self.assertRaises(ValueError):
            survey_tools.line_chart_svg(["a"], [float("nan")], "表")


class StudyTimeTest(unittest.TestCase):
    # {"責務":{"StudyTimeTest":"学習時間の記録と合計を確かめる"},"処理":["記録を加えても元の一覧が変わらないことを確かめる","日別と合計を確かめる","日付と分の拒否を確かめる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_record_does_not_mutate_and_totals(self):
        # 記録は新しい list を返し、元の一覧は変えない。日別は同じ日を足し、日付の昇順にする
        original = []
        first = survey_tools.record_study_time(original, "2026-03-02", 65)
        second = survey_tools.record_study_time(first, "2026-03-01", 30)
        third = survey_tools.record_study_time(second, "2026-03-02", 60)
        self.assertEqual(original, [])
        self.assertEqual(len(third), 3)
        result = survey_tools.total_study_time(third)
        self.assertEqual([d["日付"] for d in result["日別"]], ["2026-03-01", "2026-03-02"])
        self.assertEqual(result["日別"][1]["分"], 125)
        self.assertEqual(result["日別"][1]["表示"], "2時間5分")
        self.assertEqual(result["合計"], 155)
        self.assertEqual(result["表示"], "2時間35分")

    def test_rejections(self):
        # 日付の形、実在しない日、分の範囲、bool、records の不正は ValueError
        with self.assertRaises(ValueError):
            survey_tools.record_study_time([], "2026/03/01", 10)
        with self.assertRaises(ValueError):
            survey_tools.record_study_time([], "2026-02-30", 10)
        with self.assertRaises(ValueError):
            survey_tools.record_study_time([], "2026-03-01", 1441)
        with self.assertRaises(ValueError):
            survey_tools.record_study_time([], "2026-03-01", -1)
        with self.assertRaises(ValueError):
            survey_tools.record_study_time([], "2026-03-01", True)
        with self.assertRaises(ValueError):
            survey_tools.total_study_time(["2026-03-01"])


class FormatSignificantTest(unittest.TestCase):
    # {"責務":{"FormatSignificantTest":"有効数字の整形と入力の拒否を確かめる"},"処理":["桁数どおりの整形を確かめる","繰り上がりと指数の大きさを確かめる","不正な入力を拒否する"],"引数":{},"戻り値":{},"副作用":{}}

    def test_digits(self):
        # 桁数どおりに残す。指数表記にはしない
        self.assertEqual(survey_tools.format_significant(0.000123456, 3), "0.000123")
        self.assertEqual(survey_tools.format_significant(1234.5, 2), "1200")
        self.assertEqual(survey_tools.format_significant(-0.04567, 2), "-0.046")
        # 有効数字 3 桁の 5 は、末尾の 0 を残して 5.00 とする
        self.assertEqual(survey_tools.format_significant(5, 3), "5.00")

    def test_carry_keeps_digits(self):
        # 9.96 を 2 桁にすると 10（小数第一位まで残す）。桁の数は保たれる
        self.assertEqual(survey_tools.format_significant(9.96, 2), "10")
        self.assertEqual(survey_tools.format_significant(9.996, 3), "10.0")

    def test_zero_and_rejections(self):
        # 0 は "0"。桁数が 1 未満、NaN、bool は ValueError
        self.assertEqual(survey_tools.format_significant(0, 3), "0")
        with self.assertRaises(ValueError):
            survey_tools.format_significant(1.5, 0)
        with self.assertRaises(ValueError):
            survey_tools.format_significant(float("inf"), 2)
        with self.assertRaises(ValueError):
            survey_tools.format_significant(True, 2)


if __name__ == "__main__":
    unittest.main()
