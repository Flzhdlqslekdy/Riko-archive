#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ci/build_zips.py - 배포용 zip 2개(윈도우용·맥용)를 만든다 (GitHub Actions용)

  python ci/build_zips.py <zip-picker 폴더> <출력 폴더>

결정 이유: 맥의 zip 명령은 한글 파일 이름에 UTF-8 표시를 붙이지 않아, 윈도우에서 풀면 설치.bat 이름이 깨졌다(2026-12-18 확인).
파이썬 zipfile은 한글 이름에 UTF-8 표시를 붙이고, 파일 권한(맥의 .command 실행 권한)도 그대로 담는다.
"""
import os
import stat
import sys
import zipfile

SKIP_DIRS = {"__pycache__", ".git"}
SKIP_FILES = {".DS_Store", "Thumbs.db", "desktop.ini"}


def add_tree(z, src, arc):
    for dp, dns, fns in os.walk(src):
        dns[:] = sorted(d for d in dns if d not in SKIP_DIRS)
        for fn in sorted(fns):
            if fn in SKIP_FILES or fn.endswith((".pyc", ".pyo")) or fn.startswith("._"):
                continue
            add_file(z, os.path.join(dp, fn), arc + "/" + os.path.relpath(os.path.join(dp, fn), src).replace(os.sep, "/"))


def add_file(z, path, arc, mode=None):
    st = os.stat(path)
    zi = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
    zi.compress_type = zipfile.ZIP_DEFLATED
    zi.create_system = 3  # 유닉스: 권한 칸을 맥 압축 해제 도구가 읽는다
    zi.external_attr = (stat.S_IFREG | (mode if mode is not None else (st.st_mode & 0o777) or 0o644)) << 16
    with open(path, "rb") as f:
        z.writestr(zi, f.read())


def build(root, out, kind):
    path = os.path.join(out, "zip-picker-%s.zip" % kind)
    with zipfile.ZipFile(path, "w") as z:
        add_tree(z, os.path.join(root, "zip-picker"), "zip-picker/zip-picker")
        add_tree(z, os.path.join(root, "downloader"), "zip-picker/downloader")
        if os.path.isfile(os.path.join(root, "README.md")):
            add_file(z, os.path.join(root, "README.md"), "zip-picker/README.md")
        if kind == "windows":
            for n in ("설치.bat", "제거.bat"):
                add_file(z, os.path.join(root, n), "zip-picker/" + n, 0o644)
        else:
            for n in ("install-mac.command", "uninstall-mac.command"):
                add_file(z, os.path.join(root, n), "zip-picker/" + n, 0o755)
    return path


def check(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        bad = [i.filename for i in z.infolist() if any(ord(c) > 127 for c in i.filename) and not (i.flag_bits & 0x800)]
        assert not bad, "UTF-8 표시 없는 이름: %r" % bad
        for need in ("zip-picker/zip-picker/manifest.json", "zip-picker/downloader/install_host.py", "zip-picker/downloader/native_host.py", "zip-picker/downloader/audio_downloader.py"):
            assert need in names, "빠진 파일: " + need
        for i in z.infolist():
            if i.filename.endswith(".command"):
                assert (i.external_attr >> 16) & 0o111, "실행 권한 없음: " + i.filename
    print("ok", os.path.basename(path), len(names), "files")


def main():
    root, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    os.makedirs(out, exist_ok=True)
    for kind in ("windows", "mac"):
        check(build(root, out, kind))
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
