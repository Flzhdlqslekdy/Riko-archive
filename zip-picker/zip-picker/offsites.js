// 설정의 "이 사이트에서는 끄기" 목록. 주소를 통째로 붙여넣어도 도메인만 저장한다
(function () {
  const box = document.getElementById("offSites");
  const host = (v) => {
    v = v.trim();
    if (!v) return "";
    try {
      return new URL(v.includes("://") ? v : "http://" + v).hostname.replace(/^www\./, "");
    } catch (e) {
      return "";
    }
  };
  chrome.storage.local.get({ offSites: [] }).then((s) => (box.value = (s.offSites || []).join("\n")));
  box.addEventListener("change", () => {
    const list = [...new Set(box.value.split(/[\s,]+/).map(host).filter(Boolean))];
    box.value = list.join("\n");
    chrome.storage.local.set({ offSites: list });
  });
})();
