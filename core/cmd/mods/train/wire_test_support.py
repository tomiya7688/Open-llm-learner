"""wire テストで共通に使う setUp/tearDown の補助関数をまとめる。

試験は一時フォルダの中だけで行い、後始末は呼び出し側が cleanup を呼んで行う。
"""

import tempfile
from typing import Callable, Tuple


# {"責務":"一時フォルダを作り、そのパスと後始末の関数を返す","処理":["TemporaryDirectory を作る","名前と cleanup を組にして返す"],"引数":{},"戻り値":{"型":"tuple[str, Callable[[], None]]","内容":"一時フォルダのパスと後始末の関数"},"副作用":{"ファイル":"一時フォルダを作る"},"エラー":{"OSError":"フォルダを作れない時"}}
def make_temp_dir() -> Tuple[str, Callable[[], None]]:
    # TemporaryDirectory の参照を cleanup が保持するので、途中で消えない
    tmp = tempfile.TemporaryDirectory()
    return tmp.name, tmp.cleanup
