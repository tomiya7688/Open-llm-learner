package mod

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"sync"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 試験で使う模擬MODの起動合図。試験バイナリ自身を、環境変数つきで子プロセスとして起動する。
const helperEnv = "OLL_TEST_MOD_HELPER"

// {"責務":{"TestMain":"模擬MODとして起動された時は、MODの振る舞いをして終わる"},
//
//	"処理":["環境変数があれば模擬MODとして動く","無ければ通常の試験を行う"]}
func TestMain(m *testing.M) {
	if os.Getenv(helperEnv) == "1" {
		runHelperMOD()
		os.Exit(0)
	}
	os.Exit(m.Run())
}

// {"責務":{"runHelperMOD":"模擬MODとして、hello・invoke・cancel・shutdownに応答する"},
//
//	"処理":["helloに対応版で応答する","echoは入力をそのまま返す","failは誤りを返す","slowはcancelか10秒まで待つ","shutdownにはshutdown_ackで応じて終わる"]}
func runHelperMOD() {
	reader := protocol.NewReader(os.Stdin)
	writer := protocol.NewWriter(os.Stdout)

	var mu sync.Mutex
	cancels := map[string]chan struct{}{}
	var wg sync.WaitGroup

	for {
		msg, err := reader.Next()
		if err != nil {
			break
		}
		switch msg.Type {
		case protocol.TypeHello:
			_ = writer.Write(protocol.Message{
				Type:     protocol.TypeHello,
				Protocol: protocol.Version,
				Mod:      &protocol.Identity{ID: "test.helper", Version: "0.1.0"},
			})
		case protocol.TypeInvoke:
			switch msg.Action {
			case "echo":
				_ = writer.Write(protocol.Message{Type: protocol.TypeResult, ID: msg.ID, Output: msg.Input})
			case "fail":
				_ = writer.Write(protocol.Message{Type: protocol.TypeError, ID: msg.ID,
					Error: &protocol.Error{Code: "FILE_NOT_FOUND", Message: "見つかりません"}})
			case "slow":
				ch := make(chan struct{})
				mu.Lock()
				cancels[msg.ID] = ch
				mu.Unlock()
				wg.Add(1)
				go func(id string) {
					defer wg.Done()
					select {
					case <-ch:
						_ = writer.Write(protocol.Message{Type: protocol.TypeCancelled, ID: id})
					case <-time.After(10 * time.Second):
						_ = writer.Write(protocol.Message{Type: protocol.TypeResult, ID: id, Output: json.RawMessage(`"時間切れ"`)})
					}
				}(msg.ID)
			}
		case protocol.TypeCancel:
			mu.Lock()
			if ch, ok := cancels[msg.ID]; ok {
				close(ch)
				delete(cancels, msg.ID)
			}
			mu.Unlock()
		case protocol.TypeShutdown:
			wg.Wait()
			_ = writer.Write(protocol.Message{Type: protocol.TypeShutdownAck})
			return
		}
	}
	wg.Wait()
}

// {"責務":{"startHelper":"模擬MODを起動し、handshakeまで済ませたProcessを返す"},
//
//	"引数":{"t":"試験の枠"},"戻り値":{"p":"使えるProcess"}}
func startHelper(t *testing.T) *Process {
	t.Helper()
	exe, err := os.Executable()
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	p, err := Start(ctx, exe, []string{"-test.run=^$"}, []string{helperEnv + "=1"}, "test.helper", nil)
	if err != nil {
		t.Fatalf("起動に失敗: %v", err)
	}
	return p
}

// {"責務":{"TestInvokeRoundTrip":"handshake後にinvokeすると、入力がそのまま結果になることを確かめる"},
//
//	"処理":["模擬MODを起動する","echoを呼び、結果が入力と一致することを見る","終了させる"]}
func TestInvokeRoundTrip(t *testing.T) {
	p := startHelper(t)
	defer p.Shutdown()

	if p.Identity().ID != "test.helper" {
		t.Fatalf("識別子が違います: %+v", p.Identity())
	}
	out, err := p.Invoke(context.Background(), "echo", json.RawMessage(`{"text":"こんにちは"}`))
	if err != nil {
		t.Fatal(err)
	}
	if string(out) != `{"text":"こんにちは"}` {
		t.Fatalf("結果が違います: %s", out)
	}
}

// {"責務":{"TestInvokeReturnsMODError":"MODの誤りが、codeつきの*Errorとして返ることを確かめる"},
//
//	"処理":["failを呼ぶ","*Errorでcodeが FILE_NOT_FOUND と分かることを見る"]}
func TestInvokeReturnsMODError(t *testing.T) {
	p := startHelper(t)
	defer p.Shutdown()

	_, err := p.Invoke(context.Background(), "fail", nil)
	var modErr *Error
	if !errors.As(err, &modErr) || modErr.Code != "FILE_NOT_FOUND" {
		t.Fatalf("MODの誤りを期待しました: %v", err)
	}
}

// {"責務":{"TestInvokeTimeoutSendsCancel":"期限が切れると、MODへcancelが届き、TIMEOUTとして返ることを確かめる"},
//
//	"処理":["slowを期限つきで呼ぶ","TIMEOUTが返ることを見る","MODが応答した後も次の呼出が動くことを見る"]}
func TestInvokeTimeoutSendsCancel(t *testing.T) {
	p := startHelper(t)
	defer p.Shutdown()

	ctx, cancel := context.WithTimeout(context.Background(), 200*time.Millisecond)
	defer cancel()
	_, err := p.Invoke(ctx, "slow", nil)
	var modErr *Error
	if !errors.As(err, &modErr) || modErr.Code != "TIMEOUT" {
		t.Fatalf("TIMEOUTを期待しました: %v", err)
	}
	out, err := p.Invoke(context.Background(), "echo", json.RawMessage(`1`))
	if err != nil || string(out) != "1" {
		t.Fatalf("タイムアウト後の呼出が動きません: %s %v", out, err)
	}
}

// {"責務":{"TestInvokeCancelled":"取消しが届くと、ErrCancelledになることを確かめる"},
//
//	"処理":["slowを呼び、すぐ取り消す","ErrCancelledが返ることを見る"]}
func TestInvokeCancelled(t *testing.T) {
	p := startHelper(t)
	defer p.Shutdown()

	ctx, cancel := context.WithCancel(context.Background())
	go func() {
		time.Sleep(100 * time.Millisecond)
		cancel()
	}()
	_, err := p.Invoke(ctx, "slow", nil)
	if !errors.Is(err, ErrCancelled) {
		t.Fatalf("ErrCancelledを期待しました: %v", err)
	}
}

// {"責務":{"TestStartRejectsWrongID":"manifestのidと違うMODを、起動時に拒否することを確かめる"},
//
//	"処理":["期待するidを変えて起動する","誤りになることを見る"]}
func TestStartRejectsWrongID(t *testing.T) {
	exe, err := os.Executable()
	if err != nil {
		t.Fatal(err)
	}
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	_, err = Start(ctx, exe, []string{"-test.run=^$"}, []string{helperEnv + "=1"}, "other.id", nil)
	if err == nil {
		t.Fatal("idの違いを拒否すべきです")
	}
}
