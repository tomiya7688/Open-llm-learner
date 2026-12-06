// Package mod は、Coreが起動するMODプロセスを管理する（起動・handshake・invoke・cancel・shutdown）。
// 設計: docs/mod-protocol-v1.md
package mod

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"sync"
	"time"

	"github.com/tomiya7688/open-llm-learner/core/internal/event"
	"github.com/tomiya7688/open-llm-learner/core/internal/protocol"
)

// キャンセルへの応答を待つ時間。過ぎたらプロセスを止める（仕様の猶予期間）。
const cancelGrace = 2 * time.Second

// 終了の応答を待つ時間。過ぎたらプロセスを止める。
const shutdownGrace = 2 * time.Second

// ErrCancelled は、Coreの要求でcancelされた時の誤りを表す。
var ErrCancelled = errors.New("mod: キャンセルされました")

// ErrTerminated は、MODプロセスが応答の途中で終わった時の誤りを表す。
var ErrTerminated = errors.New("mod: MODプロセスが終了しました")

// {"責務":{"Error":"MODが返した誤り、またはCoreが決めた誤りを表す"},
//
//	"フィールド":{"Code":"誤りの符号（MODが決めるか、仕様の予約符号）","Message":"説明","Details":"補足（不透明）"}}
type Error struct {
	Code    string
	Message string
	Details json.RawMessage
}

// {"責務":{"Error.Error":"誤りを文字列にする"},"戻り値":{"text":"符号と説明"}}
func (e *Error) Error() string {
	return fmt.Sprintf("%s: %s", e.Code, e.Message)
}

// {"責務":{"Process":"1つのMODプロセスと、その通信路を保持する"},
//
//	"処理":["起動したプロセス・書き込み口・読み取り口を持つ","応答待ちの呼出を番号で管理する","同時に1件だけ呼び出す"],
//	"フィールド":{"cmd":"起動したプロセス","w":"Coreから書く口","identity":"handshakeで確かめたMODの識別子",
//	  "pending":"応答待ちの呼出（id→応答の口）","mu":"pendingを守る鍵","invokeMu":"invokeを直列にする鍵",
//	  "done":"読み取りが終わったことを知らせる口","events":"イベントを受け取る関数（任意）","seq":"呼出番号"}}
type Process struct {
	cmd      *exec.Cmd
	w        *protocol.Writer
	identity protocol.Identity
	pending  map[string]chan protocol.Message
	mu       sync.Mutex
	invokeMu sync.Mutex
	done     chan struct{}
	events   func(id, event string, data json.RawMessage)
	sinks    map[string]event.Sink // 呼出番号ごとのイベントの受け口（文脈から取る）
	seq      int

	callMu      sync.Mutex
	callHandler CallHandler
}

// CallHandler は、MODからの call を処理する関数の型。出力か誤りを返す。
type CallHandler func(ctx context.Context, msg protocol.Message) (json.RawMessage, error)

// {"責務":{"Start":"MODを起動し、handshakeを行って使える状態にする"},
//
//	"処理":["プロセスを起動する","helloを送り、対応版の応答を読む","応答の版と識別子を確かめる","読み取りの処理を始める"],
//	"引数":{"ctx":"起動の期限","path":"MODの実行ファイル","args":"引数","env":"追加の環境変数",
//	  "events":"イベントの受け取り先（nil可）","expectID":"manifestに書かれたMODのid（空なら確かめない）"},
//	"戻り値":{"p":"使えるMODプロセス"},
//	"エラー":{"ErrTerminated":"応答前に終わった","*Error":"MODが対応版なしと返した","other":"起動の失敗"}}
func Start(ctx context.Context, path string, args []string, env []string, expectID string,
	events func(id, event string, data json.RawMessage)) (*Process, error) {
	// プロセスの寿命は ctx に縛らない（起動後も使うため）。期限は handshake にだけ使う
	cmd := exec.Command(path, args...)
	setProcessGroup(cmd) // 子孫をまとめて止められるよう、専用のプロセスグループで起動する
	cmd.Env = append(os.Environ(), env...)
	cmd.Stderr = os.Stderr // ログはstderrへ（仕様）
	stdin, err := cmd.StdinPipe()
	if err != nil {
		return nil, err
	}
	stdout, err := cmd.StdoutPipe()
	if err != nil {
		return nil, err
	}
	if err := cmd.Start(); err != nil {
		return nil, err
	}

	p := &Process{
		cmd:     cmd,
		w:       protocol.NewWriter(stdin),
		pending: map[string]chan protocol.Message{},
		sinks:   map[string]event.Sink{},
		done:    make(chan struct{}),
		events:  events,
	}
	reader := protocol.NewReader(stdout)

	// hello交換は読み取りの処理より前に、同期的に行う
	if err := p.w.Write(protocol.Message{
		Type:      protocol.TypeHello,
		Protocols: []string{protocol.Version},
		Core:      &protocol.Identity{Version: "0.1.0"},
	}); err != nil {
		p.kill()
		return nil, err
	}
	reply, err := readWithContext(ctx, reader)
	if err != nil {
		p.kill()
		return nil, fmt.Errorf("handshake に失敗しました: %w", err)
	}
	if reply.Type == protocol.TypeError && reply.Error != nil {
		p.kill()
		return nil, &Error{Code: reply.Error.Code, Message: reply.Error.Message, Details: reply.Error.Details}
	}
	if reply.Type != protocol.TypeHello || reply.Protocol != protocol.Version || reply.Mod == nil {
		p.kill()
		return nil, fmt.Errorf("handshake の応答が仕様と違います（種別 %q）", reply.Type)
	}
	if expectID != "" && reply.Mod.ID != expectID {
		p.kill()
		return nil, fmt.Errorf("MODのidが manifest と違います: %q と %q", reply.Mod.ID, expectID)
	}
	p.identity = *reply.Mod

	go p.readLoop(reader, stdout)
	return p, nil
}

// {"責務":{"SetCallHandler":"MODからのcallを処理する関数を登録する"},
//
//	"処理":["鍵を取って登録する"],
//	"引数":{"h":"callを処理する関数（nilなら無効）"},"副作用":"以後のcallはこの関数で処理される"}
func (p *Process) SetCallHandler(h CallHandler) {
	p.callMu.Lock()
	defer p.callMu.Unlock()
	p.callHandler = h
}

// {"責務":{"handleCall":"MODからのcallを、登録された関数で処理し、call_result か call_error を返す"},
//
//	"処理":["登録された関数を取る（無ければ誤り）","処理して結果か誤りを書き戻す"],
//	"引数":{"msg":"MODからのcall"},
//	"副作用":"MODへ call_result か call_error を書く"}
func (p *Process) handleCall(msg protocol.Message) {
	p.callMu.Lock()
	h := p.callHandler
	p.callMu.Unlock()

	var out json.RawMessage
	var err error
	if h == nil {
		err = &Error{Code: "CAPABILITY_NOT_FOUND", Message: "このCoreはMOD間の呼出を受け付けていません"}
	} else {
		out, err = h(context.Background(), msg)
	}
	if err != nil {
		var modErr *Error
		code, text := "INVALID_REQUEST", err.Error()
		if errors.As(err, &modErr) {
			code, text = modErr.Code, modErr.Message
		}
		_ = p.w.Write(protocol.Message{Type: protocol.TypeCallError, ID: msg.ID,
			Error: &protocol.Error{Code: code, Message: text}})
		return
	}
	_ = p.w.Write(protocol.Message{Type: protocol.TypeCallResult, ID: msg.ID, Output: out})
}

// {"責務":{"Identity":"handshakeで確かめたMODの識別子を返す"},"戻り値":{"identity":"id と version"}}
func (p *Process) Identity() protocol.Identity {
	return p.identity
}

// {"責務":{"Invoke":"MODの動作を1回呼び、結果を返す。期限切れや取消しは cancel を送って止める"},
//
//	"処理":["呼出番号を作り、応答の口を登録する","invokeを送る",
//	  "result・error・cancelled のどれかを待つ","期限切れ・取消しなら cancel を送り、猶予後にプロセスを止める"],
//	"引数":{"ctx":"期限と取消し","action":"動作名","input":"入力（JSON可）"},
//	"戻り値":{"output":"結果（不透明なJSON）"},
//	"エラー":{"*Error":"MODが返した誤り（TIMEOUTなど仕様の予約符号を含む）","ErrCancelled":"取消された","ErrTerminated":"途中で終わった"},
//	"補足":"同じプロセスへの呼出は直列にする（仕様の既定）"}
func (p *Process) Invoke(ctx context.Context, action string, input json.RawMessage) (json.RawMessage, error) {
	p.invokeMu.Lock()
	defer p.invokeMu.Unlock()

	id := p.nextID()
	ch := make(chan protocol.Message, 1)
	p.mu.Lock()
	p.pending[id] = ch
	if sink := event.From(ctx); sink != nil {
		p.sinks[id] = sink
	}
	p.mu.Unlock()
	defer p.forget(id)

	if err := p.w.Write(protocol.Message{Type: protocol.TypeInvoke, ID: id, Action: action, Input: input}); err != nil {
		return nil, err
	}

	select {
	case msg := <-ch:
		return p.finish(msg)
	case <-p.done:
		return nil, ErrTerminated
	case <-ctx.Done():
		return nil, p.abort(id, ch, ctx.Err())
	}
}

// {"責務":{"finish":"終わりの応答を、Invokeの結果と誤りに直す"},
//
//	"処理":["resultならoutputを返す","errorならErrorにする","cancelledならErrCancelledにする"],
//	"引数":{"msg":"終わりの応答"},"戻り値":{"output":"結果"},"エラー":{"*Error":"MODの誤り","ErrCancelled":"取消し済み"}}
func (p *Process) finish(msg protocol.Message) (json.RawMessage, error) {
	switch msg.Type {
	case protocol.TypeResult:
		return msg.Output, nil
	case protocol.TypeError:
		return nil, &Error{Code: msg.Error.Code, Message: msg.Error.Message, Details: msg.Error.Details}
	case protocol.TypeCancelled:
		return nil, ErrCancelled
	default:
		return nil, fmt.Errorf("想定しない応答です（種別 %q）", msg.Type)
	}
}

// {"責務":{"abort":"期限切れや取消しの時に、MODへcancelを送り、応答が無ければプロセスを止める"},
//
//	"処理":["cancelを送る","猶予の間、応答を待つ","応答が無ければプロセスを止める","期限切れならTIMEOUT、取消しならErrCancelledを返す"],
//	"引数":{"id":"呼出番号","ch":"応答の口","cause":"ctx.Err()の値"},"戻り値":{"err":"Coreが決めた誤り"}}
func (p *Process) abort(id string, ch chan protocol.Message, cause error) error {
	_ = p.w.Write(protocol.Message{Type: protocol.TypeCancel, ID: id})
	timer := time.NewTimer(cancelGrace)
	defer timer.Stop()
	select {
	case <-ch: // 応答が来た（cancelled など）
	case <-p.done:
	case <-timer.C:
		p.kill()
	}
	if errors.Is(cause, context.DeadlineExceeded) {
		return &Error{Code: "TIMEOUT", Message: "MODの応答が期限内に返りませんでした"}
	}
	return ErrCancelled
}

// {"責務":{"Shutdown":"MODに終了を求め、応答が無ければ止める"},
//
//	"処理":["shutdownを送る","shutdown_ackを待つ","猶予を過ぎたらプロセスを止める","プロセスの終了を待つ"],
//	"戻り値":{"err":"終了の待ちの失敗（通常はnil）"}}
func (p *Process) Shutdown() error {
	_ = p.w.Write(protocol.Message{Type: protocol.TypeShutdown})
	timer := time.NewTimer(shutdownGrace)
	defer timer.Stop()
	select {
	case <-p.done:
	case <-timer.C:
		p.kill()
	}
	<-p.done
	err := p.cmd.Wait()
	if err != nil {
		var exitErr *exec.ExitError
		if errors.As(err, &exitErr) {
			return nil // 終了コードは利用者の判断に任せる。ここでは正常終了として扱う
		}
	}
	return err
}

// {"責務":{"readLoop":"MODからの応答を読み、待っている呼出へ渡す"},
//
//	"処理":["1件ずつ読む","eventは受け取り先へ渡す","result・error・cancelledは待っている呼出へ渡す","終わったら全ての待ちを終わらせる"],
//	"引数":{"reader":"読み取り器","stdout":"MODの標準出力（閉じるため）"}}
func (p *Process) readLoop(reader *protocol.Reader, stdout io.ReadCloser) {
	defer close(p.done)
	defer stdout.Close()
	for {
		msg, err := reader.Next()
		if err != nil {
			return // 終わり（io.EOF）または形式の誤り。どちらも待ちを終わらせる
		}
		switch msg.Type {
		case protocol.TypeEvent:
			if p.events != nil {
				p.events(msg.ID, msg.Event, msg.Data)
			}
			p.emit(msg)
		case protocol.TypeResult, protocol.TypeError, protocol.TypeCancelled:
			p.deliver(msg)
		case protocol.TypeCall:
			// 別の処理で返す。読み取りを止めると、待っている呼出の応答も止まるため
			go p.handleCall(msg)
		case protocol.TypeShutdownAck:
			return
		}
	}
}

// {"責務":{"deliver":"終わりの応答を、待っている呼出へ渡す"},
//
//	"処理":["idに対応する待ちを探す","あれば1件だけ渡す（待ちが無ければ捨てる）"],
//	"引数":{"msg":"終わりの応答"}}
func (p *Process) deliver(msg protocol.Message) {
	p.mu.Lock()
	ch, ok := p.pending[msg.ID]
	if ok {
		delete(p.pending, msg.ID)
	}
	p.mu.Unlock()
	if ok {
		ch <- msg // バッファは1件なので止まらない
	}
}

// {"責務":{"forget":"呼出の待ちを外す（後から届いた応答は捨てる）"},"引数":{"id":"呼出番号"}}
func (p *Process) forget(id string) {
	p.mu.Lock()
	delete(p.pending, id)
	delete(p.sinks, id)
	p.mu.Unlock()
}

// {"責務":{"emit":"MODのイベントを、その呼出しの受け口へ渡す（受け口が無ければ捨てる）"},
//
//	"処理":["呼出番号の受け口を探す（鍵の中）","あれば鍵の外で、イベントを渡す"],
//	"引数":{"msg":"event の応答"},"副作用":"受け口の中身（呼出し元の器）を変える"}
func (p *Process) emit(msg protocol.Message) {
	p.mu.Lock()
	sink := p.sinks[msg.ID]
	p.mu.Unlock()
	if sink != nil {
		sink(event.Event{Name: msg.Event, Data: msg.Data, At: time.Now().UTC()})
	}
}

// {"責務":{"nextID":"呼出番号を作る（このプロセス内で一意）"},"戻り値":{"id":"例: inv-001"}}
func (p *Process) nextID() string {
	p.mu.Lock()
	defer p.mu.Unlock()
	p.seq++
	return fmt.Sprintf("inv-%03d", p.seq)
}

// {"責務":{"kill":"MODプロセスを強制的に止める"},"副作用":"プロセスを終了させる（既に終わっていれば何もしない）"}
func (p *Process) kill() {
	killGroup(p.cmd)
}

// {"責務":{"readWithContext":"期限付きで1件読む（期限が切れたら止める）"},
//
//	"処理":["別の処理で読む","期限が切れたら誤りを返す"],
//	"引数":{"ctx":"期限","reader":"読み取り器"},"戻り値":{"msg":"読んだメッセージ"},"エラー":{"ctx.Err":"期限切れ"}}
func readWithContext(ctx context.Context, reader *protocol.Reader) (protocol.Message, error) {
	type result struct {
		msg protocol.Message
		err error
	}
	ch := make(chan result, 1)
	go func() {
		m, err := reader.Next()
		ch <- result{m, err}
	}()
	select {
	case r := <-ch:
		return r.msg, r.err
	case <-ctx.Done():
		return protocol.Message{}, ctx.Err()
	}
}
