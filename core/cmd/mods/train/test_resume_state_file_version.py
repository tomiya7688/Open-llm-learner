"""状態ファイルの版（version）が 1 以外なら再開を拒否することを、一時フォルダで確かめる試験（W07）。

標準ライブラリの unittest と json のみを使う。
"""

import json
import tempfile
import unittest
from pathlib import Path

from resume_state_check import check_resume_state


class ResumeStateFileVersionTest(unittest.TestCase):
    # {"責務":{"test_wrong_version_file_is_rejected":"一時フォルダの状態ファイルで version が 1 以外なら check_resume_state の ok が False になり、理由に version が入ることを確かめる"},
    #  "処理":["一時フォルダに version 2 の状態ファイルを書く","読み直して check_resume_state に渡す","ok が False で、errors に version の理由があることを見る"],
    #  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに書く（終了時に消える）"}}
    def test_wrong_version_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "resume_state.json"
            path.write_text(json.dumps({"version": 2, "step": 4, "arch": "transformer",
                                        "checkpoint": "checkpoint.pt"}), encoding="utf-8")
            state = json.loads(path.read_text(encoding="utf-8"))
            result = check_resume_state(state)
        self.assertFalse(result["ok"])
        self.assertTrue(any("version" in e for e in result["errors"]), result["errors"])


if __name__ == "__main__":
    unittest.main()
