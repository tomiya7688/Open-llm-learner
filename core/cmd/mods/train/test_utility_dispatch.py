import json
import os
import tempfile
import unittest

import utility_dispatch as ud


class UtilityDispatchTest(unittest.TestCase):
    # 一時フォルダに小さなモジュールを作って試験する
    def _make_dir(self, files):
        d = tempfile.mkdtemp()
        for name, text in files.items():
            with open(os.path.join(d, name), "w", encoding="utf-8") as f:
                f.write(text)
        return d

    def test_build_index_lists_public_functions_only(self):
        d = self._make_dir({
            "calc_a.py": 'def add(a, b=1):\n    """加算。"""\n    return a + b\n\ndef _hidden(x):\n    return x\n',
            "test_skip.py": "def test_x(): pass\n",
            "assist_ops_issue_zz.py": "def run(p): pass\n",
        })
        idx = os.path.join(d, "index.json")
        n = ud.build_index(d, idx)
        self.assertEqual(n, 1)
        entries = json.load(open(idx, encoding="utf-8"))["entries"]
        self.assertEqual(entries[0]["function"], "add")
        self.assertEqual(entries[0]["params"], [{"name": "a", "required": True}, {"name": "b", "required": False}])
        self.assertEqual(entries[0]["doc"], "加算。")

    def test_syntax_error_file_is_skipped(self):
        d = self._make_dir({"bad.py": "def broken(:\n", "ok.py": "def f(x):\n    return x\n"})
        idx = os.path.join(d, "index.json")
        self.assertEqual(ud.build_index(d, idx), 1)

    def test_call_returns_result(self):
        d = self._make_dir({"calc_b.py": "def twice(x):\n    return x * 2\n"})
        idx = os.path.join(d, "index.json")
        ud.build_index(d, idx)
        index = ud.load_index(idx)
        self.assertEqual(ud.call_utility(index, d, "calc_b", "twice", {"x": 4}), {"result": 8})

    def test_unknown_function_is_refused(self):
        d = self._make_dir({"calc_c.py": "def f(x):\n    return x\n"})
        idx = os.path.join(d, "index.json")
        ud.build_index(d, idx)
        with self.assertRaises(ValueError):
            ud.call_utility(ud.load_index(idx), d, "calc_c", "missing", {})

    def test_unknown_argument_is_refused(self):
        d = self._make_dir({"calc_d.py": "def f(x):\n    return x\n"})
        idx = os.path.join(d, "index.json")
        ud.build_index(d, idx)
        with self.assertRaises(ValueError):
            ud.call_utility(ud.load_index(idx), d, "calc_d", "f", {"x": 1, "y": 2})

    def test_missing_required_argument_is_refused(self):
        d = self._make_dir({"calc_e.py": "def f(x, y):\n    return x + y\n"})
        idx = os.path.join(d, "index.json")
        ud.build_index(d, idx)
        with self.assertRaises(ValueError):
            ud.call_utility(ud.load_index(idx), d, "calc_e", "f", {"x": 1})

    def test_function_error_is_returned_not_raised(self):
        d = self._make_dir({"calc_f.py": "def f(x):\n    return 1 / x\n"})
        idx = os.path.join(d, "index.json")
        ud.build_index(d, idx)
        out = ud.call_utility(ud.load_index(idx), d, "calc_f", "f", {"x": 0})
        self.assertIn("error", out)

    def test_non_json_result_is_made_text(self):
        d = self._make_dir({"calc_g.py": "def f():\n    return {1, 2}\n"})
        idx = os.path.join(d, "index.json")
        ud.build_index(d, idx)
        out = ud.call_utility(ud.load_index(idx), d, "calc_g", "f", {})
        self.assertIsInstance(out["result"], str)

    def test_run_rejects_non_dict(self):
        with self.assertRaises(TypeError):
            ud.run_utility_call([])

    def test_run_requires_module_and_function(self):
        with self.assertRaises(ValueError):
            ud.run_utility_call({"module": "calc"})

    def test_list_returns_sorted_entries(self):
        d = self._make_dir({"calc_h.py": "def b(x):\n    return x\n\ndef a(x):\n    return x\n"})
        idx = os.path.join(d, "index.json")
        ud.build_index(d, idx)
        index = ud.load_index(idx)
        entries = sorted(index.values(), key=lambda e: (e["module"], e["function"]))
        self.assertEqual([e["function"] for e in entries], ["a", "b"])
        self.assertRaises(TypeError, ud.run_utility_call_list, [])


if __name__ == "__main__":
    unittest.main()
