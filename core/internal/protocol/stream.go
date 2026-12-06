package protocol

import (
	"bufio"
	"io"
	"sync"
)

// 1行の上限。大きなデータは参照で渡す（仕様）ので、既定は1MiBとする。
const maxLineBytes = 1 << 20

// {"責務":{"Reader":"NDJSONを1行ずつ読み、メッセージにする"},
//
//	"処理":["行を読む","空行は読み飛ばす","1行をParseMessageで検査する"],
//	"フィールド":{"sc":"行の読み取り器","r":"入力元"}}
type Reader struct {
	sc *bufio.Scanner
}

// {"責務":{"NewReader":"入力元からNDJSONを読む Reader を作る"},
//
//	"引数":{"r":"MODの標準出力など"},"戻り値":{"reader":"作成した Reader"}}
func NewReader(r io.Reader) *Reader {
	sc := bufio.NewScanner(r)
	sc.Buffer(make([]byte, 64*1024), maxLineBytes)
	return &Reader{sc: sc}
}

// {"責務":{"Next":"次のメッセージを1件読む"},
//
//	"処理":["空行を読み飛ばす","1行をParseMessageで検査する"],
//	"戻り値":{"msg":"メッセージ","err":"終端はio.EOF、不正は ErrInvalidMessage"},
//	"エラー":{"io.EOF":"入力の終わり","ErrInvalidMessage":"形式の誤り"}}
func (r *Reader) Next() (Message, error) {
	for r.sc.Scan() {
		line := r.sc.Bytes()
		if len(line) == 0 {
			continue // 空行は仕様外だが、害がないので読み飛ばす
		}
		return ParseMessage(line)
	}
	if err := r.sc.Err(); err != nil {
		return Message{}, err
	}
	return Message{}, io.EOF
}

// {"責務":{"Writer":"メッセージを1行ずつ書き出す（並行呼び出しに安全）"},
//
//	"フィールド":{"w":"出力先","mu":"書き込みを直列にする鍵"}}
type Writer struct {
	w  io.Writer
	mu sync.Mutex
}

// {"責務":{"NewWriter":"出力先へ書くWriterを作る"},"引数":{"w":"MODの標準入力など"},
//
//	"戻り値":{"writer":"作成したWriter"}}
func NewWriter(w io.Writer) *Writer {
	return &Writer{w: w}
}

// {"責務":{"Write":"メッセージを1行にして書き出す"},
//
//	"処理":["Encodeで1行にする","鍵を取って全行を一度に書く"],
//	"引数":{"m":"送るメッセージ"},"エラー":{"ErrInvalidMessage":"検査に通らない","io":"書き出しの失敗"}}
func (w *Writer) Write(m Message) error {
	line, err := m.Encode()
	if err != nil {
		return err
	}
	w.mu.Lock()
	defer w.mu.Unlock()
	_, err = w.w.Write(line)
	return err
}
