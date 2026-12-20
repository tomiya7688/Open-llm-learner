"""wire_unchecked_items の試験（unittest）。"""

import copy
import unittest

from checklist import unchecked_items
from wire_unchecked_items import OP_NAME, run


class TestWireUncheckedItems(unittest.TestCase):
    # 正常系で、戻り値がunchecked_itemsの結果と一致することを確かめる
    def test_result_matches_unchecked_items(self):
        params = {"items": ["傘", "財布", "鍵"], "checked": ["財布"]}
        expected = unchecked_items(params["items"], params["checked"])
        self.assertEqual(run(params), {"unchecked": expected})
        self.assertEqual(OP_NAME, "utility_unchecked_items_op")

    # dictでない入力はTypeErrorになることを確かめる
    def test_non_dict_raises_type_error(self):
        for bad in (None, ["傘"], "傘", 3):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    run(bad)

    # itemsまたはcheckedのキーが無ければValueErrorになることを確かめる
    def test_missing_key_raises_value_error(self):
        with self.assertRaises(ValueError):
            run({"items": ["傘"]})
        with self.assertRaises(ValueError):
            run({"checked": []})

    # 実行後にparamsが変わっていないことを確かめる
    def test_params_not_mutated(self):
        params = {"items": ["傘", "財布"], "checked": ["傘"]}
        snapshot = copy.deepcopy(params)
        run(params)
        self.assertEqual(params, snapshot)


if __name__ == "__main__":
    unittest.main()
