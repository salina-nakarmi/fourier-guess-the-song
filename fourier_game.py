from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from fourier_guess_the_song import main
import spaces


@spaces.GPU
def _gpu_warmup():
    return True


if __name__ == "__main__":
    main()
