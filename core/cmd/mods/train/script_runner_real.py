# 実際の実行系（luau・ruby のコマンド）を呼ぶ実行器（Issue #34・#35 の段階2）。既定の未検出の実行器の代わりに登録して使う。
# 原文は一時ファイルに書き、時間制限つきで実行系に渡す。標準出力を結果にする。
# 標準ライブラリのみを使う。通信はしない。
import os
import shutil
import subprocess
import tempfile

# 既定の時間制限（秒）。長い原文が無限に回るのを防ぐ
DEFAULT_TIMEOUT = 10


# {"責務":"実際の実行系のコマンドを、時間制限つきで原文に対して呼ぶ実行器","処理":["コマンドの場所を探す（見つからなければ未検出）","原文を一時ファイルに書く","コマンドを実行し、終了コードと標準出力を読む","一時ファイルを消す"],"引数":{"command":"コマンド名（例: ruby）","suffix":"原文のファイルの拡張子（例: .rb）","timeout":"時間制限（秒）"},"戻り値":"run は {ok, result, reason} の辞書","エラー":"時間切れや異常終了は ok False の辞書で返す（例外にしない）"}
class SubprocessRunner:
    # 実行系の場所と拡張子と時間制限を内部に保持します。
    def __init__(self, command, suffix, timeout=DEFAULT_TIMEOUT):
        self.command = command
        self.suffix = suffix
        self.timeout = timeout

    # {"責務":"原文を実行系に渡し、結果を返す","処理":["コマンドが PATH にあるかを確かめる","原文を一時ファイルに書く","subprocess で時間制限つきに実行する","終了コードが 0 なら標準出力を結果にする"],"引数":{"source":"実行する原文の文字列","args":"追加の引数の列（省略可）"},"戻り値":"{ok, result} または {ok False, reason}","エラー":"未検出・時間切れ・異常終了は reason に入れる"}
    def run(self, source, args=None):
        path = shutil.which(self.command)
        if path is None:
            return {"ok": False, "reason": f"未検出: {self.command} が見つかりません"}
        if not isinstance(source, str):
            return {"ok": False, "reason": "原文は文字列で指定してください"}
        extra = [str(a) for a in (args or [])]
        fd, tmp = tempfile.mkstemp(suffix=self.suffix)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(source)
            try:
                proc = subprocess.run([path, tmp] + extra, capture_output=True, text=True,
                                      timeout=self.timeout)
            except subprocess.TimeoutExpired:
                return {"ok": False, "reason": f"時間切れ（{self.timeout} 秒）"}
        finally:
            try:
                os.remove(tmp)
            except OSError:
                pass
        if proc.returncode != 0:
            return {"ok": False, "reason": f"終了コード {proc.returncode}: {proc.stderr.strip()[:300]}"}
        return {"ok": True, "result": proc.stdout.strip()}
