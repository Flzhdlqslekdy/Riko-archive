![ZIP Picker demo](./docs/demo.gif)

# ZIP Picker

[← Riko archive](../README.md)

[한국어](#한국어) · [English](#english) · [日本語](#日本語) · [简体中文](#简体中文)

## 한국어

**ZIP 골라 받기**: 사이트가 대용량 ZIP을 통째로 받으려 할 때 자동으로 가로채서, 안의 파일 목록을 보여 주고 **원하는 파일(예: mp3만)만 골라 받는** 크롬 확장입니다.

### 설치 (크롬 웹 스토어 없이 30초)

1. 이 저장소에서 `Code → Download ZIP`을 받아 압축을 풉니다.
2. `chrome://extensions`를 열고 오른쪽 위 **개발자 모드**를 켭니다.
3. 왼쪽 위 **압축해제된 확장 프로그램 로드** → **안쪽 `zip-picker/zip-picker` 폴더**(`manifest.json`이 들어 있는 폴더)를 고릅니다.
4. *(선택)* m4a·flac·영상 변환은 Windows와 Python이 필요합니다. `zip-picker/설치.bat`을 더블클릭하세요(폴더를 옮기면 다시 실행).

### 사용 방법
1. 크롬 오른쪽 위 확장 아이콘을 눌러 **사이드패널**을 엽니다.
2. 사이트에서 평소처럼 **ZIP 다운로드**를 누르면 통째 받기가 취소되고 패널에 파일 목록이 뜹니다. 원하는 파일만 골라 받으세요.

- **언어**: 브라우저 언어를 따라가며, 패널 설정(⚙)에서 언제든 바꿀 수 있습니다.
- **특정 사이트에서 끄기**: 설정의 "이 사이트에서는 끄기"에 도메인을 한 줄에 하나씩 적습니다.
- **받은 작품 비표시** *(기본 꺼짐)*: 설정의 "다 받으면 DLsite 비표시 작품으로 옮기기"를 켜면, DLsite에서 받은 ZIP의 고른 파일이 모두 저장되면 그 작품이 DLsite Play의 비표시 목록으로 옮겨집니다. DLsite에 로그인돼 있어야 하고, 비표시 목록에서 되돌릴 수 있습니다.

> 번역은 AI가 했고 원어민 검수는 없습니다. 이용 권한이 있는 콘텐츠를 개인적으로 보관하는 용도로만 쓰세요.

## English

**ZIP Picker**: a Chrome extension that intercepts bulk ZIP downloads, lists the files inside, and lets you **save only the files you want** (e.g., MP3 only) without downloading the whole archive.

### Install (30 seconds, no Chrome Web Store)
1. Click `Code → Download ZIP` in this repository and unzip it.
2. Open `chrome://extensions` and turn on **Developer mode** (top right).
3. Click **Load unpacked** → select the **inner `zip-picker/zip-picker` folder** (the one containing `manifest.json`).
4. *(Optional)* Converting m4a, flac, or video requires Windows and Python. Double-click `zip-picker/설치.bat` (installer). Run it again if you move the folder.

### How to Use
1. Click the extension icon in Chrome's toolbar to open the **Side Panel**.
2. Click a site's **ZIP download** button as usual — the full download is auto-canceled and the file list appears in the panel. Pick your files and save.

- **Language**: Follows your browser language. Change it anytime in Settings (⚙).
- **Turn off on a site**: Add domains, one per line, under "Turn off on these sites" in Settings.
- **Hide downloaded works** *(off by default)*: turn on "Hide the work on DLsite when done" in Settings, and once every selected file from a DLsite ZIP is saved, that work is moved to the hidden list in DLsite Play. You must be logged in to DLsite, and you can restore it from that list.

> Translations are AI-made and not reviewed by native speakers. Some internal error logs remain in Korean. Use only for personal archiving of content you have the right to use.

## 日本語

**ZIP選択ダウンローダー**: サイトの大容量ZIP一括ダウンロードを自動でキャンセルし、中身の一覧から**必要なファイル（mp3のみ等）だけを選んで保存**できるChrome拡張機能です。

### インストール（Chromeウェブストア不要・30秒）
1. このリポジトリの `Code → Download ZIP` でダウンロードして展開します。
2. `chrome://extensions` を開き、右上の**デベロッパーモード**をオンにします。
3. **パッケージ化されていない拡張機能を読み込む** → **内側の `zip-picker/zip-picker` フォルダー**（`manifest.json` があるフォルダー）を選びます。
4. *(任意)* m4a・flac・動画の変換にはWindowsとPythonが必要です。`zip-picker/설치.bat`（インストーラー）を実行してください（フォルダー移動時は再実行）。

### 使い方
1. Chrome右上の拡張アイコンを押して**サイドパネル**を開きます。
2. サイトで通常通り**ZIPダウンロード**を押すと一括保存が止まり、パネルにファイル一覧が出ます。必要な曲だけ選んで保存してください。

- **言語**: ブラウザーの言語に合わせます。パネルの設定（⚙）でいつでも変更できます。
- **特定のサイトで無効にする**: 設定の「このサイトでは無効」にドメインを1行に1件入力します。
- **保存した作品を非表示** *(初期設定はオフ)*: 設定の「完了後、DLsiteで非表示にする」をオンにすると、DLsiteのZIPから選んだファイルがすべて保存されると、その作品がDLsite Playの非表示リストに移ります。DLsiteへのログインが必要で、非表示リストから元に戻せます。

> 翻訳はAIによるもので、ネイティブの確認はありません。一部のエラー記録は韓国語のままです。利用権のあるコンテンツの個人保存目的にのみお使いください。

## 简体中文

**ZIP 筛选下载**：自动拦截网页的大体积 ZIP 完整下载，列出压缩包内的文件，让你**只保存需要的文件（如仅 mp3）**的 Chrome 扩展。

### 安装（无需 Chrome 应用商店 · 30 秒）
1. 在本仓库点击 `Code → Download ZIP`，下载并解压。
2. 打开 `chrome://extensions`，开启右上角的**开发者模式**。
3. 点击**加载已解压的扩展程序** → 选择**内层的 `zip-picker/zip-picker` 文件夹**（包含 `manifest.json` 的文件夹）。
4. *(可选)* 转换 m4a、flac 或视频需要 Windows 和 Python。双击运行 `zip-picker/설치.bat`（安装程序），移动文件夹后需重新运行。

### 使用方法
1. 点击 Chrome 工具栏上的扩展图标打开**侧边栏**。
2. 在网页正常点击 **ZIP 下载**，完整下载会自动取消并在侧边栏显示文件列表，勾选需要的文件即可保存。

- **语言**：跟随浏览器语言，可随时在设置（⚙）中切换。
- **在某些网站停用**：在设置的“在这些网站停用”中每行填写一个域名。
- **隐藏已下载的作品** *(默认关闭)*：在设置中开启“下载完成后在 DLsite 设为不显示”，从 DLsite 的 ZIP 中选中的文件全部保存后，该作品会移到 DLsite Play 的不显示列表。需要已登录 DLsite，可在该列表中恢复。

> 翻译由 AI 完成，未经母语者校对，部分错误日志仍为韩语。仅用于个人保存你有权使用的内容。
