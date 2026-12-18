#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ci/check_host.py - 설치기가 등록한 연결 프로그램을 "크롬이 하는 방식 그대로" 실행해서 확인한다 (GitHub Actions용)

  python ci/check_host.py <zip-picker 폴더>        (설치 스크립트를 먼저 실행해 둬야 한다)

확인하는 것
1) 등록: 맥은 ~/Library/Application Support/Google/Chrome/NativeMessagingHosts/*.json, Windows는 레지스트리.
   JSON의 path가 있고(맥은 실행 권한까지), allowed_origins에 이 확장의 ID가 들어 있는지
2) 그 path를 직접 실행해 4바이트 길이+JSON으로 대화: hello / pickdir / exists / convert(m4a->mp3) /
   start(내 PC 안의 시험 서버에서 받기) / cancel(느린 받기 멈추기) / open / 연결 닫으면 끝나는지
3) 맥이면 osascript 창 스크립트 2개를 osacompile로 문법 확인 (창은 띄우지 않는다)
창·탐색기는 띄우지 않는다(AUDIO_DL_PICK / AUDIO_DL_NO_OPEN / AUDIO_DL_POPUP_LOG).
"""
import http.server
import json
import os
import queue
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time

HOST_NAME = "com.audiosniffer.downloader"
IS_MAC = sys.platform == "darwin"
FAILS = []


def ok(cond, what):
    print(("  ok   " if cond else "  FAIL ") + what, flush=True)
    if not cond:
        FAILS.append(what)
    return cond


# ---------- 등록 확인 ----------
def registered_json():
    if IS_MAC:
        return os.path.join(os.path.expanduser("~"), "Library", "Application Support", "Google", "Chrome", "NativeMessagingHosts", HOST_NAME + ".json")
    import winreg

    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Google\Chrome\NativeMessagingHosts" + "\\" + HOST_NAME) as k:
        return winreg.QueryValueEx(k, "")[0]


def check_registration(root):
    sys.path.insert(0, os.path.join(root, "downloader"))
    import install_host

    ext_id = install_host.extension_id(os.path.join(root, "zip-picker", "manifest.json"))
    jp = registered_json()
    print("등록 파일:", jp)
    if not ok(os.path.isfile(jp), "등록 JSON이 있다"):
        return None
    with open(jp, encoding="utf-8") as f:
        data = json.load(f)
    ok(data.get("name") == HOST_NAME, "JSON name")
    ok(data.get("type") == "stdio", "JSON type=stdio")
    ok("chrome-extension://%s/" % ext_id in data.get("allowed_origins", []), "allowed_origins에 확장 ID %s" % ext_id)
    path = data.get("path", "")
    ok(os.path.isabs(path) and os.path.isfile(path), "실행 파일이 있다: " + path)
    if IS_MAC:
        ok(os.access(path, os.X_OK), "실행 권한이 있다")
    return path


# ---------- 연결 프로그램과 대화 ----------
class Host:
    def __init__(self, path, env):
        self.p = subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        self.q = queue.Queue()
        self.seen = []
        threading.Thread(target=self._read, daemon=True).start()
        threading.Thread(target=self._err, daemon=True).start()

    def _read(self):
        out = self.p.stdout
        while True:
            head = out.read(4)
            if len(head) < 4:
                self.q.put(None)
                return
            n = struct.unpack("<I", head)[0]
            self.q.put(json.loads(out.read(n).decode("utf-8")))

    def _err(self):
        for line in self.p.stderr:
            print("  [host stderr]", line.decode("utf-8", "replace").rstrip(), flush=True)

    def send(self, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.p.stdin.write(struct.pack("<I", len(data)) + data)
        self.p.stdin.flush()

    def wait(self, pred, timeout=60):
        end = time.time() + timeout
        while time.time() < end:
            try:
                m = self.q.get(timeout=max(0.1, end - time.time()))
            except queue.Empty:
                break
            if m is None:
                return None
            self.seen.append(m)
            if m.get("type") == "log":
                print("  [log]", m.get("line"), flush=True)
            if pred(m):
                return m
        return None

    def ask(self, obj, types, timeout=60):
        self.send(obj)
        return self.wait(lambda m: m.get("id") == obj.get("id") and m.get("type") in types, timeout)


# ---------- 시험 서버 (내 PC 안, 인터넷 안 씀) ----------
def start_server(files_dir):
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=files_dir, **k)

        def log_message(self, *a):
            pass

        def do_GET(self):
            if self.path.startswith("/slow.m4a"):  # 아주 느린 받기 (중단 시험용)
                self.send_response(200)
                self.send_header("Content-Type", "audio/mp4")
                self.send_header("Content-Length", str(50 * 1024 * 1024))
                self.end_headers()
                try:
                    for _ in range(600):
                        self.wfile.write(b"\0" * 4096)
                        self.wfile.flush()
                        time.sleep(0.1)
                except Exception:
                    pass
                return
            return super().do_GET()

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def make_audio(path, seconds=3):
    import imageio_ffmpeg

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff, "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=%d" % seconds, "-c:a", "aac", "-b:a", "128k", path], check=True)


def check_osascript(root):
    sys.path.insert(0, os.path.join(root, "downloader"))
    import audio_downloader
    import native_host

    for name, lines in (("폴더 선택창", native_host.MAC_PICK_SCRIPT), ("알림 창", audio_downloader.MAC_NOTIFY_SCRIPT)):
        out = os.path.join(tempfile.mkdtemp(), "x.scpt")
        cmd = ["osacompile", "-o", out]
        for ln in lines:
            cmd += ["-e", ln]
        r = subprocess.run(cmd, capture_output=True, text=True)
        ok(r.returncode == 0, "osascript 문법(%s) %s" % (name, r.stderr.strip()))


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else ".")
    if "--host" in sys.argv:  # 등록을 건드리지 않고 실행 파일만 시험할 때 (로컬 확인용)
        path = sys.argv[sys.argv.index("--host") + 1]
        print("== 1) 등록 확인 건너뜀 (--host) ==")
    else:
        print("== 1) 등록 확인 ==")
        path = check_registration(root)
    if not path:
        return 1

    work = tempfile.mkdtemp(prefix="zp_ci_")
    conv = os.path.join(work, "변환 폴더")  # 한글·띄어쓰기 경로도 확인
    srv_dir = os.path.join(work, "serve")
    out = os.path.join(work, "받은 곳")
    for d in (conv, srv_dir, out):
        os.makedirs(d)
    make_audio(os.path.join(srv_dir, "song.m4a"))
    srv = start_server(srv_dir)
    base = "http://127.0.0.1:%d/" % srv.server_address[1]

    env = dict(os.environ)
    if IS_MAC:  # Dock에서 켠 크롬이 도우미에 주는 것과 같은 최소 PATH로 시험한다
        env["PATH"] = "/usr/bin:/bin:/usr/sbin:/sbin"
    env = dict(env, AUDIO_DL_CONF=os.path.join(work, "conf"), AUDIO_DL_PICK=conv, AUDIO_DL_NO_OPEN="1", AUDIO_DL_POPUP_LOG=os.path.join(work, "popup.log"))
    print("== 2) 연결 프로그램과 대화 ==")
    h = Host(path, env)

    m = h.ask({"type": "hello", "id": "h1"}, ("hello", "error"), 30)
    ok(bool(m and m.get("ok") and m.get("tool")), "hello 응답 %s" % (m,))

    m = h.ask({"type": "pickdir", "id": "p1"}, ("picked", "error"), 30)
    ok(bool(m and m.get("type") == "picked" and m.get("convRoot")), "pickdir(변환 폴더 기억) %s" % (m,))

    make_audio(os.path.join(conv, "a.m4a"))
    m = h.ask({"type": "exists", "id": "e1", "rel": "a.m4a"}, ("exists", "error"), 30)
    ok(bool(m and m.get("exists") is True), "exists %s" % (m,))
    m = h.ask({"type": "exists", "id": "e2", "rel": "../escape.m4a"}, ("exists", "error"), 30)
    ok(bool(m and m.get("type") == "error"), "변환 폴더 밖 경로 거부")

    m = h.ask({"type": "convert", "id": "c1", "rel": "a.m4a", "name": "a.mp3", "mp3": 192}, ("converted", "error"), 180)
    ok(bool(m and m.get("type") == "converted"), "convert m4a->mp3 %s" % (m,))
    ok(os.path.isfile(os.path.join(conv, "a.mp3")), "mp3가 생겼다")
    ok(not os.path.exists(os.path.join(conv, "a.m4a")), "원본은 지웠다")

    m = h.ask({"type": "start", "id": "s1", "url": base + "song.m4a", "outdir": out, "name": "song", "noScan": True}, ("started", "error"), 30)
    ok(bool(m and m.get("type") == "started"), "start(받기 시작) %s" % (m,))
    done = h.wait(lambda x: x.get("id") == "s1" and x.get("type") == "event" and (x.get("event") or {}).get("event") == "done", 180)
    ex = h.wait(lambda x: x.get("id") == "s1" and x.get("type") == "exit", 60)
    ok(bool(ex and ex.get("code") == 0), "받기 끝(code 0) %s" % (ex,))
    saved = ((done or {}).get("event") or {}).get("saved") or []
    ok(bool(saved) and all(os.path.isfile(p) for p in saved), "받은 파일이 있다 %s" % saved)
    folder = ((done or {}).get("event") or {}).get("folder")

    if folder:
        m = h.ask({"type": "open", "id": "o1", "path": folder}, ("opened", "error"), 30)
        ok(bool(m and m.get("type") == "opened"), "open(받은 폴더) %s" % (m,))
    m = h.ask({"type": "open", "id": "o2", "path": work}, ("opened", "error"), 30)
    ok(bool(m and m.get("type") == "error"), "open(허락 안 한 폴더) 거부")

    time.sleep(1)
    try:
        with open(os.path.join(work, "popup.log"), encoding="utf-8") as f:
            pop = f.read()
    except OSError:
        pop = ""
    ok("받기 완료" in pop, "끝 알림 창을 띄우려 했다(시험이라 기록만)")

    m = h.ask({"type": "start", "id": "s2", "url": base + "slow.m4a", "outdir": out, "name": "slow", "noScan": True}, ("started", "error"), 30)
    ok(bool(m and m.get("type") == "started"), "느린 받기 시작")
    time.sleep(4)
    t0 = time.time()
    h.send({"type": "cancel", "id": "s2"})
    ex = h.wait(lambda x: x.get("id") == "s2" and x.get("type") == "exit", 30)
    ok(bool(ex and ex.get("cancelled")), "cancel로 멈춤 (%.1f초) %s" % (time.time() - t0, ex))
    left = [n for n in os.listdir(out) if n.startswith(".adl_")] if os.path.isdir(out) else []
    ok(not left, "중단 뒤 임시 폴더가 남지 않았다 %s" % left)

    h.p.stdin.close()
    try:
        h.p.wait(15)
        ok(True, "연결을 닫으면 끝난다")
    except subprocess.TimeoutExpired:
        h.p.kill()
        ok(False, "연결을 닫아도 안 끝난다")
    srv.shutdown()

    if IS_MAC:
        print("== 3) 맥 창 스크립트 문법 ==")
        check_osascript(root)

    shutil.rmtree(work, ignore_errors=True)
    print()
    if FAILS:
        print("실패 %d개:" % len(FAILS))
        for f in FAILS:
            print("  -", f)
        return 1
    print("모두 통과")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
