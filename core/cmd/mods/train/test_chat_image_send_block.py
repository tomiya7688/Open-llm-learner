# チャットの画像の添付の送信停止（W14）の試験。上限を超える画像で送信が止まり、理由が画面に出ることを確かめる。
# {"責務":{"module":"gui/chat の画像の添付の検査を、実ブラウザ（Playwright）で動かす tools/gui/test_chat_image_send_block.js を node で走らせ、その結果を unittest にする"},
#  "処理":["node が使えるか確かめ、無ければ失敗にする","node --test で試験ファイルを走らせる","終了の状態が 0 で、失敗が 0 件であることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":{"プロセス":"node を一時に起動する（ループバックのポートを開く）"}}
import os
import shutil
import subprocess
import unittest
from pathlib import Path

# リポジトリの根（core/cmd/mods/train から四つ上）
REPO = Path(__file__).resolve().parents[4]
SCRIPT = REPO / "tools" / "gui" / "test_chat_image_send_block.js"


class ChatImageSendBlockTest(unittest.TestCase):
    # {"責務":{"ChatImageSendBlockTest":"上限超えの画像の送信停止と理由の表示を、実ブラウザの試験で確かめる"},"処理":["node で W14 の試験を走らせる"],"引数":{},"戻り値":{},"副作用":{}}

    def test_oversized_image_is_blocked_with_reason(self):
        # 上限を超える画像は image_describe が送られず、操作欄と状態欄に理由が出る
        node = shutil.which("node")
        self.assertIsNotNone(node, "node が必要です")
        self.assertTrue(SCRIPT.is_file(), f"試験ファイルがありません: {SCRIPT}")
        env = dict(os.environ)
        proc = subprocess.run(
            [node, "--test", str(SCRIPT)],
            cwd=str(REPO),
            env=env,
            capture_output=True,
            text=True,
            timeout=240,
        )
        output = proc.stdout + proc.stderr
        self.assertEqual(proc.returncode, 0, output[-4000:])
        self.assertIn("# fail 0", output, output[-4000:])
        self.assertIn("# pass 1", output, output[-4000:])


if __name__ == "__main__":
    unittest.main()
