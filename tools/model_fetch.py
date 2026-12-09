# オープンウェイト取得の CLI の薄い入口。本体は core/cmd/mods/train/model_fetch.py にある（U213）。
# {"責務":{"module":"本体を読み込み、コマンドラインの引数をそのまま渡す"}}
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "core", "cmd", "mods", "train"))

import model_fetch  # noqa: E402

if __name__ == "__main__":
    sys.exit(model_fetch.main())
