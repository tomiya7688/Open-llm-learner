# 補助機能の op の登録漏れ検査（V4123）。gui/learn/utility_panel.js の UTILITY_OPS の全ての op が、serve_main.LEARN_OPS の許可一覧にあることを確かめる。
# {"責務":{"test_assist_op_registry":"画面に出す補助機能の op が全て学習画面の許可一覧に登録されていることを確かめる"},
#  "処理":["utility_panel.js の UTILITY_OPS の配列を正規表現で読む","serve_main.LEARN_OPS と突き合わせて、無い op を一覧にする","配列の読取りが空でないことと、重複の無いことを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"なし（JS ファイルを読むだけ・通信なし）"}
import re
import unittest
from pathlib import Path

import serve_main

# このファイルは core/cmd/mods/train にあるので、四つ上がリポジトリの根になる
ROOT = Path(__file__).resolve().parents[4]
PANEL_JS = ROOT / "gui" / "learn" / "utility_panel.js"

# UTILITY_OPS の配列の本体（[ から ] まで）を探す正規表現
_ARRAY_RE = re.compile(r"var\s+UTILITY_OPS\s*=\s*\[(.*?)\]\s*;", re.S)
# 配列の中の "utility_..." の文字列を一つずつ拾う正規表現
_NAME_RE = re.compile(r'"([a-z0-9_]+)"')


def read_utility_ops(js_text):
    # {"責務":{"read_utility_ops":"utility_panel.js の本文から UTILITY_OPS の op 名の一覧を取り出す"},
    #  "処理":["var UTILITY_OPS = [ ... ]; の本体を探す","本体の中の二重引用符の名前を順に拾う"],
    #  "引数":{"js_text":"utility_panel.js の本文"},
    #  "戻り値":"op 名の list（出現順）",
    #  "副作用":"なし",
    #  "エラー":"配列が見つからない時は ValueError"}
    m = _ARRAY_RE.search(js_text)
    if not m:
        raise ValueError("UTILITY_OPS の配列が見つかりません")
    return _NAME_RE.findall(m.group(1))


class AssistOpRegistryTest(unittest.TestCase):
    # {"責務":{"AssistOpRegistryTest":"画面の補助機能 op と許可一覧の突き合わせを確かめる試験"},"処理":["画面の op 一覧を読む","許可一覧と比べる"],"引数":{},"戻り値":{},"副作用":{}}

    @classmethod
    def setUpClass(cls):
        # {"責務":{"setUpClass":"utility_panel.js を一度だけ読み、op 一覧を用意する"},"処理":["JS の本文を読む","read_utility_ops で op 一覧を作る"],"引数":{},"戻り値":"なし","副作用":"JS ファイルを読む"}
        cls.panel_ops = read_utility_ops(PANEL_JS.read_text(encoding="utf-8"))

    def test_panel_list_is_read_and_not_empty(self):
        # {"責務":{"test_panel_list_is_read_and_not_empty":"画面の op 一覧が読めて空でないことを確かめる"}}
        # 正規表現で配列が読めていることの確認（空なら突き合わせが空振りするため）
        self.assertGreater(len(self.panel_ops), 50)
        # utility_ 以外の op は、JS の配列末尾に明記した学習画面の 22 個だけのはず（画面の一覧の作りに合わせる）
        non_utility = [name for name in self.panel_ops if not name.startswith("utility_")]
        self.assertEqual(len(non_utility), 22, "utility_ 以外の op は学習画面の 22 個だけのはずです")

    def test_panel_ops_have_no_duplicates(self):
        # {"責務":{"test_panel_ops_have_no_duplicates":"画面の op 一覧に同じ名前が二度無いことを確かめる"}}
        # 同じ op が二度並ぶと、画面の選択欄に同じ項目が二つ出るため
        dup = sorted({n for n in self.panel_ops if self.panel_ops.count(n) > 1})
        self.assertEqual(dup, [])

    def test_every_panel_op_is_in_learn_ops(self):
        # {"責務":{"test_every_panel_op_is_in_learn_ops":"画面の op が全て serve_main.LEARN_OPS にあることを確かめる"},
        #  "処理":["画面の一覧と許可一覧の差を求める","差が空であることを確かめる（無い時は名前を一覧にして失敗させる）"]}
        # 許可一覧に無い op は POST /ops/<名前> が拒否されるので、差は空でなければならない
        allowed = set(serve_main.LEARN_OPS)
        missing = [name for name in self.panel_ops if name not in allowed]
        self.assertEqual(missing, [], "許可一覧（serve_main.LEARN_OPS）に無い op です")


if __name__ == "__main__":
    unittest.main()
