// 다 받은 DLsite 작품을 DLsite Play의 '비표시 작품'으로 옮긴다 (설정 hideDone, 기본 꺼짐).
// Play API: GET /api/ignore → {works:[id]}, POST /api/ignore {works:[전체 목록]}.
// POST가 전체 목록을 덮어쓰므로, 지금 목록을 읽는 데 성공했을 때만 합쳐서 보낸다.
(() => {
  const API = "https://play.dlsite.com/api/ignore";
  let chain = Promise.resolve(); // 동시에 두 번 읽고 쓰면 한쪽 작품이 빠지므로 한 줄로 처리

  async function hide(url, code) {
    // 받은 파일 주소의 마지막 번호가 그 작품이다 (탭 제목에 다른 작품 번호가 있어도 안 속는다).
    // 000으로 끝나는 번호 하나만 있으면 천 단위 폴더 이름일 수 있어서 넘겨받은 번호를 쓴다.
    const inUrl = String(url || "").match(/(RJ|BJ|VJ)\d{6,8}/gi) || [];
    const last = inUrl.length ? inUrl[inUrl.length - 1] : "";
    const id = String(last && (inUrl.length > 1 || !/000$/.test(last)) ? last : code || "").toUpperCase();
    if (!/^https:\/\/([a-z0-9-]+\.)*dlsite\.(com|jp)\//i.test(url || "")) return "notdlsite";
    if (!/^(RJ|BJ|VJ)\d{6,8}$/.test(id)) return "nocode";
    const get = await fetch(API, { credentials: "include", headers: { Accept: "application/json" } });
    if (!get.ok) throw new Error("GET HTTP " + get.status);
    const works = (await get.json()).works;
    if (!Array.isArray(works)) throw new Error("GET: 목록 형식이 다름");
    if (works.includes(id)) return "already";
    const post = await fetch(API, {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ works: works.concat(id) }),
    });
    if (!post.ok) throw new Error("POST HTTP " + post.status);
    return "hidden";
  }

  globalThis.PlayHide = (url, code) => {
    const run = chain.then(() => hide(url, code));
    chain = run.catch(() => {});
    return run;
  };
})();
