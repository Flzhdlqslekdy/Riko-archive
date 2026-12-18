#!/bin/bash
# ZIP picker helper - uninstall (macOS). 받은 파일은 그대로 둔다.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
VENV="$HOME/.audio_downloader/venv"

echo
echo " ZIP picker helper - uninstall (macOS). Downloaded files are kept."
echo
PY="$VENV/bin/python"
# 전용 환경이 없으면 python을 찾지 않는다(가짜 /usr/bin/python3가 설치 팝업을 띄울 수 있어서). 아래 셸 방식으로 지운다
if [ -x "$PY" ]; then
  (cd "$HERE/downloader" && "$PY" install_host.py --uninstall)
else
  # python이 없어도 등록 파일만 지우면 된다
  for d in "Google/Chrome" "Google/Chrome Beta" "Chromium" "Microsoft Edge" "BraveSoftware/Brave-Browser" "Vivaldi"; do
    rm -f "$HOME/Library/Application Support/$d/NativeMessagingHosts/com.audiosniffer.downloader.json"
  done
  rm -f "$HOME/.audio_downloader/native_host.sh"
fi
# install-mac.command가 만든 전용 python 환경만 지운다 (그 밖의 파일은 건드리지 않음)
if [ -d "$VENV" ]; then
  rm -rf "$VENV"
  echo " removed: $VENV"
fi
if [ -t 0 ] && [ -z "${ZP_NONINTERACTIVE:-}" ]; then
  echo
  read -r -p " Press Enter to close / 엔터를 누르면 닫힙니다 " _
fi
