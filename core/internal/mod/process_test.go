package mod

import (
	"context"
	"encoding/json"
	"errors"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/event"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// 試験で模擬MODとして起動するための環境変数名。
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

// {"責務":{"helperID":"模擬MOD自身のidを、起動された名前（symlinkの名前）から決める"},
//
//	"戻り値":{"id":"例: test.helper"}}
func helperID() string {
	return filepath.Base(os.Args[0])
}

// {"責務":{"runHelperMOD":"模擬MODとして、hello・invoke・call・cancel・shutdownに応答する"},
//
//	"処理":["helloに対応版で応答する","echoは入力をそのまま返す","failは誤りを返す","slowはcancelか10秒まで待つ",
//	  "callechoは別のMODのechoを呼び、その結果を返す","shutdownにはshutdown_ackで応じて終わる"]}
func runHelperMOD() {
	reader := protocol.NewReader(os.Stdin)
	writer := protocol.NewWriter(os.Stdout)

	var mu sync.Mutex
	cancels := map[string]chan struct{}{}
	calls := map[string]chan protocol.Message{}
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
				Mod:      &protocol.Identity{ID: helperID(), Version: "0.1.0"},
			})
		case protocol.TypeInvoke:
			switch msg.Action {
			case "echo":
				_ = writer.Write(protocol.Message{Type: protocol.TypeResult, ID: msg.ID, Output: msg.Input})
			case "emit":
				// 進捗を2件送ってから結果を返す（イベントの受け渡しの試験用）
				_ = writer.Write(protocol.Message{Type: protocol.TypeEvent, ID: msg.ID, Event: "progress", Data: json.RawMessage(`{"current":1}`)})
				_ = writer.Write(protocol.Message{Type: protocol.TypeEvent, ID: msg.ID, Event: "log", Data: json.RawMessage(`{"text":"ok"}`)})
				_ = writer.Write(protocol.Message{Type: protocol.TypeResult, ID: msg.ID, Output: json.RawMessage(`{"done":true}`)})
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
			case "callecho":
				// 別のMOD（test.helper）のechoを、Core経由で呼ぶ
				ch := make(chan protocol.Message, 1)
				callID := "call-" + msg.ID
				mu.Lock()
				calls[callID] = ch
				mu.Unlock()
				wg.Add(1)
				go func(id string, input json.RawMessage) {
					defer wg.Done()
					_ = writer.Write(protocol.Message{Type: protocol.TypeCall, ID: callID, Parent: id,
						Target: &protocol.Target{Mod: "test.helper", Action: "echo"}, Input: input})
					reply := <-ch
					if reply.Type == protocol.TypeCallResult {
						_ = writer.Write(protocol.Message{Type: protocol.TypeResult, ID: id, Output: reply.Output})
					} else {
						_ = writer.Write(protocol.Message{Type: protocol.TypeError, ID: id,
							Error: &protocol.Error{Code: "CALL_FAILED", Message: reply.Error.Code}})
					}
				}(msg.ID, msg.Input)
			}
		case protocol.TypeCallResult, protocol.TypeCallError:
			mu.Lock()
			if ch, ok := calls[msg.ID]; ok {
				ch <- msg
				delete(calls, msg.ID)
			}
			mu.Unlock()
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

// {"責務":{"helperPath":"模擬MODの実行ファイルを、指定した名前のsymlinkとして用意する"},
//
//	"引数":{"t":"試験の枠","name":"MODのid（symlinkの名前になる）"},"戻り値":{"path":"symlinkのパス"}}
func helperPath(t *testing.T, name string) string {
	t.Helper()
	exe, err := os.Executable()
	if err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(t.TempDir(), name)
	if err := os.Symlink(exe, path); err != nil {
		t.Fatal(err)
	}
	return path
}

// {"責務":{"startHelper":"模擬MODを起動し、handshakeまで済ませたProcessを返す"},
//
//	"引数":{"t":"試験の枠"},"戻り値":{"p":"使えるProcess"}}
func startHelper(t *testing.T) *Process {
	t.Helper()
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	p, err := Start(ctx, helperPath(t, "test.helper"), nil, []string{helperEnv + "=1"}, "test.helper", nil)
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

// {"責務":{"TestEventsReachInvocationSink":"呼出しの文脈に載せた受け口へ、そのMODのイベントが届いた順に入り、他の呼出しへは混ざらないことを確かめる"},
//
//	"処理":["受け口を載せた文脈で emit を呼び、2件のイベントと結果を見る","受け口を載せない呼出しのイベントは届かないことを見る"]}
func TestEventsReachInvocationSink(t *testing.T) {
	p := startHelper(t)
	defer p.Shutdown()

	var got []string
	var mu sync.Mutex
	ctx := event.WithSink(context.Background(), func(e event.Event) {
		mu.Lock()
		got = append(got, e.Name)
		mu.Unlock()
	})
	out, err := p.Invoke(ctx, "emit", nil)
	if err != nil || string(out) != `{"done":true}` {
		t.Fatalf("結果 = %s, %v", out, err)
	}
	if strings.Join(got, ",") != "progress,log" {
		t.Fatalf("届いたイベント = %v", got)
	}
	if _, err := p.Invoke(context.Background(), "emit", nil); err != nil {
		t.Fatal(err)
	}
	if len(got) != 2 {
		t.Fatalf("受け口の無い呼出しのイベントが届いた: %v", got)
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
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	_, err := Start(ctx, helperPath(t, "test.helper"), nil, []string{helperEnv + "=1"}, "other.id", nil)
	if err == nil {
		t.Fatal("idの違いを拒否すべきです")
	}
}

// {"責務":{"TestCallHandlerRoutesMODCall":"MODからのcallが、登録した関数へ渡り、結果が戻ることを確かめる"},
//
//	"処理":["callを返す関数を登録する","callechoを呼び、関数が受けた入力が結果として戻ることを見る"]}
func TestCallHandlerRoutesMODCall(t *testing.T) {
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	p, err := Start(ctx, helperPath(t, "test.caller"), nil, []string{helperEnv + "=1"}, "test.caller", nil)
	if err != nil {
		t.Fatal(err)
	}
	defer p.Shutdown()
	p.SetCallHandler(func(ctx context.Context, msg protocol.Message) (json.RawMessage, error) {
		if msg.Target == nil || msg.Target.Mod != "test.helper" || msg.Target.Action != "echo" {
			return nil, &Error{Code: "CAPABILITY_NOT_FOUND", Message: "想定外の呼出"}
		}
		return msg.Input, nil
	})

	out, err := p.Invoke(context.Background(), "callecho", json.RawMessage(`{"n":7}`))
	if err != nil {
		t.Fatal(err)
	}
	if string(out) != `{"n":7}` {
		t.Fatalf("MOD間の呼出の結果が違います: %s", out)
	}
}
