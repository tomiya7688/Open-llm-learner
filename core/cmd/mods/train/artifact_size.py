# 検索系の成果物（rule.json・bm25.json・ranker.json）を読む前に、大きさの上限を確かめる。
# {"責務":{"module":"成果物の大きさが上限を超えたら、読む前に ValueError にする（大きすぎる JSON で止まらないため）"},
#  "処理":["ファイルの大きさを得る","上限（64 MiB）を超えたら ValueError","超えなければ UTF-8 の文字列を返す"]}
import os

MAX_ARTIFACT_BYTES = 64 * 1024 * 1024


# {"責務":{"read_artifact_text":"成果物のファイルを、大きさを確かめてから UTF-8 の文字列として読む"},
#  "引数":{"path":"成果物のファイルのパス"},"戻り値":"ファイルの中身（文字列）",
#  "エラー":"上限（64 MiB）を超えるファイルは ValueError"}
def read_artifact_text(path):
    if os.path.getsize(path) > MAX_ARTIFACT_BYTES:
        raise ValueError("成果物が大きすぎます（上限は 64 MiB）")
    with open(path, encoding="utf-8") as f:
        return f.read()
