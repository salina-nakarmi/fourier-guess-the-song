import unittest

import numpy as np

from fourier_guess_the_song.app import distort_audio


class DistortAudioTests(unittest.TestCase):
    def setUp(self) -> None:
        self.sample_rate = 8_000
        times = np.arange(self.sample_rate) / self.sample_rate
        self.low_tone = np.sin(2 * np.pi * 100 * times)
        self.high_tone = 0.5 * np.sin(2 * np.pi * 1_000 * times)
        self.signal = self.low_tone + self.high_tone

    def test_zero_cutoff_preserves_the_signal(self) -> None:
        result = distort_audio(self.signal, self.sample_rate, 0)
        np.testing.assert_allclose(result, self.signal, atol=1e-12)

    def test_cutoff_removes_low_tone_and_preserves_high_tone(self) -> None:
        result = distort_audio(self.signal, self.sample_rate, 500)
        low_amplitude = abs(np.dot(result, self.low_tone)) / self.sample_rate
        high_amplitude = abs(np.dot(result, self.high_tone)) / self.sample_rate

        self.assertLess(low_amplitude, 1e-10)
        self.assertAlmostEqual(high_amplitude, 0.25, places=10)


if __name__ == "__main__":
    unittest.main()
