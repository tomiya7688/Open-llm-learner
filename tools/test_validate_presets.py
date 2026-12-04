"""validate_presets.py の試験。

実際のプリセットは通り、壊したプリセットは失敗することを確かめる。
実行: python3 -m unittest discover -s tools -p "test_validate_presets.py"
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import validate_presets as vp  # noqa: E402

try:
    from jsonschema import Draft202012Validator
except ImportError:  # jsonschema が無い環境では試験を飛ばす
    Draft202012Validator = None

REAL_MODEL = vp.PRESET_DIR / "models" / "ornith-1.5-35b-a3b-gguf-q8.model-preset.json"


@unittest.skipIf(Draft202012Validator is None, "jsonschema が必要です")
class ValidatePresetsTest(unittest.TestCase):
    """
    責務: プリセット検査の結果（通す・落とす）を試験する。
    補足: 試験用の壊したファイルは一時フォルダに作り、リポジトリを変更しない。
    """

    def test_real_model_preset_passes(self):
        """
        処理: 実際の model-preset を検査し、エラーがないことを確かめる。
        """
        self.assertEqual(vp.validate_file(REAL_MODEL, Draft202012Validator), [])

    def test_broken_base_model_source_fails(self):
        """
        処理: base_model.source を数値にした壊れたコピーを検査し、エラーになることを確かめる。
        """
        data = json.loads(REAL_MODEL.read_text(encoding="utf-8"))
        data["base_model"]["source"] = 123
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp) / "broken.model-preset.json"
            broken.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            errors = vp.validate_file(broken, Draft202012Validator)
        self.assertTrue(errors, "壊したプリセットが通ってしまいました")

    def test_unknown_suffix_has_no_schema(self):
        """
        処理: 対応しない接尾辞には、スキーマが割り当てられないことを確かめる。
        """
        self.assertIsNone(vp.schema_for(Path("something.json")))

    def test_invalid_json_is_reported(self):
        """
        処理: JSONとして読めないファイルが、エラーとして報告されることを確かめる。
        """
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.model-preset.json"
            bad.write_text("{ not json", encoding="utf-8")
            errors = vp.validate_file(bad, Draft202012Validator)
        self.assertTrue(errors and "JSONとして読めません" in errors[0])


if __name__ == "__main__":
    unittest.main()
