#!/bin/bash
# ZIP picker helper - install (macOS)
# Finder에서 더블클릭하거나, 터미널에서:  bash install-mac.command
# 하는 일: ~/.audio_downloader/venv 에 전용 python 환경을 만들고(requests, imageio-ffmpeg 설치),
#          크롬(및 설치된 Edge·Brave 등)에 연결 프로그램을 등록한다. 관리자 권한 필요 없음.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
VENV="$HOME/.audio_downloader/venv"

pause_end() {
  # Finder에서 열었을 때 창이 바로 닫히지 않게. 시험(CI)에서는 기다리지 않는다
  if [ -t 0 ] && [ -z "${ZP_NONINTERACTIVE:-}" ]; then
    echo
    read -r -p " Press Enter to close / 엔터를 누르면 닫힙니다 " _
  fi
}

echo
echo " ZIP picker helper - install (macOS)"
echo " (mp3 convert / audio download helper. No admin rights needed.)"
echo

PY=""
TRIED=" "
for c in /opt/homebrew/bin/python3 /usr/local/bin/python3 "$(command -v python3 2>/dev/null)" /usr/bin/python3; do
  [ -n "$c" ] && [ -x "$c" ] || continue
  case "$TRIED" in *" $c "*) continue ;; esac  # 같은 파일은 한 번만 확인
  TRIED="$TRIED$c "
  # /usr/bin/python3는 개발자 도구가 없으면 가짜 파일이라, 실행하면 설치 팝업이 뜬다. 도구가 있을 때만 쓴다
  if [ "$c" = /usr/bin/python3 ] && ! xcode-select -p >/dev/null 2>&1; then continue; fi
  if "$c" -c 'import sys, venv; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
    PY="$c"
    break
  fi
done
if [ -z "$PY" ]; then
  echo " Python 3 not found. / Python 3이 없어요."
  echo "   Install it, then run this again / 설치한 뒤 다시 실행하세요:"
  echo "     xcode-select --install      (or https://www.python.org/downloads/macos/)"
  pause_end
  exit 1
fi
echo " python: $PY ($("$PY" -c 'import sys; print(sys.version.split()[0])'))"

if [ ! -x "$VENV/bin/python" ] || ! "$VENV/bin/python" -c 'import sys' >/dev/null 2>&1; then
  echo " creating venv: $VENV"
  rm -rf "$VENV"
  if ! "$PY" -m venv "$VENV"; then
    echo " Failed to create venv. / 전용 환경을 만들지 못했어요."
    pause_end
    exit 1
  fi
fi

echo " installing packages (requests, imageio-ffmpeg)..."
if ! "$VENV/bin/python" -m pip install --disable-pip-version-check --quiet --upgrade requests imageio-ffmpeg; then
  echo " Package install failed (offline?). Helper is registered but convert/download may not work."
  echo " 패키지를 설치하지 못했어요(인터넷 확인). 등록은 하지만 변환·받기가 안 될 수 있어요."
fi

cd "$HERE/downloader" || exit 1
"$VENV/bin/python" install_host.py "$@"
rc=$?
if [ $rc -ne 0 ]; then
  echo
  echo " Install failed. Please copy the message above when reporting. / 설치 실패. 위 문구를 복사해 알려 주세요."
fi
pause_end
exit $rc
