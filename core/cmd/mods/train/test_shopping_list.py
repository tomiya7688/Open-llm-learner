import unittest

from shopping_list import aggregate_shopping


# {
#   "責務": {"TestAggregateShopping": "aggregate_shopping の集計結果と拒否条件を確かめる"},
#   "処理": ["名前の正規化と合計を確かめる", "単位による行の分かれ方を確かめる", "並び順を確かめる", "不正な入力の拒否を確かめる"]
# }
class TestAggregateShopping(unittest.TestCase):

    # {
    #   "責務": {"test_merges_same_name_and_unit": "名前と単位が同じ材料の分量を合計する"},
    #   "処理": ["同じ材料を 2 つのレシピに入れる", "合計された 1 行になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_merges_same_name_and_unit(self):
        recipes = [
            [{"name": "卵", "amount": 2, "unit": "個"}],
            [{"name": "卵", "amount": 1.5, "unit": "個"}],
        ]
        self.assertEqual(
            aggregate_shopping(recipes),
            [{"name": "卵", "amount": 3.5, "unit": "個"}],
        )

    # {
    #   "責務": {"test_name_ignores_outer_spaces_and_case": "名前の前後の空白と大文字小文字を無視して合計する"},
    #   "処理": ["空白と大小の違う同じ名前を入れる", "1 行にまとまることを確かめる", "表示名が最初の綴りになることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_name_ignores_outer_spaces_and_case(self):
        recipes = [
            [{"name": "  Apple ", "amount": 1, "unit": "個"}],
            [{"name": "apple", "amount": 2, "unit": "個"}],
        ]
        result = aggregate_shopping(recipes)
        self.assertEqual(result, [{"name": "Apple", "amount": 3, "unit": "個"}])

    # {
    #   "責務": {"test_different_units_are_separate_rows": "単位が違えば別の行にする"},
    #   "処理": ["同じ名前で単位が違う材料を入れる", "2 行に分かれることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_different_units_are_separate_rows(self):
        recipes = [
            [{"name": "砂糖", "amount": 100, "unit": "g"}],
            [{"name": "砂糖", "amount": 1, "unit": "大さじ"}],
        ]
        result = aggregate_shopping(recipes)
        # 同じ名前の行は単位の昇順（"g" は "大さじ" より前）
        self.assertEqual(
            result,
            [
                {"name": "砂糖", "amount": 100, "unit": "g"},
                {"name": "砂糖", "amount": 1, "unit": "大さじ"},
            ],
        )

    # {
    #   "責務": {"test_sorted_by_name_ascending": "結果が名前の昇順に並ぶことを確かめる"},
    #   "処理": ["順不同の材料を入れる", "名前の昇順になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_sorted_by_name_ascending(self):
        recipes = [
            [
                {"name": "玉ねぎ", "amount": 1, "unit": "個"},
                {"name": "にんじん", "amount": 2, "unit": "本"},
                {"name": "Banana", "amount": 3, "unit": "本"},
            ]
        ]
        names = [row["name"] for row in aggregate_shopping(recipes)]
        self.assertEqual(names, ["Banana", "にんじん", "玉ねぎ"])

    # {
    #   "責務": {"test_accepts_tuples_and_empty_input": "列としてタプルを受け付け、空の入力には空の結果を返す"},
    #   "処理": ["タプルの入力を集計する", "空のレシピ列で空の結果になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_accepts_tuples_and_empty_input(self):
        recipes = (({"name": "塩", "amount": 0, "unit": "g"},),)
        self.assertEqual(aggregate_shopping(recipes), [{"name": "塩", "amount": 0, "unit": "g"}])
        self.assertEqual(aggregate_shopping([]), [])

    # {
    #   "責務": {"test_rejects_bad_amount": "負・NaN・無限大・bool・数でない分量を拒否する"},
    #   "処理": ["不正な分量を順に入れる", "どれも ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_bad_amount(self):
        bad_amounts = [-1, float("nan"), float("inf"), float("-inf"), True, False, "2", None]
        for amount in bad_amounts:
            with self.subTest(amount=amount):
                recipes = [[{"name": "卵", "amount": amount, "unit": "個"}]]
                with self.assertRaises(ValueError):
                    aggregate_shopping(recipes)

    # {
    #   "責務": {"test_rejects_empty_unit": "空の単位（空白だけを含む）を拒否する"},
    #   "処理": ["空と空白だけの単位を入れる", "ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_empty_unit(self):
        for unit in ["", "   "]:
            with self.subTest(unit=unit):
                with self.assertRaises(ValueError):
                    aggregate_shopping([[{"name": "卵", "amount": 1, "unit": unit}]])

    # {
    #   "責務": {"test_rejects_bad_containers": "レシピ・レシピの中身・材料の型の違いを拒否する"},
    #   "処理": ["レシピ列が列でない場合を確かめる", "レシピが列でない場合を確かめる", "材料が dict でない場合を確かめる", "必須キーが無い場合を確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_bad_containers(self):
        ingredient = {"name": "卵", "amount": 1, "unit": "個"}
        with self.assertRaises(ValueError):
            aggregate_shopping({"name": "卵"})
        with self.assertRaises(ValueError):
            aggregate_shopping(["卵"])
        with self.assertRaises(ValueError):
            aggregate_shopping([ingredient])
        with self.assertRaises(ValueError):
            aggregate_shopping([["卵"]])
        with self.assertRaises(ValueError):
            aggregate_shopping([[ingredient, ["卵"]]])
        with self.assertRaises(ValueError):
            aggregate_shopping([[{"name": "卵", "amount": 1}]])

    # {
    #   "責務": {"test_rejects_bad_name": "文字列でない名前と空の名前を拒否する"},
    #   "処理": ["数値の名前を入れる", "空白だけの名前を入れる", "ValueError になることを確かめる"],
    #   "引数": {},
    #   "戻り値": []
    # }
    def test_rejects_bad_name(self):
        with self.assertRaises(ValueError):
            aggregate_shopping([[{"name": 1, "amount": 1, "unit": "個"}]])
        with self.assertRaises(ValueError):
            aggregate_shopping([[{"name": "  ", "amount": 1, "unit": "個"}]])


    # 材料が 0 件のレシピだけ、または空のレシピが混ざっても、集計は空の結果か残りの材料だけになる
    def test_empty_ingredient_lists(self):
        self.assertEqual(aggregate_shopping([[], []]), [])
        self.assertEqual(
            aggregate_shopping([[], [{"name": "卵", "amount": 1, "unit": "個"}]]),
            [{"name": "卵", "amount": 1, "unit": "個"}],
        )

    # 分量 0 の材料は行として残り、0 同士や 0.0 との合計も 0 になることを確かめる
    def test_zero_amount_is_kept_and_summed(self):
        recipes = [
            [{"name": "塩", "amount": 0, "unit": "g"}],
            [{"name": "塩", "amount": 0.0, "unit": "g"}],
        ]
        self.assertEqual(aggregate_shopping(recipes), [{"name": "塩", "amount": 0, "unit": "g"}])

    # 単位の前後の空白は無視して同じ行にまとまり、名前の前後の改行や空白も除かれることを確かめる
    def test_unit_and_name_outer_whitespace_merge(self):
        recipes = [
            [{"name": "\tApple\n", "amount": 1, "unit": "g "}],
            [{"name": "apple", "amount": 2, "unit": "g"}],
        ]
        self.assertEqual(aggregate_shopping(recipes), [{"name": "Apple", "amount": 3, "unit": "g"}])


if __name__ == "__main__":
    unittest.main()
