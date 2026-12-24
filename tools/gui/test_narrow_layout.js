// 狭い画面で横方向のはみ出しが無いかを確認する。
// gui/learn/index.html を 390x844 と 1280x800 で開き、
// document.documentElement.scrollWidth がビューポート幅を超えないことを検査する。
// 失敗時は getBoundingClientRect().right が最大の要素を表示して exit 1 する。
const { chromium } = require('playwright');

const PAGE_URL = 'file:///home/user/Open-llm-learner/gui/learn/index.html';
const SIZES = [
  { width: 390, height: 844 },
  { width: 1280, height: 800 },
];

// 最も右にはみ出している要素のセレクタ候補と right 値を返す。
// 引数: なし。戻り値: { selector, right } の配列の先頭（最大 right）。
function findWidestElement() {
  let best = null;
  for (const el of document.querySelectorAll('*')) {
    const right = el.getBoundingClientRect().right;
    if (!best || right > best.right) {
      const id = el.id ? '#' + el.id : '';
      const cls = el.classList && el.classList.length ? '.' + Array.from(el.classList).join('.') : '';
      best = { selector: el.tagName.toLowerCase() + id + cls, right };
    }
  }
  return best;
}

// 各サイズでページを開き、横スクロール幅を検査する。
// 戻り値: 失敗が1件でもあれば true。
async function run() {
  const browser = await chromium.launch({
    executablePath: '/opt/pw-browsers/chromium',
    args: ['--no-sandbox'],
    headless: true,
  });
  let failed = false;
  try {
    for (const size of SIZES) {
      const context = await browser.newContext({
        viewport: size,
        deviceScaleFactor: 1,
      });
      const page = await context.newPage();
      await page.goto(PAGE_URL, { waitUntil: 'load' });
      const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
      const ok = scrollWidth <= size.width;
      console.log(
        `${ok ? 'PASS' : 'FAIL'} ${size.width}x${size.height} scrollWidth=${scrollWidth} viewport=${size.width}`
      );
      if (!ok) {
        failed = true;
        const widest = await page.evaluate(findWidestElement);
        console.log(`  widest: ${widest.selector} right=${widest.right}`);
      }
      await context.close();
    }
  } finally {
    await browser.close();
  }
  return failed;
}

run()
  .then((failed) => process.exit(failed ? 1 : 0))
  .catch((err) => {
    console.error(err);
    process.exit(1);
  });
