# ポモドーロタイマー

背景が透明な、文字だけが表示されるシンプルなポモドーロタイマーです（Windows / PySide6）。

## 操作

| 操作 | 動作 |
| --- | --- |
| Enter | `25:00` 表示からカウントダウン開始（「ピッ」と鳴る）／終了後（`0:00`）に `25:00` 表示へ戻す |
| Esc | 終了 |
| ドラッグ | 数字の部分をドラッグしてウインドウ移動 |
| 端をドラッグ | リサイズ（文字サイズも追従）。数字にカーソルを乗せてから端へ動かします。アクティブかつマウスカーソルが乗っている時は細い青の外枠が表示され、端の位置の目安になります |

- 数字の周り以外の透明な部分では、クリックが下の画面へ抜けます。数字にカーソルを乗せると、カーソルがウインドウの外へ出るまではウインドウ全体でクリックを受け取ります。
- 作業 25 分（白文字）→ 効果音（ピピピッ）→ 休憩 5 分（緑文字）→ 効果音（ピピピッ）→ `0:00` で停止します。
- カウント中の Enter は無視します。
- ウインドウの位置とサイズは終了時に保存され、次回起動時に復元されます。
- キー操作はウインドウがアクティブなとき有効です（反応しない場合は文字をクリック）。

## 実行

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## テスト

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## exe 作成

```powershell
.\build.ps1
```

`dist\PomodoroTimer\PomodoroTimer.exe` が作成されます。
Python は `pomodoro_timer_app\.venv` → 親フォルダの `.venv` の順に使い、どちらも無ければ `.venv` を作成します。
`.venv` の作成には `py` → `python` → `uv` の順に使えるものを使います。Microsoft Store を開くだけの `python` しか無い場合は、次の `uv` を試します。
スクリプト実行が無効な環境では `powershell -ExecutionPolicy Bypass -File .\build.ps1` で実行してください。

### 別の PC でビルドする

前提として、Python 3.10〜3.14（python.org 版）または uv が必要です。インターネットから PySide6 と PyInstaller をダウンロードします。

1. リポジトリを clone します。
   ```powershell
   git clone <リポジトリの URL> pomodoro_timer_app
   cd pomodoro_timer_app
   ```
2. ビルドします。初回は `.venv` の作成とパッケージのインストールに数分かかります。
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\build.ps1
   ```
3. `dist\PomodoroTimer\PomodoroTimer.exe` を起動します。
