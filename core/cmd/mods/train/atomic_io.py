# 成果物を一時ファイル経由で原子的に保存する共通関数（U373）。
# {"責務":{"module":"同じフォルダへ一時ファイルを書き、完了後に os.replace で本来の名前へ置き換える（途中で落ちても壊れた成果物を残さない）"},
#  "処理":["bytes または書き込み関数の内容を一時ファイルへ書く","flush と fsync の後に os.replace で置き換える","失敗時は一時ファイルを消して例外を再送出する"],
#  "引数":{},"戻り値":{},"副作用":{"ファイル":"対象と同じフォルダに一時ファイルを作り、成功時は対象を置き換え、失敗時は何も残さない"}}
import json
import os
import tempfile


# {"責務":{"atomic_write":"内容を一時ファイルへ書き、完了後に path へ原子的に置き換える"},
#  "処理":["同じフォルダに一時ファイルを作る","content が bytes ならそのまま、関数なら一時ファイルのバイナリ書き込み先を渡して呼ぶ","fsync して os.replace する","例外時は一時ファイルを消して再送出する"],
#  "引数":{"path":"保存先のパス","content":"bytes、または 書き込み先ファイル（バイナリ）を受け取る関数"},
#  "戻り値":{"型":"なし"},"副作用":{"ファイル":"path を置き換える。失敗時は path を変えず一時ファイルも残さない"},
#  "エラー":{"例外":"書き込み関数や OS 由来の例外をそのまま送出する"}}
def atomic_write(path, content):
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            if isinstance(content, (bytes, bytearray)):
                f.write(content)
            else:
                content(f)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, 0o666 & ~_umask())  # mkstemp は 0600 で作るため、通常の open と同じ権限にそろえる
        os.replace(tmp, path)
    except BaseException:
        try:
            os.remove(tmp)
        except FileNotFoundError:
            pass
        raise


# {"責務":{"_umask":"現在の umask を読む"},"戻り値":{"型":"整数の umask"}}
def _umask():
    old = os.umask(0)
    os.umask(old)
    return old


# {"責務":{"atomic_write_json":"json.dump と同じ形式（UTF-8）で JSON を原子的に保存する"},
#  "引数":{"path":"保存先のパス","obj":"保存する値","kwargs":"json.dumps へ渡す引数（indent・sort_keys・ensure_ascii など）"},
#  "戻り値":{"型":"なし"},"副作用":{"ファイル":"path を原子的に置き換える"}}
def atomic_write_json(path, obj, **kwargs):
    atomic_write(path, json.dumps(obj, **kwargs).encode("utf-8"))


# {"責務":{"atomic_torch_save":"torch.save の結果を原子的に保存する"},
#  "引数":{"obj":"保存するオブジェクト","path":"保存先のパス"},
#  "戻り値":{"型":"なし"},"副作用":{"ファイル":"path を原子的に置き換える"}}
def atomic_torch_save(obj, path):
    import torch
    atomic_write(path, lambda f: torch.save(obj, f))
