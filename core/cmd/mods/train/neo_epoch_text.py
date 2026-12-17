# 判断: 秒未満は切り捨て、年は 9999 年までを受け付ける（超える値は ValueError）。負の値は ValueError
# UNIX 秒を『2026-12-17 10:00 UTC』の形の文字列にする純粋関数の試験対象。標準ライブラリの datetime の UTC 変換だけを使う。
# {"責務":{"module":"UNIX 秒を UTC の日時文字列にする"},
#  "処理":["引数が int（bool を除く）か確かめる","負の値を拒否する","1970-01-01 UTC からの加算で日時を求める","『年-月-日 時:分 UTC』の形に整える"],
#  "補足":"ローカル時刻の設定には依存しない。"}
import datetime

# UNIX 時間の起点（UTC）
_EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)


# {"責務":{"utc_text":"UNIX 秒を『2026-12-17 10:00 UTC』の形の文字列にする"},
#  "処理":["引数が int か確かめる（bool は拒否）","負の値を拒否する","起点に秒数を加えて UTC の日時を求める","年月日・時分を所定の形で文字列にする"],
#  "引数":{"epoch":"UNIX 秒（int、0 以上）"},
#  "戻り値":{"str":"UTC の日時文字列（例: 『2026-12-17 10:00 UTC』）"},
#  "エラー":"負の値、または年が 9999 を超える時は ValueError。int でない時（bool を含む）は TypeError"}
def utc_text(epoch: int) -> str:
    # bool は int の一種だが、時刻の値としては扱わない
    if isinstance(epoch, bool) or not isinstance(epoch, int):
        raise TypeError("epoch は int で指定してください")
    if epoch < 0:
        raise ValueError("epoch は 0 以上で指定してください")
    try:
        # 起点に秒数を足す。年が範囲を超えると OverflowError になる
        moment = _EPOCH + datetime.timedelta(seconds=epoch)
    except OverflowError as error:
        raise ValueError("epoch が表せる範囲を超えています") from error
    return moment.strftime("%Y-%m-%d %H:%M UTC")
