'use strict';
// Markdown 変換の試験。HTML のエスケープ（スクリプトが通らない）と、基本の書式を確かめる。
const test = require('node:test');
const assert = require('node:assert');
const { render, escapeHtml } = require('../../gui/chat/markdown.js');

test('HTML はエスケープされ、タグとして残らない', () => {
  const html = render('<script>alert(1)</script> <img src=x onerror=alert(1)>');
  assert.ok(!html.includes('<script'));
  assert.ok(!html.includes('<img'));
  assert.ok(html.includes('&lt;script&gt;'));
});

test('コードブロックの中身もエスケープし、書式は解釈しない', () => {
  const html = render('```js\nconst a = "<b>**x**</b>";\n```');
  assert.match(html, /^<pre><code class="language-js">/);
  assert.ok(html.includes('&lt;b&gt;**x**&lt;/b&gt;'));
  assert.ok(!html.includes('<strong>'));
});

test('閉じていないコードブロックは最後までコードにする', () => {
  assert.match(render('```\nabc'), /<pre><code>abc<\/code><\/pre>/);
});

test('言語名に記号があるとコードブロックにならず本文として扱う', () => {
  const html = render('```"><script>\nx\n```');
  assert.ok(!html.includes('<script'));
});

test('見出し・箇条書き・番号つき・段落・インラインの書式', () => {
  const html = render('# 題\n\n- a\n- **b**\n\n1. x\n2. `y<z`\n\n本文 *強調*');
  assert.ok(html.includes('<h3>題</h3>'));
  assert.ok(html.includes('<ul><li>a</li><li><strong>b</strong></li></ul>'));
  assert.ok(html.includes('<ol><li>x</li><li><code>y&lt;z</code></li></ol>'));
  assert.ok(html.includes('<p>本文 <em>強調</em></p>'));
});

test('リンクと画像の記法は解釈せず文字のまま出す', () => {
  const html = render('[x](javascript:alert(1)) ![i](http://e/x.png)');
  assert.ok(!html.includes('<a'));
  assert.ok(!html.includes('<img'));
});

test('属性の引用符もエスケープする', () => {
  assert.strictEqual(escapeHtml('"\'&<>'), '&quot;&#39;&amp;&lt;&gt;');
});
