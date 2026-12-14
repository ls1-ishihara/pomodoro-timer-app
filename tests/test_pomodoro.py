import io
import unittest
import wave

from pomodoro import Phase, PomodoroTimer, make_beep_wav


class PomodoroTimerTests(unittest.TestCase):
    def test_full_cycle(self):
        timer = PomodoroTimer()
        self.assertEqual((timer.phase, timer.text), (Phase.IDLE, "25:00"))

        self.assertTrue(timer.press_enter(1000.0))
        self.assertFalse(timer.tick(1000.1))
        self.assertEqual((timer.phase, timer.text), (Phase.WORK, "25:00"))
        timer.tick(1001.0)
        self.assertEqual(timer.text, "24:59")

        self.assertTrue(timer.tick(1000.0 + 25 * 60))
        self.assertEqual((timer.phase, timer.text), (Phase.BREAK, "5:00"))
        timer.tick(1000.0 + 29 * 60 + 59.5)
        self.assertEqual(timer.text, "0:01")

        self.assertTrue(timer.tick(1000.0 + 30 * 60))
        self.assertEqual((timer.phase, timer.text), (Phase.DONE, "0:00"))
        self.assertFalse(timer.tick(1000.0 + 40 * 60))
        self.assertEqual(timer.text, "0:00")

        self.assertFalse(timer.press_enter(5000.0))
        self.assertEqual((timer.phase, timer.text), (Phase.IDLE, "25:00"))

    def test_enter_ignored_while_counting(self):
        timer = PomodoroTimer()
        timer.press_enter(0.0)
        timer.tick(10.0)
        self.assertFalse(timer.press_enter(10.0))
        self.assertEqual((timer.phase, timer.text), (Phase.WORK, "24:50"))

        timer.tick(25 * 60 + 30.0)
        self.assertFalse(timer.press_enter(25 * 60 + 30.0))
        self.assertEqual((timer.phase, timer.text), (Phase.BREAK, "4:30"))

    def test_beep_is_valid_wav(self):
        with wave.open(io.BytesIO(make_beep_wav())) as wav:
            self.assertEqual((wav.getnchannels(), wav.getsampwidth()), (1, 2))
            self.assertGreater(wav.getnframes(), 0)


if __name__ == "__main__":
    unittest.main()
