"""method_registry.py の単体試験です。"""

import copy
import unittest

import method_registry


# {"責務":"試験で使う契約の例を作る","処理":["テキストを読んでトークンを出す手法の契約を返す"],"引数":{},"戻り値":"契約の辞書","副作用":"なし","エラー":"なし"}
def _tokenizer_contract():
    return {"inputs": {"text": "text"}, "outputs": {"tokens": "tokens"}}


# {"責務":"試験で使う契約の例を作る","処理":["トークンを受けてスコアを出す手法の契約を返す"],"引数":{},"戻り値":"契約の辞書","副作用":"なし","エラー":"なし"}
def _scorer_contract():
    return {"inputs": {"tokens": "tokens"}, "outputs": {"score": "score"}}


# {"責務":"試験で使う登録簿を作る","処理":["二つの手法を登録した登録簿を返す"],"引数":{},"戻り値":"登録簿の辞書","副作用":"なし","エラー":"登録に失敗した場合は例外が伝わる"}
def _sample_registry():
    registry = method_registry.register({}, "tokenizer", _tokenizer_contract())
    return method_registry.register(registry, "scorer", _scorer_contract())


class MethodRegistryTest(unittest.TestCase):

    # {"責務":"register が新しい登録簿を返し、元を変えないことを検証する","処理":["登録後の登録簿に名前があることを確かめる","元の登録簿が空のままかを確かめる"],"引数":{},"戻り値":"なし","エラー":"期待と違う場合は失敗する"}
    def test_register_returns_new_registry_without_mutation(self):
        original = {}
        new = method_registry.register(original, "tokenizer", _tokenizer_contract())
        self.assertIn("tokenizer", new)
        self.assertEqual(original, {})

    # {"責務":"契約が複製され、元の辞書と共有されないことを検証する","処理":["契約を変えた後も登録簿の中身が変わらないかを確かめる"],"引数":{},"戻り値":"なし","エラー":"共有されていた場合は失敗する"}
    def test_register_copies_contract(self):
        contract = _tokenizer_contract()
        registry = method_registry.register({}, "tokenizer", contract)
        contract["inputs"]["text"] = "file"
        self.assertEqual(registry["tokenizer"]["inputs"]["text"], "text")

    # {"責務":"重複した名前の拒否を検証する","処理":["同じ名前を二度登録すると ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_duplicate_name_raises(self):
        registry = method_registry.register({}, "tokenizer", _tokenizer_contract())
        with self.assertRaises(ValueError):
            method_registry.register(registry, "tokenizer", _tokenizer_contract())

    # {"責務":"未知の型の拒否を検証する","処理":["型 json を入力に使うと ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_unknown_type_raises(self):
        bad = {"inputs": {"text": "json"}, "outputs": {}}
        with self.assertRaises(ValueError):
            method_registry.register({}, "bad", bad)

    # {"責務":"出力側の未知の型の拒否を検証する","処理":["出力の型が数値の時に ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_non_string_output_type_raises(self):
        bad = {"inputs": {}, "outputs": {"score": 1}}
        with self.assertRaises(ValueError):
            method_registry.register({}, "bad", bad)

    # {"責務":"契約の欠けを検証する","処理":["outputs が無い契約で ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_contract_missing_outputs_raises(self):
        with self.assertRaises(ValueError):
            method_registry.register({}, "bad", {"inputs": {}})

    # {"責務":"空の名前の拒否を検証する","処理":["空文字の名前で ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_empty_name_raises(self):
        with self.assertRaises(ValueError):
            method_registry.register({}, "", _tokenizer_contract())

    # {"責務":"許される五つの型をすべて登録できることを検証する","処理":["五つの型を端子に持つ契約を登録できるかを確かめる"],"引数":{},"戻り値":"なし","エラー":"登録できない型があれば失敗する"}
    def test_all_allowed_types_accepted(self):
        contract = {
            "inputs": {"a": "text", "b": "tokens", "c": "vector"},
            "outputs": {"d": "score", "e": "file"},
        }
        registry = method_registry.register({}, "all", contract)
        self.assertEqual(registry["all"]["outputs"]["e"], "file")

    # {"責務":"接続できる型一致の場合を検証する","処理":["出力 tokens と入力 tokens の接続が ok になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"ok でない場合は失敗する"}
    def test_connection_with_matching_types_is_ok(self):
        result = method_registry.check_connection(_sample_registry(), "tokenizer", "tokens", "scorer", "tokens")
        self.assertTrue(result["ok"])

    # {"責務":"型が違う接続の拒否を検証する","処理":["出力 tokens と入力 text の接続が ok でないことを確かめる"],"引数":{},"戻り値":"なし","エラー":"ok になった場合は失敗する"}
    def test_connection_with_type_mismatch_is_rejected(self):
        result = method_registry.check_connection(_sample_registry(), "tokenizer", "tokens", "tokenizer", "text")
        self.assertFalse(result["ok"])
        self.assertIn("型が一致しません", result["reason"])

    # {"責務":"未登録の送り元の拒否を検証する","処理":["存在しない送り元で ok が False になり、理由が日本語であることを確かめる"],"引数":{},"戻り値":"なし","エラー":"条件を満たさない場合は失敗する"}
    def test_unknown_source_provider_is_rejected(self):
        result = method_registry.check_connection(_sample_registry(), "ghost", "tokens", "scorer", "tokens")
        self.assertFalse(result["ok"])
        self.assertIn("登録されていません", result["reason"])

    # {"責務":"未登録の受け手の拒否を検証する","処理":["存在しない受け手で ok が False になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"条件を満たさない場合は失敗する"}
    def test_unknown_destination_provider_is_rejected(self):
        result = method_registry.check_connection(_sample_registry(), "tokenizer", "tokens", "ghost", "tokens")
        self.assertFalse(result["ok"])

    # {"責務":"存在しない出力端子の拒否を検証する","処理":["送り元に無い出力端子名で ok が False になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"条件を満たさない場合は失敗する"}
    def test_unknown_output_port_is_rejected(self):
        result = method_registry.check_connection(_sample_registry(), "tokenizer", "nope", "scorer", "tokens")
        self.assertFalse(result["ok"])
        self.assertIn("出力端子", result["reason"])

    # {"責務":"存在しない入力端子の拒否を検証する","処理":["受け手に無い入力端子名で ok が False になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"条件を満たさない場合は失敗する"}
    def test_unknown_input_port_is_rejected(self):
        result = method_registry.check_connection(_sample_registry(), "tokenizer", "tokens", "scorer", "nope")
        self.assertFalse(result["ok"])
        self.assertIn("入力端子", result["reason"])

    # {"責務":"check_connection が登録簿を変えないことを検証する","処理":["検査の前後で登録簿が同じかを確かめる"],"引数":{},"戻り値":"なし","エラー":"変わっていれば失敗する"}
    def test_check_connection_does_not_mutate_registry(self):
        registry = _sample_registry()
        before = copy.deepcopy(registry)
        method_registry.check_connection(registry, "tokenizer", "tokens", "scorer", "tokens")
        self.assertEqual(registry, before)

    # {"責務":"flow がすべて通る場合を検証する","処理":["接続が一つ正しい flow の ok が True になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"ok でない場合は失敗する"}
    def test_check_flow_valid_returns_ok(self):
        flow = [{"from": "tokenizer", "from_port": "tokens", "to": "scorer", "to_port": "tokens"}]
        result = method_registry.check_flow(_sample_registry(), flow)
        self.assertEqual(result, {"ok": True, "problems": []})

    # {"責務":"flow の問題を一つずつ集めることを検証する","処理":["二つの誤った接続の理由が problems に二つ入ることを確かめる"],"引数":{},"戻り値":"なし","エラー":"件数が違う場合は失敗する"}
    def test_check_flow_collects_all_problems(self):
        flow = [
            {"from": "tokenizer", "from_port": "tokens", "to": "tokenizer", "to_port": "text"},
            {"from": "ghost", "from_port": "tokens", "to": "scorer", "to_port": "tokens"},
        ]
        result = method_registry.check_flow(_sample_registry(), flow)
        self.assertFalse(result["ok"])
        self.assertEqual(len(result["problems"]), 2)

    # {"責務":"空の flow が通ることを検証する","処理":["空の列で ok が True になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"ok でない場合は失敗する"}
    def test_check_flow_empty_is_ok(self):
        self.assertEqual(method_registry.check_flow(_sample_registry(), []), {"ok": True, "problems": []})

    # {"責務":"flow が列でない時の拒否を検証する","処理":["辞書を flow に渡すと ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_check_flow_non_list_raises(self):
        with self.assertRaises(ValueError):
            method_registry.check_flow(_sample_registry(), {"from": "tokenizer"})

    # {"責務":"flow の項目の不足の拒否を検証する","処理":["to_port が無い接続で ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_check_flow_missing_key_raises(self):
        flow = [{"from": "tokenizer", "from_port": "tokens", "to": "scorer"}]
        with self.assertRaises(ValueError):
            method_registry.check_flow(_sample_registry(), flow)

    # {"責務":"flow の要素が辞書でない時の拒否を検証する","処理":["文字列の要素で ValueError になることを確かめる"],"引数":{},"戻り値":"なし","エラー":"例外が出ない場合は失敗する"}
    def test_check_flow_non_dict_item_raises(self):
        with self.assertRaises(ValueError):
            method_registry.check_flow(_sample_registry(), ["tokenizer"])


if __name__ == "__main__":
    unittest.main()
