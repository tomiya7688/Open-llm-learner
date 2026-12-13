# 資源の方式の既定の値（resource_modes.DEFAULTS）と、画面の表示の既定（gui/chat/app.js の RESOURCE_DEFAULTS）が同じ値であることを固定する試験（U965）。
# {"責務":{"module":"Python の既定の値と画面の既定の値の突き合わせ、既定の値で validate_modes が変えないこと"},
#  "処理":["gui/chat/app.js の RESOURCE_DEFAULTS の JSON を読み、DEFAULTS と鍵と値が一致することを確かめる","validate_modes({}) と validate_modes(画面の既定) が DEFAULTS と同じことを確かめる","画面の既定が読めない（定数が無い）時は、失敗として原因を示す"],
#  "副作用":{"ファイル":"gui/chat/app.js を読むだけ（書かない）。画面は描画しない（定数の値を静的に読む）"}}
import json
import os
import re
import unittest

import resource_modes as rm

# core/cmd/mods/train から見たリポジトリの根（4 階層上）の gui/chat/app.js
APP_JS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "gui", "chat", "app.js"))
UI_DEFAULTS_RE = re.compile(r"var RESOURCE_DEFAULTS = (\{[^;]*\});")


# {"責務":{"read_ui_defaults":"gui/chat/app.js の RESOURCE_DEFAULTS の定数（JSON）を辞書にして返す"},
#  "処理":["app.js を UTF-8 で読む","RESOURCE_DEFAULTS の代入の波括弧の中を取り出し、JSON として読む"],
#  "戻り値":{"defaults":"画面の既定の辞書"},"エラー":{"AssertionError":"定数が見つからない時"}}
def read_ui_defaults():
    with open(APP_JS, encoding="utf-8") as f:
        text = f.read()
    m = UI_DEFAULTS_RE.search(text)
    if m is None:
        raise AssertionError("gui/chat/app.js に RESOURCE_DEFAULTS の定数が見つかりません: " + APP_JS)
    return json.loads(m.group(1))


class ResourceModesUiDefaultsTest(unittest.TestCase):
    # {"責務":{"test_ui_defaults_equal_python_defaults":"画面の既定と DEFAULTS は、鍵の集合も各値（型を含む）も同じ"}}
    def test_ui_defaults_equal_python_defaults(self):
        ui = read_ui_defaults()
        self.assertEqual(sorted(ui), sorted(rm.DEFAULTS))
        for key, value in rm.DEFAULTS.items():
            self.assertEqual(ui[key], value, key)
            self.assertIs(type(ui[key]), type(value), key)

    # {"責務":{"test_empty_config_keeps_ui_defaults":"設定が空の時の validate_modes は、画面の既定と同じ値を返す（表示と判定の食い違いが無い）"}}
    def test_empty_config_keeps_ui_defaults(self):
        self.assertEqual(rm.validate_modes({}), read_ui_defaults())

    # {"責務":{"test_ui_defaults_are_accepted_as_is":"画面の既定をそのまま送っても validate_modes は値を変えない"}}
    def test_ui_defaults_are_accepted_as_is(self):
        ui = read_ui_defaults()
        self.assertEqual(rm.validate_modes(ui), ui)


if __name__ == "__main__":
    unittest.main()
