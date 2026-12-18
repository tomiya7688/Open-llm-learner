# 翻訳・校正・補足の選択肢が、プリセットの一覧（preset_list）から作られることの試験（W10）。
# {"責務":{"module":"gui/learn/tasks.js の seq2seq の用途欄が、preset_list の一覧と各用途の -fast・-careful から作られ、一覧に無い項目を出さないことを確かめる"},
#  "処理":["tasks.js を node で読み、applySeq2seqPresets に一覧を渡して用途欄の選択肢を得る","選択肢が「指定しない」と、一覧にある translate・proofread・annotate の -fast・既定・-careful に一致することを確かめる","一覧から項目を外すと、選択肢からも消えることを確かめる（手書きでないことの確認）"]}
import json
import pathlib
import shutil
import subprocess
import unittest

import presets

# core/cmd/mods/train から見たリポジトリの根（train → mods → cmd → core → 根）
REPO_ROOT = pathlib.Path(__file__).resolve().parents[4]
TASKS_JS = REPO_ROOT / "gui" / "learn" / "tasks.js"
BASES = ("translate", "proofread", "annotate")

# node で tasks.js を読み、標準入力の preset 一覧を渡して用途欄の選択肢を標準出力に書く
NODE_SCRIPT = """
const tasks = require(process.argv[1]);
let data = '';
process.stdin.on('data', (c) => { data += c; });
process.stdin.on('end', () => {
  tasks.applySeq2seqPresets(JSON.parse(data));
  const field = tasks.findTask('seq2seq').fields.filter((f) => f.key === 'preset')[0];
  process.stdout.write(JSON.stringify(field.options));
});
"""


class TaskPresetOptionsTest(unittest.TestCase):
    # {"責務":{"_options_from":"tasks.js の用途欄を、渡した preset 一覧で作り直した選択肢を返す"},"引数":{"preset_rows":"preset 一覧（id・purpose の項目の配列）"},"戻り値":"[値, 表示] の配列","副作用":"node を一時的に起動する（ファイルは書かない）"}
    def _options_from(self, preset_rows):
        node = shutil.which("node")
        if node is None:
            self.skipTest("node が無いため、tasks.js の読込みを試せません")
        out = subprocess.run(
            [node, "-e", NODE_SCRIPT, str(TASKS_JS)],
            input=json.dumps(preset_rows), capture_output=True, text=True, check=True,
        )
        return json.loads(out.stdout)

    # {"責務":{"_expected_ids":"一覧にある翻訳・校正・補足の -fast・既定・-careful の id を、表示の順に返す"},"引数":{"listed":"id をキーにした一覧"},"戻り値":"id の配列"}
    def _expected_ids(self, listed):
        return [pid for base in BASES for pid in (base + "-fast", base, base + "-careful") if pid in listed]

    # {"責務":{"test_options_match_preset_list":"用途欄の選択肢が「指定しない」と、一覧の翻訳・校正・補足の三段の id に一致する"}}
    def test_options_match_preset_list(self):
        rows = presets.preset_list()["presets"]
        listed = {p["id"]: p for p in rows}
        options = self._options_from(rows)
        self.assertEqual(options[0], ["", "指定しない"])
        self.assertEqual([o[0] for o in options[1:]], self._expected_ids(listed))
        for value, label in options[1:]:
            with self.subTest(preset=value):
                self.assertEqual(label, listed[value]["purpose"])

    # {"責務":{"test_fast_and_careful_are_offered":"翻訳・校正・補足のそれぞれについて、-fast と -careful が選択肢に出る"}}
    def test_fast_and_careful_are_offered(self):
        values = [o[0] for o in self._options_from(presets.preset_list()["presets"])]
        for base in BASES:
            with self.subTest(base=base):
                self.assertIn(base + "-fast", values)
                self.assertIn(base, values)
                self.assertIn(base + "-careful", values)

    # {"責務":{"test_options_follow_the_list":"一覧から項目を外すと、その項目は選択肢から消える（手書きの一覧ではないことの確認）"}}
    def test_options_follow_the_list(self):
        rows = [p for p in presets.preset_list()["presets"] if p["id"] != "translate-careful"]
        values = [o[0] for o in self._options_from(rows)]
        self.assertNotIn("translate-careful", values)
        self.assertIn("translate-fast", values)
        self.assertEqual(values[1:], self._expected_ids({p["id"] for p in rows}))


if __name__ == "__main__":
    unittest.main()
