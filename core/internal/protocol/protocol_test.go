package protocol

import (
	"bytes"
	"encoding/json"
	"errors"
	"io"
	"strings"
	"testing"
)

// {"責務":{"TestParseRejectsBadInput":"不正なJSONと必須欄の欠落を誤りにすることを確かめる"},
//
//	"処理":["不正なJSON、種別なし、未知の種別、必須欄の欠落を与える","すべて ErrInvalidMessage になることを見る"]}
func TestParseRejectsBadInput(t *testing.T) {
	cases := map[string]string{
		"JSONでない":         `{not json`,
		"種別なし":            `{"id":"1"}`,
		"未知の種別":           `{"type":"nope"}`,
		"invokeにaction無し": `{"type":"invoke","id":"1"}`,
		"errorにcode無し":    `{"type":"error","id":"1","error":{"message":"x"}}`,
		"helloに版無し":       `{"type":"hello"}`,
	}
	for name, line := range cases {
		t.Run(name, func(t *testing.T) {
			_, err := ParseMessage([]byte(line))
			if !errors.Is(err, ErrInvalidMessage) {
				t.Fatalf("ErrInvalidMessage を期待しましたが %v でした", err)
			}
		})
	}
}

// {"責務":{"TestRoundTrip":"送ったメッセージを読み直すと同じ内容になることを確かめる"},
//
//	"処理":["invokeを書く","Readerで読む","動作名と入力が一致することを見る"]}
func TestRoundTrip(t *testing.T) {
	var buf bytes.Buffer
	w := NewWriter(&buf)
	in := Message{Type: TypeInvoke, ID: "inv-001", Action: "read_text", Input: json.RawMessage(`{"path":"README.md"}`)}
	if err := w.Write(in); err != nil {
		t.Fatal(err)
	}
	if !strings.HasSuffix(buf.String(), "\n") || strings.Count(buf.String(), "\n") != 1 {
		t.Fatalf("1行のNDJSONを期待しました: %q", buf.String())
	}
	got, err := NewReader(&buf).Next()
	if err != nil {
		t.Fatal(err)
	}
	if got.ID != "inv-001" || got.Action != "read_text" || string(got.Input) != `{"path":"README.md"}` {
		t.Fatalf("読み直した内容が違います: %+v", got)
	}
}

// {"責務":{"TestReaderSkipsBlankAndEnds":"空行を読み飛ばし、終わりでio.EOFを返すことを確かめる"},
//
//	"処理":["空行を含む入力を読む","メッセージを1件読み、次でEOFを得る"]}
func TestReaderSkipsBlankAndEnds(t *testing.T) {
	r := NewReader(strings.NewReader("\n{\"type\":\"shutdown_ack\"}\n\n"))
	m, err := r.Next()
	if err != nil || m.Type != TypeShutdownAck {
		t.Fatalf("shutdown_ack を期待しました: %+v %v", m, err)
	}
	if _, err := r.Next(); err != io.EOF {
		t.Fatalf("io.EOF を期待しました: %v", err)
	}
}

// {"責務":{"TestHandshakeWithFakeMOD":"CoreとMODのhello交換が、版と識別子を含めて成立することを確かめる"},
//
//	"処理":["Core側のhelloを書く","模擬MODが読んで同じ版で応答する","返答の版と識別子を見る"]}
func TestHandshakeWithFakeMOD(t *testing.T) {
	// io.Pipe は（読み取り側, 書き込み側）を返す
	modIn, coreToMOD := io.Pipe()
	coreIn, modOut := io.Pipe()
	defer coreToMOD.Close()
	defer coreIn.Close()

	// 模擬MOD: hello を読み、対応版で応答する
	go func() {
		defer modOut.Close()
		r := NewReader(modIn)
		hello, err := r.Next()
		if err != nil || hello.Type != TypeHello || len(hello.Protocols) == 0 {
			return
		}
		w := NewWriter(modOut)
		_ = w.Write(Message{
			Type:     TypeHello,
			Protocol: Version,
			Mod:      &Identity{ID: "official.file", Version: "0.1.0"},
		})
	}()

	core := NewWriter(coreToMOD)
	if err := core.Write(Message{Type: TypeHello, Protocols: []string{Version}, Core: &Identity{Version: "0.1.0"}}); err != nil {
		t.Fatal(err)
	}
	reply, err := NewReader(coreIn).Next()
	if err != nil {
		t.Fatal(err)
	}
	if reply.Protocol != Version || reply.Mod == nil || reply.Mod.ID != "official.file" {
		t.Fatalf("handshake の応答が仕様と違います: %+v", reply)
	}
}
