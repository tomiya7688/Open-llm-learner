# 画面が呼ぶ /ops/<名前> が、serve の許可リスト（LEARN_OPS）か専用の経路に入っていることを確かめる試験（W21）。
# {"責務":{"モジュール":"gui/ の各画面（learn・chat・agent）の JS と HTML を読み、POST される op の名前を集めて許可の有無を確かめる"},
#  "処理":["/ops/<名前>、callOp・OllLearnCallOp・run の文字列、tasks.js の op: の値を正規表現で集める","許可リスト LEARN_OPS か、先に処理される専用の経路（stop・idle_start・idle_stop・resource_set）に入っているかを見る"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"gui/ の読み取りだけ。ファイルとネットワークには触れない"}
import os
import re
import unittest
from pathlib import Path

import serve_main

# gui/ は core/cmd/mods/train から四つ上がった所にある
REPO_ROOT = Path(__file__).resolve().parents[4]
GUI_DIR = REPO_ROOT / "gui"

# 許可リストを通らず、serve_main.do_POST で先に処理される名前（停止・常駐監視・資源の設定）
SPECIAL_ROUTES = ("stop", "idle_start", "idle_stop", "resource_set")

# 画面から直接呼ばれる op の例。集め方が壊れていないかを見る目印（W21 の時点で確かめた名前）
KNOWN_SCREEN_OPS = ("train", "evaluate", "package_run", "agent_run", "spill_offer", "spill_choice", "model_fetch", "judgment_train")

# 正規表現の集め方（画面の呼び出しの書き方に合わせる）
PATTERNS = (
    re.compile(r"/ops/([a-z][a-z0-9_]*)"),
    re.compile(r"\b(?:callOp|OllLearnCallOp|run)\(\s*\"([a-z][a-z0-9_]*)\""),
)
# 課題欄（tasks.js）の op: の値だけを見る。他のファイルの op: は描画の命令など別の意味
TASK_PATTERN = re.compile(r"\bop:\s*\"([a-z][a-z0-9_]*)\"")


class ScreenOpsAllowlistTest(unittest.TestCase):
    # {"責務":{"ScreenOpsAllowlistTest":"画面の操作が許可リストに入っていることの試験"},"処理":["gui/ の操作名を一度だけ集める"],"引数":{},"戻り値":{},"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.screen_ops = cls.collect_screen_ops()

    @classmethod
    def collect_screen_ops(cls):
        # {"責務":{"collect_screen_ops":"gui/ の JS と HTML から画面が呼ぶ op の名前の集合を返す"},"処理":["gui/ 以下を再帰的に歩く","各ファイルの文字列を PATTERNS で集める","tasks.js だけ TASK_PATTERN も使う"],"引数":{},"戻り値":{"names":"op の名前の集合（ファイル名の対応つき辞書）"},"副作用":{"ファイル":"読み取りのみ"}}
        found = {}
        for root, _dirs, files in os.walk(GUI_DIR):
            for name in files:
                if not name.endswith((".js", ".html")):
                    continue
                path = Path(root) / name
                text = path.read_text(encoding="utf-8")
                names = set()
                for pattern in PATTERNS:
                    names.update(pattern.findall(text))
                if name == "tasks.js":
                    names.update(TASK_PATTERN.findall(text))
                for op in names:
                    found.setdefault(op, set()).add(str(path.relative_to(REPO_ROOT)))
        return found

    def test_gui_directory_is_scanned(self):
        # {"責務":{"test_gui_directory_is_scanned":"集めた名前に既知の画面の op が入ることを見る（集め方が空振りしていないこと）"},"処理":["既知の op を一つずつ確かめる"],"引数":{},"戻り値":"なし","副作用":{}}
        self.assertTrue(GUI_DIR.is_dir(), "gui/ が見つからない")
        for op in KNOWN_SCREEN_OPS:
            with self.subTest(op=op):
                self.assertIn(op, self.screen_ops)

    def test_every_screen_op_is_allowed(self):
        # {"責務":{"test_every_screen_op_is_allowed":"画面が呼ぶ全ての op が LEARN_OPS か専用の経路に入っている"},"処理":["集めた名前ごとに、許可リストと専用の経路を確かめる","入らないものは呼んだファイルの一覧つきで失敗させる"],"引数":{},"戻り値":"なし","副作用":{}}
        allowed = set(serve_main.LEARN_OPS) | set(SPECIAL_ROUTES)
        missing = {op: sorted(files) for op, files in self.screen_ops.items() if op not in allowed}
        self.assertEqual(missing, {}, "許可リストに無い画面の op: %r" % missing)

    def test_learn_ops_has_no_duplicates(self):
        # {"責務":{"test_learn_ops_has_no_duplicates":"許可リストに同じ名前が二度入っていないことを見る"},"処理":["LEARN_OPS の件数と集合の件数を比べる"],"引数":{},"戻り値":"なし","副作用":{}}
        self.assertEqual(len(serve_main.LEARN_OPS), len(set(serve_main.LEARN_OPS)))


if __name__ == "__main__":
    unittest.main()
