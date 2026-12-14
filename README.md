# ポモドーロタイマー

背景が透明な、文字だけが表示されるシンプルなポモドーロタイマーです（Windows / PySide6）。

## 操作

| 操作 | 動作 |
| --- | --- |
| Enter | `25:00` 表示からカウントダウン開始（「ピッ」と鳴る）／終了後（`0:00`）に `25:00` 表示へ戻す |
| Esc | 終了 |
| ドラッグ | ウインドウ移動 |
| 端をドラッグ | リサイズ（文字サイズも追従）。アクティブかつマウスカーソルが乗っている時は細い青の外枠が表示され、端の位置の目安になります |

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
スクリプト実行が無効な環境では `powershell -ExecutionPolicy Bypass -File .\build.ps1` で実行してください。
