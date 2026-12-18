// zip-picker 실제 브라우저 시험: 확장을 올린 Chromium에서 ZIP 다운로드를 눌렀을 때 패널에 목록이 뜨는지
// 사용(저장소 맨 위에서): cd ci/e2e && npm install && node run.js ../../zip-picker
// 확인하는 것: ① 다운로드를 누르면 패널에 ZIP 목록 ② 같은 사이트 다른 탭에 붙은 목록도 표시 ③ 다른 사이트 것은 안 끌어옴
const { chromium } = require("playwright-core");
const http = require("http");
const fs = require("fs");
const os = require("os");
const path = require("path");
const zlib = require("zlib");

const EXT = path.resolve(process.argv[2]);
// Chromium 찾기: CHROMIUM_PATH > Playwright가 받아 둔 가장 새 chromium (윈도우·맥)
function findChromium() {
  if (process.env.CHROMIUM_PATH) return process.env.CHROMIUM_PATH;
  const base = process.platform === "darwin" ? path.join(os.homedir(), "Library/Caches/ms-playwright") : path.join(os.homedir(), "AppData/Local/ms-playwright");
  const dirs = fs.existsSync(base) ? fs.readdirSync(base).filter((d) => /^chromium-\d+$/.test(d)).sort((a, b) => +b.split("-")[1] - +a.split("-")[1]) : [];
  for (const d of dirs) {
    for (const rel of ["chrome-win64/chrome.exe", "chrome-mac-arm64/Chromium.app/Contents/MacOS/Chromium", "chrome-mac/Chromium.app/Contents/MacOS/Chromium"]) {
      const p = path.join(base, d, rel);
      if (fs.existsSync(p)) return p;
    }
  }
  throw new Error("Chromium을 못 찾았어요. npx playwright install chromium 또는 CHROMIUM_PATH를 정하세요");
}
const EXE = findChromium();

// ---- 폴더 + mp3 + pdf가 든 진짜 ZIP 만들기 (stored, 1MB 넘게) ----
function crc32(buf) {
  let c, t = [];
  for (let n = 0; n < 256; n++) { c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
  let crc = 0xffffffff;
  for (const b of buf) crc = t[(crc ^ b) & 0xff] ^ (crc >>> 8);
  return (crc ^ 0xffffffff) >>> 0;
}
function makeZip(files) {
  const locals = [], cents = [];
  let off = 0;
  for (const [name, data] of files) {
    const nb = Buffer.from(name, "utf8"), crc = crc32(data);
    const lh = Buffer.alloc(30); lh.writeUInt32LE(0x04034b50, 0); lh.writeUInt16LE(20, 4); lh.writeUInt16LE(0x800, 6); lh.writeUInt16LE(0, 8);
    lh.writeUInt32LE(crc, 14); lh.writeUInt32LE(data.length, 18); lh.writeUInt32LE(data.length, 22); lh.writeUInt16LE(nb.length, 26);
    const ch = Buffer.alloc(46); ch.writeUInt32LE(0x02014b50, 0); ch.writeUInt16LE(20, 4); ch.writeUInt16LE(20, 6); ch.writeUInt16LE(0x800, 8);
    ch.writeUInt32LE(crc, 16); ch.writeUInt32LE(data.length, 20); ch.writeUInt32LE(data.length, 24); ch.writeUInt16LE(nb.length, 28); ch.writeUInt32LE(off, 42);
    locals.push(lh, nb, data); cents.push(ch, nb); off += 30 + nb.length + data.length;
  }
  const cd = Buffer.concat(cents), e = Buffer.alloc(22);
  e.writeUInt32LE(0x06054b50, 0); e.writeUInt16LE(files.length, 8); e.writeUInt16LE(files.length, 10); e.writeUInt32LE(cd.length, 12); e.writeUInt32LE(off, 16);
  return Buffer.concat([...locals, cd, e]);
}
const mp3 = Buffer.concat([Buffer.from([0xff, 0xfb, 0x90, 0x64]), Buffer.alloc(700 * 1024, 1)]);
const ZIP = makeZip([
  ["01本編/01.mp3", mp3], ["01本編/02.mp3", mp3], ["02特典/03.mp3", mp3], ["readme.pdf", Buffer.from("%PDF-1.4 test")],
]);

const PAGE = `<!doctype html><title>Play test</title><h1>作品首页</h1>
<a id="dl" href="/get/RJ01780624.zip">下载</a> <a href="/viewer/readme.pdf">readme.pdf</a>`;
const srv = http.createServer((req, res) => {
  if (req.url.startsWith("/get/")) {
    const total = ZIP.length, h = { "Content-Type": "application/zip", "Accept-Ranges": "bytes", "Content-Disposition": 'attachment; filename="RJ01780624.zip"' };
    const m = /bytes=(\d+)-(\d*)/.exec(req.headers.range || "");
    if (m) {
      const s = +m[1], e = m[2] ? Math.min(+m[2], total - 1) : total - 1;
      res.writeHead(206, Object.assign(h, { "Content-Range": `bytes ${s}-${e}/${total}`, "Content-Length": e - s + 1 }));
      return res.end(ZIP.subarray(s, e + 1));
    }
    res.writeHead(200, Object.assign(h, { "Content-Length": total }));
    return res.end(ZIP);
  }
  res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
  res.end(PAGE);
});

const results = [];
const ok = (c, w) => { results.push([c, w]); console.log((c ? "  ok   " : "  FAIL ") + w); };

async function panelState(ctx, extId, tabId) {
  const p = await ctx.newPage();
  await p.goto(`chrome-extension://${extId}/sidepanel.html?tab=${tabId}`);
  await p.waitForTimeout(2500);
  const txt = await p.evaluate(() => document.body.innerText);
  const diag = await p.evaluate(async () => (await chrome.storage.session.get("zlog")).zlog || []);
  await p.close();
  return { txt, diag };
}

(async () => {
  await new Promise((r) => srv.listen(0, "127.0.0.1", r));
  const base = `http://127.0.0.1:${srv.address().port}`;
  const ctx = await chromium.launchPersistentContext(fs.mkdtempSync(path.join(os.tmpdir(), "zp-e2e-")), {
    executablePath: EXE, headless: false, acceptDownloads: true,
    args: [`--disable-extensions-except=${EXT}`, `--load-extension=${EXT}`],
  });
  let sw = ctx.serviceWorkers()[0] || (await ctx.waitForEvent("serviceworker"));
  const extId = new URL(sw.url()).host;
  console.log("ext", extId, "zip bytes", ZIP.length);
  const tabIdOf = async (url) => sw.evaluate(async (u) => (await chrome.tabs.query({})).find((t) => (t.url || "").startsWith(u)).id, url);

  // ① 평소: 페이지에서 다운로드를 누르면 그 탭 패널에 목록
  const page = await ctx.newPage();
  await page.goto(base + "/work/RJ01780624");
  await page.bringToFront();
  await page.click("#dl");
  await page.waitForTimeout(4000);
  const tid = await tabIdOf(base + "/work/");
  let st = await panelState(ctx, extId, tid);
  const lines = st.diag.map((x) => [x.kind, x.note].filter(Boolean).join(" → "));
  console.log("  diag:", lines.slice(-3).join(" | "));
  ok(lines.some((l) => /통째 받기는 취소함/.test(l)), "① 확장이 ZIP을 읽고 통째 받기를 취소");
  ok(/4\s*(개|files)/.test(st.txt) || /파일 4개/.test(st.txt), "① 같은 탭 패널에 파일 4개 목록");
  ok(lines.some((l) => /붙인 탭 #\d+/.test(l)), "① 진단에 붙인 탭이 남음");

  // ② 어긋남: 목록이 다른 탭(같은 사이트)에 붙은 상황 → 이 탭 패널에서도 보여야 함
  const other = await ctx.newPage();
  await other.goto(base + "/other");
  const oid = await tabIdOf(base + "/other");
  await sw.evaluate(async ({ oid, tid, base }) => {
    await chrome.storage.session.remove("z" + tid);
    const c = { url: base + "/get/RJ01780624.zip", name: "RJ01780624.zip", size: 0, time: Date.now(), ref: base };
    await chrome.storage.session.set({ ["z" + oid]: [c], zlatest: Object.assign({ tabId: oid }, c) });
  }, { oid, tid, base });
  st = await panelState(ctx, extId, tid);
  ok(/파일 4개/.test(st.txt), "② 다른 탭에 붙어도 같은 사이트면 이 탭 패널에 목록");

  // ③ 다른 사이트 것은 끌어오지 않음 (엉뚱한 작품이 뜨면 안 됨)
  await sw.evaluate(async ({ oid, tid }) => {
    await chrome.storage.session.remove("z" + tid);
    const c = { url: "http://example.invalid/x.zip", name: "x.zip", size: 0, time: Date.now(), ref: "http://example.invalid" };
    await chrome.storage.session.set({ ["z" + oid]: [c], zlatest: Object.assign({ tabId: oid }, c) });
  }, { oid, tid });
  st = await panelState(ctx, extId, tid);
  ok(!/x\.zip/.test(st.txt), "③ 다른 사이트에서 잡힌 ZIP은 이 탭에 안 뜸");

  await ctx.close();
  srv.close();
  const bad = results.filter((r) => !r[0]);
  console.log(bad.length ? `실패 ${bad.length}개` : "모두 통과");
  process.exit(bad.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
