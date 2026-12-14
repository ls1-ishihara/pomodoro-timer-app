from __future__ import annotations

import io
import math
import struct
import wave
from enum import Enum

WORK_SECONDS = 25 * 60
BREAK_SECONDS = 5 * 60


class Phase(Enum):
    IDLE = "idle"
    WORK = "work"
    BREAK = "break"
    DONE = "done"


def format_time(seconds: int) -> str:
    minutes, secs = divmod(max(seconds, 0), 60)
    return f"{minutes}:{secs:02d}"


class PomodoroTimer:
    """Enter で開始し、作業→休憩→停止と進むタイマー。時刻は外部から与える。"""

    def __init__(self, work_seconds: int = WORK_SECONDS, break_seconds: int = BREAK_SECONDS) -> None:
        self.work_seconds = work_seconds
        self.break_seconds = break_seconds
        self.phase = Phase.IDLE
        self._deadline = 0.0
        self._remaining = work_seconds

    def press_enter(self, now: float) -> bool:
        """Enter 入力を処理する。カウントダウンを開始した場合 True。"""
        if self.phase is Phase.IDLE:
            self.phase = Phase.WORK
            self._deadline = now + self.work_seconds
            self._remaining = self.work_seconds
            return True
        if self.phase is Phase.DONE:
            self.phase = Phase.IDLE
            self._remaining = self.work_seconds
        return False

    def tick(self, now: float) -> bool:
        """残り時間を更新する。フェーズが終了した (効果音を鳴らす) 場合 True。"""
        if self.phase not in (Phase.WORK, Phase.BREAK):
            return False
        self._remaining = max(0, math.ceil(self._deadline - now))
        if self._remaining > 0:
            return False
        if self.phase is Phase.WORK:
            self.phase = Phase.BREAK
            self._deadline += self.break_seconds
            self._remaining = max(0, math.ceil(self._deadline - now))
        else:
            self.phase = Phase.DONE
        return True

    @property
    def text(self) -> str:
        return format_time(self._remaining)


def make_beep_wav(
    frequency: float = 880.0,
    beeps: int = 3,
    beep_seconds: float = 0.12,
    gap_seconds: float = 0.08,
    sample_rate: int = 44100,
) -> bytes:
    """「ピピピッ」というビープ音の WAV データを生成する。"""
    frames = bytearray()
    beep_samples = int(sample_rate * beep_seconds)
    fade = int(sample_rate * 0.005)
    for index in range(beeps):
        for n in range(beep_samples):
            envelope = min(1.0, n / fade, (beep_samples - n) / fade)
            value = 0.5 * envelope * math.sin(2 * math.pi * frequency * n / sample_rate)
            frames += struct.pack("<h", int(value * 32767))
        if index < beeps - 1:
            frames += b"\x00\x00" * int(sample_rate * gap_seconds)
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(bytes(frames))
    return buffer.getvalue()
