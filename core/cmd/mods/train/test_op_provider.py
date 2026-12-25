# op_provider の試験。OpRegistry の登録・参照・連結検査・実行と既定レジストリを確かめる。

import unittest

from op_provider import OpRegistry, make_default_registry


# {"責務":"OpRegistry の振る舞いを確かめる試験ケースを束ねる","処理":["登録・重複・引数不正を確かめる","参照と KeyError を確かめる","連結検査と実行を確かめる","既定レジストリを確かめる"],"引数":{"なし":"unittest が生成する"},"戻り値":"なし","エラー":"試験が失敗した時は unittest が報告する"}
class OpRegistryTest(unittest.TestCase):

    # {"責務":"試験ごとに空のレジストリを用意する","処理":["OpRegistry を新規作成して self.reg に保存する"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def setUp(self):
        # 各試験を独立させるため毎回空のレジストリにする
        self.reg = OpRegistry()

    # {"責務":"正しい引数で演算を登録できることを確かめる","処理":["演算を1件登録する","names に名前が現れることを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"登録に失敗すると試験が失敗する"}
    def test_register_happy_path(self):
        self.reg.register("f", "text", "tokens", str.split)
        self.assertEqual(self.reg.names(), ["f"])

    # {"責務":"同じ名前の二重登録が ValueError になることを確かめる","処理":["同名の演算を2回登録する","2回目で ValueError が出ることを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_duplicate_name_raises(self):
        self.reg.register("f", "a", "b", len)
        with self.assertRaises(ValueError):
            self.reg.register("f", "a", "b", len)

    # {"責務":"空の名前が ValueError になることを確かめる","処理":["空文字の名前で登録する","ValueError を確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_empty_name_raises(self):
        with self.assertRaises(ValueError):
            self.reg.register("", "a", "b", len)

    # {"責務":"空または非文字列の型名が ValueError になることを確かめる","処理":["空の in_type・空の out_type・非文字列の in_type で登録する","いずれも ValueError を確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_invalid_type_names_raise(self):
        with self.assertRaises(ValueError):
            self.reg.register("f", "", "b", len)
        with self.assertRaises(ValueError):
            self.reg.register("g", "a", "", len)
        with self.assertRaises(ValueError):
            self.reg.register("h", 1, "b", len)

    # {"責務":"呼び出し不可能な fn が ValueError になることを確かめる","処理":["文字列を fn として登録する","ValueError を確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_non_callable_fn_raises(self):
        with self.assertRaises(ValueError):
            self.reg.register("f", "a", "b", "not callable")

    # {"責務":"get が登録内容を辞書で返すことを確かめる","処理":["演算を登録する","get の結果の各キーを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_get_returns_definition(self):
        fn = len
        self.reg.register("count", "tokens", "number", fn)
        d = self.reg.get("count")
        self.assertEqual(d["name"], "count")
        self.assertEqual(d["in_type"], "tokens")
        self.assertEqual(d["out_type"], "number")
        self.assertIs(d["fn"], fn)

    # {"責務":"未登録名の get が KeyError になることを確かめる","処理":["未登録の名前で get する","KeyError を確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_get_missing_raises_key_error(self):
        with self.assertRaises(KeyError):
            self.reg.get("missing")

    # {"責務":"型が連結する並びに問題がないことを確かめる","処理":["3段の型の合う並びを検査する","空のリストが返ることを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_check_chain_well_typed(self):
        self.reg.register("a", "text", "tokens", str.split)
        self.reg.register("b", "tokens", "number", len)
        self.reg.register("c", "number", "number", lambda x: x * 2)
        self.assertEqual(self.reg.check_chain(["a", "b", "c"]), [])

    # {"責務":"型が合わない隣接ペアが検出されることを確かめる","処理":["出力と入力が合わない並びを検査する","型不一致のメッセージが1件出ることを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_check_chain_ill_typed(self):
        self.reg.register("a", "text", "tokens", str.split)
        self.reg.register("c", "number", "number", lambda x: x * 2)
        errors = self.reg.check_chain(["a", "c"])
        self.assertEqual(len(errors), 1)
        self.assertIn("型が一致しません", errors[0])

    # {"責務":"未登録名が検査で報告されることを確かめる","処理":["未登録名を含む並びを検査する","未登録のメッセージが出ることを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_check_chain_unknown_name(self):
        self.reg.register("a", "text", "tokens", str.split)
        errors = self.reg.check_chain(["a", "nope"])
        self.assertTrue(any("未登録" in e and "nope" in e for e in errors))

    # {"責務":"空の並びが ValueError になることを確かめる","処理":["空リストで check_chain と run_chain を呼ぶ","いずれも ValueError を確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_empty_chain_raises(self):
        with self.assertRaises(ValueError):
            self.reg.check_chain([])
        with self.assertRaises(ValueError):
            self.reg.run_chain([], 1)

    # {"責務":"well-typed な連結が順に実行されることを確かめる","処理":["既定レジストリで split→count→double を実行する","結果が6になることを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_run_chain_success(self):
        reg = make_default_registry()
        self.assertEqual(reg.run_chain(["split", "count", "double"], "a b c"), 6)

    # {"責務":"ill-typed な連結で run_chain が ValueError になることを確かめる","処理":["型の合わない並びで実行する","ValueError が出ることを確かめる","関数が呼ばれないことを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_run_chain_failure_does_not_call_fn(self):
        called = []
        self.reg.register("a", "text", "tokens", lambda x: called.append("a") or x)
        self.reg.register("c", "number", "number", lambda x: called.append("c") or x)
        with self.assertRaises(ValueError):
            self.reg.run_chain(["a", "c"], "x")
        self.assertEqual(called, [])

    # {"責務":"未登録名での run_chain が ValueError になることを確かめる","処理":["未登録名を含む並びで実行する","ValueError を確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_run_chain_unknown_name_raises(self):
        with self.assertRaises(ValueError):
            self.reg.run_chain(["ghost"], 1)

    # {"責務":"names が名前の昇順で返ることを確かめる","処理":["順不同で3件登録する","昇順のリストと一致することを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_names_sorted(self):
        for n in ["zeta", "alpha", "mid"]:
            self.reg.register(n, "a", "b", len)
        self.assertEqual(self.reg.names(), ["alpha", "mid", "zeta"])

    # {"責務":"既定レジストリに3件の演算が登録されていることを確かめる","処理":["既定レジストリの names を取得する","3件の名前を確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_default_registry_names(self):
        reg = make_default_registry()
        self.assertEqual(reg.names(), ["count", "double", "split"])

    # {"責務":"既定レジストリの各演算の型が仕様どおりであることを確かめる","処理":["split・count・double の in_type と out_type を確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_default_registry_types(self):
        reg = make_default_registry()
        self.assertEqual((reg.get("split")["in_type"], reg.get("split")["out_type"]), ("text", "tokens"))
        self.assertEqual((reg.get("count")["in_type"], reg.get("count")["out_type"]), ("tokens", "number"))
        self.assertEqual((reg.get("double")["in_type"], reg.get("double")["out_type"]), ("number", "number"))

    # {"責務":"既定レジストリの連結検査が well-typed を返すことを確かめる","処理":["split→count→double を検査する","問題がないことを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_default_registry_chain_is_well_typed(self):
        reg = make_default_registry()
        self.assertEqual(reg.check_chain(["split", "count", "double"]), [])

    # {"責務":"既定レジストリで count の後に split を置くと型不一致になることを確かめる","処理":["count→split を検査する","型不一致が1件出ることを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_default_registry_ill_typed_chain(self):
        reg = make_default_registry()
        self.assertEqual(len(reg.check_chain(["count", "split"])), 1)

    # {"責務":"既定レジストリが呼び出しごとに独立していることを確かめる","処理":["既定レジストリに演算を追加する","別の既定レジストリに影響しないことを確かめる"],"引数":{"なし":"引数は取らない"},"戻り値":"なし","エラー":"なし"}
    def test_default_registry_instances_are_independent(self):
        first = make_default_registry()
        first.register("extra", "a", "b", len)
        second = make_default_registry()
        self.assertNotIn("extra", second.names())


if __name__ == "__main__":
    unittest.main()
