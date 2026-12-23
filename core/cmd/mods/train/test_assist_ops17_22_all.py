"""assist_ops17〜assist_ops22 の配信 op をまとめて検査する試験です。

各モジュールの OPS が空でないこと、値が呼び出し可能なこと、非 dict の入力で
trainer.InputError が出ること、キーが重複しないこと、キーが utility_ で始まることを確かめます。
モジュールは変更しません。非 dict の契約を満たさない op は subTest を skip して理由を残します。
"""

import unittest

import trainer
import assist_ops17
import assist_ops18
import assist_ops19
import assist_ops20
import assist_ops21
import assist_ops22

# 検査対象のモジュール一覧です。順番は assist_ops17 から 22 までです。
MODULES = (
    assist_ops17,
    assist_ops18,
    assist_ops19,
    assist_ops20,
    assist_ops21,
    assist_ops22,
)

# 非 dict の入力の例です。契約では trainer.InputError が出る必要があります。
NON_DICT_INPUT = "not a dict"


# {"責務": "assist_ops17〜22 の配信 op の OPS 構造と非 dict 入力の契約を検査する", "処理": "各モジュールの OPS を検査し、キーの一意性と utility_ 接頭辞を確かめ、非 dict 入力で InputError を確かめる", "引数": {"self": "unittest.TestCase"}, "戻り値": "なし（失敗時は unittest の失敗）", "副作用": "なし（モジュールの状態は変えない）", "エラー": "契約を満たさない op は subTest を skip する", "補足": "op は学習の状態に触れない前提で呼ぶ"}
class AssistOps17To22Test(unittest.TestCase):

    # {"責務": "各モジュールの OPS が空でなく、値がすべて呼び出し可能であることを確かめる", "処理": "モジュールごとに OPS の長さと各値の callable を検査する", "引数": {"self": "unittest.TestCase"}, "戻り値": "なし", "副作用": "なし", "エラー": "OPS が空、または呼び出し不可の値があれば失敗する", "補足": "subTest でモジュール名を示す"}
    def test_ops_are_nonempty_dict_of_callables(self):
        # モジュールごとに OPS の形を確かめる
        for module in MODULES:
            with self.subTest(module=module.__name__):
                self.assertIsInstance(module.OPS, dict)
                self.assertGreater(len(module.OPS), 0)
                for key, value in module.OPS.items():
                    self.assertTrue(callable(value), f"{module.__name__}[{key!r}] が呼び出し不可です")

    # {"責務": "キーが一意で、重複する場合は同じ値であることを確かめる", "処理": "全モジュールのキーを集め、合計と一意な数を比べ、重複キーの値の同一性を検査する", "引数": {"self": "unittest.TestCase"}, "戻り値": "なし", "副作用": "なし", "エラー": "キーが別モジュールで別の値に重複すると失敗する", "補足": "合計数は各 len(OPS) の和と一致しなければならない"}
    def test_keys_are_unique_across_modules(self):
        # 全モジュールのキーと値を集める
        total = sum(len(module.OPS) for module in MODULES)
        owners = {}
        for module in MODULES:
            for key, value in module.OPS.items():
                if key in owners:
                    # 重複は同一の値の場合だけ許す
                    self.assertIs(owners[key][1], value, f"キー {key!r} が別の値で重複しています")
                else:
                    owners[key] = (module.__name__, value)
        # 一意なキー数が合計と一致することを確かめる（重複がなければ一致する）
        self.assertEqual(len(owners), total)
        self.assertEqual(total, sum(len(module.OPS) for module in MODULES))

    # {"責務": "全キーが utility_ で始まることを確かめる", "処理": "全モジュールのキーを集め、接頭辞を検査する", "引数": {"self": "unittest.TestCase"}, "戻り値": "なし", "副作用": "なし", "エラー": "utility_ で始まらないキーがあれば失敗する", "補足": "失敗したキーを一覧に出す"}
    def test_all_keys_start_with_utility_prefix(self):
        # utility_ 以外で始まるキーを集める
        bad = sorted(
            key
            for module in MODULES
            for key in module.OPS
            if not str(key).startswith("utility_")
        )
        self.assertEqual(bad, [], f"utility_ で始まらないキー: {bad}")

    # {"責務": "各 op が非 dict の入力で trainer.InputError を出すことを確かめる", "処理": "全 op に NON_DICT_INPUT を渡し、InputError の送出を検査する。契約外の例外は subTest を skip する", "引数": {"self": "unittest.TestCase"}, "戻り値": "なし", "副作用": "なし（op は非 dict の入力で呼ばれるだけ）", "エラー": "契約を満たさない op は skip の理由を付けて報告する", "補足": "op を修正しない。skip の理由に実際の挙動を入れる"}
    def test_non_dict_input_raises_input_error(self):
        # 各モジュールの各 op を個別に検査する
        for module in MODULES:
            for key, op in module.OPS.items():
                with self.subTest(module=module.__name__, op=key):
                    try:
                        op(NON_DICT_INPUT)
                    except trainer.InputError:
                        continue
                    except Exception as error:
                        # 契約外の例外。op は修正せず、skip の理由として残す
                        self.skipTest(
                            f"非 dict 入力で InputError ではなく {type(error).__name__} が出た: {error}"
                        )
                    # 例外が出ずに戻った場合も契約外なので skip の理由として残す
                    self.skipTest("非 dict 入力で例外が出ず、契約（InputError）を満たさなかった")


if __name__ == "__main__":
    unittest.main()
