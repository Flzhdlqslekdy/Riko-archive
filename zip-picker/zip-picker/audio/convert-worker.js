// WAV -> MP3 변환 워커. 사이드 패널에서 만들어 쓴다.
// lame.min.js(변환 엔진)는 별도로 같은 폴더에 있어야 한다. (guide.html의 '변환 엔진 설치' 참고)
importScripts("lame.min.js", "convert-core.js");

self.onmessage = async function (e) {
  const msg = e.data || {};
  const ctl = new AbortController();
  const READ_TIMEOUT = 30000;
  let timedOut = false;
  try {
    let hdrTimer;
    let res;
    try {
      hdrTimer = setTimeout(function () {
        timedOut = true;
        ctl.abort();
      }, READ_TIMEOUT);
      res = await fetch(msg.url, { credentials: "include", signal: ctl.signal });
    } finally {
      clearTimeout(hdrTimer);
    }
    if (!res.ok) throw new Error("서버 응답 " + res.status);
    const ce = res.headers.get("content-encoding");
    const total = Number(res.headers.get("content-length")) || msg.total || 0;
    const reader = res.body.getReader();
    async function* gen() {
      let got = 0;
      try {
        while (true) {
          let timer;
          let r;
          try {
            r = await Promise.race([
              reader.read(),
              new Promise(function (_, rej) {
                timer = setTimeout(function () {
                  timedOut = true;
                  ctl.abort();
                  rej(new Error("30초 동안 데이터가 오지 않았어요 (시간 초과)"));
                }, READ_TIMEOUT);
              }),
            ]);
          } finally {
            clearTimeout(timer);
          }
          if (r.done) break;
          got += r.value.length;
          yield r.value;
        }
        if (!ce && total > 0 && got !== total) {
          throw new Error("받은 크기가 달라요 (" + got + " / " + total + " 바이트 · 중간에 끊겼을 수 있어요)");
        }
      } finally {
        reader.cancel().catch(function () {});
      }
    }
    let last = -1;
    const parts = await self.WavMp3.wavToMp3({
      chunks: gen(),
      totalSize: total,
      kbps: msg.kbps || 320,
      Lame: self.lamejs,
      onProgress: function (p) {
        const pct = Math.floor(p * 100);
        if (pct !== last) {
          last = pct;
          self.postMessage({ type: "progress", pct: pct });
        }
      },
    });
    self.postMessage({ type: "done", parts: parts }, parts.map(function (p) { return p.buffer; }));
  } catch (err) {
    const message = timedOut && err && err.name === "AbortError"
      ? "30초 동안 서버 응답이 없어요 (시간 초과)"
      : String((err && err.message) || err);
    self.postMessage({ type: "error", message: message });
  }
};
