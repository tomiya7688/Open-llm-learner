# 外部の画像生成へ会話モデルの指示文を渡す経路（package._run_external_image）の試験（U198）。
# {"責務":{"module":"外部経路の成功・out_path 誤り・外部の誤りの伝播"}}
import base64
import json
import os
import tempfile
import threading
import unittest
from http.server import HTTPServer
from unittest import mock

import package
import openai_image
from test_openai_image import PNG, _Fake


class ExternalImageTest(unittest.TestCase):
    # {"責務":{"test_routes_instruction_to_external_runtime":"会話モデルの指示文を外部へ渡し、PNG を保存する"}}
    def test_routes_instruction_to_external_runtime(self):
        srv = HTTPServer(("127.0.0.1", 0), _Fake)
        srv.seen = []
        srv.reply = (200, {"data": [{"b64_json": base64.b64encode(PNG).decode()}]})
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        try:
            with tempfile.TemporaryDirectory() as d:
                out = os.path.join(d, "x.png")
                fake_write = {"continuation": "青い海\n次の行"}
                with mock.patch.object(package, "_write_text", return_value=fake_write):
                    res = package._run_external_image({"conversation": "c"}, "海", {
                        "base_url": base, "out_path": out, "width": 64, "height": 64},
                        40, 0, 0)
                self.assertEqual(res["prompt"], "青い海")
                self.assertEqual(srv.seen[0][1]["prompt"], "青い海")
                with open(out, "rb") as f:
                    self.assertEqual(f.read(), PNG)
        finally:
            srv.shutdown()
            srv.server_close()

    # {"責務":{"test_out_path_is_required":"保存先が無ければ拒否する"}}
    def test_out_path_is_required(self):
        with self.assertRaises(ValueError):
            package._run_external_image({"conversation": "c"}, "海", {"base_url": "http://127.0.0.1:1"},
                                        40, 0, 0)


if __name__ == "__main__":
    unittest.main()
