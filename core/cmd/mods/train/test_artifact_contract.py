# artifact_contract の試験。成果物メタ情報（#65）と契約（#81）の検査を、標準ライブラリの unittest で確かめる。
# {"責務":"validate_artifact・validate_recipe・check_all の正常系と異常系を試験する",
#  "処理":["正しい辞書が問題なしになることを確かめる","欠け・型の誤り・値の範囲外が問題になることを確かめる","不正な上位の型が ValueError になることを確かめる"],
#  "引数":{},
#  "戻り値":"unittest の結果",
#  "副作用":"なし",
#  "エラー":"試験の失敗は unittest が報告する"}
import unittest

import artifact_contract as ac


# 正しい成果物メタ情報の見本（試験の基準）
_GOOD_META = {
    "format": "safetensors",
    "params": 1000,
    "dtype": "fp16",
    "sha256": "a" * 64,
    "license": "apache-2.0",
}

# 正しいレシピの見本（試験の基準）
_GOOD_RECIPE = {
    "task": "text_classification",
    "dataset": {"name": "sample-set", "license": "cc-by-4.0"},
    "model": {"base": "small-encoder"},
    "steps": 100,
}


# {"責務":"成果物メタ情報の検査を試験する",
#  "処理":["正しい見本が問題なしになることを確かめる","欠け・型・範囲の誤りを確かめる"],
#  "引数":{},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"試験の失敗は assert が報告する"}
class ValidateArtifactTest(unittest.TestCase):

    # 正しい見本は問題が出ないことを確かめる
    def test_good_meta_has_no_problems(self):
        self.assertEqual(ac.validate_artifact(dict(_GOOD_META)), [])

    # 四つの形式がすべて通ることを確かめる
    def test_every_format_is_accepted(self):
        for fmt in ("safetensors", "gguf", "onnx", "pt"):
            meta = dict(_GOOD_META, format=fmt)
            self.assertEqual(ac.validate_artifact(meta), [], fmt)

    # 未対応の形式は問題になることを確かめる
    def test_unknown_format_is_a_problem(self):
        problems = ac.validate_artifact(dict(_GOOD_META, format="npz"))
        self.assertEqual(len(problems), 1)
        self.assertIn("format", problems[0])

    # params が 0 や負数の時は問題になることを確かめる
    def test_non_positive_params_is_a_problem(self):
        self.assertTrue(ac.validate_artifact(dict(_GOOD_META, params=0)))
        self.assertTrue(ac.validate_artifact(dict(_GOOD_META, params=-5)))

    # params に真偽値を入れた時は整数として扱わないことを確かめる
    def test_bool_params_is_a_problem(self):
        problems = ac.validate_artifact(dict(_GOOD_META, params=True))
        self.assertTrue(any("params" in p for p in problems))

    # sha256 が大文字や長さの違う時は問題になることを確かめる
    def test_bad_sha256_is_a_problem(self):
        self.assertTrue(ac.validate_artifact(dict(_GOOD_META, sha256="A" * 64)))
        self.assertTrue(ac.validate_artifact(dict(_GOOD_META, sha256="a" * 63)))

    # 必須の項目が欠けた時は、欠けた項目ごとに問題になることを確かめる
    def test_missing_keys_each_become_a_problem(self):
        problems = ac.validate_artifact({})
        self.assertEqual(len(problems), 5)
        for key in ("format", "params", "dtype", "sha256", "license"):
            self.assertTrue(any(key in p for p in problems), key)

    # license が空文字の時は問題になることを確かめる
    def test_empty_license_is_a_problem(self):
        self.assertTrue(ac.validate_artifact(dict(_GOOD_META, license="  ")))

    # dtype が列挙外の時は問題になることを確かめる
    def test_unknown_dtype_is_a_problem(self):
        self.assertTrue(ac.validate_artifact(dict(_GOOD_META, dtype="fp8")))

    # 辞書でない時は例外にせず一件の問題として返すことを確かめる
    def test_non_dict_meta_returns_one_problem(self):
        problems = ac.validate_artifact("not a dict")
        self.assertEqual(len(problems), 1)


# {"責務":"レシピ（課題・データ・モデル・手順数）の検査を試験する",
#  "処理":["正しい見本が問題なしになることを確かめる","欠け・型・範囲の誤りを確かめる"],
#  "引数":{},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"試験の失敗は assert が報告する"}
class ValidateRecipeTest(unittest.TestCase):

    # 正しい見本は問題が出ないことを確かめる
    def test_good_recipe_has_no_problems(self):
        self.assertEqual(ac.validate_recipe(dict(_GOOD_RECIPE)), [])

    # task が空文字の時は問題になることを確かめる
    def test_empty_task_is_a_problem(self):
        self.assertTrue(ac.validate_recipe(dict(_GOOD_RECIPE, task="")))

    # dataset が辞書でない時は問題になることを確かめる
    def test_dataset_not_dict_is_a_problem(self):
        self.assertTrue(ac.validate_recipe(dict(_GOOD_RECIPE, dataset="sample")))

    # dataset の name が欠けた時は問題になることを確かめる
    def test_dataset_missing_name_is_a_problem(self):
        problems = ac.validate_recipe(dict(_GOOD_RECIPE, dataset={"license": "mit"}))
        self.assertTrue(any("dataset.name" in p for p in problems))

    # model.base が欠けた時は問題になることを確かめる
    def test_model_missing_base_is_a_problem(self):
        problems = ac.validate_recipe(dict(_GOOD_RECIPE, model={}))
        self.assertTrue(any("model.base" in p for p in problems))

    # steps が 0 の時は問題になり、真偽値の True は整数として扱わないことを確かめる
    def test_steps_zero_and_bool_are_problems(self):
        self.assertTrue(ac.validate_recipe(dict(_GOOD_RECIPE, steps=0)))
        self.assertTrue(ac.validate_recipe(dict(_GOOD_RECIPE, steps=True)))

    # 辞書でない時は例外にせず一件の問題として返すことを確かめる
    def test_non_dict_recipe_returns_one_problem(self):
        self.assertEqual(len(ac.validate_recipe(None)), 1)


# {"責務":"check_all の合否と上位の型の扱いを試験する",
#  "処理":["両方正しい時に ok が真になることを確かめる","どちらかが誤る時に ok が偽で問題が付くことを確かめる","辞書でない引数が ValueError になることを確かめる"],
#  "引数":{},
#  "戻り値":"なし",
#  "副作用":"なし",
#  "エラー":"試験の失敗は assert が報告する"}
class CheckAllTest(unittest.TestCase):

    # 両方が正しい時は ok が真で問題が空であることを確かめる
    def test_both_good_is_ok(self):
        self.assertEqual(ac.check_all(dict(_GOOD_META), dict(_GOOD_RECIPE)),
                         {"ok": True, "problems": []})

    # 成果物だけ誤る時は ok が偽になり問題が付くことを確かめる
    def test_meta_problem_makes_not_ok(self):
        result = ac.check_all(dict(_GOOD_META, dtype="fp8"), dict(_GOOD_RECIPE))
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # レシピだけ誤る時も ok が偽になることを確かめる
    def test_recipe_problem_makes_not_ok(self):
        result = ac.check_all(dict(_GOOD_META), dict(_GOOD_RECIPE, steps=0))
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 1)

    # meta が辞書でない時は ValueError（日本語）になることを確かめる
    def test_non_dict_meta_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            ac.check_all([], dict(_GOOD_RECIPE))
        self.assertIn("meta", str(ctx.exception))

    # recipe が辞書でない時は ValueError（日本語）になることを確かめる
    def test_non_dict_recipe_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            ac.check_all(dict(_GOOD_META), "text")
        self.assertIn("recipe", str(ctx.exception))

    # 検査は引数の辞書を書き換えないことを確かめる
    def test_inputs_are_not_mutated(self):
        meta = {"format": "gguf"}
        recipe = {"task": "x"}
        ac.check_all(meta, recipe)
        self.assertEqual(meta, {"format": "gguf"})
        self.assertEqual(recipe, {"task": "x"})


if __name__ == "__main__":
    unittest.main()
