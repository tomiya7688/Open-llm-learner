# TAH の学習・推論時の最大メモリ（RSS）を測る純粋な関数。外部への通信やファイル I/O はしない。標準ライブラリのみ。
# 判断: 最大 RSS は resource.getrusage(RESOURCE_USAGE_SELF).ru_maxrss を使い、Linux では単位が KB なので 1024 で割って MB にする
# 判断: MB の値は小数 1 桁に丸める
# 判断: Linux 以外（または resource が無い環境）では None を返し、例外にしない
# 判断: measure の計測対象は func を 1 回だけ実行する（呼び出しの前後で差分を取らず、プロセス全体の最大値を返す）

import sys


# {"責務":{"peak_rss_mb":"現在のプロセスの最大 RSS を MB（小数 1 桁）で返す。Linux 以外では None"},
#  "処理":["プラットフォームが Linux か確かめる","resource モジュールが使えるか確かめる","getrusage の ru_maxrss（KB）を MB に直して小数 1 桁に丸める"],
#  "引数":{},
#  "戻り値":"最大 RSS（MB、float）。Linux 以外・resource が無い時は None",
#  "副作用":"なし（OS から使用量を読むだけ）",
#  "補足":["ru_maxrss は実行中の最大値で、プロセスが終了するまで下がらない"]}
def peak_rss_mb():
    if not sys.platform.startswith("linux"):
        return None
    try:
        import resource
    except ImportError:
        return None
    kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(kb / 1024.0, 1)


# {"責務":{"measure":"関数を一度実行し、その結果と実行後の最大 RSS を一組で返す"},
#  "処理":["func が呼び出し可能か確かめる","func(*args) を一度だけ実行する","実行後に peak_rss_mb() を読む","結果と最大 RSS の辞書を返す"],
#  "引数":{"func":"計測する関数（呼び出し可能なもの）","args":"func に渡す位置引数"},
#  "戻り値":{"result":"func の戻り値","peak_rss_mb":"実行後の最大 RSS（MB、Linux 以外は None）"},
#  "副作用":"func の副作用がそのまま起きる",
#  "エラー":{"TypeError":"func が呼び出し可能でない時"}}
def measure(func, *args):
    if not callable(func):
        raise TypeError("func は呼び出し可能なものを指定してください")
    result = func(*args)
    return {"result": result, "peak_rss_mb": peak_rss_mb()}
